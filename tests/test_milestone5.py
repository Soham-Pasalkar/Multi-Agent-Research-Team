import pytest
from agents.planner import planner_agent
from agents.critic import parse_critic_response, critic_agent
from agents.synthesizer import synthesizer_agent
from graph.research_graph import build_graph
from graph.state import ResearchState

class MockLLM:
    def __init__(self, responses=None):
        self.call_count = 0
        self.responses = responses or {}

    def invoke(self, prompt: str):
        self.call_count += 1
        class Resp:
            def __init__(self, content):
                self.content = content

        prompt_lower = prompt.lower()
        if "synthesizer" in prompt_lower or "executive-grade" in prompt_lower:
            return Resp("# Final Research Report\nQuantum computing has achieved notable coherence milestones. [IBM](https://ibm.com)\n## Critical Analysis\nCryogenic costs remain substantial.")
        elif "planner" in prompt_lower or "queries" in prompt_lower:
            return Resp("1. Qubit coherence limits\n2. Cryogenic power footprint\n3. Commercial error thresholds")
        elif "critic" in prompt_lower or "scrutinize" in prompt_lower:
            return Resp("SCORE: 0.65\nGAPS:\n- Missing dilution refrigerator maintenance costs\n- Lack of room-temp comparison\nCRITIQUE:\nThe research is promising but severely under-reports cryogenics cost.")
        elif "knowledge graph" in prompt_lower:
            return Resp('{"nodes": [{"id": "Qubit", "label": "Qubit", "category": "technology"}, {"id": "Cryo", "label": "Cryo", "category": "challenge"}], "edges": [{"source": "Qubit", "target": "Cryo", "relation": "needs"}]}')
        else:
            return Resp("General research findings with [Source](https://example.com/test) data.")

def test_planner_agent():
    mock_llm = MockLLM()
    queries = planner_agent("Quantum Computing", persona_id="tech", llm=mock_llm)
    assert len(queries) >= 2
    assert any("qubit" in q.lower() or "quantum" in q.lower() for q in queries)

def test_parse_critic_response_variations():
    # 0.0 - 1.0 format
    sample1 = "SCORE: 0.72\nGAPS:\n- Cost model\n- Cycle life\nCRITIQUE:\nGood overview but weak economics."
    s1, g1, c1 = parse_critic_response(sample1)
    assert s1 == 0.72
    assert len(g1) == 2
    assert "Cost model" in g1[0]
    assert "Good overview" in c1

    # Percentage format
    sample2 = "RATING: 85%\nGAPS:\n- Scale testing\nCRITIQUE:\nSolid paper."
    s2, g2, c2 = parse_critic_response(sample2)
    assert s2 == 0.85
    assert len(g2) == 1

    # 10-scale format
    sample3 = "Score: 7/10\nGAPS:\nNone\nCRITIQUE:\nBalanced."
    s3, g3, c3 = parse_critic_response(sample3)
    assert s3 == 0.70

def test_synthesizer_agent():
    mock_llm = MockLLM()
    report = synthesizer_agent(
        topic="Solid State Batteries",
        research_text="High energy density.",
        critique_text="Cycle life under-reported.",
        persona_id="general",
        director_guidance="Emphasize automotive scale.",
        llm=mock_llm
    )
    assert "# Final Research Report" in report

def test_build_graph_compilation():
    graph = build_graph(llm=MockLLM())
    assert graph is not None

def test_graph_execution_end_to_end():
    mock_llm = MockLLM()
    graph = build_graph(llm=mock_llm)

    initial_state: ResearchState = {
        "topic": "Quantum Computing",
        "persona": "general",
        "max_iterations": 1,
        "director_mode": False
    }

    result = graph.invoke(initial_state)

    assert "final_report" in result
    assert "Quantum" in result["final_report"]
    assert "compression_stats" in result
    assert result["compression_stats"]["raw_tokens"] > 0
    assert "knowledge_graph" in result
    assert len(result["knowledge_graph"]["nodes"]) >= 2
    assert "graph TD" in result["knowledge_graph"]["mermaid"]

def test_graph_director_looping():
    # Test that when director requests refinement, it loops back and iteration reaches 2
    mock_llm = MockLLM()
    
    def test_director_hook(state):
        if state.get("iteration", 0) == 1:
            return {
                "director_action": "refine",
                "plan_queries": ["Targeted gap query: dilution refrigerator cost"]
            }
        return {"director_action": "proceed"}

    graph = build_graph(llm=mock_llm, director_hook=test_director_hook)

    state: ResearchState = {
        "topic": "Quantum Computing",
        "persona": "tech",
        "max_iterations": 2,
        "director_mode": True
    }

    result = graph.invoke(state)
    assert result["iteration"] >= 2
    assert "final_report" in result
