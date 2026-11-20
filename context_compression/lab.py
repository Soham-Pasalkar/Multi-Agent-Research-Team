import sys
from typing import Optional
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, IntPrompt
from rich.progress import Progress, SpinnerColumn, TextColumn

from context_compression.compressor import (
    compress_extractive,
    compress_claims,
    compress_abstractive,
    count_tokens,
)
from utils.llm import get_llm

console = Console()

SAMPLE_TEXTS = {
    "1": (
        "Quantum Computing Hardware Scalability",
        """In recent developments throughout 2026, superconducting qubit architectures have demonstrated notable progress in coherence times, with IBM and Google reporting T1 relaxation times exceeding 350 microseconds, representing a 40% improvement over 2024 baselines [IBM Quantum Report](https://ibm.com/quantum/2026). However, it is important to note that physical error rates of 1.2x10^-3 per two-qubit gate remain a formidable hurdle before fault-tolerant surface codes can achieve break-even thresholds. Furthermore, cryogenic cooling requirements at 15 millikelvin impose extreme power constraints, consuming up to 14 kW per dilution refrigerator. Notably, neutral atom quantum processors led by QuEra have scaled to 1,200 physical qubits with two-qubit fidelity of 99.5% [QuEra Nature 2026](https://nature.com/articles/quera-1200). Needless to say, error mitigation techniques such as zero-noise extrapolation continue to bridge the NISQ era, although logical qubit overhead remains between 100:1 and 1,000:1 physical-to-logical qubits. In conclusion, while hardware gains are undeniable, commercial viability for cryptanalysis or drug discovery remains targeted for post-2030."""
    ),
    "2": (
        "Solid-State Battery Energy Density & Manufacturing",
        """Solid-state lithium metal batteries represent one of the most promising frontiers in next-generation electric mobility. Recent pilot production figures from QuantumScape and Toyota indicate volumetric energy densities reaching 1,050 Wh/L compared to traditional liquid lithium-ion cells at approximately 750 Wh/L, yielding an estimated 40% increase in electric vehicle range [Toyota Battery Briefing](https://toyota.com/battery-2026). In addition, lithium metal anodes paired with sulfide solid electrolytes exhibit fast-charging capability of 10% to 80% state of charge within 12 minutes at ambient temperatures. Nevertheless, it should be mentioned that stack pressure requirements of 2 to 5 MPa in pouch cells necessitate heavy mechanical packaging, offsetting gravimetric gains. Furthermore, dendritic growth during high-rate stripping and plating cycles at sub-zero temperatures (-10°C) continues to trigger micro-short circuits after 650 cycles. From a manufacturing standpoint, continuous roll-to-roll dry room processing elevates cell capital expenditure by 35% relative to established NMC-811 manufacturing lines. Overall, widespread automotive adoption is expected to phase in gradually between 2027 and 2030."""
    )
}

def render_gauge(savings_pct: float, width: int = 16) -> str:
    """Renders a graphical ASCII bar gauge for token savings."""
    filled = int((savings_pct / 100.0) * width)
    filled = max(0, min(width, filled))
    empty = width - filled
    return f"[green]{'█' * filled}[/green][dim]{'░' * empty}[/dim] {savings_pct:.1f}%"

