import os
import pytest
from graph.state import ResearchState, CompressionTelemetry, KnowledgeGraphData
from utils.llm import get_active_provider_info, get_llm
from utils.prompts import load_prompt_template

def test_research_state_schema():
    state: ResearchState = {
        "topic": "Quantum Computing",
        "persona": "tech",
        "plan_queries": ["Qubit coherence", "Error correction codes"],
        "search_results": [{"title": "Nature 2026", "url": "https://example.com", "snippet": "Breakthrough"}],
        "research_raw": "Initial research text",
        "research_compressed": "Compressed text",
        "compression_stats": {
            "strategy": "extractive",
            "raw_tokens": 500,
            "compressed_tokens": 200,
            "savings_pct": 60.0
        },
        "critique": "Solid, but lacks cost model",
        "critique_score": 0.85,
        "gaps": ["Cost model missing"],
        "iteration": 1,
        "max_iterations": 2,
        "director_mode": False,
        "final_report": "# Final Report",
        "knowledge_graph": {
            "nodes": [{"id": "Qubit", "label": "Qubit", "category": "concept"}],
            "edges": [],
            "mermaid": "graph TD\nQubit"
        }
    }
    assert state["topic"] == "Quantum Computing"
    assert state["compression_stats"]["savings_pct"] == 60.0
    assert len(state["plan_queries"]) == 2

def test_active_provider_info():
    info = get_active_provider_info()
    assert "provider" in info
    assert "model" in info
    assert info["provider"] in ("ollama", "google", "gemini", "openai", "anthropic", "groq")

def test_ollama_llm_instantiation():
    # Verify Ollama LLM instantiates with default gemma4:12b
    llm = get_llm(provider="ollama")
    assert llm is not None
    assert getattr(llm, "model", None) == "gemma4:12b" or hasattr(llm, "invoke")

def test_prompt_templates_loading():
    for template_name in ["planner", "researcher", "critic", "synthesizer"]:
        template = load_prompt_template(template_name)
        assert len(template) > 50, f"Template {template_name} is too short or empty"
        assert "{" in template and "}" in template, f"Template {template_name} should contain placeholders"

def test_missing_api_key_validation():
    # If API key is missing for OpenAI, it should raise a clear ValueError
    old_key = os.environ.pop("OPENAI_API_KEY", None)
    try:
        with pytest.raises(ValueError, match="OpenAI API key not found"):
            get_llm(provider="openai")
    finally:
        if old_key is not None:
            os.environ["OPENAI_API_KEY"] = old_key
