import os
import sys
import argparse
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt, Confirm
from rich.markdown import Markdown

from ui.banner import print_banner, print_status_bar
from ui.dashboard import execute_mission
from benchmark.comparator import run_benchmark, display_benchmark_table
from context_compression.lab import run_compression_lab
from agents.personas import list_personas, get_persona
from utils.llm import get_active_provider_info, get_llm

console = Console()

def menu_launch_mission():
    """Interactive wizard to launch a deep research mission."""
    console.print("\n[bold cyan]NEW DEEP RESEARCH MISSION[/bold cyan]")
    topic = Prompt.ask("Enter research topic").strip()
    if not topic:
        console.print("[red]Topic cannot be empty.[/red]")
        return

    # Select Persona
    personas = list_personas()
    console.print("\n[bold yellow]Select Research Lens / Persona:[/bold yellow]")
    for idx, p in enumerate(personas, start=1):
        console.print(f"  [[bold cyan]{idx}[/bold cyan]] {p.name} - [dim]{p.tagline}[/dim]")

    persona_choice = Prompt.ask(
        "\nChoose persona",
        choices=[str(i) for i in range(1, len(personas) + 1)],
        default="1"
    )
    selected_persona = personas[int(persona_choice) - 1].id

    # Optional Document Attachment
    doc_path = None
    attach_doc = Confirm.ask("\nAttach a local document (.pdf, .md, .txt) for hybrid grounding?", default=False)
    if attach_doc:
        doc_input = Prompt.ask("Enter relative or absolute path to document").strip()
        if os.path.exists(doc_input):
            doc_path = doc_input
            console.print(f"[green]Attached document: {doc_input}[/green]")
        else:
            console.print(f"[yellow]File not found at '{doc_input}'. Proceeding without document.[/yellow]")

    # Director Mode (HITL)
    director_mode = Confirm.ask("\nEnable 'Director Mode' (Human-in-the-Loop pause on critique)?", default=True)

    # Execute
    execute_mission(
        topic=topic,
        persona_id=selected_persona,
        document_path=doc_path,
        director_mode=director_mode
    )

def menu_run_benchmark():
    """Runs head-to-head comparison between single-agent baseline and multi-agent team."""
    console.print("\n[bold cyan]HEAD-TO-HEAD BENCHMARK MODE[/bold cyan]")
    topic = Prompt.ask("Enter topic to benchmark").strip()
    if not topic:
        console.print("[red]Topic cannot be empty.[/red]")
        return

    console.print("\n[cyan]Running Single-Agent baseline vs Multi-Agent Team...[/cyan]\n")
    data = run_benchmark(topic=topic, persona_id="general")
    display_benchmark_table(data)

def menu_settings():
    """Settings menu to inspect and toggle model providers."""
    console.print("\n[bold cyan]SYSTEM & PROVIDER SETTINGS[/bold cyan]")
    info = get_active_provider_info()
    console.print(f"Current Provider: [bold green]{info['provider'].upper()}[/bold green]")
    console.print(f"Active Model:     [cyan]{info['model']}[/cyan]\n")

    console.print("[bold]Choose action:[/bold]")
    console.print("  [1] Switch to Ollama (Local)")
    console.print("  [2] Switch to Google Gemini (Cloud API)")
    console.print("  [3] Switch to OpenAI (Cloud API)")
    console.print("  [4] Switch to Anthropic Claude (Cloud API)")
    console.print("  [5] Switch to Groq (Cloud API)")
    console.print("  [0] Back to Main Menu")

    c = Prompt.ask("\nSelect option", choices=["0", "1", "2", "3", "4", "5"], default="0")
    provider_map = {
        "1": ("ollama", "gemma4:12b"),
        "2": ("google", "gemini-2.0-flash"),
        "3": ("openai", "gpt-4o-mini"),
        "4": ("anthropic", "claude-3-5-sonnet-20241022"),
        "5": ("groq", "llama-3.3-70b-versatile")
    }
    if c in provider_map:
        prov, default_mod = provider_map[c]
        os.environ["LLM_PROVIDER"] = prov
        console.print(f"[green]Switched LLM Provider to: {prov.upper()}[/green]")

