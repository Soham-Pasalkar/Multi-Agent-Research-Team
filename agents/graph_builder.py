import json
import re
from typing import Dict, Any, List, Optional
from graph.state import KnowledgeGraphData

CATEGORY_COLORS = {
    "technology": "#38bdf8",  # Sky blue
    "metric": "#4ade80",      # Green
    "challenge": "#fb923c",   # Orange
    "concept": "#a855f7",     # Purple
    "organization": "#f43f5e" # Rose
}

def clean_node_id(text: str) -> str:
    """Creates a clean alphanumeric identifier for graph nodes."""
    clean = re.sub(r'[^a-zA-Z0-9_]', '', text.replace(" ", "_"))
    return clean[:25] or "Node"

def generate_mermaid(nodes: List[Dict[str, str]], edges: List[Dict[str, str]]) -> str:
    """Constructs a clean Mermaid graph diagram string."""
    lines = ["graph TD"]
    
    # Declare nodes with labels
    for n in nodes:
        nid = clean_node_id(n.get("id", n.get("label", "Node")))
        label = n.get("label", nid).replace('"', "'")
        lines.append(f'    {nid}["{label}"]')

    # Declare edges
    for e in edges:
        s_id = clean_node_id(e.get("source", ""))
        t_id = clean_node_id(e.get("target", ""))
        rel = e.get("relation", "relates to").replace('"', "'")
        if s_id and t_id:
            lines.append(f'    {s_id} -->|"{rel}"| {t_id}')

    return "\n".join(lines)

def heuristic_graph_extraction(text: str, topic: str) -> Dict[str, Any]:
    """
    Fallback deterministic heuristic extractor:
    Extracts key concepts from markdown headings and bullet claims.
    """
    nodes = []
    edges = []
    
    topic_id = clean_node_id(topic)
    nodes.append({
        "id": topic_id,
        "label": topic[:35],
        "category": "concept"
    })

    # Extract markdown headings or bullet points
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    extracted_items = []
    for line in lines:
        if line.startswith(("#", "###", "##", "•", "-", "*")):
            clean_item = re.sub(r'^[#•\-\*\d\.\s]+', '', line)
            clean_item = re.sub(r'\[(.*?)\]\(.*?\)', r'\1', clean_item)  # strip markdown links
            clean_item = clean_item.split(":")[0].strip()
            if 3 < len(clean_item) < 40 and clean_item.lower() != topic.lower():
                extracted_items.append(clean_item)

    # Pick up to 6 distinct items
    seen = set([topic.lower()])
    for item in extracted_items:
        if item.lower() not in seen and len(nodes) < 7:
            seen.add(item.lower())
            n_id = clean_node_id(item)
            cat = "metric" if re.search(r'\d', item) else "technology" if "tech" in item.lower() else "challenge" if "risk" in item.lower() else "concept"
            nodes.append({
                "id": n_id,
                "label": item,
                "category": cat
            })
            edges.append({
                "source": topic_id,
                "target": n_id,
                "relation": "comprises" if cat == "technology" else "measured by" if cat == "metric" else "associated with"
            })

    # Interconnect consecutive nodes if multiple exist
    if len(nodes) >= 3:
        for i in range(1, len(nodes) - 1):
            edges.append({
                "source": clean_node_id(nodes[i]["id"]),
                "target": clean_node_id(nodes[i+1]["id"]),
                "relation": "influences"
            })

    return {"nodes": nodes, "edges": edges}

def build_knowledge_graph(
    text: str,
    topic: str,
    llm = None
) -> KnowledgeGraphData:
    """
    Builds structured Knowledge Graph data containing nodes, edges, and Mermaid diagram.
    Uses LLM JSON extraction if available, falling back to deterministic extraction.
    """
    nodes: List[Dict[str, str]] = []
    edges: List[Dict[str, str]] = []

    if llm is not None:
        prompt = f"""You are a Knowledge Graph Architect.
Extract 6 to 9 key entities (concepts, technologies, metrics, challenges) and 6 to 10 directional relationships from this research summary.

Topic: {topic}

Research Summary:
{text[:2500]}

Output STRICTLY a JSON object with this exact schema:
{{
  "nodes": [
    {{"id": "ShortId", "label": "Readable Name", "category": "technology|metric|challenge|concept|organization"}}
  ],
  "edges": [
    {{"source": "ShortId1", "target": "ShortId2", "relation": "relationship verb phrase"}}
  ]
}}
Do NOT wrap in markdown quotes if possible, output raw JSON."""

        try:
            response = llm.invoke(prompt)
            raw_content = response.content.strip()
            # Clean possible markdown fencing
            raw_content = re.sub(r'^```json\s*', '', raw_content)
            raw_content = re.sub(r'\s*```$', '', raw_content)
            data = json.loads(raw_content)
            if "nodes" in data and "edges" in data and len(data["nodes"]) >= 3:
                nodes = data["nodes"]
                edges = data["edges"]
        except Exception:
            pass

    # If extraction did not yield sufficient nodes, run heuristic extraction
    if not nodes or len(nodes) < 3:
        h_data = heuristic_graph_extraction(text, topic)
        nodes = h_data["nodes"]
        edges = h_data["edges"]

    mermaid_code = generate_mermaid(nodes, edges)

    return {
        "nodes": nodes,
        "edges": edges,
        "mermaid": mermaid_code
    }
