import re
from typing import List, Optional
from utils.llm import get_llm
from utils.prompts import load_prompt_template
from agents.personas import get_persona

def planner_agent(
    topic: str,
    persona_id: str = "general",
    document_context: Optional[str] = None,
    llm = None
) -> List[str]:
    """
    Planner Agent:
    Decomposes the broad research topic into 3-4 targeted search queries
    tailored to the active persona and any ingested local document context.
    """
    if not topic or not topic.strip():
        return []

    if llm is None:
        llm = get_llm()

    persona = get_persona(persona_id)
    template = load_prompt_template("planner")

    doc_ctx = document_context or "No local documents provided."
    prompt = template.format(
        topic=topic.strip(),
        persona_context=persona.planner_directive,
        document_context=doc_ctx
    )

    try:
        response = llm.invoke(prompt)
        content = response.content.strip()
        lines = [l.strip() for l in content.split("\n") if l.strip()]
        
        # Clean query strings (remove bullet points, numbers, quotes)
        cleaned_queries = []
        for line in lines:
            q = re.sub(r'^[0-9\.\-\*•"\'\s]+', '', line)
            q = q.strip('"\' ')
            if len(q) > 5 and not q.lower().startswith(("here are", "queries:", "sure")):
                cleaned_queries.append(q)

        if len(cleaned_queries) >= 2:
            return cleaned_queries[:4]
    except Exception:
        pass

    # Heuristic fallback if LLM call or parsing fails
    clean_topic = topic.strip()
    return [
        f"{clean_topic} latest breakthroughs state of the art",
        f"{clean_topic} technical benchmarks empirical metrics",
        f"{clean_topic} limitations failure modes challenges"
    ]
