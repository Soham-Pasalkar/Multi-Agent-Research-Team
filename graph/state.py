from typing import TypedDict, List, Dict, Any, Optional

class SearchHit(TypedDict, total=False):
    title: str
    url: str
    snippet: str

class CompressionTelemetry(TypedDict, total=False):
    strategy: str
    raw_tokens: int
    compressed_tokens: int
    savings_pct: float

class KnowledgeGraphData(TypedDict, total=False):
    nodes: List[Dict[str, str]]  # e.g., [{"id": "Qubit", "label": "Qubit", "category": "concept"}]
    edges: List[Dict[str, str]]  # e.g., [{"source": "Qubit", "target": "Decoherence", "relation": "subject to"}]
    mermaid: str

class ResearchState(TypedDict, total=False):
    topic: str
    persona: str  # general, investment, academic, tech, debunker
    local_docs_text: Optional[str]
    plan_queries: List[str]
    search_results: List[Dict[str, Any]]
    research_raw: str
    research_compressed: str
    compression_stats: CompressionTelemetry
    critique: str
    critique_score: float  # 0.0 to 1.0
    gaps: List[str]
    iteration: int
    max_iterations: int
    director_mode: bool
    director_action: Optional[str]  # 'proceed', 'refine', 'steer'
    director_feedback: Optional[str]
    final_report: str
    knowledge_graph: KnowledgeGraphData
