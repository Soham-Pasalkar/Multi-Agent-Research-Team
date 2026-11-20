from typing import Optional, List, Dict, Any
from utils.llm import get_llm
from utils.prompts import load_prompt_template
from tools.search import format_search_results_for_prompt

DEFAULT_PERSONA_DIRECTIVE = (
    "Conduct an objective, thorough empirical investigation covering recent developments, "
    "technical trade-offs, and verified data points."
)

def researcher_agent(
    topic: str,
    search_results: Optional[List[Dict[str, Any]]] = None,
    document_context: Optional[str] = None,
    persona_directive: Optional[str] = None,
    llm = None
) -> str:
    """
    Researcher Agent:
    Synthesizes factual, structured information grounded strictly on live web search results
    and optional local document excerpts. Embeds source citations as markdown hyperlinks.
    """
    if llm is None:
        llm = get_llm()

    template = load_prompt_template("researcher")
    
    formatted_search = format_search_results_for_prompt(search_results or [])
    doc_ctx = document_context or "No local documents provided."
    directive = persona_directive or DEFAULT_PERSONA_DIRECTIVE

    prompt = template.format(
        topic=topic,
        persona_directive=directive,
        document_context=doc_ctx,
        search_context=formatted_search
    )

    response = llm.invoke(prompt)
    return response.content
