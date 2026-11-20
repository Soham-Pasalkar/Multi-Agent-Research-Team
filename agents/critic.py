import re
from typing import Tuple, List, Optional
from utils.llm import get_llm
from utils.prompts import load_prompt_template
from agents.personas import get_persona

def parse_critic_response(content: str) -> Tuple[float, List[str], str]:
    """
    Parses LLM critic response into:
    (score: float [0.0 - 1.0], gaps: List[str], critique_text: str)
    """
    score = 0.80  # Default reasonable score
    gaps: List[str] = []

    # 1. Parse Score
    score_match = re.search(r'(?:SCORE|RATING):\s*([0-9]*\.?[0-9]+)(?:/10|/100|%)?', content, re.I)
    if score_match:
        try:
            val = float(score_match.group(1))
            if val > 1.0 and val <= 10.0:
                score = val / 10.0
            elif val > 10.0 and val <= 100.0:
                score = val / 100.0
            elif 0.0 <= val <= 1.0:
                score = val
        except ValueError:
            pass

    # 2. Parse Gaps
    gaps_match = re.search(r'GAPS:\s*(.*?)(?:CRITIQUE:|$)', content, re.DOTALL | re.I)
    if gaps_match:
        raw_gaps = gaps_match.group(1).strip()
        gap_lines = [l.strip() for l in raw_gaps.split("\n") if l.strip()]
        for gl in gap_lines:
            clean_g = re.sub(r'^[0-9\.\-\*•\s]+', '', gl).strip()
            if len(clean_g) > 8 and not clean_g.lower().startswith("none"):
                gaps.append(clean_g)

    # 3. Parse Critique body
    critique_match = re.search(r'CRITIQUE:\s*(.*)', content, re.DOTALL | re.I)
    if critique_match:
        critique_text = critique_match.group(1).strip()
    else:
        # Fallback to entire content
        critique_text = content.strip()

    return round(score, 2), gaps[:3], critique_text

def critic_agent(
    research_text: str,
    persona_id: str = "general",
    llm = None
) -> Tuple[float, List[str], str]:
    """
    Critic Agent:
    Audits the research briefing against persona-specific criteria,
    extracts identified gaps, and outputs a quality score from 0.00 to 1.00.
    Returns: (score, gaps, critique_text)
    """
    if not research_text or not research_text.strip():
        return 0.50, ["No research findings available to critique."], "Empty research input."

    if llm is None:
        llm = get_llm()

    persona = get_persona(persona_id)
    template = load_prompt_template("critic")

    prompt = template.format(
        persona_lens=persona.critic_lens,
        research_text=research_text
    )

    response = llm.invoke(prompt)
    content = response.content.strip()
    return parse_critic_response(content)
