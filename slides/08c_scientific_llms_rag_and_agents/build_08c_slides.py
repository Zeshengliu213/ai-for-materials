#!/usr/bin/env python3
"""Build 08c · Scientific LLMs, RAG & Research Agents Slide Deck."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from oe_html_engine import (
    NAVY, NAVY_MID, NAVY_TINT, CORAL, CORAL_MID, CORAL_TINT, INK, MUTED, BORDER, WHITE,
    code_panel, svg_wrap, svg_card,
    cover_slide, roadmap_slide, section_divider_slide, split_slide, summary_slide, render_deck_html,
)

OUT_HTML = Path(__file__).resolve().parent / "index.html"
PARTS = [
    (1, "01 · Training & Scaling"),
    (2, "02 · Zero-Hallucination"),
    (3, "03 · Hybrid RAG & RRF"),
    (4, "04 · ReAct & Safety"),
]


# ── BESPOKE VECTOR FIGURES FOR 08C ───────────────────────────────────────────

def fig_04_llm_pipeline_chinchilla() -> str:
    b = []
    # Top Card: 4-Stage Pipeline
    b.append(svg_card(12, 8, 696, 230, "Four-Stage Evolution of Modern Scientific LLMs",
                      "Pre-training builds world knowledge; SFT, RLHF/DPO & CoT align scientific behavior", NAVY))

    stages = [
        ("1. Pre-training", "Trillions of tokens\nChinchilla D ≈ 20N", NAVY, NAVY_TINT),
        ("2. SFT", "Curated Q&amp;A pairs\nJablonka (&lt;500 ex.)", NAVY, WHITE),
        ("3. RLHF / DPO", "Reward accuracy\nHonest refusal", CORAL, CORAL_TINT),
        ("4. Test-Time CoT", "Step-by-step trace\nFewer logic leaps", CORAL, WHITE),
    ]
    for i, (hd, sub, col, fill) in enumerate(stages):
        sx = 28 + i * 168
        fop = "0.45" if fill != WHITE else "1.0"
        b.append(f'<rect x="{sx}" y="78" width="144" height="136" rx="8" fill="{fill}" fill-opacity="{fop}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{sx+72}" y="106" text-anchor="middle" font-size="12" fill="{col}">{hd}</text>')
        b.append(f'<line x1="{sx+14}" y1="118" x2="{sx+130}" y2="118" stroke="{col}" stroke-width="0.9" opacity="0.35"/>')
        for j, ln in enumerate(sub.split("\n")):
            b.append(f'<text x="{sx+72}" y="{146 + j*24}" text-anchor="middle" font-size="11" fill="{INK}">{ln}</text>')
        if i < 3:
            b.append(f'<line x1="{sx+146}" y1="146" x2="{sx+165}" y2="146" stroke="{NAVY}" stroke-width="1.4" marker-end="url(#aNavy)"/>')

    # Bottom Card: Chinchilla Compute-Optimal Curve + DPO/CoT (Cells 07 & 10)
    b.append(svg_card(12, 254, 696, 202, "Chinchilla Scaling (C=6e20 &amp; 3e21) + DPO/CoT Alignment (Cells 07, 10)", None, CORAL))

    # U-shaped curve plot on left
    b.append(f'<line x1="60" y1="422" x2="386" y2="422" stroke="{MUTED}" stroke-width="1.2" marker-end="url(#aSlate)"/>')
    b.append(f'<line x1="60" y1="422" x2="60" y2="306" stroke="{MUTED}" stroke-width="1.2" marker-end="url(#aSlate)"/>')
    b.append(f'<text x="223" y="442" text-anchor="middle" font-size="10.5" fill="{MUTED}">Model Parameters N (log scale, fixed C)</text>')
    b.append(f'<text x="48" y="366" text-anchor="middle" font-size="10.5" fill="{MUTED}" transform="rotate(-90 48 366)">Loss L(N, D)</text>')

    b.append(f'<path d="M 88 320 Q 170 402 222 396 Q 290 388 368 318" fill="none" stroke="{NAVY}" stroke-width="2.2"/>')
    b.append(f'<circle cx="216" cy="396" r="5.5" fill="{CORAL}"/>')
    b.append(f'<line x1="216" y1="396" x2="216" y2="422" stroke="{CORAL}" stroke-width="1.1" stroke-dasharray="3 3"/>')
    b.append(f'<text x="223" y="330" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{NAVY}">C=6e20: N*=1.449B, D*=69.0B (47.6x)</text>')
    b.append(f'<text x="223" y="348" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">08c-1 C=3e21: N*=2.99B, D*=167.0B</text>')

    # Callout box on right: Cell 10 DPO + CoT
    b.append(f'<rect x="412" y="308" width="276" height="128" rx="8" fill="{CORAL_TINT}" fill-opacity="0.4" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="550" y="330" text-anchor="middle" font-size="11.5" fill="{CORAL}">Cell 10 · DPO &amp; CoT Safeguards</text>')
    b.append(f'<text x="550" y="352" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{NAVY}">DPO P(honest &gt; fab) = 60.3%</text>')
    b.append(f'<text x="550" y="374" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">Direct guess: 4.62 (9.4% err!)</text>')
    b.append(f'<text x="550" y="396" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{NAVY}">CoT steps   : 5.101 (&lt;0.1% err)</text>')
    b.append(f'<text x="550" y="418" text-anchor="middle" font-size="10" fill="{MUTED}">SFT (Jablonka 2024) + RAG beats from-scratch</text>')
    return svg_wrap("\n".join(b))


def fig_06_three_gates() -> str:
    b = []
    # Top Card: 3 Sequential Gates
    b.append(svg_card(12, 8, 696, 194, "PERLA / NOMAD Pattern: 3 Sequential Verification Gates", None, NAVY))
    gates = [
        ("Gate 1: JSON Schema", "Enforce required keys,\nfloat types (no '1.56 eV')", NAVY),
        ("Gate 2: Verbatim Quote", "quote in SOURCE_TEXT\n&amp; str(PCE) in quote", NAVY),
        ("Gate 3: Physics &amp; Stoich", "PCE ≤ 33.7% SQ limit\n|∑A_site − 1.0| ≤ 0.03", CORAL),
    ]
    for i, (gt, desc, col) in enumerate(gates):
        gx = 28 + i * 228
        b.append(f'<rect x="{gx}" y="66" width="204" height="118" rx="8" fill="{WHITE}" stroke="{col}" stroke-width="1.3"/>')
        b.append(f'<text x="{gx+102}" y="92" text-anchor="middle" font-size="12" fill="{col}">{gt}</text>')
        b.append(f'<line x1="{gx+14}" y1="104" x2="{gx+190}" y2="104" stroke="{col}" stroke-width="0.9" opacity="0.35"/>')
        for j, ln in enumerate(desc.split("\n")):
            b.append(f'<text x="{gx+102}" y="{132 + j*22}" text-anchor="middle" font-size="10.8" font-family="Consolas, monospace" fill="{INK}">{ln}</text>')
        if i < 2:
            b.append(f'<line x1="{gx+206}" y1="125" x2="{gx+225}" y2="125" stroke="{NAVY}" stroke-width="1.4" marker-end="url(#aNavy)"/>')

    # Bottom Card: Live Audit on All 5 Test Records (Cells 12-13)
    b.append(svg_card(12, 214, 696, 242, "Live Audit on 5 Candidate Records (Cs0.05FA0.80MA0.15PbI2.55Br0.45)",
                      "Source truth: E_g = 1.56 eV, certified PCE = 24.8% (Single-junction SQ limit = 33.7%)", CORAL))

    rows = [
        ("#1 Valid", "PCE = 24.8% | E_g = 1.56 | quote in abstract", "✓ ACCEPTED", NAVY, WHITE),
        ("#2 SQ Limit", "MAPbI3, PCE = 38.4% | quote = 'PCE of 38.4%'", "✗ QUARANTINED (L2+L3)", CORAL, CORAL_TINT),
        ("#3 Tampered", "PCE = 26.1% | quote = 'achieved a PCE of 26.1%'", "✗ QUARANTINED (L2 Quote)", CORAL, CORAL_TINT),
        ("#4 Schema", "bandgap_eV = '1.56 eV' (string breaks float!)", "✗ QUARANTINED (L1 Type)", CORAL, CORAL_TINT),
        ("#5 OCR Stoich", "Cs0.50FA0.80MA0.15 (sum = 1.45 != 1.00)", "✗ QUARANTINED (L3 Stoich)", CORAL, CORAL_TINT),
    ]
    for i, (rid, txt, status, col, fill) in enumerate(rows):
        ry = 278 + i * 34
        fop = "0.42" if fill == CORAL_TINT else "1.0"
        b.append(f'<rect x="28" y="{ry}" width="664" height="28" rx="5" fill="{fill}" fill-opacity="{fop}" stroke="{col}" stroke-width="1.0"/>')
        b.append(f'<text x="40" y="{ry+18}" font-size="10.2" font-family="Consolas, monospace" fill="{INK}">{rid:12s} {txt}</text>')
        b.append(f'<text x="680" y="{ry+18}" text-anchor="end" font-size="10.2" font-family="Consolas, monospace" fill="{col}">{status}</text>')
    return svg_wrap("\n".join(b))


def fig_07_stoich_guard() -> str:
    b = []
    # Top Card: OCR Stoichiometry Trap
    b.append(svg_card(12, 8, 696, 224, "Hidden PDF/OCR Failure: A-Site Perovskite Stoichiometry Imbalance",
                      "Paper reads Cs0.05FA0.85MA0.10PbI3, but PDF OCR misreads 0.05 → 0.50", CORAL))

    # Equation blocks
    tokens = [("Cs", "0.50", CORAL, CORAL_TINT), ("FA", "0.85", NAVY, WHITE), ("MA", "0.10", NAVY, WHITE)]
    for i, (el, val, col, fill) in enumerate(tokens):
        bx = 34 + i * 124
        fop = "0.5" if fill == CORAL_TINT else "1.0"
        b.append(f'<rect x="{bx}" y="82" width="102" height="58" rx="7" fill="{fill}" fill-opacity="{fop}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{bx+51}" y="105" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{col}">{el}</text>')
        b.append(f'<text x="{bx+51}" y="128" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{INK}">{val}</text>')
        if i < 2:
            b.append(f'<text x="{bx+113}" y="116" text-anchor="middle" font-size="15" fill="{MUTED}">+</text>')

    b.append(f'<line x1="392" y1="111" x2="430" y2="111" stroke="{CORAL}" stroke-width="1.5" marker-end="url(#aCoral)"/>')
    b.append(f'<rect x="438" y="82" width="250" height="58" rx="7" fill="{CORAL_TINT}" fill-opacity="0.55" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="563" y="105" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{CORAL}">Sum = 1.45 ≠ 1.00</text>')
    b.append(f'<text x="563" y="128" text-anchor="middle" font-size="11" fill="{CORAL}">STATUS: QUARANTINED</text>')

    # Contrast clean row
    b.append(f'<rect x="34" y="160" width="654" height="52" rx="7" fill="{NAVY_TINT}" fill-opacity="0.32" stroke="{NAVY}" stroke-width="1.1"/>')
    b.append(f'<text x="361" y="191" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">True formula: 0.05 (Cs) + 0.85 (FA) + 0.10 (MA) = 1.00 ✓  (within ±0.03 tolerance)</text>')

    # Bottom Card: 3 Domain Consistency Rules
    b.append(svg_card(12, 248, 696, 208, "Three Physical &amp; String Invariants Beyond Plain JSON Schema", None, NAVY))
    rules = [
        ("1. Number-in-Quote", "Check str(pce) in quote\nto catch silent rounding or\nsemantic number drift.", NAVY),
        ("2. Charge / Site Sum", "|sum(A_site) - 1.0| &lt;= 0.03\ncatches OCR decimal shifts\nlike 0.05 → 0.50.", CORAL),
        ("3. Property Confusion", "LLM mistakes PLQY (78.4%)\nfor PCE; caught instantly by\n33.7% SQ physics bound.", NAVY),
    ]
    for i, (hd, body, col) in enumerate(rules):
        rx = 28 + i * 228
        b.append(f'<rect x="{rx}" y="304" width="204" height="134" rx="7" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{rx+102}" y="328" text-anchor="middle" font-size="12" fill="{col}">{hd}</text>')
        for j, ln in enumerate(body.split("\n")):
            b.append(f'<text x="{rx+102}" y="{358 + j*22}" text-anchor="middle" font-size="10.5" fill="{INK}">{ln}</text>')
    return svg_wrap("\n".join(b))


def fig_09_hybrid_rag() -> str:
    b = []
    # Top Card: Dual-path RRF Diagram
    b.append(svg_card(12, 8, 696, 250, "Hybrid RAG: Sparse Lexical + Dense Semantic + RRF (k = 60)",
                      'Query: "garnet solid electrolyte Li6.4La3Zr1.4Ta0.6O12 cubic phase"', NAVY))

    # Query box
    b.append(f'<rect x="26" y="114" width="124" height="74" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="88" y="144" text-anchor="middle" font-size="12" fill="{NAVY}">User Query</text>')
    b.append(f'<text x="88" y="166" text-anchor="middle" font-size="10" font-family="Consolas, monospace" fill="{MUTED}">Ta-LLZO garnet</text>')

    b.append(f'<line x1="152" y1="138" x2="190" y2="110" stroke="{NAVY}" stroke-width="1.3" marker-end="url(#aNavy)"/>')
    b.append(f'<line x1="152" y1="164" x2="190" y2="194" stroke="{CORAL}" stroke-width="1.3" marker-end="url(#aCoral)"/>')

    # Sparse branch
    b.append(f'<rect x="194" y="74" width="240" height="68" rx="7" fill="{NAVY_TINT}" fill-opacity="0.38" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="314" y="96" text-anchor="middle" font-size="11.5" fill="{NAVY}">Sparse Lexical (TF-IDF / BM25)</text>')
    b.append(f'<text x="314" y="116" text-anchor="middle" font-size="10" font-family="Consolas, monospace" fill="{INK}">Exact match: Li6.4La3Zr1.4Ta0.6O12</text>')
    b.append(f'<text x="314" y="132" text-anchor="middle" font-size="9.5" fill="{MUTED}">Distinguishes Ta-doped vs undoped LLZO</text>')

    # Dense branch
    b.append(f'<rect x="194" y="162" width="240" height="68" rx="7" fill="{CORAL_TINT}" fill-opacity="0.45" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="314" y="184" text-anchor="middle" font-size="11.5" fill="{CORAL}">Dense Semantic Embedding</text>')
    b.append(f'<text x="314" y="204" text-anchor="middle" font-size="10" fill="{INK}">Bridges "garnet" ↔ "LLZO" ↔ "Ia-3d"</text>')
    b.append(f'<text x="314" y="220" text-anchor="middle" font-size="9.5" fill="{MUTED}">Captures synonyms without exact tokens</text>')

    b.append(f'<line x1="436" y1="108" x2="470" y2="138" stroke="{NAVY}" stroke-width="1.3" marker-end="url(#aNavy)"/>')
    b.append(f'<line x1="436" y1="196" x2="470" y2="164" stroke="{CORAL}" stroke-width="1.3" marker-end="url(#aCoral)"/>')

    # RRF Merger
    b.append(f'<rect x="474" y="98" width="218" height="106" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.4"/>')
    b.append(f'<text x="583" y="122" text-anchor="middle" font-size="12" fill="{NAVY}">RRF Rank Fusion</text>')
    b.append(f'<text x="583" y="148" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">1/(60+r_lex) + 1/(60+r_sem)</text>')
    b.append(f'<text x="583" y="174" text-anchor="middle" font-size="10.5" fill="{INK}">Top-k chunks → Grounded</text>')
    b.append(f'<text x="583" y="191" text-anchor="middle" font-size="10.5" fill="{INK}">Prompt with citations</text>')

    # Bottom Card: Ranked Corpus Results (14-Document Corpus + Query B + Grounded Check)
    b.append(svg_card(12, 274, 696, 182, "Verified on 14-Document Materials Corpus (Cells 16–20)", None, CORAL))
    docs = [
        ("Query A · D02 #1 (RRF=0.0328)", "Ta-LLZO Li6.4La3Zr1.4Ta0.6O12 (lex=1, sem=1)", NAVY),
        ("Query B · 'garnet ion conductor'", "D01 TF-IDF = 0.0000 (miss!) vs sem = 0.981 ✓", CORAL),
        ("Groundedness Check (Cell 20)", "Memory '1.25' in ctx? False | RAG D02 '1.0'? True", NAVY_MID),
    ]
    for i, (score, txt, col) in enumerate(docs):
        y = 328 + i * 40
        b.append(f'<rect x="28" y="{y}" width="664" height="32" rx="5" fill="{WHITE}" stroke="{col}" stroke-width="1.1"/>')
        b.append(f'<text x="40" y="{y+20}" font-size="10.2" font-family="Consolas, monospace" fill="{col}">{score}</text>')
        b.append(f'<text x="304" y="{y+20}" font-size="10.2" fill="{INK}">{txt}</text>')
    return svg_wrap("\n".join(b))


def fig_11_react_llzo() -> str:
    b = []
    # Top Card: ReAct Loop
    b.append(svg_card(12, 8, 696, 268, "ReAct Loop: Thought → Action → Observation (Cubic LLZO)",
                      "Query: Molar mass, ρ_XRD (Z=8, a=12.98 Å), and Arrhenius gain (300 → 350 K, Ea=0.30 eV)", NAVY))

    b.append(f'<rect x="28" y="84" width="212" height="172" rx="8" fill="{NAVY_TINT}" fill-opacity="0.35" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="134" y="110" text-anchor="middle" font-size="12.5" fill="{NAVY}">LLM Reasoning Planner</text>')
    b.append(f'<line x1="44" y1="122" x2="224" y2="122" stroke="{NAVY}" stroke-width="0.9" opacity="0.35"/>')
    b.append(f'<text x="44" y="148" font-size="11" fill="{INK}">1. Decompose multi-step</text>')
    b.append(f'<text x="44" y="166" font-size="11" fill="{INK}">   crystallography query</text>')
    b.append(f'<text x="44" y="194" font-size="11" fill="{CORAL}">2. Never do mental math!</text>')
    b.append(f'<text x="44" y="222" font-size="11" fill="{INK}">3. Emit typed tool args</text>')
    b.append(f'<text x="44" y="240" font-size="11" fill="{INK}">   &amp; read exact float Obs</text>')

    tools = [
        ("Step 1: tool_molar_mass('Li7La3Zr2O12')", "839.7442 g/mol", NAVY),
        ("Step 2: tool_xrd_density(..., Z=8, a=12.98)", "5.1011 g/cm³", CORAL),
        ("Step 3: tool_arrhenius_ratio(0.30, 300, 350)", "5.2477 × gain", NAVY),
    ]
    for i, (call, obs, col) in enumerate(tools):
        ty = 82 + i * 60
        b.append(f'<line x1="242" y1="{ty+24}" x2="312" y2="{ty+24}" stroke="{CORAL}" stroke-width="1.3" marker-end="url(#aCoral)"/>')
        b.append(f'<text x="277" y="{ty+16}" text-anchor="middle" font-size="9.5" fill="{CORAL}">Action</text>')
        b.append(f'<rect x="316" y="{ty}" width="376" height="48" rx="6" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="328" y="{ty+20}" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">{call}</text>')
        b.append(f'<text x="328" y="{ty+38}" font-size="11" font-family="Consolas, monospace" fill="{col}">Obs → {obs}</text>')

    # Bottom Card: Auditable Physics Equations
    b.append(svg_card(12, 292, 696, 164, "Auditable Physics Executed Outside the Neural Network", None, CORAL))
    b.append(f'<rect x="28" y="346" width="322" height="94" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="189" y="370" text-anchor="middle" font-size="12" fill="{NAVY}">Crystallographic XRD Density</text>')
    b.append(f'<text x="189" y="394" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">ρ = (Z·M) / (N_A · a³ · 10⁻²⁴)</text>')
    b.append(f'<text x="189" y="420" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">5.101 g/cm³ (matches exp ~5.10)</text>')

    b.append(f'<rect x="370" y="346" width="322" height="94" rx="7" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="531" y="370" text-anchor="middle" font-size="12" fill="{CORAL}">Arrhenius &amp; Faraday Checks</text>')
    b.append(f'<text x="531" y="394" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">σ₂/σ₁ = exp[-(Ea/k_B)(1/T₂ - 1/T₁)]</text>')
    b.append(f'<text x="531" y="420" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">5.25× | LiCoO₂ Q = 273.8 mAh/g</text>')
    return svg_wrap("\n".join(b))


def fig_12_safe_tool_guard() -> str:
    b = []
    # Top Card: safe_tool_call JSON Schema + Physical Boundary Guardrails (Cell 23)
    b.append(svg_card(12, 8, 696, 268, "safe_tool_call: JSON Schema &amp; Physical Boundary Guardrails (Cell 23)",
                      "Intercepts unphysical parameters and hallucinated elements before deterministic tools execute", NAVY))

    # Left: 3 Blocked Bad Calls
    bad_calls = [
        ("xrd_density(a = -5.0 Å, Z = 8)", "BLOCKED: require Z &gt; 0 and a &gt; 0.5 Å"),
        ("arrhenius_ratio(Ea = -0.2 eV)", "BLOCKED: require Ea &gt; 0 eV and T &gt; 0 K"),
        ("molar_mass('Li7Xx2O12')", "BLOCKED: unknown/fake element 'Xx'"),
    ]
    for i, (call, err) in enumerate(bad_calls):
        py = 76 + i * 60
        b.append(f'<rect x="28" y="{py}" width="406" height="48" rx="6" fill="{CORAL_TINT}" fill-opacity="0.42" stroke="{CORAL}" stroke-width="1.2"/>')
        b.append(f'<text x="42" y="{py+19}" font-size="10.8" font-family="Consolas, monospace" fill="{INK}">{call}</text>')
        b.append(f'<text x="42" y="{py+38}" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">{err}</text>')
        b.append(f'<line x1="436" y1="{py+24}" x2="470" y2="164" stroke="{CORAL}" stroke-width="1.2" marker-end="url(#aCoral)"/>')

    # Right: safe_tool_call Shield
    b.append(f'<rect x="474" y="76" width="218" height="176" rx="8" fill="{NAVY_TINT}" fill-opacity="0.32" stroke="{NAVY}" stroke-width="1.4"/>')
    b.append(f'<text x="583" y="104" text-anchor="middle" font-size="12.5" fill="{NAVY}">safe_tool_call Shield</text>')
    b.append(f'<line x1="490" y1="116" x2="676" y2="116" stroke="{NAVY}" stroke-width="0.9" opacity="0.35"/>')
    b.append(f'<text x="583" y="140" text-anchor="middle" font-size="10.5" fill="{INK}">1. JSON args parse &amp; types</text>')
    b.append(f'<text x="583" y="162" text-anchor="middle" font-size="10.5" fill="{INK}">2. Physical domain bounds</text>')
    b.append(f'<text x="583" y="184" text-anchor="middle" font-size="10.5" fill="{INK}">3. Valid element registry</text>')
    b.append(f'<text x="583" y="216" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">returns ok=False + error</text>')
    b.append(f'<text x="583" y="236" text-anchor="middle" font-size="10" fill="{MUTED}">Agent retries cleanly, no crash!</text>')

    # Bottom Card: Real-World Benchmarks (Cell 21)
    b.append(svg_card(12, 292, 696, 164, "Landmark Autonomous Chemistry Agents Cited in Lecture 08c (Cell 21)", None, CORAL))
    b.append(f'<rect x="28" y="346" width="322" height="94" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="189" y="370" text-anchor="middle" font-size="12" fill="{NAVY}">ChemCrow (Nat. Mach. Intell. 2024)</text>')
    b.append(f'<text x="189" y="394" text-anchor="middle" font-size="11" fill="{INK}">Bran et al.: GPT-4 + 18 RDKit &amp; safety tools</text>')
    b.append(f'<text x="189" y="418" text-anchor="middle" font-size="10.5" fill="{MUTED}">Designed organocatalysts &amp; chromophores</text>')

    b.append(f'<rect x="370" y="346" width="322" height="94" rx="7" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="531" y="370" text-anchor="middle" font-size="12" fill="{CORAL}">Coscientist (Nature 2023)</text>')
    b.append(f'<text x="531" y="394" text-anchor="middle" font-size="11" fill="{INK}">Boiko et al.: GPT-4 + liquid-handling robotics</text>')
    b.append(f'<text x="531" y="418" text-anchor="middle" font-size="10.5" fill="{MUTED}">Autonomously optimized Suzuki &amp; Sonogashira</text>')
    return svg_wrap("\n".join(b))


def fig_13_risk_matrix() -> str:
    b = []
    b.append(svg_card(12, 8, 696, 448, "Four Critical Scientific LLM Failure Modes &amp; Engineering Fixes",
                      "Never deploy an ungrounded general-purpose LLM directly into lab or publication workflows", CORAL))

    rows = [
        ("1. Fabricated Literature", "Hallucinates DOIs, authors &amp; PCEs", "Hybrid RAG (RRF) + Verbatim Quote Check"),
        ("2. Physics / Unit Drift", "PLQY (78%) confused with PCE; OCR 1.45", "SQ 33.7% Limit + A-Site Stoich Guard (±0.03)"),
        ("3. Mental Arithmetic Errors", "Wrong molar mass, ρ_XRD or log scale", "ReAct Tool Calls (pymatgen, RDKit, SciPy)"),
        ("4. Data Cutoff &amp; Lab Safety", "Misses 2025 papers or toxic reagents", "Private Vector DB + Human/ChemCrow Safety"),
    ]
    for i, (risk, symptom, fix) in enumerate(rows):
        ry = 80 + i * 92
        b.append(f'<rect x="28" y="{ry}" width="266" height="74" rx="7" fill="{CORAL_TINT}" fill-opacity="0.45" stroke="{CORAL}" stroke-width="1.2"/>')
        b.append(f'<text x="161" y="{ry+28}" text-anchor="middle" font-size="12" fill="{CORAL}">{risk}</text>')
        b.append(f'<text x="161" y="{ry+52}" text-anchor="middle" font-size="10.5" fill="{INK}">{symptom}</text>')

        b.append(f'<line x1="298" y1="{ry+37}" x2="342" y2="{ry+37}" stroke="{NAVY}" stroke-width="1.6" marker-end="url(#aNavy)"/>')

        b.append(f'<rect x="348" y="{ry}" width="344" height="74" rx="7" fill="{NAVY_TINT}" fill-opacity="0.32" stroke="{NAVY}" stroke-width="1.2"/>')
        b.append(f'<text x="520" y="{ry+28}" text-anchor="middle" font-size="11.5" fill="{NAVY}">Engineering Mitigation</text>')
        b.append(f'<text x="520" y="{ry+52}" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">{fix}</text>')
    return svg_wrap("\n".join(b))


# ── BUILD DECK ───────────────────────────────────────────────────────────────

def main() -> None:
    total = 14
    slides = [
        cover_slide(
            "AI FOR MATERIALS SCIENCE · MODULE 08C",
            "Scientific LLMs, RAG & Research Agents",
            "Chinchilla Scaling, Zero-Hallucination Literature Extraction, Hybrid RAG & Tool-Calling Materials Agents",
            "Companion Notebook: 08c_scientific_llms_rag_and_agents.ipynb",
            "欢迎来到第八讲收官节 08c。通用大语言模型虽然博学，但如果直接放进材料科研工作流，会撞上三大致命痛点：编造文献数据（幻觉）、不了解课题组最新私有实验、以及算错物理公式与晶体密度。今天我们用三重防幻觉校验、Hybrid RAG 与 ReAct 工具智能体，彻底打通科研大模型安全落地的闭环。",
            total,
        ),
        roadmap_slide(
            "Lecture 08c Roadmap: Grounding LLMs for Materials Science",
            [
                ("PART 01", "Training & Scaling", ["4-stage LLM evolution", "Chinchilla law: D ≈ 20N", "Small-data SFT (Jablonka)", "CoT test-time reasoning"], NAVY),
                ("PART 02", "Zero-Hallucination", ["PERLA / NOMAD 3 gates", "JSON Schema enforcement", "Verbatim quote provenance", "SQ 33.7% & stoich guards"], CORAL),
                ("PART 03", "Hybrid RAG & RRF", ["Pure dense misses formulas", "TF-IDF exact formula match", "Dense semantic synonym recall", "RRF k=60 rank fusion"], NAVY),
                ("PART 04", "ReAct & Safety", ["Thought → Action → Obs", "LLZO density & LiCoO2", "safe_tool_call guardrails", "4-risk guardrail matrix"], CORAL),
            ],
            "ENGINEERING TRIAD",
            "Never trust raw LLM memory alone: combine Grounded Extraction + Hybrid RAG + Deterministic Physical Tools to eliminate hallucinations.",
            "看清今天 08c 的四段路线图：首先摸清科学大模型的四阶段训练与 Chinchilla 算力定律；其次建立 PERLA/NOMAD 式零幻觉文献抽取三重防线；第三用词法加语义的双路 Hybrid RAG 精准召回掺杂化学式；最后用 ReAct 架构把密度计算与 RDKit 反应检查外包给确定性代码。",
            2, total,
        ),
        section_divider_slide(
            1, "PART 01",
            "How Scientific LLMs Are Trained & Scaled",
            "From trillion-token pre-training and Chinchilla optimality to small-data chemistry SFT",
            "Pre-training (D ≈ 20N) · SFT (Jablonka 2024) · RLHF / DPO · CoT Reasoning",
            PARTS,
            "进入第一部分：科学大模型是怎么练出来的？用 Chinchilla 缩放定律算清材料语料的规模天花板，看看为什么通常不必从零重训大模型。",
            3, total,
        ),
        split_slide(
            "4-Stage Pipeline, Chinchilla & DPO/CoT (Cells 07–10)",
            fig_04_llm_pipeline_chinchilla(),
            code_panel(
                "08c · Chinchilla Law + DPO / CoT (Cells 07, 10)",
                '''import math, numpy as np

# Cell 07 (C=6.0e20) & Ex 08c-1 (C=3.0e21)
for C in [6.0e20, 3.0e21]:
    N = np.logspace(7.5, 11.0, 4000)
    D = C / (6.0 * N)
    L = 1.69 + 406.4 / (N ** 0.34) + 410.7 / (D ** 0.28)
    i = int(np.argmin(L))
    print(f"C={C:.0e}: N*={N[i]/1e9:.2f}B, D*={D[i]/1e9:.1f}B")

# Cell 10: DPO honest preference (beta=0.10)
p_hon = 1.0 / (1.0 + math.exp(-0.10 * (1.8 - (-2.4))))
print(f"DPO P={p_hon:.1%} | CoT=5.101 vs Direct=4.62")''',
                '''C=6e+20: N*=1.449B, D*=69.00B (47.6 tok/param, L*=2.381)
C=3e+21: N*=2.99B,  D*=167.0B (Ex 08c-1: 55.8 tok/param)
DPO P(honest>fab)=60.3% | CoT=5.101 vs Direct=4.62''',
                badge="§1.1 CELL 07–10", accent=NAVY, font_size=11.3,
            ),
            "DATA-LIMITED SCIENCE + ALIGNMENT",
            "Chinchilla demands 47.6–55.8 tokens/param (SFT + RAG beats training from scratch), while DPO (60.3% honest) & CoT (5.101 vs 4.62) curb leaps.",
            "现代推理大模型经历预训练、SFT、RLHF/DPO 与测试时思维链 CoT 四阶段。Cell 07 在算力 C=6e20 FLOPs 下算出最优配比为 N*=1.449B、D*=69.00B（47.6 倍）；练习 08c-1 在 C=3e21 下算出 2.99B 配 167.0B 词元，远超公开材料论文总量，因此 Jablonka 2024 的小样本 SFT 加 RAG 路线完胜从零重训。同时 Cell 10 展示 DPO 让诚实拒答概率升至 60.3%，CoT 分步草稿将密度误差从直接口算的 9.4%（4.62）压低到 0.1% 以内（5.101）。",
            4, total,
        ),
        section_divider_slide(
            2, "PART 02",
            "Zero-Hallucination Literature Extraction",
            "The PERLA / NOMAD 3-gate defense: Schema + Verbatim Provenance + Physics Limits",
            "JSON Schema · Verbatim Substring Quote · Shockley–Queisser 33.7% · OCR Stoichiometry Audit",
            PARTS,
            "进入第二部分：如何安全地用大模型从几万篇 PDF 论文里自动抽取钙钛矿带隙与光电转化效率？核心铁律是绝对不许模型“裸奔输出”。",
            5, total,
        ),
        split_slide(
            "PERLA / NOMAD Pattern: 3-Gate Audit (5 Test Records)",
            fig_06_three_gates(),
            code_panel(
                "08c · 3-Gate Extraction Audit (Cells 12–13)",
                '''def audit_extraction(rec, source_text):
    req = {"formula", "bandgap_eV", "PCE_pct", "quote"}
    if not req.issubset(rec) or not isinstance(
        rec["bandgap_eV"], (int, float)
    ):
        return "QUARANTINED", ["L1_SCHEMA"]
    errs = []
    if rec["quote"] not in source_text:
        errs.append("L2_QUOTE")
    if not (0.0 < rec["PCE_pct"] <= 33.7):
        errs.append("L3_PHYSICS")
    # + L3_STOICH: |sum(Cs, FA, MA) - 1.0| <= 0.03
    return ("ACCEPTED" if not errs else "QUARANTINED"), errs''',
                '''Rec #1 (Valid 24.8%)   -> ACCEPTED
Rec #2 (SQ 38.4%)      -> QUARANTINED (L2_QUOTE + L3_PHYSICS)
Rec #3 (Tampered 26.1) -> QUARANTINED (L2_QUOTE)
Rec #4 ("1.56 eV" str) -> QUARANTINED (L1_SCHEMA)
Rec #5 (OCR Cs0.50)    -> QUARANTINED (L3_STOICH sum=1.45)''',
                badge="§2.1 CELL 12–13", accent=CORAL, font_size=11.0,
            ),
            "VERIFY, NEVER TRUST",
            "Every extracted record must pass all 3 gates: strict numeric Schema (#4), verbatim quote (#3), and SQ 33.7% / stoichiometry limits (#2, #5).",
            "看 Cells 12–13 实现的 PERLA/NOMAD 三重审计器在全部 5 条测试记录上的表现：第 1 条 24.8% 三关全过（ACCEPTED）；第 2 条 38.4% 突破 33.7% SQ 极限且引文造假；第 3 条 26.1% 虽不越界但原文无此逐字引文；第 4 条在带隙里混入带单位字符串 '1.56 eV' 触发 L1 类型拦截；第 5 条则是 PDF OCR 把 Cs0.05 错读为 Cs0.50，导致 A 位总和 1.45 被 L3 化学计量守门员拦截隔离。",
            6, total,
        ),
        split_slide(
            "Domain Guardrails: Catching OCR Stoichiometry & PLQY Traps",
            fig_07_stoich_guard(),
            code_panel(
                "08c · OCR Stoichiometry Auditor",
                '''import re

def audit_perovskite_record(rec, source_text):
    flags = []
    if str(rec["PCE_pct"]) not in rec["quote"]:
        flags.append("NUMBER_NOT_IN_QUOTE")
    a_part = rec["formula"].split("Pb")[0]
    coeffs = [float(x or 1.0) for _, x in
              re.findall(r"(Cs|FA|MA)(\\d*\\.?\\d*)", a_part)]
    if abs(sum(coeffs) - 1.0) > 0.03:
        flags.append(f"A_SITE_STOICH(sum={sum(coeffs):.2f})")
    return ("QUARANTINED" if flags else "ACCEPTED"), flags

print(audit_perovskite_record(ocr_rec, SOURCE_ABSTRACT))''',
                '''('QUARANTINED', ['A_SITE_STOICH(sum=1.45)'])''',
                badge="§2.1 CELL 13 / 08c-2", accent=CORAL, font_size=11.6,
            ),
            "PHYSICAL INVARIANTS",
            "Even if a quote is verbatim, domain invariants like A-site stoichiometry (∑ = 1.0) and number-in-quote checks catch silent PDF OCR corruptions.",
            "再来看一个真实文献挖掘里防不胜防的工程坑：有时候不是 LLM 编造，而是 PDF OCR 扫描把 Cs0.05 错认成了 Cs0.50！此时引文存在、效率也在 33.7% 以内，唯独练习 08c-2 写的化学计量守恒审计发现 A 位阳离子总和等于 1.45 偏离 1.0，立刻把脏记录隔离出来等待人工复核。",
            7, total,
        ),
        section_divider_slide(
            3, "PART 03",
            "Hybrid RAG & Reciprocal Rank Fusion",
            "Combining exact chemical-formula lexical search with dense semantic retrieval",
            "Sparse TF-IDF / BM25 · Dense Embeddings · RRF (k=60) · Grounded Context Injection",
            PARTS,
            "第三部分解决大模型“不知道课题组最新实验与私有数据”的难题——检索增强生成 RAG，重点拆解为什么材料科学必须做双路混合检索。",
            8, total,
        ),
        split_slide(
            "Hybrid RAG (14 Abstracts): Lexical + Semantic + RRF",
            fig_09_hybrid_rag(),
            code_panel(
                "08c · Hybrid RRF & Grounded Check (Cells 18–20)",
                '''def run_hybrid_search(query, k_rrf=60):
    q_vec = vec_tfidf.transform([query]).T
    s_lex = (M_lex @ q_vec).toarray().ravel()
    s_sem = M_sem @ semantic_vec(query)
    r_lex = np.argsort(np.argsort(-s_lex, kind="mergesort"))+1
    r_sem = np.argsort(np.argsort(-s_sem, kind="mergesort"))+1
    rrf = 1.0 / (k_rrf + r_lex) + 1.0 / (k_rrf + r_sem)
    return s_lex, s_sem, r_lex, r_sem, rrf

# Cell 20: Groundedness check vs. retrieved context
print("Ungrounded 1.25:", "1.25" in retrieved_ctx)
print("RAG D02    1.0 :", "1.0"  in retrieved_ctx)''',
                '''Query A: D02 RRF=0.0328 (lex=1, sem=1) | Dense ties D01-D04!
Query B: D01 TF-IDF=0.0000 (miss!) vs sem=0.981
Cell 20: Ungrounded '1.25' -> False | RAG D02 '1.0' -> True''',
                badge="§3.1 CELL 18–20", accent=NAVY, font_size=10.8,
            ),
            "HYBRID RETRIEVAL & GROUNDEDNESS",
            "Pure Dense ties Ta/Al/Nb-LLZO; pure TF-IDF misses Query B completely (0.0000 vs 0.981)—Hybrid RRF (k=60) + context checks eliminate memory drift.",
            "在 14 篇材料摘要库上的对比实验非常震撼：Query A 查 Ta-LLZO 时，纯语义分数把 Ta/Al/Nb-LLZO 并列打成 1.000；而换成同义词 Query B（garnet ceramic ion conductor），纯词法 TF-IDF 在 D01 上直接得 0.0000 彻底漏检，但语义路拿到了 0.981！用 RRF(k=60) 融合后 D02 稳居第一（0.0328），Cell 20 更把无 RAG 的记忆幻觉 '1.25'（False）与有据可查的 '1.0'（True）当场区分。",
            9, total,
        ),
        section_divider_slide(
            4, "PART 04",
            "ReAct Agents & Physical Tool Guardrails",
            "Outsourcing crystallography and kinetics to deterministic code with safe_tool_call",
            "ReAct Loop · LLZO XRD & LiCoO2 · safe_tool_call Boundary Shield · ChemCrow & Coscientist",
            PARTS,
            "最后第四部分，我们赋予定向科研智能体“使用外部工具的双手”，并通过 safe_tool_call 物理边界校验器防住非法输入，彻底告别心算与边界幻觉。",
            10, total,
        ),
        split_slide(
            "ReAct Materials Agent: Zero Arithmetic Hallucination",
            fig_11_react_llzo(),
            code_panel(
                "08c · ReAct LLZO & LiCoO2 Tools (Cells 22, 24)",
                '''from pymatgen.core import Composition
import math

def tool_molar_mass(formula):
    return round(Composition(formula).weight, 4)

def tool_xrd_density(formula, Z, a_A):
    M = Composition(formula).weight
    den = 6.02214076e23 * (a_A ** 3) * 1e-24
    return round((Z * M) / den, 4)

def tool_arrhenius_ratio(Ea_eV, T1_K, T2_K):
    kB = 8.617333262e-5
    return round(math.exp(-(Ea_eV/kB) * (1/T2_K - 1/T1_K)), 4)''',
                '''Step 1: molar_mass('Li7La3Zr2O12')      -> 839.7442
Step 2: xrd_density(..., Z=8, a=12.98)  -> 5.1011 g/cm3
Step 3: arrhenius_ratio(0.30, 300, 350) -> 5.2477x
Step 4: theoretical_capacity('LiCoO2',1)-> 273.8394 mAh/g''',
                badge="§4.1 CELL 22/24", accent=NAVY, font_size=11.3,
            ),
            "LLM AS PLANNER",
            "LLMs are probabilistic token predictors, not calculators—ReAct delegates stoichiometry, XRD density, kinetics, and Faraday capacity to exact Python tools.",
            "让大模型直接心算立方相 LLZO 固态电解质的理论密度，十有八九会算错小数点。在 Cell 24 的 ReAct 循环里，智能体先思考再分别调用 Pymatgen 摩尔质量工具（839.7442）、XRD 密度工具（5.1011 g/cm³）、阿伦尼乌斯倍率工具（5.2477×）以及正极 LiCoO2 法拉第比容量工具（273.8394 mAh/g），全程零心算且可审计。",
            11, total,
        ),
        split_slide(
            "safe_tool_call Guardrails & Autonomous Chem Agents",
            fig_12_safe_tool_guard(),
            code_panel(
                "08c · safe_tool_call Boundary Guard (Cell 23)",
                '''def safe_tool_call(tool_name: str, args_json: str):
    try:
        args = json.loads(args_json)
        if tool_name == "xrd_density":
            if int(args["Z"]) <= 0 or float(args["a_angstrom"]) <= 0.5:
                raise ValueError("Require Z > 0 & a > 0.5 A")
            res = tool_xrd_density(...)
        elif tool_name == "arrhenius_ratio":
            if float(args["Ea_eV"]) <= 0 or float(args["T1_K"]) <= 0:
                raise ValueError("Require Ea > 0 & T > 0 K")
            res = tool_arrhenius_ratio(...)
        elif tool_name == "molar_mass":
            res = tool_molar_mass(args["formula"])
        return {"ok": True, "value": round(res, 4)}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}''',
                '''xrd_density(a=-5.0)     -> ok=False: Z>0 & a>0.5 A
arrhenius_ratio(Ea=-0.2)-> ok=False: Ea>0 & T>0 K
molar_mass("Li7Xx2O12") -> ok=False: invalid element 'Xx' ''',
                badge="§4.1 CELL 23", accent=CORAL, font_size=10.6,
            ),
            "PHYSICAL BOUNDARY GUARDRAILS",
            "Always wrap scientific tools with JSON schema checks, physical bounds (a > 0.5 Å, Ea > 0), and valid-element guards—just like ChemCrow & Coscientist.",
            "工具外包之后还得加一层保险：如果大模型在 JSON 参数里幻觉出晶格常数 a = -5.0 埃、负的活化能 Ea = -0.2 eV，甚至编造假元素 Li7Xx2O12 怎么办？Cell 23 实现的 safe_tool_call 会在执行前做 JSON 解析、物理边界校验与元素合法性检查，把三条非法调用优雅拦截并返回 ok=False 与清晰报错，让智能体自省重试而不是直接崩掉——这正是 ChemCrow（2024）和 Coscientist（Nature 2023）能安全驱动实验设备的关键防线。",
            12, total,
        ),
        split_slide(
            "Failure Modes & Guardrails for Scientific LLMs",
            fig_13_risk_matrix(),
            code_panel(
                "08c · Unified Scientific LLM Guardrail",
                '''def verify_agent_claim(claim, rag_docs):
    issues = []
    if not any(claim["quote"] in d for d in rag_docs):
        issues.append("Quote missing from RAG docs")
    if claim.get("PCE_pct", 0) > 33.7:
        issues.append(f"PCE={claim['PCE_pct']}% > SQ 33.7%")
    if not claim.get("tool_verified", False):
        issues.append("Calculation bypassed tool call")
    if issues:
        msg = "\\n  - ".join(issues)
        raise ValueError("GUARDRAIL REJECTED:\\n  - " + msg)''',
                '''ValueError: GUARDRAIL REJECTED:
  - Quote missing from RAG docs
  - PCE=38.4% > SQ 33.7%''',
                badge="§4.1 CELL 13/23", accent=CORAL, error_output=True, font_size=11.8,
            ),
            "HUMAN-IN-THE-LOOP",
            "Scientific LLMs accelerate discovery only when gated by RAG provenance, physical conservation laws, deterministic tools, and lab safety review.",
            "在第八讲收尾前，请把左侧这张“材料大模型四大翻车现场与工程解药”对照表牢记于心：文献幻觉靠 Hybrid RAG 加逐字引文溯源封堵；物理与 OCR 漂移靠肖克利-奎伊瑟极限与化学计量守恒拦截；心算出错靠 ReAct 外包工具与 safe_tool_call 边界检查解决；而实验安全与知识截止则必须依托私有向量库和人类化学家的最终复核。",
            13, total,
        ),
        summary_slide(
            "Summary: Core Takeaways from Lecture 08c & Module 08",
            [
                ("01 · TRAINING", "Scaling & Alignment", ["Pre-train → SFT → DPO → CoT", "Chinchilla C=6e20: 1.449B/69B", "DPO (60.3%) & CoT (5.101 vs 4.62)"], NAVY),
                ("02 · EXTRACTION", "Zero-Hallucination", ["JSON Schema + units check", "Verbatim quote in source text", "5-record SQ & OCR stoich audit"], CORAL),
                ("03 · RETRIEVAL", "Hybrid RAG (14 Docs)", ["TF-IDF catches exact formulas", "Dense rescues Query B (0.981)", "RRF (k=60) + grounded check"], NAVY),
                ("04 · AGENTS", "ReAct & Guardrails", ["LLZO 5.101 & LiCoO2 273.8 (C24)", "safe_tool_call blocks a<0, Ea<0", "Ex 08c-2 OCR & 08c-3 batching"], CORAL),
            ],
            "NEXT MODULE · 09A",
            "09a_autoencoders_and_molecular_vae.ipynb — Continuous Latent Spaces, Autoencoders & Molecular Variational Autoencoders",
            "PRACTICE",
            "Complete 08c-1 (Chinchilla C=3e21), 08c-2 (OCR perovskite A-site audit), and 08c-3 (LLZO density 5.1128 g/cm3 & 2099.33 mg batching), plus 08d Exercises 9–10.",
            "至此，我们圆满走完了第八讲“离散序列模型与大语言模型”的全部旅程：从 08a 的分词与 NLL 探针，到 08b 的注意力与 ReactionTransformer，再到 08c 的 Chinchilla/DPO/CoT、5 条文献审计、14 篇摘要 Hybrid RAG 与 ReAct + safe_tool_call 智能体（Cell 24 已演示 LiCoO2 273.8 mAh/g）。请完成练习 08c-1 算力求解、08c-2 OCR 钙钛矿 A 位化学计量审计、08c-3 LLZO 理论密度（5.1128）与 2099.33 毫克配料计算，以及 08d 第 9–10 题后，开启第九讲《变分自编码器与扩散生成模型》！",
            14, total,
        ),
    ]

    html_text = render_deck_html(
        "08c · Scientific LLMs, RAG & Research Agents — AI for Materials Science",
        "Slide Overview · 08c Scientific LLMs, RAG & Agents",
        slides,
    )
    OUT_HTML.write_text(html_text, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({len(html_text):,} bytes, {total} slides)")


if __name__ == "__main__":
    main()
