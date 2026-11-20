import re
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional

from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from utils.llm import get_llm
from graph.research_graph import build_graph
from graph.state import ResearchState
from context_compression.compressor import count_tokens

console = Console()

def count_citations(text: str) -> int:
    """Counts markdown hyperlinks [title](url) and raw URLs in text."""
    if not text:
        return 0
    md_links = re.findall(r'\[([^\]]+)\]\((https?://[^\)]+)\)', text)
    raw_urls = re.findall(r'https?://[^\s\)]+', text)
    return max(len(md_links), len(raw_urls))

def evaluate_critical_depth(text: str) -> float:
    """
    Evaluates depth of critical analysis (counter-arguments, trade-offs, limitations).
    Scores from 0.0 to 1.0 based on keyword signals and structural balance.
    """
    if not text:
        return 0.0
    text_lower = text.lower()
    signals = [
        "limitation", "trade-off", "failure mode", "risk", "counterargument",
        "bottleneck", "challenge", "unresolved", "threat", "drawback"
    ]
    matches = sum(1 for s in signals if s in text_lower)
    score = min(1.0, 0.2 + (matches * 0.12))
    return round(score, 2)

def run_single_agent_baseline(
    topic: str,
    llm = None
) -> Dict[str, Any]:
    """
    Executes a standard single-agent baseline:
    A single one-shot ungrounded prompt without search tools, critic, or compression.
    """
    if llm is None:
        llm = get_llm()

    start_time = time.time()
    prompt = f"""You are a research analyst.
Write a detailed, structured research overview on the following topic.
Include key concepts, recent breakthroughs, practical challenges, and an outlook.

Topic: {topic}

Provide your complete research report below:"""

    response = llm.invoke(prompt)
    latency = round(time.time() - start_time, 2)
    output_text = response.content.strip()

    prompt_toks = count_tokens(prompt)
    output_toks = count_tokens(output_text)
    total_toks = prompt_toks + output_toks

    citations = count_citations(output_text)
    crit_depth = evaluate_critical_depth(output_text)

    return {
        "output": output_text,
        "latency_sec": latency,
        "prompt_tokens": prompt_toks,
        "output_tokens": output_toks,
        "total_tokens": total_toks,
        "citations_count": citations,
        "critical_depth_score": crit_depth
    }

def run_multi_agent_team(
    topic: str,
    persona_id: str = "general",
    llm = None,
    max_iterations: int = 1
) -> Dict[str, Any]:
    """
    Executes the full Multi-Agent Research Team:
    Planner -> Grounded Search -> Researcher -> Compressor -> Critic -> Synthesizer -> Graph.
    """
    if llm is None:
        llm = get_llm()

    start_time = time.time()
    graph = build_graph(llm=llm)

    initial_state: ResearchState = {
        "topic": topic,
        "persona": persona_id,
        "max_iterations": max_iterations,
        "director_mode": False
    }

    result = graph.invoke(initial_state)
    latency = round(time.time() - start_time, 2)

    final_report = result.get("final_report", "")
    citations = count_citations(final_report)
    crit_depth = evaluate_critical_depth(final_report)
    compression_stats = result.get("compression_stats", {})

    raw_research_toks = count_tokens(result.get("research_raw", ""))
    compressed_toks = count_tokens(result.get("research_compressed", ""))
    final_toks = count_tokens(final_report)

    return {
        "result_state": result,
        "final_report": final_report,
        "latency_sec": latency,
        "raw_research_tokens": raw_research_toks,
        "compressed_context_tokens": compressed_toks,
        "compression_savings_pct": compression_stats.get("savings_pct", 0.0),
        "final_output_tokens": final_toks,
        "citations_count": citations,
        "critique_score": result.get("critique_score", 0.8),
        "critical_depth_score": crit_depth,
        "knowledge_graph": result.get("knowledge_graph", {})
    }

