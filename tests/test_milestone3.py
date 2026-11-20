import pytest
from context_compression.compressor import (
    count_tokens,
    compute_telemetry,
    compress_extractive,
    compress_claims,
    compress_abstractive,
    compress,
    score_sentence_density
)

SAMPLE_RESEARCH = """
In recent developments throughout 2026, superconducting qubit architectures have demonstrated notable progress in coherence times, with IBM and Google reporting T1 relaxation times exceeding 350 microseconds, representing a 40% improvement [IBM Quantum](https://ibm.com/quantum).
Needless to say, it is important to note that physical error rates of 1.2x10^-3 per two-qubit gate remain a challenge.
Furthermore, cryogenic cooling requirements at 15 millikelvin impose extreme power constraints, consuming up to 14 kW per dilution refrigerator.
In conclusion, commercial viability for cryptanalysis remains targeted for post-2030.
"""

def test_count_tokens():
    assert count_tokens("") == 0
    assert count_tokens("Hello world") >= 2
    raw_count = count_tokens(SAMPLE_RESEARCH)
    assert raw_count > 50

def test_compute_telemetry():
    tel = compute_telemetry("Hello world this is a test text.", "Hello world", "extractive")
    assert tel["strategy"] == "extractive"
    assert tel["raw_tokens"] > tel["compressed_tokens"]
    assert 0.0 < tel["savings_pct"] < 100.0

def test_score_sentence_density():
    high_density = "IBM achieved 99.5% fidelity at 14 kW power [Report](https://example.com)."
    low_density = "In conclusion, it is important to note that furthermore things are as mentioned earlier."
    assert score_sentence_density(high_density) > score_sentence_density(low_density)

def test_compress_extractive_boundary_preservation():
    # Target 60 tokens
    compressed, telemetry = compress_extractive(SAMPLE_RESEARCH, max_tokens=60)
    assert telemetry["compressed_tokens"] <= 65  # Slight buffer for encoding
    assert telemetry["savings_pct"] > 0
    # Complete sentence guarantee: should end with punctuation or markdown link
    assert compressed.endswith((".", "!", "?", ")"))
    # Highest density sentences (with 350 microseconds, 40%, 14 kW) should be prioritized
    assert ("350" in compressed or "40%" in compressed or "14 kW" in compressed)

def test_compress_claims():
    compressed, telemetry = compress_claims(SAMPLE_RESEARCH, max_tokens=70)
    assert telemetry["strategy"] == "structured_claims"
    lines = [l for l in compressed.split("\n") if l.strip()]
    for line in lines:
        assert line.startswith("•")

def test_compress_abstractive_with_mock_llm():
    class MockLLM:
        def invoke(self, prompt):
            class Resp:
                content = "• Superconducting qubits reached 350us T1 (40% gain) [IBM](https://ibm.com).\n• 15mK cryogenics consume 14kW per fridge."
            return Resp()

    compressed, telemetry = compress_abstractive(SAMPLE_RESEARCH, llm=MockLLM(), max_tokens=80)
    assert telemetry["strategy"] == "abstractive"
    assert "350us" in compressed
    assert telemetry["savings_pct"] > 30.0

def test_compress_unified_router():
    # Test strategy selection
    ext_res, ext_tel = compress(SAMPLE_RESEARCH, max_tokens=50, strategy="extractive")
    assert ext_tel["strategy"] == "extractive"

    cla_res, cla_tel = compress(SAMPLE_RESEARCH, max_tokens=50, strategy="claims")
    assert cla_tel["strategy"] == "structured_claims"

    # Default strategy
    def_res, def_tel = compress(SAMPLE_RESEARCH, max_tokens=50)
    assert def_tel["strategy"] == "extractive"
