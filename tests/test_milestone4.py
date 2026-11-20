import os
import tempfile
import pytest
from agents.personas import get_persona, list_personas, PERSONAS
from agents.graph_builder import (
    build_knowledge_graph,
    heuristic_graph_extraction,
    generate_mermaid
)
from utils.graph_visualizer import generate_mermaid_block, export_interactive_html

SAMPLE_REPORT = """
# Quantum Computing Landscape 2026
## Superconducting Qubits
Superconducting processors have achieved coherence times of 350 microseconds.
### Cryogenic Dilution Refrigerator
Dilution refrigerators maintain operating temperatures of 15 millikelvin.
## Error Correction Surface Codes
Logical qubits require high physical-to-logical overhead.
"""

def test_persona_registry():
    personas = list_personas()
    assert len(personas) == 5
    expected_ids = {"general", "investment", "academic", "tech", "debunker"}
    assert set(PERSONAS.keys()) == expected_ids

    for p in personas:
        assert p.id in expected_ids
        assert len(p.name) > 0
        assert len(p.planner_directive) > 20
        assert len(p.researcher_directive) > 20
        assert len(p.critic_lens) > 20
        assert len(p.synthesis_lens) > 20

    # Fallback to general
    assert get_persona("non_existent_persona").id == "general"
    assert get_persona("academic").id == "academic"

def test_heuristic_graph_extraction():
    data = heuristic_graph_extraction(SAMPLE_REPORT, topic="Quantum Computing")
    assert "nodes" in data
    assert "edges" in data
    assert len(data["nodes"]) >= 3
    assert len(data["edges"]) >= 2
    
    # Topic should be the root concept node
    assert any("Quantum" in n["label"] for n in data["nodes"])

def test_generate_mermaid():
    nodes = [{"id": "Q1", "label": "Qubit", "category": "tech"}, {"id": "C1", "label": "Cryogenics", "category": "challenge"}]
    edges = [{"source": "Q1", "target": "C1", "relation": "cooled by"}]
    mermaid = generate_mermaid(nodes, edges)
    assert mermaid.startswith("graph TD")
    assert 'Q1["Qubit"]' in mermaid
    assert 'Q1 -->|"cooled by"| C1' in mermaid

def test_build_knowledge_graph():
    kg = build_knowledge_graph(SAMPLE_REPORT, topic="Quantum Computing", llm=None)
    assert "nodes" in kg
    assert "edges" in kg
    assert "mermaid" in kg
    assert len(kg["nodes"]) >= 3
    assert "graph TD" in kg["mermaid"]

def test_build_knowledge_graph_with_mock_llm():
    class MockLLM:
        def invoke(self, prompt):
            class Resp:
                content = '{"nodes": [{"id": "Q1", "label": "Qubit", "category": "technology"}, {"id": "E1", "label": "Error Rate", "category": "metric"}, {"id": "C1", "label": "Cryo", "category": "challenge"}], "edges": [{"source": "Q1", "target": "E1", "relation": "exhibits"}, {"source": "Q1", "target": "C1", "relation": "requires"}]}'
            return Resp()

    kg = build_knowledge_graph(SAMPLE_REPORT, topic="Quantum Computing", llm=MockLLM())
    assert len(kg["nodes"]) == 3
    assert len(kg["edges"]) == 2
    assert "Qubit" in kg["mermaid"]

def test_graph_visualizer_mermaid_block():
    block = generate_mermaid_block("graph TD\nA-->B")
    assert block.startswith("```mermaid\n")
    assert block.endswith("\n```")

def test_export_interactive_html():
    kg = {
        "nodes": [
            {"id": "Qubit", "label": "Superconducting Qubit", "category": "technology"},
            {"id": "Cryo", "label": "15 mK Cryogenics", "category": "challenge"}
        ],
        "edges": [
            {"source": "Qubit", "target": "Cryo", "relation": "requires"}
        ],
        "mermaid": "graph TD\nQubit --> Cryo"
    }

    with tempfile.TemporaryDirectory() as tmpdir:
        out_path = os.path.join(tmpdir, "test_graph.html")
        created_path = export_interactive_html(kg, "Quantum Computing", out_path)
        assert os.path.exists(created_path)
        with open(created_path, "r", encoding="utf-8") as f:
            html = f.read()
        assert "Knowledge Graph: Quantum Computing" in html
        assert "Superconducting Qubit" in html
        assert "vis-network" in html
        assert "togglePhysics" in html
