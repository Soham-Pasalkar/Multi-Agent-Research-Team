import os
import json
from pathlib import Path
from typing import Dict, Any
from graph.state import KnowledgeGraphData

CATEGORY_COLORS = {
    "technology": {"background": "#0284c7", "border": "#38bdf8", "font": "#f0f9ff"},
    "metric": {"background": "#15803d", "border": "#4ade80", "font": "#f0fdf4"},
    "challenge": {"background": "#c2410c", "border": "#fb923c", "font": "#fff7ed"},
    "concept": {"background": "#7e22ce", "border": "#c084fc", "font": "#faf5ff"},
    "organization": {"background": "#be123c", "border": "#f43f5e", "font": "#fff1f2"}
}

DEFAULT_COLOR = {"background": "#334155", "border": "#64748b", "font": "#f8fafc"}

def generate_mermaid_block(mermaid_code: str) -> str:
    """Wraps mermaid code in markdown codeblock formatting."""
    if not mermaid_code or not mermaid_code.strip():
        return ""
    return f"```mermaid\n{mermaid_code.strip()}\n```"

def export_interactive_html(
    graph_data: KnowledgeGraphData,
    topic: str,
    output_path: str
) -> str:
    """
    Renders an interactive, standalone HTML network visualization using Vis.js.
    Features dark mode, category filtering, physics simulation, and node details sidebar.
    """
    nodes = graph_data.get("nodes", [])
    edges = graph_data.get("edges", [])

    vis_nodes = []
    for n in nodes:
        cat = n.get("category", "concept").lower()
        col = CATEGORY_COLORS.get(cat, DEFAULT_COLOR)
        vis_nodes.append({
            "id": n.get("id"),
            "label": n.get("label", n.get("id")),
            "title": f"Category: {cat.upper()}",
            "color": {
                "background": col["background"],
                "border": col["border"],
                "highlight": {"background": col["border"], "border": "#ffffff"}
            },
            "font": {"color": col["font"], "size": 14, "face": "system-ui, sans-serif"},
            "shape": "box",
            "margin": 10,
            "borderWidth": 2,
            "shadow": {"enabled": True, "color": "rgba(0,0,0,0.4)", "size": 8}
        })

    vis_edges = []
    for e in edges:
        vis_edges.append({
            "from": e.get("source"),
            "to": e.get("target"),
            "label": e.get("relation", ""),
            "arrows": "to",
            "color": {"color": "#64748b", "highlight": "#38bdf8"},
            "font": {"color": "#94a3b8", "size": 11, "align": "middle", "strokeWidth": 0},
            "smooth": {"type": "cubicBezier", "roundness": 0.2}
        })

    nodes_json = json.dumps(vis_nodes)
    edges_json = json.dumps(vis_edges)

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Knowledge Graph: {topic}</title>
    <script type="text/javascript" src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
    <style>
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            background-color: #0b0f19;
            color: #f1f5f9;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
            display: flex;
            flex-direction: column;
            height: 100vh;
            overflow: hidden;
        }}
        header {{
            background: #111827;
            border-bottom: 1px solid #1f2937;
            padding: 12px 24px;
            display: flex;
            align-items: center;
            justify-content: space-between;
        }}
        .brand {{
            display: flex;
            align-items: center;
            gap: 12px;
        }}
        .title {{
            font-size: 1.15rem;
            font-weight: 700;
            color: #38bdf8;
        }}
        .badge {{
            background: #1e293b;
            color: #94a3b8;
            font-size: 0.75rem;
            padding: 4px 10px;
            border-radius: 9999px;
            border: 1px solid #334155;
        }}
        .legend {{
            display: flex;
            gap: 14px;
            font-size: 0.8rem;
        }}
        .legend-item {{
            display: flex;
            align-items: center;
            gap: 6px;
        }}
        .dot {{
            width: 10px;
            height: 10px;
            border-radius: 50%;
        }}
        #container {{
            display: flex;
            flex: 1;
            position: relative;
        }}
        #network {{
            flex: 1;
            height: 100%;
            background: radial-gradient(circle, #131d31 0%, #0b0f19 100%);
        }}
        #sidebar {{
            width: 320px;
            background: #0f172a;
            border-left: 1px solid #1e293b;
            padding: 20px;
            display: flex;
            flex-direction: column;
            gap: 16px;
        }}
        .panel-title {{
            font-size: 0.9rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #94a3b8;
            font-weight: 600;
        }}
        .node-card {{
            background: #1e293b;
            border: 1px solid #334155;
            border-radius: 8px;
            padding: 16px;
        }}
        .node-name {{
            font-size: 1.1rem;
            font-weight: 700;
            color: #f8fafc;
            margin-bottom: 6px;
        }}
        .btn {{
            background: #1e293b;
            color: #38bdf8;
            border: 1px solid #0284c7;
            padding: 8px 14px;
            border-radius: 6px;
            cursor: pointer;
            font-weight: 600;
            font-size: 0.85rem;
            transition: all 0.2s;
        }}
        .btn:hover {{
            background: #0284c7;
            color: #ffffff;
        }}
    </style>
