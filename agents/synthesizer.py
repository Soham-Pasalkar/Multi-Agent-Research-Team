from typing import Optional
from utils.llm import get_llm
from utils.prompts import load_prompt_template
from agents.personas import get_persona

def synthesizer_agent(
    topic: str,
    research_text: str,
    critique_text: str,
    persona_id: str = "general",
    director_guidance: Optional[str] = None,
    llm = None
) -> str:
    """
    Synthesizer Agent:
    Produces a final, executive-grade research dossier by reconciling research findings
    with critical evaluation and optional human-in-the-loop director feedback.
    """
    if llm is None:
        llm = get_llm()

    persona = get_persona(persona_id)
    template = load_prompt_template("synthesizer")

    guidance = director_guidance or "No custom director intervention; proceed with standard rigorous synthesis."

    prompt = template.format(
        topic=topic,
        persona_synthesis_lens=persona.synthesis_lens,
        research_text=research_text,
        critique_text=critique_text,
        director_guidance=guidance
    )

    response = llm.invoke(prompt)
    return response.content.strip()
