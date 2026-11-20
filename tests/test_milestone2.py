import os
import tempfile
import pytest
from tools.search import search_web, format_search_results_for_prompt
from tools.document_loader import load_document, format_documents_for_prompt
from agents.researcher import researcher_agent

class DummyLLM:
    def __init__(self, response_text: str = "Research Output with [Source](https://example.com)"):
        self.response_text = response_text
        self.last_prompt = None

    def invoke(self, prompt: str):
        self.last_prompt = prompt
        class Response:
            def __init__(self, content):
                self.content = content
        return Response(self.response_text)

def test_search_web_empty_query():
    assert search_web("") == []
    assert search_web("   ") == []

def test_format_search_results_for_prompt():
    raw_hits = [
        {"title": "Quantum Physics 2026", "url": "https://example.com/qp", "snippet": "Breakthrough in qubit life."},
        {"title": "Tech Report", "url": "https://example.com/tr", "snippet": "Commercial viability roadmap."}
    ]
    formatted = format_search_results_for_prompt(raw_hits)
    assert "[1] [Quantum Physics 2026](https://example.com/qp)" in formatted
    assert "Breakthrough in qubit life" in formatted
    assert "[2] [Tech Report](https://example.com/tr)" in formatted

def test_load_document_text():
    with tempfile.NamedTemporaryFile(mode="w", suffix=".md", delete=False) as f:
        f.write("# Battery Research\nSolid-state electrolytes offer higher energy density.")
        temp_path = f.name

    try:
        doc = load_document(temp_path)
        assert doc["filename"] == os.path.basename(temp_path)
        assert doc["extension"] == ".md"
        assert "Solid-state electrolytes" in doc["text"]
        assert doc["is_truncated"] is False
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

def test_load_document_missing_file():
    with pytest.raises(FileNotFoundError):
        load_document("/non/existent/path/paper.pdf")

def test_researcher_agent_with_grounding():
    dummy_llm = DummyLLM("Grounded Research Briefing")
    hits = [{"title": "Nature Energy", "url": "https://nature.com", "snippet": "Silicon anode stability reached 90%."}]
    doc_ctx = "Internal whitepaper on battery cell testing."

    output = researcher_agent(
        topic="Silicon Anodes",
        search_results=hits,
        document_context=doc_ctx,
        persona_directive="Focus on battery metrics.",
        llm=dummy_llm
    )

    assert output == "Grounded Research Briefing"
    assert "Silicon Anodes" in dummy_llm.last_prompt
    assert "https://nature.com" in dummy_llm.last_prompt
    assert "Internal whitepaper" in dummy_llm.last_prompt
    assert "Focus on battery metrics." in dummy_llm.last_prompt