</head>
<body>
    <header>
        <div class="brand">
            <span style="font-size: 1.2rem; font-weight: bold; color: #38bdf8;">[KG]</span>
            <div>
                <div class="title">{topic}</div>
                <div style="font-size: 0.75rem; color: #64748b;">Multi-Agent Synthesized Knowledge Topology</div>
            </div>
            <span class="badge">{len(nodes)} Nodes • {len(edges)} Relationships</span>
        </div>
        <div class="legend">
            <div class="legend-item"><div class="dot" style="background:#38bdf8;"></div> Technology</div>
            <div class="legend-item"><div class="dot" style="background:#4ade80;"></div> Metric</div>
            <div class="legend-item"><div class="dot" style="background:#fb923c;"></div> Challenge</div>
            <div class="legend-item"><div class="dot" style="background:#c084fc;"></div> Concept</div>
            <div class="legend-item"><div class="dot" style="background:#f43f5e;"></div> Organization</div>
        </div>
    </header>
    <div id="container">
        <div id="network"></div>
        <div id="sidebar">
            <div class="panel-title">Node Inspector</div>
            <div id="node-info" class="node-card">
                <div class="node-name">Click on a Node</div>
                <p style="color: #94a3b8; font-size: 0.85rem;">Select any concept node in the graph to inspect connected relationships and attributes.</p>
            </div>
            <div style="margin-top: auto; display: flex; gap: 8px;">
                <button class="btn" style="flex: 1;" onclick="network.fit({{animation: true}})">Fit View</button>
                <button class="btn" style="flex: 1;" id="toggle-physics" onclick="togglePhysics()">Freeze Physics</button>
            </div>
        </div>
    </div>

    <script type="text/javascript">
        const nodes = new vis.DataSet({nodes_json});
        const edges = new vis.DataSet({edges_json});

        const container = document.getElementById('network');
        const data = {{ nodes: nodes, edges: edges }};
        const options = {{
            nodes: {{
                shape: 'box',
                shadow: true
            }},
            edges: {{
                arrows: 'to',
                shadow: true,
                smooth: {{ type: 'cubicBezier' }}
            }},
            physics: {{
                stabilization: true,
                barnesHut: {{
                    gravitationalConstant: -3500,
                    centralGravity: 0.3,
                    springLength: 120,
                    springConstant: 0.04
                }}
            }},
            interaction: {{
                hover: true,
                navigationButtons: false,
                keyboard: true
            }}
        }};

        const network = new vis.Network(container, data, options);
        let physicsEnabled = true;

        function togglePhysics() {{
            physicsEnabled = !physicsEnabled;
            network.setOptions({{ physics: {{ enabled: physicsEnabled }} }});
            document.getElementById('toggle-physics').innerText = physicsEnabled ? 'Freeze Physics' : 'Enable Physics';
        }}

        network.on("click", function (params) {{
            if (params.nodes.length > 0) {{
                const nodeId = params.nodes[0];
                const node = nodes.get(nodeId);
                const connectedEdges = network.getConnectedEdges(nodeId);
                
                let relText = "";
                connectedEdges.forEach(eId => {{
                    const e = edges.get(eId);
                    const isOutgoing = e.from === nodeId;
                    const otherNode = nodes.get(isOutgoing ? e.to : e.from);
                    relText += `<div style="font-size:0.8rem; margin-top:6px; color:#cbd5e1;">
                        ${{isOutgoing ? '↳' : '↲'}} <b style="color:#38bdf8;">${{e.label || 'relates to'}}</b>: ${{otherNode ? otherNode.label : ''}}
                    </div>`;
                }});

                document.getElementById('node-info').innerHTML = `
                    <div class="node-name">${{node.label}}</div>
                    <div style="font-size:0.75rem; color:#38bdf8; text-transform:uppercase; margin-bottom:8px;">${{node.title}}</div>
                    <div style="font-size:0.8rem; font-weight:600; color:#94a3b8; margin-top:10px;">Relationships:</div>
                    ${{relText || '<div style="font-size:0.8rem; color:#64748b;">No direct relations.</div>'}}
                `;
            }}
        }});
    </script>
</body>
</html>
"""
    out_file = Path(output_path).resolve()
    out_file.parent.mkdir(parents=True, exist_ok=True)
    with open(out_file, "w", encoding="utf-8") as f:
        f.write(html_content)

    return str(out_file)
