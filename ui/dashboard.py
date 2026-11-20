import os
import sys
from typing import Optional, Dict, Any, List
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.markdown import Markdown
from rich.prompt import Prompt
from rich.progress import Progress, SpinnerColumn, TextColumn

from graph.research_graph import build_graph
from graph.state import ResearchState
from agents.personas import get_persona
from tools.document_loader import load_document
from utils.exporter import export_mission_report
from context_compression.lab import render_gauge
from utils.llm import get_llm

console = Console()

def cli_director_hook(state: ResearchState) -> Dict[str, Any]:
    """Interactive Director prompt when Human-in-the-Loop is active."""
    score = state.get("critique_score", 0.8)
    gaps = state.get("gaps", [])

    console.print("\n")
    console.print(Panel(
        f"[bold yellow]HUMAN-IN-THE-LOOP DIRECTOR INTERVENTION[/bold yellow]\n"
        f"[dim]The Critic completed an audit with Rigor Score:[/dim] [bold cyan]{score:.2f} / 1.00[/bold cyan]\n"
        f"[bold]Identified Research Gaps:[/bold]\n" +
        "\n".join([f"  • [red]{g}[/red]" for g in gaps]) if gaps else "  • No major gaps detected.",
        title="[bold yellow]DIRECTOR GATE[/bold yellow]",
        border_style="yellow"
    ))

    console.print("[bold]Choose an action:[/bold]")
    console.print("  [[bold cyan]1[/bold cyan]] Authorize Researcher to conduct targeted web search on identified gaps")
    console.print("  [[bold cyan]2[/bold cyan]] Dismiss gaps and proceed directly to executive synthesis")
    console.print("  [[bold cyan]3[/bold cyan]] Inject custom steering instructions")

    choice = Prompt.ask("\nEnter Director Action", choices=["1", "2", "3"], default="1")

    if choice == "1":
        gap_queries = [f"{state.get('topic', '')} {g[:50]}" for g in gaps[:2]]
        console.print("[green]Authorized gap refinement search.[/green]\n")
        return {
            "director_action": "refine",
            "plan_queries": gap_queries
        }
    elif choice == "3":
        custom_steer = Prompt.ask("Enter custom steering directive for the team")
        console.print(f"[green]Injected director steering: '{custom_steer}'[/green]\n")
        return {
            "director_action": "refine",
            "director_feedback": custom_steer,
            "plan_queries": [f"{state.get('topic', '')} {custom_steer[:50]}"]
        }
    else:
        console.print("[cyan]Proceeding directly to synthesis.[/cyan]\n")
        return {
            "director_action": "proceed"
        }

def execute_mission(
    topic: str,
    persona_id: str = "general",
    document_path: Optional[str] = None,
    director_mode: bool = False,
    max_iterations: int = 2,
    llm = None
) -> Dict[str, Any]:
    """
    Executes a complete deep research mission with live terminal Mission Control telemetry.
    """
    persona = get_persona(persona_id)

    # Ingest document if provided
    doc_text = None
    if document_path and os.path.exists(document_path):
        try:
            doc_data = load_document(document_path)
            doc_text = doc_data["text"]
            console.print(f"[dim]Ingested local document: {doc_data['filename']} ({doc_data['char_count']} chars)[/dim]")
        except Exception as e:
            console.print(f"[yellow]Warning: Could not ingest document '{document_path}': {e}[/yellow]")

    console.print("\n" + "=" * 70)
    console.print(f"[bold cyan]INITIATING DEEP RESEARCH MISSION[/bold cyan]")
    console.print(f"[bold]Topic:[/bold] {topic}")
    console.print(f"[bold]Persona:[/bold] {persona.name} ([dim]{persona.tagline}[/dim])")
    console.print("=" * 70 + "\n")

    # Build graph with director hook if HITL is enabled
    hook = cli_director_hook if director_mode else None
    graph = build_graph(llm=llm, director_hook=hook)

    initial_state: ResearchState = {
        "topic": topic,
        "persona": persona_id,
        "local_docs_text": doc_text,
        "director_mode": director_mode,
        "max_iterations": max_iterations
    }

    final_state = {}

    with Progress(
        SpinnerColumn(style="cyan"),
        TextColumn("[progress.description]{task.description}"),
        transient=False,
    ) as progress:
        task_id = progress.add_task("[cyan]Orchestrating multi-agent pipeline...", total=None)

        def step_stream():
            nonlocal final_state
            # Stream execution events
            for event in graph.stream(initial_state):
                for node_name, node_output in event.items():
                    if node_name == "planner":
                        queries = node_output.get("plan_queries", [])
                        progress.console.print(f"[bold cyan][PLANNER][/bold cyan] Formulated {len(queries)} search subqueries")
                        for q in queries:
                            progress.console.print(f"   ↳ [dim]Query:[/dim] {q}")

                    elif node_name == "search":
                        hits = node_output.get("search_results", [])
                        progress.console.print(f"[bold green][SEARCH][/bold green] Retrieved {len(hits)} grounded web intelligence results")

                    elif node_name == "researcher":
                        raw_len = len(node_output.get("research_raw", ""))
                        progress.console.print(f"[bold blue][RESEARCHER][/bold blue] Synthesized empirical research briefing ({raw_len} chars)")

                    elif node_name == "compressor":
                        stats = node_output.get("compression_stats", {})
                        gauge = render_gauge(stats.get("savings_pct", 0.0))
                        progress.console.print(
                            f"[bold magenta][COMPRESSOR][/bold magenta] Context distilled: "
                            f"{stats.get('raw_tokens', 0)} tok -> {stats.get('compressed_tokens', 0)} tok "
                            f"({gauge})"
                        )

                    elif node_name == "critic":
                        score = node_output.get("critique_score", 0.0)
                        gaps = node_output.get("gaps", [])
                        progress.console.print(
                            f"[bold yellow][CRITIC][/bold yellow] Red-team audit complete: "
                            f"Rigor Score = [bold]{score:.2f} / 1.00[/bold] ({len(gaps)} gaps identified)"
                        )

                    elif node_name == "synthesizer":
                        progress.console.print(f"[bold green][SYNTHESIZER][/bold green] Reconciled critique and finalized executive dossier")

                    elif node_name == "graph_builder":
                        kg = node_output.get("knowledge_graph", {})
                        n_count = len(kg.get("nodes", []))
                        e_count = len(kg.get("edges", []))
                        progress.console.print(f"[bold cyan][GRAPH BUILDER][/bold cyan] Extracted knowledge topology ({n_count} nodes, {e_count} relationships)")

                    final_state.update(node_output)

        step_stream()
        progress.remove_task(task_id)

    # Export report and HTML graph
    exported = export_mission_report(final_state)

    # Render Final Report to Terminal
    console.print("\n" + "=" * 70)
    console.print(Panel(
        Markdown(final_state.get("final_report", "No report generated.")),
        title=f"[bold green]FINAL RESEARCH DOSSIER: {topic.upper()}[/bold green]",
        border_style="green"
    ))

    # Print Export Badges
    console.print("\n[bold cyan]MISSION ARTIFACTS EXPORTED:[/bold cyan]")
    console.print(f"  [bold]Markdown Dossier:[/bold]   [cyan]{exported['markdown_path']}[/cyan]")
    console.print(f"  [bold]Interactive Graph:[/bold]  [cyan]{exported['html_graph_path']}[/cyan]")
    console.print(f"  [bold]Context Savings:[/bold]    [green]{exported['savings_pct']:.1f}% reduction[/green] ({exported['raw_tokens']} -> {exported['compressed_tokens']} tokens)\n")

    return final_state
