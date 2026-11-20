from typing import Callable, Optional, Dict, Any, List
from langgraph.graph import StateGraph, END

from graph.state import ResearchState
from agents.planner import planner_agent
from agents.researcher import researcher_agent
from agents.critic import critic_agent
from agents.synthesizer import synthesizer_agent
from agents.graph_builder import build_knowledge_graph
from agents.personas import get_persona
from context_compression.compressor import compress
from tools.search import search_web
from utils.llm import get_llm

def build_graph(llm = None, director_hook: Optional[Callable[[ResearchState], Dict[str, Any]]] = None):
    """
    Constructs and compiles the full Multi-Agent Research LangGraph pipeline.
    Flow:
      Planner -> Search -> Researcher -> Compressor -> Critic -> Director Check
      Conditional routing:
        - If gaps found & iteration < max_iterations: loop to Search
        - Else: Synthesizer -> Knowledge Graph Builder -> END
    """
    workflow = StateGraph(ResearchState)

    # 1. Planner Node
    def planner_node(state: ResearchState) -> Dict[str, Any]:
        topic = state.get("topic", "")
        persona_id = state.get("persona", "general")
        doc_ctx = state.get("local_docs_text")
        
        queries = planner_agent(
            topic=topic,
            persona_id=persona_id,
            document_context=doc_ctx,
            llm=llm
        )
        return {"plan_queries": queries}

    # 2. Search Node
    def search_node(state: ResearchState) -> Dict[str, Any]:
        queries = state.get("plan_queries", [])
        existing_results = list(state.get("search_results", []))
        
        # Search web for each query
        new_hits = []
        for q in queries:
            hits = search_web(q, max_results=3)
            new_hits.extend(hits)

        # Merge deduplicated by URL
        seen_urls = set(r.get("url", "") for r in existing_results if r.get("url"))
        for hit in new_hits:
            u = hit.get("url", "")
            if u not in seen_urls:
                seen_urls.add(u)
                existing_results.append(hit)

        return {"search_results": existing_results}

    # 3. Researcher Node
    def research_node(state: ResearchState) -> Dict[str, Any]:
        topic = state.get("topic", "")
        persona = get_persona(state.get("persona", "general"))
        doc_ctx = state.get("local_docs_text")
        search_hits = state.get("search_results", [])

        research_raw = researcher_agent(
            topic=topic,
            search_results=search_hits,
            document_context=doc_ctx,
            persona_directive=persona.researcher_directive,
            llm=llm
        )
        return {"research_raw": research_raw}

    # 4. Context Compressor Node
    def compress_node(state: ResearchState) -> Dict[str, Any]:
        raw_text = state.get("research_raw", "")
        strategy = state.get("compression_strategy", "extractive")
        
        compressed_text, telemetry = compress(
            text=raw_text,
            max_tokens=350,
            strategy=strategy,
            llm=llm
        )
        return {
            "research_compressed": compressed_text,
            "compression_stats": telemetry
        }

    # 5. Critic Node
    def critique_node(state: ResearchState) -> Dict[str, Any]:
        comp_text = state.get("research_compressed", "")
        persona_id = state.get("persona", "general")
        
        score, gaps, critique_text = critic_agent(
            research_text=comp_text,
            persona_id=persona_id,
            llm=llm
        )
        current_iter = state.get("iteration", 0) + 1

        return {
            "critique": critique_text,
            "critique_score": score,
            "gaps": gaps,
            "iteration": current_iter
        }

    # 6. Director Node (Human-in-the-Loop or Automated Gap Routing)
    def director_node(state: ResearchState) -> Dict[str, Any]:
        is_hitl = state.get("director_mode", False)
        score = state.get("critique_score", 0.8)
        iteration = state.get("iteration", 1)
        max_iter = state.get("max_iterations", 2)
        gaps = state.get("gaps", [])

        if is_hitl and director_hook is not None:
            # Delegate to custom director callback (e.g. CLI prompt)
            decision = director_hook(state)
            return decision

        # Automated logic
        if score < 0.75 and iteration < max_iter and gaps:
            gap_queries = [f"{state.get('topic', '')} {g[:50]}" for g in gaps[:2]]
            return {
                "director_action": "refine",
                "plan_queries": gap_queries
            }
        else:
            return {
                "director_action": "proceed"
            }

    # 7. Synthesizer Node
    def synthesize_node(state: ResearchState) -> Dict[str, Any]:
        topic = state.get("topic", "")
        persona_id = state.get("persona", "general")
        comp_research = state.get("research_compressed", "")
        critique = state.get("critique", "")
        feedback = state.get("director_feedback")

        final_report = synthesizer_agent(
            topic=topic,
            research_text=comp_research,
            critique_text=critique,
            persona_id=persona_id,
            director_guidance=feedback,
            llm=llm
        )
        return {"final_report": final_report}

    # 8. Knowledge Graph Builder Node
    def graph_node(state: ResearchState) -> Dict[str, Any]:
        topic = state.get("topic", "")
        final_report = state.get("final_report", "")
        
        kg_data = build_knowledge_graph(
            text=final_report,
            topic=topic,
            llm=llm
        )
        return {"knowledge_graph": kg_data}

    # Register all nodes
    workflow.add_node("planner", planner_node)
    workflow.add_node("search", search_node)
    workflow.add_node("researcher", research_node)
    workflow.add_node("compressor", compress_node)
    workflow.add_node("critic", critique_node)
    workflow.add_node("director", director_node)
    workflow.add_node("synthesizer", synthesize_node)
    workflow.add_node("graph_builder", graph_node)

    # Establish sequential flow
    workflow.set_entry_point("planner")
    workflow.add_edge("planner", "search")
    workflow.add_edge("search", "researcher")
    workflow.add_edge("researcher", "compressor")
    workflow.add_edge("compressor", "critic")
    workflow.add_edge("critic", "director")

    # Conditional routing edge from director
    def route_director_decision(state: ResearchState) -> str:
        action = state.get("director_action", "proceed")
        iteration = state.get("iteration", 1)
        max_iter = state.get("max_iterations", 2)

        if action == "refine" and iteration < max_iter:
            return "search"
        return "synthesizer"

    workflow.add_conditional_edges(
        "director",
        route_director_decision,
        {
            "search": "search",
            "synthesizer": "synthesizer"
        }
    )

    workflow.add_edge("synthesizer", "graph_builder")
    workflow.add_edge("graph_builder", END)

    return workflow.compile()