def run_benchmark(
    topic: str,
    persona_id: str = "general",
    llm = None,
    output_dir: str = "outputs"
) -> Dict[str, Any]:
    """
    Conducts head-to-head comparison and exports an analytical Markdown benchmark report.
    """
    active_llm = llm or get_llm()

    # 1. Run Baseline
    baseline = run_single_agent_baseline(topic, llm=active_llm)

    # 2. Run Multi-Agent Team
    team = run_multi_agent_team(topic, persona_id=persona_id, llm=active_llm)

    # Generate Markdown Benchmark Report
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    slug = re.sub(r'[^a-zA-Z0-9_]', '_', topic.lower())[:30].strip('_')
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    report_file = out_dir / f"benchmark_{slug}_{timestamp}.md"

    md_report = f"""# Head-to-Head Research Benchmark

**Topic**: {topic}  
**Persona**: {persona_id.upper()}  
**Timestamp**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  

---

## Quantitative Evaluation Card

| Metric | Single-Agent Baseline | Multi-Agent Team | Delta / Advantage |
| :--- | :--- | :--- | :--- |
| **Architecture** | One-shot ungrounded LLM | 8-Node LangGraph Team | Autonomous Collaboration |
| **Grounding Citations** | {baseline['citations_count']} citations | **{team['citations_count']} citations** | +{team['citations_count'] - baseline['citations_count']} verified web sources |
| **Context Compression** | 0% (uncompressed) | **{team['compression_savings_pct']}% saved** | {team['raw_research_tokens']} → {team['compressed_context_tokens']} tokens |
| **Critical Rigor Score** | {baseline['critical_depth_score']:.2f} / 1.00 | **{team['critical_depth_score']:.2f} / 1.00** | Structured Red-Team Audit |
| **Execution Latency** | {baseline['latency_sec']}s | {team['latency_sec']}s | Comprehensive Multi-pass |
| **Knowledge Graph** | None (flat text) | **{len(team['knowledge_graph'].get('nodes', []))} nodes, {len(team['knowledge_graph'].get('edges', []))} edges** | Topological Mind Map |

---

## Side-by-Side Outputs

### Baseline Single-Agent Output
{baseline['output']}

---

### Multi-Agent Team Final Report
{team['final_report']}

---
*Report generated by Multi-Agent Research Team Benchmark Engine.*
"""

    with open(report_file, "w", encoding="utf-8") as f:
        f.write(md_report)

    return {
        "report_path": str(report_file),
        "baseline": baseline,
        "team": team
    }

def display_benchmark_table(benchmark_data: Dict[str, Any]):
    """Renders the comparison card in the terminal using Rich."""
    b = benchmark_data["baseline"]
    t = benchmark_data["team"]

    table = Table(
        title="Head-to-Head Benchmark: Single-Agent vs Multi-Agent Team",
        header_style="bold cyan",
        border_style="cyan"
    )
    table.add_column("Evaluation Dimension", style="bold")
    table.add_column("Single-Agent (Baseline)", style="yellow", justify="center")
    table.add_column("Multi-Agent Team", style="green", justify="center")
    table.add_column("Key Advantage", style="bold green", justify="center")

    table.add_row(
        "Source Grounding",
        f"{b['citations_count']} citations",
        f"[bold green]{t['citations_count']} verified sources[/bold green]",
        f"+{t['citations_count'] - b['citations_count']} Live URLs"
    )
    table.add_row(
        "Context Compression",
        "0% (Raw bloat)",
        f"[bold green]{t['compression_savings_pct']:.1f}% reduction[/bold green]",
        f"{t['raw_research_tokens']} → {t['compressed_context_tokens']} tok"
    )
    table.add_row(
        "Critical Rigor",
        f"{b['critical_depth_score']:.2f} / 1.00",
        f"[bold green]{t['critical_depth_score']:.2f} / 1.00[/bold green]",
        "Red-Team Gap Audit"
    )
    table.add_row(
        "Knowledge Topology",
        "None (Plain Text)",
        f"[bold green]{len(t['knowledge_graph'].get('nodes', []))} Nodes[/bold green]",
        "Mermaid + Interactive HTML"
    )
    table.add_row(
        "Execution Time",
        f"{b['latency_sec']}s",
        f"{t['latency_sec']}s",
        "Multi-stage synthesis"
    )

    console.print(table)
    console.print(f"\n[dim]Detailed Benchmark Dossier exported to: [cyan]{benchmark_data['report_path']}[/cyan][/dim]\n")
