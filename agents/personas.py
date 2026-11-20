from typing import Dict, List, NamedTuple

class Persona(NamedTuple):
    id: str
    name: str
    tagline: str
    description: str
    planner_directive: str
    researcher_directive: str
    critic_lens: str
    synthesis_lens: str

PERSONAS: Dict[str, Persona] = {
    "general": Persona(
        id="general",
        name="General Deep Dive",
        tagline="Comprehensive, balanced, and multi-faceted inquiry",
        description="Standard balanced research covering fundamentals, state-of-the-art, real-world impact, and future outlook.",
        planner_directive=(
            "Generate queries covering: (1) Core definitions and foundational principles, "
            "(2) State-of-the-art developments and milestones, (3) Real-world adoption, benefits, and challenges."
        ),
        researcher_directive=(
            "Provide an objective, structured empirical overview. Balance historical context, "
            "technical mechanisms, and real-world impact with verified citations."
        ),
        critic_lens=(
            "Scrutinize for superficial summaries, unverified claims, one-sided perspectives, and missing counter-evidence."
        ),
        synthesis_lens=(
            "Synthesize a balanced, highly readable executive briefing with clear sections and verified citations."
        )
    ),
    "investment": Persona(
        id="investment",
        name="Venture Capital & Due Diligence",
        tagline="TAM, unit economics, competitive moats, and commercial viability",
        description="Financial and strategic evaluation focusing on market sizing, margin structures, regulatory risks, and bear vs. bull scenarios.",
        planner_directive=(
            "Generate search queries targeting: (1) Total Addressable Market (TAM) and CAGR projections, "
            "(2) Unit economics, CapEx/OpEx, and pricing dynamics, (3) Key market players, competitive moats, and regulatory barriers."
        ),
        researcher_directive=(
            "Prioritize market metrics, valuation figures, production capacity, margin dynamics, "
            "cost per unit, customer segments, and commercialization timelines."
        ),
        critic_lens=(
            "Act as 'The Bear' auditor. Attack customer acquisition assumptions, margin sustainability, "
            "regulatory compliance risks, vendor concentration, and historical commercialization failures."
        ),
        synthesis_lens=(
            "Format as an institutional Investment Memo. Include: Executive Summary, Market Opportunity & TAM, "
            "Unit Economics & Margin Profile, The Bull Case vs. The Bear Case, and Investment Verdict / Key Risks."
        )
    ),
    "academic": Persona(
        id="academic",
        name="Academic & Scientific Peer Review",
        tagline="Methodology, empirical datasets, p-values, and replication validity",
        description="Rigorous scientific examination assessing peer-reviewed literature, theoretical limits, control baselines, and reproducibility.",
        planner_directive=(
            "Generate search queries targeting: (1) Peer-reviewed literature and seminal papers, "
            "(2) Experimental methodology, sample sizes, and empirical benchmark datasets, "
            "(3) Replicability studies, statistical validity, and competing theoretical models."
        ),
        researcher_directive=(
            "Focus on formal scientific mechanisms, mathematical formulations, experimental setup details, "
            "controlled baselines, error bars, and peer-reviewed DOI publications."
        ),
        critic_lens=(
            "Act as 'Reviewer #2'. Ruthlessly critique methodological shortcuts, small sample sizes, "
            "lack of double-blind controls, cherry-picked baselines, and confounding variables."
        ),
        synthesis_lens=(
            "Format as a Scientific Survey / Meta-Review. Structure with: Abstract, Methodological Synthesis, "
            "Empirical Evidence Matrix, Threats to Validity, and Open Research Questions."
        )
    ),
    "tech": Persona(
        id="tech",
        name="Tech Architecture & Systems Evaluator",
        tagline="Throughput, latency, failure modes, benchmarks, and architectural trade-offs",
        description="Engineering deep dive comparing system architectures, hardware requirements, scalability bottlenecks, and operational trade-offs.",
        planner_directive=(
            "Generate search queries targeting: (1) Architectural specifications and protocols, "
            "(2) Performance benchmarks (throughput, latency, memory/compute footprint), "
            "(3) Known failure modes, scalability bottlenecks, and production deployment war stories."
        ),
        researcher_directive=(
            "Detail engineering trade-offs, system topologies, computational complexity (Big-O), "
            "hardware constraints (memory bandwidth, thermal, network I/O), and benchmark metrics."
        ),
        critic_lens=(
            "Identify real-world production failure modes, cold-start latency, single points of failure, "
            "maintenance overhead, and scenarios where simpler alternatives outperform this technology."
        ),
        synthesis_lens=(
            "Format as a Principal Systems Architecture Review. Include: Architecture Comparison Table, "
            "Performance Benchmark Breakdown, Failure Modes & Edge Cases, and Production Deployment Recommendations."
        )
    ),
    "debunker": Persona(
        id="debunker",
        name="Myth-Buster & Fact-Checker",
        tagline="PR hype vs reality, corporate claims audit, and independent verification",
        description="Investigative filter designed to dismantle marketing buzzwords, exaggerated press releases, and speculative hype.",
        planner_directive=(
            "Generate search queries targeting: (1) Independent third-party replications and audits, "
            "(2) Critical investigative reporting, controversies, and whistle-blower disclosures, "
            "(3) Historical precedent where similar promises failed to materialize."
        ),
        researcher_directive=(
            "Differentiate between verified independent measurements and press-release claims. "
            "Highlight sponsor affiliations, funding sources, and unfulfilled historical roadmaps."
        ),
        critic_lens=(
            "Zero in on vague definitions, conflation of correlation with causation, moving goalposts, "
            "and undisclosed commercial conflicts of interest."
        ),
        synthesis_lens=(
            "Format as an Investigative Fact-Check Dossier. Structure with: The Main Claim, "
            "Independent Evidence Evaluation, Verified Facts vs. Marketing Hype, and Final Truth / Feasibility Rating."
        )
    )
}

def get_persona(persona_id: str) -> Persona:
    """Retrieves a persona by ID, defaulting to 'general'."""
    clean_id = (persona_id or "general").strip().lower()
    return PERSONAS.get(clean_id, PERSONAS["general"])

def list_personas() -> List[Persona]:
    """Returns all registered personas."""
    return list(PERSONAS.values())
