# Multi-Agent Research Mission Control

```text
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
```

A collaborative, production-grade multi-agent AI research system orchestrated with **LangGraph**, featuring **ScaleDown-style Context Compression**, **Live DuckDuckGo Grounding**, **Hybrid Document Ingestion**, **Interactive Knowledge Graph Generation**, **Human-in-the-Loop Director Mode**, and an immersive **Terminal Mission Control UI**.

---

## 🚀 Key Features

- **💻 Terminal "Mission Control" Dashboard**: Retro-futuristic, aesthetic terminal interface powered by `rich`, featuring live agent thought streams, telemetry meters, and markdown report rendering.
- **🗜️ Pluggable Context Compression**: 3 distinct compression engines (*Extractive Sentence Distillation*, *Structured Claim Extraction*, and *Abstractive Densifier*) that eliminate token bloat and deliver 40–70% token savings between agents.
- **🌐 Hybrid Web & Document Grounding**: Combines live DuckDuckGo web search with local document ingestion (`.pdf`, `.md`, `.txt`) to produce verifiable markdown citations `[Title](URL)`.
- **🎭 5 Specialized Research Personas**:
  - `General Deep Dive`: Balanced, comprehensive multi-angle overview.
  - `Venture Capital & Due Diligence`: TAM, unit economics, moats, and Bear vs. Bull analysis.
  - `Academic & Scientific Review`: Methodological rigor, p-values, sample sizes, and replication validity.
  - `Tech Architecture & Systems`: Scalability, throughput, latency, Big-O, and hardware bottlenecks.
  - `Myth-Buster & Fact-Checker`: Exposing PR hype, vendor bias, and unverified marketing claims.
- **🕸️ Interactive Knowledge Graph Generation**: Automatically extracts conceptual entities and relationships into embedded **Mermaid.js** diagrams and standalone **interactive HTML network graphs** with physics and drag-and-drop nodes.
- **🕹️ "War Room" Director Mode (Human-in-the-Loop)**: Pauses execution when the Critic flags critical gaps, allowing the human director to authorize targeted gap queries, proceed directly, or steer with custom guidance.
- **🥊 Head-to-Head Benchmark Engine**: Compares the Multi-Agent Team against a traditional Single-Agent baseline, generating quantitative comparison cards (citations, token efficiency, critical rigor, latency).
- **🤖 Multi-Provider LLM Engine**: Defaults to zero-cost local **Ollama** (`gemma4:12b`), with instant cloud API switching to **Google Gemini**, **OpenAI**, **Anthropic Claude**, or **Groq**.

---

## 🧠 System Architecture

```mermaid
flowchart TD
    User([User in Mission Control Terminal UI]) --> Menu{Command / Menu Selection}
    
    Menu -->|Option 1: Deep Research| Config[Select Persona & Ingest Local Docs]
    Menu -->|Option 2: Benchmark| Bench[Run Single-Agent vs Multi-Agent]
    Menu -->|Option 3: Compression Lab| CompLab[Benchmark Compression Strategies]
    
    Config --> Graph[LangGraph Orchestrator]
    
    subgraph MultiAgentEngine [Multi-Agent Core Engine]
        Planner[1. Query Planner\nDecomposes into 3-4 Targeted Searches]
        Planner --> HybridSearch[2. Hybrid Grounding\nLocal Docs + DuckDuckGo Search]
        HybridSearch --> Researcher[3. Researcher Agent\nPersona-Conditioned Fact Gathering]
        Researcher --> Compressor[4. Context Compression Layer\nExtractive / Schema / Abstractive]
        Compressor --> Critic[5. Critic Agent\nIdentifies Gaps & Scores Rigor]
        Critic --> HITLCheck{Director Mode Active\nor Score < Threshold?}
        HITLCheck -- Pause for User --> Director[6. Director HITL Console\nAuthorize / Bypass / Steer]
        Director --> HybridSearch
        HITLCheck -- Approved --> Synthesizer[7. Synthesizer Agent\nResolves Conflicts & Formats Report]
        Synthesizer --> KG[8. Knowledge Graph Builder\nExtracts Nodes & Relationships]
    end
    
    Graph --> MultiAgentEngine
    KG --> Exporter[File Exporter: Markdown Report + Interactive HTML Graph]
    Exporter --> Dashboard[Live Mission Control Display & Telemetry]
```

