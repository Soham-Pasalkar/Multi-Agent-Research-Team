import os
import tempfile
import pytest
from benchmark.comparator import (
    count_citations,
    evaluate_critical_depth,
    run_single_agent_baseline,
    run_multi_agent_team,
    run_benchmark
)

class MockLLM:
    def invoke(self, prompt: str):
        class Resp:
            def __init__(self, content):
                self.content = content

        prompt_lower = prompt.lower()
        if "synthesizer" in prompt_lower or "executive-grade" in prompt_lower:
            return Resp("# Final Research Report\nQuantum computing has achieved notable coherence milestones. [IBM](https://ibm.com)\n## Critical Analysis\nCryogenic costs remain a major trade-off and challenge.")
        elif "planner" in prompt_lower or "queries" in prompt_lower:
            return Resp("1. Qubit coherence limits\n2. Cryogenic power footprint\n3. Commercial error thresholds")
        elif "critic" in prompt_lower or "scrutinize" in prompt_lower:
            return Resp("SCORE: 0.85\nGAPS:\nNone\nCRITIQUE:\nSolid coverage of trade-offs.")
        elif "knowledge graph" in prompt_lower:
            return Resp('{"nodes": [{"id": "Qubit", "label": "Qubit", "category": "technology"}], "edges": []}')
        else:
            return Resp("Single agent response on Quantum Computing with trade-offs and limitations mentioned.")

def test_count_citations():
    assert count_citations("") == 0
    assert count_citations("No links here.") == 0
    text_with_links = "See [Nature 2026](https://nature.com/articles/123) and https://ibm.com/quantum."
    assert count_citations(text_with_links) >= 2

def test_evaluate_critical_depth():
    shallow_text = "Everything is great and perfect with no issues."
    deep_text = "The system faces severe trade-offs, cryogenic bottlenecks, failure modes, and unresolved scaling challenges."
    assert evaluate_critical_depth(deep_text) > evaluate_critical_depth(shallow_text)

def test_run_single_agent_baseline():
    mock_llm = MockLLM()
    res = run_single_agent_baseline("Quantum Computing", llm=mock_llm)
    assert "output" in res
    assert "latency_sec" in res
    assert res["total_tokens"] > 0
    assert 0.0 <= res["critical_depth_score"] <= 1.0

def test_run_multi_agent_team():
    mock_llm = MockLLM()
    res = run_multi_agent_team("Quantum Computing", persona_id="general", llm=mock_llm)
    assert "final_report" in res
    assert res["citations_count"] >= 1
    assert "knowledge_graph" in res
    assert res["compression_savings_pct"] >= 0.0

def test_run_benchmark_and_export():
    mock_llm = MockLLM()
    with tempfile.TemporaryDirectory() as tmpdir:
        bench_data = run_benchmark("Quantum Computing", persona_id="tech", llm=mock_llm, output_dir=tmpdir)
        assert os.path.exists(bench_data["report_path"])
        with open(bench_data["report_path"], "r", encoding="utf-8") as f:
            content = f.read()
        assert "Head-to-Head Research Benchmark" in content
        assert "Single-Agent Baseline" in content
        assert "Multi-Agent Team" in content
        assert "Quantitative Evaluation Card" in content
