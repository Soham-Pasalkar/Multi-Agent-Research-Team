from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from utils.llm import get_active_provider_info

console = Console()

BANNER_ART = r"""
           ███╗   ███╗██╗   ██╗██╗  ████████╗██╗      █████╗  ██████╗ ███████╗███╗   ██╗████████╗
           ████╗ ████║██║   ██║██║  ╚══██╔══╝██║     ██╔══██╗██╔════╝ ██╔════╝████╗  ██║╚══██╔══╝
           ██╔████╔██║██║   ██║██║     ██║   ██║     ███████║██║  ███╗█████╗  ██╔██╗ ██║   ██║   
           ██║╚██╔╝██║██║   ██║██║     ██║   ██║     ██╔══██║██║   ██║██╔══╝  ██║╚██╗██║   ██║   
           ██║ ╚═╝ ██║╚██████╔╝███████╗██║   ██║     ██║  ██║╚██████╔╝███████╗██║ ╚████║   ██║   
           ╚═╝     ╚═╝ ╚═════╝ ╚══════╝╚═╝   ╚═╝     ╚═╝  ╚═╝ ╚═════╝ ╚══════╝╚═╝  ╚═══╝   ╚═╝   

██████╗ ███████╗███████╗███████╗ █████╗ ██████╗  ██████╗ ██╗  ██╗    ████████╗███████╗ █████╗ ███╗   ███╗
██╔══██╗██╔════╝██╔════╝██╔════╝██╔══██╗██╔══██╗██╔════╝ ██║  ██║    ╚══██╔══╝██╔════╝██╔══██╗████╗ ████║
██████╔╝█████╗  ███████╗█████╗  ███████║██████╔╝██║      ███████║       ██║   █████╗  ███████║██╔████╔██║
██╔══██╗██╔══╝  ╚════██║██╔══╝  ██╔══██║██╔══██╗██║      ██╔══██║       ██║   ██╔══╝  ██╔══██║██║╚██╔╝██║
██║  ██║███████╗███████║███████╗██║  ██║██║  ██║╚██████╗ ██║  ██║       ██║   ███████╗██║  ██║██║ ╚═╝ ██║
╚═╝  ╚═╝╚══════╝╚══════╝╚══════╝╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═╝       ╚═╝   ╚══════╝╚═╝  ╚═╝╚═╝     ╚═╝
"""

TAGLINE = "MULTI-AGENT RESEARCH INTELLIGENCE SYSTEM • CONTEXT COMPRESSION MISSION CONTROL"

def print_banner():
    """Prints the styled retro-futuristic ASCII banner."""
    console.print(f"[bold cyan]{BANNER_ART}[/bold cyan]")
    console.print(f"[bold yellow]{TAGLINE:^105}[/bold yellow]\n")

def print_status_bar(director_mode: bool = False, active_persona: str = "general"):
    """Displays real-time system engine telemetry and provider metadata."""
    info = get_active_provider_info()
    provider_str = f"[bold green]{info['provider'].upper()}[/bold green] ([dim]{info['model']}[/dim])"
    web_str = "[bold green]DuckDuckGo [ONLINE][/bold green]"
    comp_str = "[bold cyan]ScaleDown Distillation [ACTIVE][/bold cyan]"
    hitl_str = "[bold green]ENABLED[/bold green]" if director_mode else "[dim]AUTO[/dim]"

    status_text = (
        f"[bold]Engine:[/bold] {provider_str}  │  "
        f"[bold]Search:[/bold] {web_str}  │  "
        f"[bold]Compression:[/bold] {comp_str}  │  "
        f"[bold]Director (HITL):[/bold] {hitl_str}"
    )

    console.print(Panel(
        status_text,
        title="[bold cyan]SYSTEM TELEMETRY & CONFIGURATION[/bold cyan]",
        border_style="cyan"
    ))