---


```text
├── app.py                      # Main entrypoint: Interactive Mission Control CLI
├── requirements.txt            # Project dependencies
├── .env.example                # Configuration template for providers & models
├── agents/
│   ├── planner.py              # Query decomposition agent
│   ├── researcher.py           # Grounded empirical research agent
│   ├── critic.py               # Red-team auditing & gap analysis agent
│   ├── synthesizer.py          # Final report reconciliation agent
│   ├── graph_builder.py        # Knowledge topology extraction agent
│   └── personas.py             # 5 Specialized research lens definitions
├── context_compression/
│   ├── compressor.py           # Extractive, claims, & abstractive compression engines
│   └── lab.py                  # Standalone interactive Compression Lab console
├── graph/
│   ├── state.py                # Strongly typed LangGraph State schema
│   └── research_graph.py       # LangGraph state machine with conditional looping
├── tools/
│   ├── search.py               # DuckDuckGo live web search wrapper
│   └── document_loader.py      # PDF, Markdown, and Text local document parser
├── ui/
│   ├── banner.py               # ASCII header art & telemetry status bars
│   └── dashboard.py            # Live mission telemetry & director intervention UI
├── utils/
│   ├── llm.py                  # Multi-provider LLM factory (Ollama default, Gemini, OpenAI, etc.)
│   ├── prompts.py              # Dynamic template loader
│   ├── exporter.py             # Markdown dossier and HTML graph file exporter
│   └── graph_visualizer.py     # Mermaid & Vis.js HTML graph renderer
├── prompts/                    # Externalized prompt templates
├── outputs/                    # Exported Markdown dossiers & HTML graphs
└── tests/                      # Automated unit test suite (39 test cases)
```

---

## ⚡ Quickstart Guide

### 1. Installation
Clone the repository and install the dependencies in a virtual environment:

```bash
git clone https://github.com/your-username/Multi-Agent-Research-Team.git
cd Multi-Agent-Research-Team

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install requirements
pip install -r requirements.txt
```

### 2. Configure Model Provider (Default: Ollama)
By default, the application runs on **local Ollama** using `gemma4:12b`. Ensure Ollama is running:

```bash
ollama run gemma4:12b
```

To use cloud API providers instead, copy the environment template and set your API key:
```bash
cp .env.example .env
```
Edit `.env`:
```bash
# Switch provider to google, openai, anthropic, or groq
LLM_PROVIDER=google
GEMINI_API_KEY=your_gemini_api_key
```

---

## 🖥️ Usage

### Interactive Mission Control Menu
Launch the interactive terminal UI:
```bash
python app.py
```
This opens the operations hub:
```text
OPERATIONS MENU:
  [1] Launch Deep Research Mission
  [2] Run Head-to-Head Benchmark (Team vs. Single-Agent)
  [3] Enter Context Compression Lab
  [4] Model Provider & System Settings
  [5] Browse Past Reports & Knowledge Graphs
  [0] Exit
```

### Direct CLI Commands
Run specific research missions directly from the terminal:

```bash
# Direct deep research mission
python app.py --topic "Next-Gen Solid State Batteries" --persona tech

# Attach a local PDF or whitepaper for hybrid grounding
python app.py --topic "Autonomous AI Agents" --doc ./papers/sample.pdf

# Enable Human-in-the-Loop Director Mode
python app.py --topic "Quantum Computing Cryptanalysis" --director

# Run a Head-to-Head Benchmark trial
python app.py --benchmark "CRISPR Gene Editing in 2026"

# Launch the standalone Compression Lab
python app.py --lab
```

---

## 🧪 Automated Testing

Execute the complete automated test suite covering all components:

```bash
python -m pytest tests/ -v
```

All 39 unit tests cover:
- Typed state validation and schema integrity
- Multi-provider LLM loading & fallbacks
- DuckDuckGo search formatting & PDF/text document parsing
- Sentence-boundary preservation and token reduction telemetry
- Persona registries and knowledge topology extraction
- LangGraph conditional loops and director interventions
- Head-to-head benchmarking metrics
- Markdown report exports and standalone HTML graph rendering

---

## 📄 License
MIT License. Feel free to use, modify, and extend for research and commercial applications.