def run_compression_lab(llm = None):
    """Interactive Compression Lab session."""
    console.clear()
    console.print(Panel(
        "[bold cyan]COMPRESSION LAB & BENCHMARKING CONSOLE[/bold cyan]\n"
        "[dim]Evaluate and stress-test multi-agent context compression algorithms[/dim]",
        border_style="cyan"
    ))

    console.print("\n[bold yellow]Select Input Text for Testing:[/bold yellow]")
    for key, (title, _) in SAMPLE_TEXTS.items():
        console.print(f"  [[bold cyan]{key}[/bold cyan]] Sample: {title}")
    console.print("  [[bold cyan]3[/bold cyan]] Enter Custom Text")
    console.print("  [[bold cyan]0[/bold cyan]] Return to Main Menu")

    choice = Prompt.ask("\nEnter choice", choices=["0", "1", "2", "3"], default="1")
    if choice == "0":
        return

    if choice in ("1", "2"):
        title, text = SAMPLE_TEXTS[choice]
    else:
        title = "Custom Text"
        console.print("[dim]Paste your text below (Press Enter twice to finish):[/dim]")
        lines = []
        while True:
            line = input()
            if not line and lines and not lines[-1]:
                break
            lines.append(line)
        text = "\n".join(lines).strip()
        if not text:
            console.print("[red]No text provided. Returning.[/red]")
            return

    target_budget = IntPrompt.ask("\nSet target token budget (max_tokens)", default=120)

    raw_tokens = count_tokens(text)
    console.print(f"\n[bold]Input Analysis:[/bold] [yellow]{raw_tokens} tokens[/yellow] ({len(text)} characters)\n")

    results = {}
    with Progress(
        SpinnerColumn(style="cyan"),
        TextColumn("[progress.description]{task.description}"),
        transient=True,
    ) as progress:
        # 1. Extractive
        t1 = progress.add_task("[cyan]Testing Extractive Sentence Distillation...", total=None)
        res_ext, tel_ext = compress_extractive(text, max_tokens=target_budget)
        results["Extractive Distillation"] = (res_ext, tel_ext)
        progress.remove_task(t1)

        # 2. Structured Claims
        t2 = progress.add_task("[magenta]Testing Structured Claim Extraction...", total=None)
        res_cla, tel_cla = compress_claims(text, max_tokens=target_budget)
        results["Structured Claims"] = (res_cla, tel_cla)
        progress.remove_task(t2)

        # 3. Abstractive (LLM)
        t3 = progress.add_task("[green]Testing Abstractive Densifier...", total=None)
        try:
            active_llm = llm or get_llm()
            res_abs, tel_abs = compress_abstractive(text, llm=active_llm, max_tokens=target_budget)
        except Exception:
            res_abs, tel_abs = compress_extractive(text, max_tokens=target_budget)
            tel_abs["strategy"] = "abstractive (fallback)"
        results["Abstractive Densifier"] = (res_abs, tel_abs)
        progress.remove_task(t3)

    # Render Summary Table
    table = Table(title="Strategy Benchmark Results", header_style="bold cyan", border_style="dim")
    table.add_column("Strategy", style="bold")
    table.add_column("Input", justify="right")
    table.add_column("Output", justify="right")
    table.add_column("Savings Gauge", justify="center")
    table.add_column("Citations Preserved", justify="center")

    for strat_name, (comp_text, telemetry) in results.items():
        out_tokens = telemetry["compressed_tokens"]
        savings = telemetry["savings_pct"]
        gauge = render_gauge(savings)
        citations_found = len([x for x in comp_text.split() if "http" in x or "](" in x])
        table.add_row(
            strat_name,
            f"{raw_tokens} tok",
            f"[bold green]{out_tokens} tok[/bold green]",
            gauge,
            f"[cyan]{citations_found}[/cyan]"
        )

    console.print(table)

    # Inspect options
    console.print("\n[bold]Options:[/bold]")
    console.print("  [1] Inspect Extractive Output")
    console.print("  [2] Inspect Structured Claims Output")
    console.print("  [3] Inspect Abstractive Output")
    console.print("  [0] Done")

    insp = Prompt.ask("\nInspect strategy output", choices=["0", "1", "2", "3"], default="1")
    strategy_map = {
        "1": "Extractive Distillation",
        "2": "Structured Claims",
        "3": "Abstractive Densifier"
    }
    if insp in strategy_map:
        key = strategy_map[insp]
        text_out, tel = results[key]
        console.print(Panel(
            text_out,
            title=f"[bold green]{key} Preview ({tel['compressed_tokens']} tokens, {tel['savings_pct']}% reduction)[/bold green]",
            border_style="green"
        ))
        Prompt.ask("\nPress Enter to continue...")

if __name__ == "__main__":
    run_compression_lab()
