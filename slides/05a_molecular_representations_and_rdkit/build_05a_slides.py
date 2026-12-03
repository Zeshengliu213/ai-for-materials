#!/usr/bin/env python3
"""Build 05a · Molecular Representations & RDKit HTML Slide Deck (oe-course-slides style)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from oe_html_engine import (
    NAVY, NAVY_MID, NAVY_TINT, CORAL, CORAL_MID, CORAL_TINT, INK, MUTED, BORDER, WHITE,
    rdkit_svg_group, code_panel, svg_wrap, svg_card,
    cover_slide, roadmap_slide, section_divider_slide, split_slide, summary_slide, render_deck_html,
)

OUT_HTML = Path(__file__).resolve().parent / "index.html"
PARTS = [
    (1, "01 · Identifiers & Hygiene"),
    (2, "02 · Descriptors & MACCS"),
    (3, "03 · Morgan / ECFP"),
    (4, "04 · Scaffolds & Splits"),
]


# ── BESPOKE VECTOR FIGURES FOR 05A ───────────────────────────────────────────

def fig_04_identifiers() -> str:
    b = []
    # Top Card: Isomer ambiguity & Canonical SMILES
    b.append(svg_card(12, 8, 696, 188, "Why Formulas Fail & SMILES Duplicate",
                      "Isomers share C4H10O; Ethanol has 3 valid SMILES spelling variants", CORAL))

    # Left sub-box: Isomers sharing C4H10O
    b.append(f'<rect x="26" y="72" width="322" height="112" rx="8" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<text x="187" y="90" text-anchor="middle" font-size="11.5" fill="{CORAL}">Same Formula C4H10O · Different Properties</text>')
    b.append(rdkit_svg_group("CCCCO", 36, 94, 130, 64, bond_len=18, stroke_color=NAVY))
    b.append(f'<text x="101" y="172" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">1-Butanol (bp 118°C)</text>')
    b.append(f'<line x1="186" y1="98" x2="186" y2="174" stroke="{BORDER}" stroke-width="1"/>')
    b.append(rdkit_svg_group("CCOCC", 198, 94, 130, 64, bond_len=18, stroke_color=CORAL))
    b.append(f'<text x="263" y="172" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">Diethyl ether (bp 35°C)</text>')

    # Right sub-box: 3 SMILES -> 1 Canonical Ethanol
    b.append(f'<rect x="364" y="72" width="328" height="112" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="528" y="90" text-anchor="middle" font-size="11.5" fill="{NAVY}">String Deduplication via MolToSmiles()</text>')
    for idx, smi in enumerate(['"CCO"', '"OCC"', '"C(O)C"']):
        y_box = 100 + idx * 26
        b.append(f'<rect x="380" y="{y_box}" width="92" height="21" rx="4" fill="{NAVY_TINT}" fill-opacity="0.45" stroke="{NAVY_MID}" stroke-width="1"/>')
        b.append(f'<text x="426" y="{y_box+15}" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">{smi}</text>')
    b.append(f'<line x1="478" y1="136" x2="544" y2="136" stroke="{NAVY}" stroke-width="1.6" marker-end="url(#aNavy)"/>')
    b.append(f'<text x="511" y="127" text-anchor="middle" font-size="10" fill="{NAVY}">Canon.</text>')
    b.append(rdkit_svg_group("CCO", 554, 96, 120, 62, bond_len=20, stroke_color=NAVY))
    b.append(f'<text x="614" y="173" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">Canonical: CCO</text>')

    # Bottom Card: 27-Char Layered InChIKey
    b.append(svg_card(12, 210, 696, 246, "InChIKey: 27-Character Layered Cross-Database Primary Key",
                      "14-char Connectivity  -  10-char Stereochemistry  -  1-char Protonation", NAVY))

    # Trans vs Cis 1,2-difluoroethene comparison
    rows = [
        ("trans-1,2-DFE", "F/C=C/F", "WFLOTYSKFUPZQB", "OWOJBTEDSA", "N", 278, NAVY),
        ("cis-1,2-DFE",   r"F/C=C\F", "WFLOTYSKFUPZQB", "UPHRSURJSA", "N", 342, CORAL),
        ("Ethanol",       "CCO",     "LFQSCWFLJHTTHZ", "UHFFFAOYSA", "N", 402, INK),
    ]
    for nm, smi, b1, b2, b3, y, col in rows:
        b.append(f'<text x="32" y="{y+20}" font-size="12" fill="{col}">{nm}</text>')
        b.append(f'<text x="32" y="{y+36}" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">{smi}</text>')
        # Block 1: 14-char connectivity
        b.append(f'<rect x="164" y="{y+4}" width="214" height="32" rx="6" fill="{NAVY_TINT}" fill-opacity="0.45" stroke="{NAVY}" stroke-width="1.2"/>')
        b.append(f'<text x="271" y="{y+25}" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{NAVY}">{b1}</text>')
        b.append(f'<text x="386" y="{y+25}" text-anchor="middle" font-size="13" fill="{MUTED}">-</text>')
        # Block 2: 10-char stereo
        bcol = CORAL if col != INK else BORDER
        bfill = CORAL_TINT if col != INK else WHITE
        b.append(f'<rect x="396" y="{y+4}" width="164" height="32" rx="6" fill="{bfill}" fill-opacity="0.65" stroke="{bcol}" stroke-width="1.2"/>')
        b.append(f'<text x="478" y="{y+25}" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{CORAL if col != INK else INK}">{b2}</text>')
        b.append(f'<text x="568" y="{y+25}" text-anchor="middle" font-size="13" fill="{MUTED}">-</text>')
        # Block 3: 1-char protonation
        b.append(f'<rect x="578" y="{y+4}" width="44" height="32" rx="6" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
        b.append(f'<text x="600" y="{y+25}" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{INK}">{b3}</text>')

    b.append(f'<text x="271" y="446" text-anchor="middle" font-size="10.5" fill="{NAVY}">Same 14-char graph connectivity</text>')
    b.append(f'<text x="478" y="446" text-anchor="middle" font-size="10.5" fill="{CORAL}">Distinct stereo layer!</text>')
    b.append(f'<text x="634" y="446" text-anchor="middle" font-size="10.5" fill="{MUTED}">Neutral (N)</text>')
    return svg_wrap("\n".join(b))


def fig_05_smarts_hygiene() -> str:
    b = []
    # Top Card: SMARTS matching Aspirin vs Caffeine
    b.append(svg_card(12, 8, 696, 214, "SMARTS Substructure Query: C(=O)[OH] (Carboxylic Acid)",
                      "SMARTS defines structural patterns — SMILES defines concrete molecules", NAVY))

    # Aspirin Match Box
    b.append(f'<rect x="28" y="72" width="320" height="136" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(rdkit_svg_group("CC(=O)Oc1ccccc1C(=O)O", 42, 76, 178, 122, bond_len=19, stroke_color=NAVY))
    b.append(f'<text x="278" y="114" text-anchor="middle" font-size="13" fill="{NAVY}">Aspirin</text>')
    b.append(f'<rect x="226" y="128" width="104" height="26" rx="13" fill="{NAVY_TINT}" fill-opacity="0.55" stroke="{NAVY}" stroke-width="1.1"/>')
    b.append(f'<text x="278" y="145" text-anchor="middle" font-size="12" fill="{NAVY}">✓ Match (1)</text>')
    b.append(f'<text x="278" y="176" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">Has -COOH</text>')

    # Caffeine No-Match Box
    b.append(f'<rect x="372" y="72" width="320" height="136" rx="8" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(rdkit_svg_group("Cn1cnc2c1c(=O)n(C)c(=O)n2C", 386, 76, 178, 122, bond_len=19, stroke_color=CORAL))
    b.append(f'<text x="622" y="114" text-anchor="middle" font-size="13" fill="{CORAL}">Caffeine</text>')
    b.append(f'<rect x="570" y="128" width="104" height="26" rx="13" fill="{CORAL_TINT}" fill-opacity="0.65" stroke="{CORAL}" stroke-width="1.1"/>')
    b.append(f'<text x="622" y="145" text-anchor="middle" font-size="12" fill="{CORAL}">✗ No Match</text>')
    b.append(f'<text x="622" y="176" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">Amide C=O only</text>')

    # Bottom Card: AqSolDB Cleaning Funnel
    b.append(svg_card(12, 236, 696, 220, "AqSolDB Hygiene Pipeline: Catching Salts & Invalid Valence",
                      "Raw database strings must pass salt and RDKit sanitization checks before modeling", CORAL))

    stages = [
        ("Raw CSV", "9,482", "Original rows", BORDER, INK),
        ("Drop '.' Salts", "-1,044", "Mixtures &amp; ions", CORAL, CORAL),
        ("Valence Check", "-2", "MolFromSmiles=None", CORAL, CORAL),
        ("Clean Pool", "8,436", "Unique InChIKeys", NAVY, NAVY),
    ]
    for i, (t1, num, t2, bcol, tcol) in enumerate(stages):
        x = 28 + i * 172
        fill = CORAL_TINT if bcol == CORAL else (NAVY_TINT if bcol == NAVY else WHITE)
        b.append(f'<rect x="{x}" y="308" width="146" height="106" rx="8" fill="{fill}" fill-opacity="0.48" stroke="{bcol}" stroke-width="1.3"/>')
        b.append(f'<text x="{x+73}" y="332" text-anchor="middle" font-size="12" fill="{INK}">{t1}</text>')
        b.append(f'<text x="{x+73}" y="366" text-anchor="middle" font-size="22" font-family="Consolas, monospace" fill="{tcol}">{num}</text>')
        b.append(f'<text x="{x+73}" y="394" text-anchor="middle" font-size="10.5" fill="{MUTED}">{t2}</text>')
        if i < 3:
            marker = "url(#aCoral)" if i < 2 else "url(#aNavy)"
            lcol = CORAL if i < 2 else NAVY
            b.append(f'<line x1="{x+148}" y1="361" x2="{x+169}" y2="361" stroke="{lcol}" stroke-width="1.6" marker-end="{marker}"/>')

    b.append(f'<text x="360" y="440" text-anchor="middle" font-size="11.5" fill="{MUTED}">RDKit flags explicit valence errors (e.g. pentavalent N) without crashing Python</text>')
    return svg_wrap("\n".join(b))


def fig_07_desc_maccs() -> str:
    b = []
    # Top Card: 217 Global 0D-2D Descriptors
    b.append(svg_card(12, 8, 696, 224, "217 Global 0D–2D Descriptors (RDKit Descriptors._descList)",
                      "Physically interpretable scalars, but topology & connectivity order are compressed", NAVY))

    # Aspirin mini-box
    b.append(f'<rect x="26" y="72" width="212" height="146" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(rdkit_svg_group("CC(=O)Oc1ccccc1C(=O)O", 44, 76, 176, 86, bond_len=16, stroke_color=NAVY))
    b.append(f'<text x="132" y="176" text-anchor="middle" font-size="12" fill="{NAVY}">Aspirin</text>')
    b.append(f'<text x="132" y="196" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">MW=180.16  LogP=1.31</text>')
    b.append(f'<text x="132" y="211" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{MUTED}">TPSA = 63.6 A^2</text>')

    # Caffeine mini-box
    b.append(f'<rect x="252" y="72" width="212" height="146" rx="8" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(rdkit_svg_group("Cn1cnc2c1c(=O)n(C)c(=O)n2C", 270, 76, 176, 86, bond_len=16, stroke_color=CORAL))
    b.append(f'<text x="358" y="176" text-anchor="middle" font-size="12" fill="{CORAL}">Caffeine</text>')
    b.append(f'<text x="358" y="196" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">MW=194.19  LogP=-1.03</text>')
    b.append(f'<text x="358" y="211" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{MUTED}">TPSA = 61.8 A^2</text>')

    # Right summary taxonomy box
    b.append(f'<rect x="478" y="72" width="214" height="146" rx="8" fill="{NAVY_TINT}" fill-opacity="0.35" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="585" y="96" text-anchor="middle" font-size="12.5" fill="{NAVY}">217 Total Features</text>')
    b.append(f'<line x1="494" y1="106" x2="676" y2="106" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<text x="494" y="128" font-size="11.5" fill="{INK}">· 0D: Atom &amp; bond counts</text>')
    b.append(f'<text x="494" y="152" font-size="11.5" fill="{INK}">· 1D: HBD, HBA, TPSA</text>')
    b.append(f'<text x="494" y="176" font-size="11.5" fill="{INK}">· 2D: BertzCT, Chi, LogP</text>')
    b.append(f'<text x="494" y="202" font-size="10.5" fill="{CORAL}">! High collinearity (r &gt; 0.9)</text>')

    # Bottom Card: MACCS Keys 166 bits
    b.append(svg_card(12, 246, 696, 210, "MACCS Keys: 166 Fixed SMARTS Substructure Questions",
                      "Each bit tests 1 predefined motif — saturates once repeating units appear", CORAL))

    bits = [
        ("bit 66", "C(C)(C)C", "0", MUTED),
        ("bit 163", "6-Mem Ring", "1", NAVY),
        ("bit 139", "-OH", "1", NAVY),
        ("bit 154", "C=O", "1", NAVY),
        ("bit 162", "Arom Atom", "1", NAVY),
    ]
    for i, (bid, desc, val, col) in enumerate(bits):
        x = 28 + i * 134
        fill = NAVY_TINT if val == "1" else WHITE
        b.append(f'<rect x="{x}" y="314" width="124" height="68" rx="6" fill="{fill}" fill-opacity="0.45" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{x+62}" y="333" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">{bid}</text>')
        b.append(f'<text x="{x+62}" y="352" text-anchor="middle" font-size="12" fill="{INK}">{desc}</text>')
        b.append(f'<text x="{x+62}" y="372" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{col}">= {val}</text>')

    b.append(f'<rect x="28" y="396" width="664" height="44" rx="7" fill="{CORAL_TINT}" fill-opacity="0.65" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="360" y="423" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{CORAL}">Saturation Trap: MACCS Tanimoto(Tetracene, Pentacene) = 1.000  |  (3T, 4T) = 1.000</text>')
    return svg_wrap("\n".join(b))


def fig_09_morgan_mechanism() -> str:
    b = []
    # Top Card: Circular neighborhood -> Hash % 2048
    b.append(svg_card(12, 8, 696, 266, "Step 1–3: Circular Atom Neighborhoods -> 2048-Dim Bit Vector",
                      "Rogers & Hahn, J. Chem. Inf. Model. 50, 742 (2010) — no fixed fragment dictionary", NAVY))

    # Aspirin with concentric r=0, 1, 2 rings
    b.append(f'<rect x="26" y="72" width="248" height="184" rx="8" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(rdkit_svg_group("CC(=O)Oc1ccccc1C(=O)O", 44, 86, 210, 146, bond_len=20, stroke_color=NAVY))
    # Concentric shells centered near ester/ring junction
    cx, cy = 148, 152
    b.append(f'<circle cx="{cx}" cy="{cy}" r="50" fill="none" stroke="{NAVY_MID}" stroke-width="1.5" stroke-dasharray="5 3"/>')
    b.append(f'<circle cx="{cx}" cy="{cy}" r="28" fill="none" stroke="{NAVY}" stroke-width="1.6"/>')
    b.append(f'<circle cx="{cx}" cy="{cy}" r="6" fill="{CORAL}" fill-opacity="0.85"/>')
    b.append(f'<text x="150" y="246" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">r=0 (dot)  r=1 (solid)  r=2 (dashed)</text>')

    # Arrow -> Hash % 2048
    b.append(f'<line x1="280" y1="164" x2="362" y2="164" stroke="{NAVY}" stroke-width="1.8" marker-end="url(#aNavy)"/>')
    b.append(f'<text x="321" y="152" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">Hash % 2048</text>')

    # Vector representation card on right
    b.append(f'<rect x="370" y="72" width="322" height="184" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="531" y="96" text-anchor="middle" font-size="12.5" fill="{NAVY}">2048-Slot Fingerprint Vector</text>')
    # Binary row
    b.append(f'<text x="386" y="128" font-size="11" fill="{MUTED}">Binary:</text>')
    bits_bin = ["0", "1", "0", "0", "1", "0", "1", "0", "0", "1"]
    for i, v in enumerate(bits_bin):
        bx = 442 + i * 23
        on = v == "1"
        b.append(f'<rect x="{bx}" y="112" width="20" height="24" rx="3" fill="{CORAL_TINT if on else WHITE}" stroke="{CORAL if on else BORDER}" stroke-width="1.1"/>')
        b.append(f'<text x="{bx+10}" y="128" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL if on else MUTED}">{v}</text>')
    # Count row
    b.append(f'<text x="386" y="174" font-size="11" fill="{NAVY}">Count:</text>')
    bits_cnt = ["0", "3", "0", "0", "2", "0", "5", "0", "0", "1"]
    for i, v in enumerate(bits_cnt):
        bx = 442 + i * 23
        on = v != "0"
        b.append(f'<rect x="{bx}" y="158" width="20" height="24" rx="3" fill="{NAVY_TINT if on else WHITE}" stroke="{NAVY if on else BORDER}" stroke-width="1.1"/>')
        b.append(f'<text x="{bx+10}" y="174" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY if on else MUTED}">{v}</text>')
    b.append(f'<text x="531" y="214" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">Aspirin: 24 on-bits | 35 total counts</text>')
    b.append(f'<text x="531" y="236" text-anchor="middle" font-size="11" fill="{MUTED}">Count preserves repeat frequency!</text>')

    # Bottom Card: Hyperparameters
    b.append(svg_card(12, 288, 696, 168, "Hyperparameters: Radius (ECFP4) & Bit Collisions (fpSize)", None, CORAL))
    b.append(f'<rect x="28" y="346" width="322" height="92" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="189" y="372" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{NAVY}">radius = 2  (diameter 4 = ECFP4)</text>')
    b.append(f'<text x="189" y="396" text-anchor="middle" font-size="11.5" fill="{INK}">Captures local 2-hop functional groups</text>')
    b.append(f'<text x="189" y="418" text-anchor="middle" font-size="11" fill="{MUTED}">r=3 (ECFP6) captures larger rings, sparser</text>')

    b.append(f'<rect x="370" y="346" width="322" height="92" rx="8" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="531" y="372" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{CORAL}">fpSize = 2048 (Imatinib 66 motifs)</text>')
    b.append(f'<text x="531" y="396" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">fpSize=64: 27/66 collisions (40.9%)</text>')
    b.append(f'<text x="531" y="418" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">fpSize=2048: 1/66 collisions (1.5%)</text>')
    return svg_wrap("\n".join(b))


def fig_10_binary_vs_count() -> str:
    b = []
    # Top Card: Tetracene vs Pentacene blind spot
    b.append(svg_card(12, 8, 696, 266, "Same Motif Set, Different Repeat Count: Tetracene vs. Pentacene",
                      "4 fused rings vs. 5 fused rings share identical r=2 environment types", CORAL))

    # Left: Tetracene
    b.append(f'<rect x="24" y="74" width="234" height="184" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(rdkit_svg_group("c1ccc2cc3cc4ccccc4cc3cc2c1", 32, 90, 218, 98, bond_len=19, stroke_color=NAVY))
    b.append(f'<text x="141" y="206" text-anchor="middle" font-size="12.5" fill="{NAVY}">Tetracene (4 rings)</text>')
    b.append(f'<text x="141" y="228" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">11 unique bits</text>')
    b.append(f'<text x="141" y="246" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">54 total counts</text>')

    # Right: Pentacene
    b.append(f'<rect x="462" y="74" width="234" height="184" rx="8" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(rdkit_svg_group("c1ccc2cc3cc4cc5ccccc5cc4cc3cc2c1", 468, 90, 222, 98, bond_len=16, stroke_color=CORAL))
    b.append(f'<text x="579" y="206" text-anchor="middle" font-size="12.5" fill="{CORAL}">Pentacene (5 rings)</text>')
    b.append(f'<text x="579" y="228" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">11 unique bits</text>')
    b.append(f'<text x="579" y="246" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">66 total counts</text>')

    # Center comparison badges
    b.append(f'<rect x="270" y="96" width="180" height="62" rx="8" fill="{CORAL_TINT}" fill-opacity="0.7" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="360" y="119" text-anchor="middle" font-size="11.5" fill="{CORAL}">Binary Morgan</text>')
    b.append(f'<text x="360" y="144" text-anchor="middle" font-size="14" font-family="Consolas, monospace" fill="{CORAL}">Tanimoto = 1.000 !</text>')

    b.append(f'<rect x="270" y="176" width="180" height="62" rx="8" fill="{NAVY_TINT}" fill-opacity="0.55" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="360" y="199" text-anchor="middle" font-size="11.5" fill="{NAVY}">Count Morgan</text>')
    b.append(f'<text x="360" y="224" text-anchor="middle" font-size="14" font-family="Consolas, monospace" fill="{NAVY}">Tanimoto = 0.818 ✓</text>')

    # Bottom Card: Unified Tanimoto formula + 3T vs 4T
    b.append(svg_card(12, 288, 696, 168, "Unified Tanimoto Kernel & Oligothiophene Check (3T vs. 4T)", None, NAVY))
    b.append(f'<rect x="28" y="346" width="356" height="92" rx="8" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<text x="206" y="372" text-anchor="middle" font-size="12" fill="{NAVY}">Unified Vector Tanimoto Similarity</text>')
    b.append(f'<text x="206" y="402" text-anchor="middle" font-size="13.5" font-family="Consolas, monospace" fill="{INK}">T(a,b) = (a·b) / (||a||² + ||b||² - a·b)</text>')
    b.append(f'<text x="206" y="424" text-anchor="middle" font-size="11" fill="{MUTED}">Works for both binary {0,1} and integer counts</text>')

    b.append(f'<rect x="402" y="346" width="290" height="92" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="547" y="372" text-anchor="middle" font-size="12" fill="{NAVY}">3T vs. 4T Oligothiophenes</text>')
    b.append(f'<text x="547" y="400" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{CORAL}">Binary = 1.000  (blind!)</text>')
    b.append(f'<text x="547" y="424" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{NAVY}">Count  = 0.750  (resolved ✓)</text>')
    return svg_wrap("\n".join(b))


def fig_11_four_way_bench() -> str:
    b = []
    # Top Card: 4-Way XGBoost Test RMSE & R2
    b.append(svg_card(12, 8, 696, 252, "4-Way XGBoost Benchmark on AqSolDB (N = 2,000, 8:2 Split)",
                      "Same train/test split (SEED=42) · XGBRegressor(n_estimators=120, max_depth=6, lr=0.08)", NAVY))

    rows = [
        ("0D-2D Desc (17d)",     1.091, 0.772, NAVY,     76),
        ("Count Morgan (2048d)", 1.185, 0.732, NAVY_MID, 120),
        ("MACCS (167d)",         1.306, 0.674, CORAL_MID,164),
        ("Bit Morgan (2048d)",   1.476, 0.583, CORAL,    208),
    ]
    for lbl, rmse, r2, col, y in rows:
        bw = (rmse / 1.75) * 320
        b.append(f'<text x="192" y="{y+18}" text-anchor="end" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">{lbl}</text>')
        b.append(f'<rect x="204" y="{y+3}" width="{bw:.1f}" height="22" rx="4" fill="{col}" fill-opacity="0.82"/>')
        b.append(f'<text x="{214+bw:.1f}" y="{y+19}" font-size="11.5" font-family="Consolas, monospace" fill="{col}">RMSE = {rmse:.3f} | R2 = {r2:.3f}</text>')

    # Bottom Card: Matrix Sparsity & Density Trade-Off
    b.append(svg_card(12, 274, 696, 182, "Matrix Shape, Sparsity (% Zeros) & Physical Takeaway",
                      "Dense 0D–2D physics wins on small-molecule log S; counts rescue 2048-d Morgan", CORAL))

    chips = [
        ("0D-2D Desc", "(2000, 17)",   "17.7% zeros", "Best RMSE 1.091", NAVY,     28),
        ("MACCS Keys", "(2000, 167)",  "82.2% zeros", "Fixed SMARTS cap", CORAL_MID,198),
        ("Bit Morgan", "(2000, 2048)", "98.7% zeros", "Drops repeats!",   CORAL,    368),
        ("Count Morgan","(2000, 2048)","98.7% zeros", "Counts beat bits", NAVY_MID, 538),
    ]
    for nm, shp, spr, note, col, x in chips:
        fill = CORAL_TINT if col == CORAL else (NAVY_TINT if col == NAVY else WHITE)
        b.append(f'<rect x="{x}" y="336" width="154" height="106" rx="8" fill="{fill}" fill-opacity="0.45" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{x+77}" y="358" text-anchor="middle" font-size="12" fill="{col}">{nm}</text>')
        b.append(f'<text x="{x+77}" y="380" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">{shp}</text>')
        b.append(f'<text x="{x+77}" y="402" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{col}">{spr}</text>')
        b.append(f'<text x="{x+77}" y="426" text-anchor="middle" font-size="10.5" fill="{MUTED}">{note}</text>')
    return svg_wrap("\n".join(b))


def fig_12_murcko_cores() -> str:
    b = []
    # Top Card: C8-BTBT -> BTBT
    b.append(svg_card(12, 8, 696, 214, "Example 1: C8-BTBT  ->  BTBT Conjugated Core",
                      "Solubilizing alkyl chains stripped; ring systems & linkers retained", NAVY))
    b.append(f'<rect x="26" y="72" width="318" height="134" rx="8" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(rdkit_svg_group("CCCCCCCCc1ccc2c(c1)sc1cc(CCCCCCCC)ccc12", 34, 78, 302, 100, bond_len=14, stroke_color=INK))
    b.append(f'<text x="185" y="194" text-anchor="middle" font-size="11.5" fill="{INK}">C8-BTBT (alkylated semiconductor)</text>')

    b.append(f'<line x1="352" y1="139" x2="436" y2="139" stroke="{NAVY}" stroke-width="1.8" marker-end="url(#aNavy)"/>')
    b.append(f'<text x="394" y="128" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">Murcko</text>')

    b.append(f'<rect x="444" y="72" width="248" height="134" rx="8" fill="{NAVY_TINT}" fill-opacity="0.32" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(rdkit_svg_group("c1ccc2c(c1)sc1ccccc12", 464, 78, 208, 100, bond_len=20, stroke_color=NAVY))
    b.append(f'<text x="568" y="194" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">BTBT: c1ccc2c(c1)sc1ccccc12</text>')

    # Bottom Card: TIPS-Pentacene -> Pentacene + Acyclic fallback
    b.append(svg_card(12, 236, 696, 220, "Example 2: TIPS-Pentacene  ->  Pentacene Core (+ Acyclic Fallback)",
                      "All side-chain homologs map to one Scaffold ID for MoleculeNet Split", CORAL))
    b.append(f'<rect x="26" y="298" width="318" height="122" rx="8" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(rdkit_svg_group("CC(C)[Si](C#Cc1c2ccccc2cc2cc3ccccc3cc12)(C(C)C)C(C)C", 36, 300, 298, 98, bond_len=15, stroke_color=INK))
    b.append(f'<text x="185" y="410" text-anchor="middle" font-size="11.5" fill="{INK}">TIPS-Pentacene (bulky Si side group)</text>')

    b.append(f'<line x1="352" y1="359" x2="436" y2="359" stroke="{CORAL}" stroke-width="1.8" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="394" y="348" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">Prune</text>')

    b.append(f'<rect x="444" y="298" width="248" height="122" rx="8" fill="{CORAL_TINT}" fill-opacity="0.45" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(rdkit_svg_group("c1ccc2cc3cc4cc5ccccc5cc4cc3cc2c1", 456, 304, 224, 90, bond_len=16, stroke_color=CORAL))
    b.append(f'<text x="568" y="410" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">Pentacene Core (5 rings)</text>')

    b.append(f'<text x="360" y="442" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{MUTED}">Acyclic mols return "" -> fallback f"acyclic_{{i}}" (503 / 2,000 in AqSolDB)</text>')
    return svg_wrap("\n".join(b))


def fig_13_scaffold_butina() -> str:
    b = []
    # Top Card: Random Split vs Deterministic Scaffold Split
    b.append(svg_card(12, 8, 696, 250, "Deterministic Descending-Size Scaffold Split · MoleculeNet Standard",
                      "Wu et al., Chem. Sci. 9, 513 (2018) — 2,000 clean AqSolDB mols (1,114 scaffolds)", NAVY))

    # Left: Random Split (optimistic leakage)
    b.append(f'<rect x="28" y="74" width="320" height="168" rx="8" fill="{CORAL_TINT}" fill-opacity="0.42" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="188" y="98" text-anchor="middle" font-size="13" fill="{CORAL}">Random 80 / 20 Split</text>')
    b.append(f'<rect x="46" y="112" width="132" height="44" rx="6" fill="{WHITE}" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<text x="112" y="131" text-anchor="middle" font-size="11" fill="{INK}">Train Fold</text>')
    b.append(f'<text x="112" y="148" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">Me-BTBT</text>')
    b.append(f'<rect x="198" y="112" width="132" height="44" rx="6" fill="{WHITE}" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<text x="264" y="131" text-anchor="middle" font-size="11" fill="{INK}">Test Fold</text>')
    b.append(f'<text x="264" y="148" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">C8-BTBT</text>')
    b.append(f'<line x1="178" y1="134" x2="198" y2="134" stroke="{CORAL}" stroke-width="1.5" stroke-dasharray="3 2"/>')
    b.append(f'<text x="188" y="182" text-anchor="middle" font-size="11.5" fill="{CORAL}">Homolog leakage gives optimistic RMSE!</text>')
    b.append(f'<text x="188" y="220" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">Random Test RMSE = 1.185</text>')

    # Right: Deterministic Scaffold Split (clean)
    b.append(f'<rect x="372" y="74" width="320" height="168" rx="8" fill="{NAVY_TINT}" fill-opacity="0.36" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="532" y="98" text-anchor="middle" font-size="13" fill="{NAVY}">Descending-Size Scaffold Split</text>')
    b.append(f'<rect x="390" y="112" width="132" height="44" rx="6" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.1"/>')
    b.append(f'<text x="456" y="131" text-anchor="middle" font-size="11" fill="{NAVY}">Train: 1,600</text>')
    b.append(f'<text x="456" y="148" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">714 large cores</text>')
    b.append(f'<rect x="542" y="112" width="132" height="44" rx="6" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.1"/>')
    b.append(f'<text x="608" y="131" text-anchor="middle" font-size="11" fill="{NAVY}">Test: 400</text>')
    b.append(f'<text x="608" y="148" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">400 unseen cores</text>')
    b.append(f'<text x="532" y="182" text-anchor="middle" font-size="11.5" fill="{NAVY}">0 overlap · true out-of-core test</text>')
    b.append(f'<text x="532" y="220" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">Scaffold RMSE = 1.512 (+0.327)</text>')

    # Bottom Card: Taylor-Butina Clustering
    b.append(svg_card(12, 272, 696, 184, "Companion Tool: Taylor–Butina Diversity Clustering (1 - Tanimoto)",
                      "Pick 1 representative centroid per cluster within distance cutoff (no core pruning needed)", CORAL))

    # 3 Schematic Clusters
    clusters = [
        (132, 386, 46, NAVY, "Cluster 1", [(116, 376), (146, 396), (124, 404)]),
        (264, 386, 38, CORAL, "Cluster 2", [(252, 374), (278, 392)]),
        (376, 386, 30, NAVY_MID, "Cluster 3", [(384, 396)]),
    ]
    for cx, cy, r, col, lbl, pts in clusters:
        b.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{col}" fill-opacity="0.08" stroke="{col}" stroke-width="1.2" stroke-dasharray="4 3"/>')
        b.append(f'<circle cx="{cx}" cy="{cy}" r="5.5" fill="{col}"/>')
        for px, py in pts:
            b.append(f'<circle cx="{px}" cy="{py}" r="3.2" fill="{WHITE}" stroke="{col}" stroke-width="1.3"/>')
        b.append(f'<text x="{cx}" y="{cy+r+15}" text-anchor="middle" font-size="10.5" fill="{col}">{lbl}</text>')

    # Cutoff scan box on right
    b.append(f'<rect x="444" y="334" width="244" height="106" rx="8" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<text x="566" y="354" text-anchor="middle" font-size="12" fill="{CORAL}">AqSolDB Sample (N = 600)</text>')
    b.append(f'<text x="566" y="376" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">cut=0.45: 468 cls (85.0% sing.)</text>')
    b.append(f'<text x="566" y="398" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">cut=0.25 -&gt; 568 | 0.65 -&gt; 276</text>')
    b.append(f'<text x="566" y="422" text-anchor="middle" font-size="10.5" fill="{MUTED}">Select centroids for diverse screening</text>')
    return svg_wrap("\n".join(b))


# ── BUILD ALL 14 SLIDES ──────────────────────────────────────────────────────

def main():
    total = 15
    slides = [
        cover_slide(
            "AI FOR MATERIALS SCIENCE · MODULE 05A",
            "Molecular Representations & RDKit",
            "Chemical Identifiers, SMARTS, Morgan Fingerprints & Bemis–Murcko Scaffold Splits",
            "Companion Notebook: 05a_molecular_representations_and_rdkit.ipynb",
            "欢迎进入第五章第一节 05a《分子表征与 RDKit 化学信息学》。从这一节开始，我们要解决材料机器学习最底层的核心问题：如何把烧瓶里的分子结构无歧义地转化成机器可读的向量，同时用骨架划分守住防泄漏底线。",
            total
        ),
        roadmap_slide(
            "Lecture 05a Roadmap: From Flasks to Feature Vectors",
            [
                ("PART 01", "Identifiers & Hygiene", ["Name & formula ambiguity", "Canonical SMILES & InChIKey", "SMARTS substructure filter", "Clean AqSolDB (9,482 -> 8,436)"], NAVY),
                ("PART 02", "Descriptors & MACCS", ["217 RDKit 0D–2D descriptors", "166-bit MACCS dictionary", "Interpretability vs. coverage", "Saturation on oligomers"], CORAL),
                ("PART 03", "Morgan / ECFP", ["Circular r=0->2 & collisions", "Binary Tanimoto=1.000 trap", "Count Morgan fix (0.818)", "XGBoost 4-way benchmark"], NAVY),
                ("PART 04", "Scaffolds & Splits", ["Bemis–Murcko core pruning", "Deterministic Scaffold Split", "1.185 vs. 1.512 (+0.327 gap)", "Taylor–Butina clustering"], CORAL),
            ],
            "GOAL",
            "Turn raw chemical strings into deduplicated, physics-faithful numerical vectors evaluated under leak-free deterministic scaffold splits.",
            "05a 节串联起四个完整步骤：先建立分子的唯一身份证并洗掉数据集里的盐和非法价态；接着对比全局描述符和 MACCS 专家字典的局限；然后深入 Morgan 环形指纹、破解二值盲区并完成四套表征 XGBoost 同台大考；最后用确定性 Bemis-Murcko 骨架划分和 Taylor-Butina 聚类保障模型泛化评估。",
            2, total
        ),
        section_divider_slide(
            1, "PART 01", "Chemical Identifiers & AqSolDB Hygiene",
            "Eliminating isomer ambiguity, string duplicates, and multi-component salts",
            "Canonical SMILES · 27-char InChIKey (14-10-1) · SMARTS queries · Salt & valence audit",
            PARTS,
            "第一部分先解决数据入口的卫生问题：分子式 C4H10O 会把性质迥异的同分异构体混为一谈，同一个乙醇分子又有多种等价 SMILES 写法，公开数据库里还藏着上千条离子盐记录。",
            3, total
        ),
        split_slide(
            "Identifier Hierarchy: Canonical SMILES & 27-Char InChIKey",
            fig_04_identifiers(),
            code_panel(
                "05a · Canonical SMILES & InChIKey",
                '''from rdkit import Chem

# 3 SMILES spellings -> 1 Canonical & 1 InChIKey
for raw in ["CCO", "OCC", "C(O)C"]:
    mol = Chem.MolFromSmiles(raw)
    print(f"{raw:6s} -> {Chem.MolToSmiles(mol):4s}"
          f" | {Chem.MolToInchiKey(mol)}")

# Layered InChIKey separates trans/cis isomers
for smi in ["F/C=C/F", r"F/C=C\\F"]:
    m = Chem.MolFromSmiles(smi)
    print(smi, "->", Chem.MolToInchiKey(m))''',
                '''CCO    -> CCO  | LFQSCWFLJHTTHZ-UHFFFAOYSA-N
OCC    -> CCO  | LFQSCWFLJHTTHZ-UHFFFAOYSA-N
C(O)C  -> CCO  | LFQSCWFLJHTTHZ-UHFFFAOYSA-N
F/C=C/F -> WFLOTYSKFUPZQB-OWOJBTEDSA-N
F/C=C\\F -> WFLOTYSKFUPZQB-UPHRSURJSA-N''',
                badge="§1.1 · CELL 09", accent=NAVY
            ),
            "CANONICAL KEY",
            "Deduplicate within RDKit using Canonical SMILES, and join across external databases using the 27-character layered InChIKey.",
            "库内部去重依靠 Canonical SMILES 把 CCO、OCC、C(O)C 全部归一；跨数据库（如把 AqSolDB 和 PubChem 拼接）则必须用 27 位分层 InChIKey（14-10-1）：前 14 位锁死分子骨架连接，中间 10 位区分顺反和手性立体构型，最后 1 位标明质子化状态。",
            4, total
        ),
        split_slide(
            "SMARTS Queries & Cleaning AqSolDB (9,482 → 8,436)",
            fig_05_smarts_hygiene(),
            code_panel(
                "05a · SMARTS Filter & Salt Removal",
                '''acid = Chem.MolFromSmarts("C(=O)[OH]")
mols_q = [("Aspirin",  "CC(=O)Oc1ccccc1C(=O)O"),
          ("Caffeine", "Cn1cnc2c1c(=O)n(C)c(=O)n2C")]
for nm, smi in mols_q:
    hit = Chem.MolFromSmiles(smi).HasSubstructMatch(acid)
    print(f"{nm:8s} -> {'MATCH' if hit else 'NO'}")

# AqSolDB cleaning: strip salts ('.') & None
df = df[~df["SMILES"].str.contains(r"\\.", na=False)]
mols = [Chem.MolFromSmiles(s) for s in df["SMILES"]]
clean = [m for m in mols if m is not None]
print(f"Valid single-component: {len(clean)}")''',
                '''Aspirin  -> MATCH
Caffeine -> NO
[RDKit] Explicit valence for atom # 5 N, 4
Valid single-component: 8436 (dropped 1044 salts + 2 invalid)''',
                badge="§1.2–1.3 · CELL 11–13", accent=CORAL
            ),
            "DATA HYGIENE",
            "Always filter multi-component '.' salts and None valence failures before featurization; use SMARTS for exact functional-group screening.",
            "SMARTS 是化学结构界的正则表达式：用 C(=O)[OH] 搜羧基，阿司匹林准确命中而只有酰胺羰基的咖啡因被排除。接着看 AqSolDB 清洗漏斗：先用含点号剔除 1,044 条多组分离子盐，再通过 RDKit 化合价校验拦截 2 条五价氮错误记录，最终留下 8,436 个干净单组分分子。",
            5, total
        ),
        section_divider_slide(
            2, "PART 02", "0D–2D Descriptors & MACCS Dictionary Keys",
            "Interpretable physicochemical summaries vs. fixed 166-bit fragment dictionaries",
            "217 RDKit Descriptors · MolWt / MolLogP / TPSA · MACCSkeys (166 bits) · Dictionary saturation",
            PARTS,
            "第二部分先看两类最经典、可解释性最强的基线表征：RDKit 内置的 217 个全局理化描述符，以及源自药物化学专家知识的 166 位 MACCS 结构字典指纹。",
            6, total
        ),
        split_slide(
            "Global 0D–2D Descriptors vs. 166-Bit MACCS Keys",
            fig_07_desc_maccs(),
            code_panel(
                "RDKit · Descriptors & MACCS Keys",
                '''from rdkit.Chem import Descriptors, MACCSkeys
from rdkit import DataStructs

mol = Chem.MolFromSmiles("CC(=O)Oc1ccccc1C(=O)O")
print("Total descriptors:", len(Descriptors._descList))
print(f"MW={Descriptors.MolWt(mol):.2f},"
      f" LogP={Descriptors.MolLogP(mol):.2f}")

# 166-bit MACCS dictionary keys
m_tet = Chem.MolFromSmiles("c1ccc2cc3cc4ccccc4cc3cc2c1")
s_pen = "c1ccc2cc3cc4cc5ccccc5cc4cc3cc2c1"
m_pen = Chem.MolFromSmiles(s_pen)
sim = DataStructs.TanimotoSimilarity(
    MACCSkeys.GenMACCSKeys(m_tet),
    MACCSkeys.GenMACCSKeys(m_pen))
print(f"MACCS Tanimoto(Tet, Pen) = {sim:.3f}")''',
                '''Total descriptors: 217
MW=180.16, LogP=1.31
MACCS Tanimoto(Tet, Pen) = 1.000''',
                badge="§2.1 · CONCEPT + API", accent=NAVY, font_size=11.5
            ),
            "BASELINE TRADE-OFF",
            "0D–2D descriptors offer physical clarity and MACCS captures 166 expert motifs, yet neither resolves repeating polymer or acene length.",
            "全局描述符（如分子量、MolLogP、极性表面积 TPSA）物理意义直观，但丢失了局部原子连接顺序且高度共线；MACCS 用 166 个固定 SMARTS 问题编码常见官能团，但一旦遇到重复共轭单元（如并四苯和并五苯），字典位全部点亮后就会饱和失效，相似度卡死在 1.000。",
            7, total
        ),
        section_divider_slide(
            3, "PART 03", "Morgan / ECFP Circular Fingerprints",
            "Hash-based local neighborhoods, binary blind spots & 4-way benchmark",
            "Radial expansion r = 0 -> 2 (ECFP4) · Bit collisions · Count Morgan · 4-way XGBoost",
            PARTS,
            "第三部分介绍不依赖固定专家字典的 Morgan / ECFP 环形指纹：如何按半径扫描局部化学环境、避免短指纹位碰撞、破解二值盲区，并通过四套表征 XGBoost 同台大考一决高下。",
            8, total
        ),
        split_slide(
            "Morgan (ECFP4) Mechanism: Radial Shells to 2048 Bits",
            fig_09_morgan_mechanism(),
            code_panel(
                "05a · RDKit MorganGenerator & Collisions",
                '''from rdkit.Chem import rdFingerprintGenerator

gen = rdFingerprintGenerator.GetMorganGenerator(
    radius=2, fpSize=2048
)
mol = Chem.MolFromSmiles("CC(=O)Oc1ccccc1C(=O)O")

fp_bit = gen.GetFingerprint(mol)       # binary 0/1
fp_cnt = gen.GetCountFingerprint(mol)  # integer counts
n_tot  = sum(fp_cnt.GetNonzeroElements().values())
print("On bits:", fp_bit.GetNumOnBits(),
      "| Total counts:", n_tot)''',
                '''On bits: 24 | Total counts: 35 | Shape: (2048,)
Imatinib (66 motifs):
  fpSize=64   -> 27 collisions (40.9%)
  fpSize=2048 ->  1 collision  ( 1.5%)''',
                badge="§2.1 · CELL 16", accent=NAVY
            ),
            "ECFP4 MECHANISM",
            "Morgan fingerprints hash r=0..2 atom environments into a 2048-d vector; on Imatinib, fpSize=64 causes 40.9% collisions vs. 1.5% at 2048.",
            "Morgan 指纹以每个重原子为圆心，从半径 0 向外扩展到半径 2（即直径 4 键的 ECFP4），把局部碎片哈希映射到固定 2048 维向量里。在伊马替尼（66 个独特子结构）的定量碰撞实验里，如果贪短把 fpSize 设为 64，碰撞多达 27 次（40.9%）；提升到 2048 维后碰撞骤降到仅 1 次（1.5%）。",
            9, total
        ),
        split_slide(
            "The Binary Tanimoto = 1.000 Blind Spot & Count Fix",
            fig_10_binary_vs_count(),
            code_panel(
                "05a · Binary vs. Count Morgan Check",
                '''from rdkit import DataStructs

m_tet = Chem.MolFromSmiles("c1ccc2cc3cc4ccccc4cc3cc2c1")
s_pen = "c1ccc2cc3cc4cc5ccccc5cc4cc3cc2c1"
m_pen = Chem.MolFromSmiles(s_pen)

gen = rdFingerprintGenerator.GetMorganGenerator(
    radius=2, fpSize=2048
)
sim_bin = DataStructs.TanimotoSimilarity(
    gen.GetFingerprint(m_tet), gen.GetFingerprint(m_pen))
sim_cnt = DataStructs.TanimotoSimilarity(
    gen.GetCountFingerprint(m_tet),
    gen.GetCountFingerprint(m_pen))
print(f"Binary={sim_bin:.3f} | Count={sim_cnt:.3f}")''',
                '''Binary Tanimoto = 1.000
Count  Tanimoto = 0.818
3T vs 4T: Binary = 1.000 | Count = 0.750''',
                badge="§2.2 · CELL 18", accent=CORAL, font_size=11.5
            ),
            "COUNT FINGERPRINTS",
            "Binary fingerprints collapse repeating acenes and oligomers (Tanimoto = 1.000); always prefer Count Morgan for property regression.",
            "在半径 r=2 的局部视野下，并四苯和并五苯的原子环境种类完全相同（都激活相同的 11 个位置），导致二值 Tanimoto 得出荒谬的 1.000，模型根本分不出四环和五环！改用 Count Morgan 记录片段出现次数（54 次 vs 66 次）后，相似度立刻回到合理的 0.818（3T 与 4T 寡聚噻吩也从 1.000 降至 0.750）。",
            10, total
        ),
        split_slide(
            "4-Way Benchmark: Descriptors vs. MACCS vs. Morgan",
            fig_11_four_way_bench(),
            code_panel(
                "05a · 4-Way XGBoost Benchmark (N = 2,000)",
                '''# Same 8:2 random split (SEED=42) on 2,000 clean mols
mats = [
    ("0D-2D Desc (17d)",     X_desc),
    ("MACCS (167d)",         X_maccs),
    ("Bit Morgan (2048d)",   X_bit),
    ("Count Morgan (2048d)", X_cnt),
]
for name, mat in mats:
    xgb = XGBRegressor(n_estimators=120, max_depth=6,
                       learning_rate=0.08, random_state=42)
    xgb.fit(mat[idx_tr], y_sub[idx_tr])
    pred = xgb.predict(mat[idx_te])
    rmse = root_mean_squared_error(y_sub[idx_te], pred)''',
                '''0D-2D Desc (17d)     | zeros 17.7% | RMSE=1.091 | R2=0.772
Count Morgan (2048d) | zeros 98.7% | RMSE=1.185 | R2=0.732
MACCS (167d)         | zeros 82.2% | RMSE=1.306 | R2=0.674
Bit Morgan (2048d)   | zeros 98.7% | RMSE=1.476 | R2=0.583''',
                badge="§2.3–2.4 · CELL 20–21", accent=NAVY, font_size=11.5
            ),
            "4-WAY BENCHMARK",
            "On N=2,000 AqSolDB, 17 dense 0D–2D descriptors (RMSE 1.091, R2=0.772) beat 2048-d Count Morgan (1.185), while Count crushes Bit Morgan (1.476).",
            "把四套分子表征放到同一套 2,000 样本、8:2 随机划分的 XGBoost 擂台上同台大考：17 维致密 0D-2D 理化描述符仅 17.7% 零元素，凭借明确的物理信息以 RMSE 1.091、R 方 0.772 夺冠；2048 维 Count Morgan 虽有 98.7% 稀疏度仍拿下 1.185；MACCS 字典为 1.306；而丢弃频次的 Bit Morgan 垫底（1.476，R 方仅 0.583）。",
            11, total
        ),
        section_divider_slide(
            4, "PART 04", "Bemis–Murcko Scaffolds & Chemical Splits",
            "Preventing homolog leakage across train/test splits and sampling chemical diversity",
            "MurckoScaffoldSmiles · Descending-Size Scaffold Split · Taylor–Butina clustering",
            PARTS,
            "第四部分聚焦数据集划分与化学空间采样：如果把带有不同侧链的同系物拆散到训练集和测试集，模型会靠背诵母核偷分。我们要用确定性的按骨架规模降序划分守住泛化评估防线。",
            12, total
        ),
        split_slide(
            "Bemis–Murcko Scaffolds: Stripping Side Chains to Cores",
            fig_12_murcko_cores(),
            code_panel(
                "05a · Extracting Bemis–Murcko Scaffolds",
                '''from rdkit.Chem.Scaffolds import MurckoScaffold

s_tips = ("CC(C)[Si](C#Cc1c2ccccc2cc2cc3ccccc3cc12)"
          "(C(C)C)C(C)C")
examples = [
    ("C8-BTBT",  "CCCCCCCCc1ccc2c(c1)sc1cc(CCCCCCCC)ccc12"),
    ("TIPS-Pen", s_tips),
    ("Aspirin",  "CC(=O)Oc1ccccc1C(=O)O"),
    ("Ethanol",  "CCO"),
]
for i, (nm, smi) in enumerate(examples):
    mol = Chem.MolFromSmiles(smi)
    sc = MurckoScaffold.MurckoScaffoldSmiles(mol=mol)
    print(f"{nm:8s} -> {sc or f'acyclic_{i}'}")''',
                '''C8-BTBT  -> c1ccc2c(c1)sc1ccccc12
TIPS-Pen -> c1ccc2cc3cc4ccccc4cc3cc2c1
Aspirin  -> c1ccccc1
Ethanol  -> acyclic_3''',
                badge="§3.1 · CELL 23", accent=NAVY, font_size=11.5
            ),
            "CORE EXTRACTION",
            "Bemis–Murcko pruning strips solubilizing side chains to reveal shared conjugated cores; acyclic molecules return '' and need a unique fallback.",
            "调用 MurckoScaffoldSmiles 时，算法会自动修剪掉外围所有增溶侧链和取代基（如 C8 烷基链、TIPS 硅乙炔基），只留下核心环系及连接桥键，从而把 C8-BTBT 和 Me-BTBT 归到同一个 BTBT 母核 ID 下。特别注意：无环小分子（在 2,000 个 AqSolDB 样本中有 503 个）会返回空字符串，分组前务必补上 acyclic_{i} 唯一回退。",
            13, total
        ),
        split_slide(
            "Random Split vs. Scaffold Split & Taylor–Butina Clustering",
            fig_13_scaffold_butina(),
            code_panel(
                "05a · Deterministic Scaffold Split vs. Random",
                '''# Group by Murcko scaffold & sort descending by size
sorted_groups = sorted(scaf_groups.values(),
                       key=len, reverse=True)
tr_s, te_s, cutoff = [], [], int(0.8 * len(mols_sub))
for grp in sorted_groups:
    tgt = tr_s if len(tr_s) + len(grp) <= cutoff else te_s
    tgt.extend(grp)

overlap = {scaf[i] for i in tr_s} & {scaf[i] for i in te_s}
assert len(overlap) == 0
# Count Morgan (2048d) + XGBoost: Random vs. Scaffold''',
                '''2,000 mols -> 1,114 unique scaffolds (503 acyclic)
Train = 1,600 (714 scaffolds) | Test = 400 (400 scaffolds, 0 overlap)
Random   Split Test RMSE = 1.185
Scaffold Split Test RMSE = 1.512  (+0.327 out-of-core gap!)
Taylor-Butina (N=600, cut=0.45): 468 clusters (85.0% singletons)''',
                badge="§3.1–3.3 · CELL 23–27", accent=CORAL, font_size=11.5
            ),
            "HONEST VALIDATION",
            "Deterministic MoleculeNet scaffold splitting reveals a +0.327 RMSE out-of-core gap (1.185 -> 1.512); Taylor–Butina picks diverse cluster centroids.",
            "按照 MoleculeNet 标准，把 1,114 个骨架按簇规模从大到小排序分配：前 1,600 个分子占 714 个大骨架进训练集，剩下 400 个小众骨架进测试集，交集严格为零！在 Count Morgan 上，随机划分误差虚低到 1.185，而真实跨骨架外推误差跳涨到 1.512（恶化 +0.327）。配合 Taylor-Butina 聚类（cutoff=0.45 在 600 分子上得 468 簇、85% 单分子），即可高性价比挑选实验代表。",
            14, total
        ),
        summary_slide(
            "Summary: Core Takeaways from Lecture 05a",
            [
                ("01 · IDENTIFIERS", "Clean & Deduplicate", ["Canonical SMILES in RDKit", "27-char InChIKey (14-10-1)", "Drop '.' salts & None mols"], NAVY),
                ("02 · BASELINES", "Descriptors & MACCS", ["217 physical descriptors", "166-bit MACCS SMARTS keys", "Saturates on repeat units"], CORAL),
                ("03 · FINGERPRINTS", "Count Morgan & Bench", ["Imatinib 40.9% -> 1.5% coll.", "Count fixes 3T/4T & acenes", "17d Desc 1.091 > Bit 1.476"], NAVY),
                ("04 · VALIDATION", "Scaffolds & Clustering", ["MurckoScaffoldSmiles()", "Deterministic Scaffold Split", "Taylor–Butina diversity"], CORAL),
            ],
            "NEXT LECTURE · 05b",
            "05b_feature_engineering_and_shap.ipynb — Physical Ratio Features, Leak-Free Pipeline Selection & Game-Theoretic SHAP",
            "PRACTICE",
            "Complete Exercises 05a-1 (InChIKey deduplication), 05a-2 (1T->6T fingerprint resolution), and 05a-3 (Taylor–Butina cutoff scan).",
            "本节我们打通了化学信息学数据入口的四大基石：标识符归一与清洗、描述符与 MACCS 基线对比、Count Morgan 破解重复单元盲区及四套表征大考、以及确定性 Murcko 骨架防泄漏划分。请完成随堂练习 05a-1、05a-2 与 05a-3，下一节 05b 我们将进入特征工程与博弈论 SHAP 可解释性。",
            15, total
        ),
    ]

    html_text = render_deck_html(
        "05a · Molecular Representations & RDKit — AI for Materials Science",
        "Slide Overview · 05a Molecular Representations & RDKit",
        slides
    )
    OUT_HTML.write_text(html_text, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({len(html_text):,} bytes, {total} slides)")


if __name__ == "__main__":
    main()
