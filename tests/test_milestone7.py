import os
import tempfile
import pytest
from utils.exporter import slugify, export_mission_report
from ui.banner import print_banner, print_status_bar
from ui.dashboard import execute_mission
from graph.state import ResearchState

class MockLLM:
    def invoke(self, prompt: str):
        class Resp:
            def __init__(self, content):
                self.content = content

        prompt_lower = prompt.lower()
        if "synthesizer" in prompt_lower or "executive-grade" in prompt_lower:
            return Resp("# Final Research Report\nQuantum computing coherence milestone. [IBM](https://ibm.com)\n## Critical Analysis\nCryogenics costs remain significant.")
        elif "planner" in prompt_lower or "queries" in prompt_lower:
            return Resp("1. Qubit coherence limits\n2. Cryogenic power footprint\n3. Commercial error thresholds")
        elif "critic" in prompt_lower or "scrutinize" in prompt_lower:
            return Resp("SCORE: 0.88\nGAPS:\nNone\nCRITIQUE:\nGood overview.")
        elif "knowledge graph" in prompt_lower:
            return Resp('{"nodes": [{"id": "Qubit", "label": "Qubit", "category": "technology"}], "edges": []}')
        else:
            return Resp("Grounded empirical findings with [Source](https://example.com) data.")

def test_slugify():
    assert slugify("Quantum Computing 2026!!") == "quantum_computing_2026"
    assert slugify("Solid-State Batteries") == "solid-state_batteries"
    assert slugify("") == "research_report"

def test_export_mission_report():
    state: ResearchState = {
        "topic": "Quantum Computing",
        "persona": "tech",
        "final_report": "## Executive Summary\nBreakthroughs in superconducting qubits.",
        "critique": "Solid analysis.",
        "search_results": [
            {"title": "IBM Quantum 2026", "url": "https://ibm.com/q", "snippet": "350 microseconds T1."}
        ],
        "compression_stats": {
            "strategy": "extractive",
            "raw_tokens": 800,
            "compressed_tokens": 300,
            "savings_pct": 62.5
        },
        "knowledge_graph": {
            "nodes": [{"id": "Qubit", "label": "Qubit", "category": "technology"}],
            "edges": [],
            "mermaid": "graph TD\nQubit"
        }
    }

    with tempfile.TemporaryDirectory() as tmpdir:
        result = export_mission_report(state, output_dir=tmpdir)
        assert os.path.exists(result["markdown_path"])
        assert os.path.exists(result["html_graph_path"])
        assert result["savings_pct"] == 62.5

        with open(result["markdown_path"], "r", encoding="utf-8") as f:
            md_content = f.read()

        assert "Research Dossier: Quantum Computing" in md_content
        assert "62.5% token savings" in md_content
        assert "IBM Quantum 2026" in md_content
        assert "graph TD" in md_content

def test_banner_and_status_bar():
    # Verify banner prints without crashing
    print_banner()
    print_status_bar(director_mode=True, active_persona="tech")

def test_execute_mission_dashboard():
    mock_llm = MockLLM()
    with tempfile.TemporaryDirectory() as tmpdir:
        # Patch output dir by calling execute_mission
        final_state = execute_mission(
            topic="Solid State Batteries",
            persona_id="tech",
            director_mode=False,
            max_iterations=1,
            llm=mock_llm
        )
        assert "final_report" in final_state
        assert "Quantum" in final_state["final_report"] or "Solid" in final_state["final_report"]
