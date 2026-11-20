import re
from typing import Tuple, Dict, Any, List, Optional
import tiktoken

ENCODING_NAME = "cl100k_base"

try:
    _encoder = tiktoken.get_encoding(ENCODING_NAME)
except Exception:
    _encoder = None

def count_tokens(text: str) -> int:
    """Accurately counts tokens using tiktoken (cl100k_base)."""
    if not text:
        return 0
    if _encoder:
        return len(_encoder.encode(text))
    # Fallback approximation: 1 token ~= 4 characters
    return max(1, len(text) // 4)

def compute_telemetry(raw_text: str, compressed_text: str, strategy: str) -> Dict[str, Any]:
    """Calculates compression metrics and token savings percentage."""
    raw_tokens = count_tokens(raw_text)
    comp_tokens = count_tokens(compressed_text)
    savings = 0.0
    if raw_tokens > 0:
        savings = round(((raw_tokens - comp_tokens) / raw_tokens) * 100, 1)
        savings = max(0.0, savings)

    return {
        "strategy": strategy,
        "raw_tokens": raw_tokens,
        "compressed_tokens": comp_tokens,
        "savings_pct": savings
    }

def split_into_sentences(text: str) -> List[str]:
    """Splits text into coherent sentences or bullet items while preserving structure."""
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    elements = []
    for line in lines:
        if line.startswith(("-", "*", "#", "1.", "2.", "3.", "4.", "5.", "•")):
            elements.append(line)
        else:
            # Split standard paragraphs by sentence boundaries
            sub_sentences = re.split(r'(?<=[.!?])\s+', line)
            for s in sub_sentences:
                s_clean = s.strip()
                if s_clean:
                    elements.append(s_clean)
    return elements

def score_sentence_density(sentence: str) -> float:
    """
    Heuristic scoring for information density:
    Rewards figures, percentages, dates, citations [title](url), and technical terms.
    Penalizes conversational filler.
    """
    score = 1.0

    # Strong positive signals: numbers, metrics, currency, citations
    if re.search(r'\b\d+(\.\d+)?%?\b', sentence):
        score += 2.0
    if re.search(r'\[.+?\]\(.+?\)', sentence):  # Markdown citations
        score += 3.0
    if re.search(r'\b(measured|increased|decreased|resulted|benchmark|efficiency|cost|capacity)\b', sentence, re.I):
        score += 1.5

    # Penalize rhetorical / conversational filler
    filler_patterns = [
        r'\bin conclusion\b', r'\bit is important to note\b', r'\bas mentioned earlier\b',
        r'\bfurthermore\b', r'\bmoreover\b', r'\boverall\b', r'\bin summary\b',
        r'\bneedless to say\b', r'\bit should be noted\b'
    ]
    for pattern in filler_patterns:
        if re.search(pattern, sentence, re.I):
            score -= 1.0

    return max(0.1, score)

def compress_extractive(text: str, max_tokens: int = 350) -> Tuple[str, Dict[str, Any]]:
    """
    Strategy A: Extractive Sentence Distillation.
    Preserves complete sentence boundaries and selects highest-density factual statements
    within token budget. Zero mid-word or mid-sentence chops.
    """
    if not text:
        return "", compute_telemetry("", "", "extractive")

    raw_tokens = count_tokens(text)
    if raw_tokens <= max_tokens:
        return text, compute_telemetry(text, text, "extractive (passed-through)")

    elements = split_into_sentences(text)
    scored = [(el, score_sentence_density(el), idx) for idx, el in enumerate(elements)]
    
    # Sort by score descending to pick top informative items
    scored.sort(key=lambda x: x[1], reverse=True)

    selected = []
    current_tokens = 0

    for el, score, orig_idx in scored:
        el_tokens = count_tokens(el)
        if current_tokens + el_tokens + 2 <= max_tokens:
            selected.append((el, orig_idx))
            current_tokens += el_tokens + 2
        if current_tokens >= max_tokens:
            break

    # Restore chronological order
    selected.sort(key=lambda x: x[1])
    compressed_text = "\n".join([item[0] for item in selected])

    telemetry = compute_telemetry(text, compressed_text, "extractive")
    return compressed_text, telemetry

def compress_claims(text: str, max_tokens: int = 350) -> Tuple[str, Dict[str, Any]]:
    """
    Strategy B: Structured Claim Extraction.
    Transforms raw paragraphs into high-density assertion bullets,
    stripping conversational transitions and retaining evidence.
    """
    if not text:
        return "", compute_telemetry("", "", "structured_claims")

    elements = split_into_sentences(text)
    claims = []

    for el in elements:
        # Strip common transitional prefixes
        clean = re.sub(
            r'^(Furthermore|Moreover|In addition|Notably|Interestingly|However|Therefore|Thus),?\s*',
            '',
            el,
            flags=re.I
        )
        if len(clean) > 20:
            if not clean.startswith(("-", "*", "•")):
                clean = f"• {clean}"
            claims.append(clean)

    # Pack into token budget
    selected_claims = []
    current_tokens = 0
    for claim in claims:
        claim_tokens = count_tokens(claim)
        if current_tokens + claim_tokens + 1 <= max_tokens:
            selected_claims.append(claim)
            current_tokens += claim_tokens + 1
        else:
            break

    compressed_text = "\n".join(selected_claims)
    telemetry = compute_telemetry(text, compressed_text, "structured_claims")
    return compressed_text, telemetry

def compress_abstractive(
    text: str,
    llm = None,
    max_tokens: int = 350
) -> Tuple[str, Dict[str, Any]]:
    """
    Strategy C: Abstractive Densifier.
    Uses an LLM to rewrite verbose research into dense, fact-preserving bullet points.
    Falls back gracefully to extractive compression if LLM is unavailable.
    """
    if not text:
        return "", compute_telemetry("", "", "abstractive")

    raw_tokens = count_tokens(text)
    if raw_tokens <= max_tokens:
        return text, compute_telemetry(text, text, "abstractive (passed-through)")

    if llm is None:
        # Fallback to extractive
        return compress_extractive(text, max_tokens=max_tokens)

    prompt = f"""You are a high-density information compressor.
Compress the following research text into ultra-dense bullet points.
Requirements:
- Preserve all empirical metrics, numbers, percentages, dates, and markdown citations [Source](URL).
- Discard all polite, introductory, or transitional filler.
- Target strictly under {max_tokens} tokens.

Text to compress:
{text}

Output ONLY the compressed bullet points:"""

    try:
        response = llm.invoke(prompt)
        compressed_text = response.content.strip()
        telemetry = compute_telemetry(text, compressed_text, "abstractive")
        return compressed_text, telemetry
    except Exception:
        # Fallback to extractive if LLM call fails
        return compress_extractive(text, max_tokens=max_tokens)

def compress(
    text: str,
    max_tokens: int = 350,
    strategy: str = "extractive",
    llm = None
) -> Tuple[str, Dict[str, Any]]:
    """
    Unified entry point for context compression.
    Strategies: 'extractive', 'claims', 'abstractive'.
    Returns (compressed_text, telemetry_dict).
    """
    strategy = (strategy or "extractive").lower()

    if strategy in ("claims", "structured", "structured_claims"):
        return compress_claims(text, max_tokens=max_tokens)
    elif strategy in ("abstractive", "llm"):
        return compress_abstractive(text, llm=llm, max_tokens=max_tokens)
    else:
        return compress_extractive(text, max_tokens=max_tokens)