def menu_browse_reports():
    """Browse and inspect generated markdown dossiers."""
    out_dir = Path("outputs")
    if not out_dir.exists():
        console.print("[yellow]No outputs directory found yet.[/yellow]")
        return

    files = sorted(list(out_dir.glob("*.md")), key=os.path.getmtime, reverse=True)
    if not files:
        console.print("[yellow]No research dossiers found in outputs/.[/yellow]")
        return

    table = Table(title="Generated Research Dossiers", header_style="bold cyan", border_style="dim")
    table.add_column("#", justify="center")
    table.add_column("Filename", style="bold")
    table.add_column("Size (KB)", justify="right")

    for i, f in enumerate(files[:10], start=1):
        size_kb = f"{f.stat().st_size / 1024:.1f}"
        table.add_row(str(i), f.name, size_kb)

    console.print(table)
    c = Prompt.ask("\nEnter file # to preview, or 0 to return", default="0")
    if c.isdigit() and 1 <= int(c) <= len(files):
        target_file = files[int(c) - 1]
        with open(target_file, "r", encoding="utf-8") as f:
            content = f.read()
        console.clear()
        console.print(Panel(Markdown(content), title=f"[bold cyan]{target_file.name}[/bold cyan]"))
        Prompt.ask("\nPress Enter to continue...")

def interactive_loop():
    """Main interactive menu loop."""
    while True:
        console.clear()
        print_banner()
        print_status_bar()

        console.print("[bold yellow]OPERATIONS MENU:[/bold yellow]")
        console.print("  [[bold cyan]1[/bold cyan]] Launch Deep Research Mission")
        console.print("  [[bold cyan]2[/bold cyan]] Run Head-to-Head Benchmark (Team vs. Single-Agent)")
        console.print("  [[bold cyan]3[/bold cyan]] Enter Context Compression Lab")
        console.print("  [[bold cyan]4[/bold cyan]] Model Provider & System Settings")
        console.print("  [[bold cyan]5[/bold cyan]] Browse Past Reports & Knowledge Graphs")
        console.print("  [[bold cyan]0[/bold cyan]] Exit")

        choice = Prompt.ask("\nEnter selection", choices=["0", "1", "2", "3", "4", "5"], default="1")

        if choice == "1":
            menu_launch_mission()
            Prompt.ask("\nPress Enter to return to menu...")
        elif choice == "2":
            menu_run_benchmark()
            Prompt.ask("\nPress Enter to return to menu...")
        elif choice == "3":
            run_compression_lab()
        elif choice == "4":
            menu_settings()
            Prompt.ask("\nPress Enter to return to menu...")
        elif choice == "5":
            menu_browse_reports()
        elif choice == "0":
            console.print("\n[bold green]Mission Control deactivated. Goodbye![/bold green]\n")
            sys.exit(0)

def main():
    parser = argparse.ArgumentParser(description="Multi-Agent Research Mission Control")
    parser.add_argument("--topic", type=str, help="Research topic for direct execution")
    parser.add_argument("--persona", type=str, default="general", help="Research persona (general, investment, academic, tech, debunker)")
    parser.add_argument("--doc", type=str, help="Path to local document (.pdf, .md, .txt) to ingest")
    parser.add_argument("--director", action="store_true", help="Enable Human-in-the-Loop Director Mode")
    parser.add_argument("--benchmark", type=str, help="Run head-to-head benchmark on a topic")
    parser.add_argument("--lab", action="store_true", help="Launch the Context Compression Lab")
    parser.add_argument("--provider", type=str, help="Override LLM provider (ollama, google, openai, anthropic, groq)")

    args = parser.parse_args()

    if args.provider:
        os.environ["LLM_PROVIDER"] = args.provider

    if args.lab:
        run_compression_lab()
    elif args.benchmark:
        data = run_benchmark(topic=args.benchmark, persona_id=args.persona)
        display_benchmark_table(data)
    elif args.topic:
        execute_mission(
            topic=args.topic,
            persona_id=args.persona,
            document_path=args.doc,
            director_mode=args.director
        )
    else:
        interactive_loop()

if __name__ == "__main__":
    main()
