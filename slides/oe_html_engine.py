#!/usr/bin/env python3
"""
Shared HTML Slide Engine strictly enforcing the Organic Electronics (`oe-course-slides`) visual design system:
- Font: 100% Arial Regular (font-weight: 400 !important everywhere, zero bold) + Consolas Regular for code
- Palette: Deep Navy (#1F4E79) + Muted Terracotta Coral (#B84A39) + Neutrals (#262626, #666666, #CBD5E1, #FFFFFF)
- Pure white (#FFFFFF) / transparent cards with crisp hairline borders
- Bilingual split: Concise academic English slide body + rich beginner-friendly Chinese speaker notes (press N)
"""
import html
import re
from typing import List, Tuple
from rdkit import Chem
from rdkit.Chem import AllChem
from rdkit.Chem.Draw import rdMolDraw2D

# ── Locked oe-course-slides Palette ──────────────────────────────────────────
NAVY       = "#1F4E79"
NAVY_MID   = "#5B84B1"
NAVY_TINT  = "#D6E4F0"
CORAL      = "#B84A39"
CORAL_MID  = "#D9887A"
CORAL_TINT = "#F8F1F0"
INK        = "#262626"
MUTED      = "#666666"
BORDER     = "#CBD5E1"
WHITE      = "#FFFFFF"


def rdkit_svg_group(smiles: str, tx: float, ty: float, w: int, h: int,
                    bond_len: float = 22, scale: float = 1.0,
                    stroke_color: str = INK) -> str:
    """Generate an ACS-1996 ChemDraw-style vector <g> via RDKit."""
    mol = Chem.MolFromSmiles(smiles)
    AllChem.Compute2DCoords(mol)
    drawer = rdMolDraw2D.MolDraw2DSVG(w, h)
    opts = drawer.drawOptions()
    opts.clearBackground = False
    opts.bondLineWidth = 1.9
    opts.fixedBondLength = bond_len
    opts.multipleBondOffset = 0.20
    opts.padding = 0.08
    opts.useBWAtomPalette()
    drawer.DrawMolecule(mol)
    drawer.FinishDrawing()
    svg = drawer.GetDrawingText()
    inner = re.sub(r"^.*?<svg[^>]*>", "", svg, flags=re.S)
    inner = re.sub(r"</svg>\s*$", "", inner)
    inner = re.sub(r"<rect[^>]*style='opacity:1\.0;fill:#FFFFFF[^>]*/>", "", inner)
    inner = inner.replace("#000000", stroke_color)
    inner = inner.replace("font-weight:bold", "font-weight:400")
    return f'<g transform="translate({tx},{ty}) scale({scale})">{inner}</g>'


# ── Minimal 2-Color Editorial Python Syntax Highlighter (Zero Bold) ──────────
KW_SET = {
    "def", "return", "if", "elif", "else", "for", "in", "while",
    "import", "from", "as", "and", "or", "not", "True", "False", "None",
}
BUILTIN_SET = {
    "print", "type", "len", "round", "max", "min", "sum", "sorted",
    "enumerate", "zip", "range", "list", "dict", "tuple", "str", "int", "float",
}
TOKEN_RE = re.compile(
    r'(?P<comment>#[^\n]*)'
    r'|(?P<string>f?"(?:\\.|[^"\\])*"|f?\'(?:\\.|[^\'\\])*\')'
    r'|(?P<number>\b\d+(?:\.\d+)?(?:e[+-]?\d+)?\b)'
    r'|(?P<ident>\b[A-Za-z_][A-Za-z0-9_]*\b)'
)


def highlight_py(code: str) -> str:
    out = []
    pos = 0
    for m in TOKEN_RE.finditer(code):
        if m.start() > pos:
            out.append(html.escape(code[pos:m.start()]))
        kind = m.lastgroup
        val = html.escape(m.group(0))
        if kind == "comment":
            out.append(f'<span class="tok-cm">{val}</span>')
        elif kind == "string":
            out.append(f'<span class="tok-st">{val}</span>')
        elif kind == "number":
            out.append(f'<span class="tok-num">{val}</span>')
        elif kind == "ident":
            raw = m.group(0)
            if raw in KW_SET:
                out.append(f'<span class="tok-kw">{val}</span>')
            elif raw in BUILTIN_SET:
                out.append(f'<span class="tok-bi">{val}</span>')
            else:
                out.append(val)
        pos = m.end()
    if pos < len(code):
        out.append(html.escape(code[pos:]))
    return "".join(out)


def code_panel(title: str, code: str, output: str = "", badge: str = "PYTHON",
               accent: str = NAVY, error_output: bool = False, font_size: float = 13.0) -> str:
    """Pure-white hairline-bordered code + output panel (oe-course-slides style)."""
    highlighted = highlight_py(code.strip("\n"))
    out_html = ""
    if output:
        out_cls = "code-out is-err" if error_output else "code-out"
        out_label = "TRACEBACK" if error_output else "OUTPUT"
        out_html = (
            f'<div class="{out_cls}">'
            f'<div class="code-out-label">{out_label}</div>'
            f'<pre>{html.escape(output.strip(chr(10)))}</pre>'
            f'</div>'
        )
    return (
        f'<div class="code-card">'
        f'  <div class="code-head">'
        f'    <span class="code-title" style="color:{accent};">{html.escape(title)}</span>'
        f'    <span class="code-badge" style="color:{accent}; border-color:{accent};">{html.escape(badge)}</span>'
        f'  </div>'
        f'  <pre class="code-body" style="font-size:{font_size}px;"><code>{highlighted}</code></pre>'
        f'  {out_html}'
        f'</div>'
    )


def svg_wrap(body: str, vb: str = "0 0 720 468", defs_extra: str = "") -> str:
    return f'''<svg class="fig-svg" viewBox="{vb}" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <filter id="sh" x="-5%" y="-5%" width="110%" height="115%">
      <feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#1F4E79" flood-opacity="0.04"/>
    </filter>
    <marker id="aNavy" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M0 1L10 5L0 9z" fill="{NAVY}"/>
    </marker>
    <marker id="aCoral" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M0 1L10 5L0 9z" fill="{CORAL}"/>
    </marker>
    <marker id="aSlate" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M0 1L10 5L0 9z" fill="{MUTED}"/>
    </marker>
    <linearGradient id="gNavy" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{NAVY}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{NAVY}" stop-opacity="0.02"/>
    </linearGradient>
    <linearGradient id="gCoral" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{CORAL}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{CORAL}" stop-opacity="0.02"/>
    </linearGradient>
    {defs_extra}
  </defs>
  {body}
</svg>'''


def svg_card(x, y, w, h, title=None, subtitle=None, accent=NAVY, border=BORDER) -> str:
    parts = [f'<g filter="url(#sh)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{WHITE}" stroke="{border}" stroke-width="1.2"/></g>']
    if title:
        cx = x + w / 2.0
        if subtitle:
            parts.append(f'<text x="{cx:.1f}" y="{y+25}" text-anchor="middle" font-size="14" fill="{accent}">{html.escape(title)}</text>')
            parts.append(f'<text x="{cx:.1f}" y="{y+43}" text-anchor="middle" font-size="11.5" fill="{MUTED}">{html.escape(subtitle)}</text>')
            parts.append(f'<line x1="{x+16}" y1="{y+54}" x2="{x+w-16}" y2="{y+54}" stroke="{accent}" stroke-width="1" opacity="0.38"/>')
        else:
            parts.append(f'<text x="{cx:.1f}" y="{y+28}" text-anchor="middle" font-size="14" fill="{accent}">{html.escape(title)}</text>')
            parts.append(f'<line x1="{x+16}" y1="{y+40}" x2="{x+w-16}" y2="{y+40}" stroke="{accent}" stroke-width="1" opacity="0.38"/>')
    return "\n".join(parts)


def cover_slide(kicker: str, title: str, subtitle: str, notebook_line: str,
                notes_cn: str, total: int,
                source_line: str = "Laboratory of Organic Electronics (LOE) · Linköping University") -> str:
    return f'''
    <section class="slide slide-cover" data-title="{html.escape(title)}" data-notes="{html.escape(notes_cn)}">
      <div class="top-bar" style="background:{NAVY};"></div>
      <div class="cover-inner">
        <div class="cover-kicker">{html.escape(kicker)}</div>
        <h1 class="cover-title">{html.escape(title)}</h1>
        <p class="cover-sub">{html.escape(subtitle)}</p>
        <div class="cover-rule"></div>
        <p class="cover-meta">{html.escape(notebook_line)}</p>
        <p class="cover-source">{html.escape(source_line)}</p>
      </div>
      <div class="cover-logos">
        <img src="./figs/liu_logo.png" alt="Linköping University" class="logo-liu" />
        <img src="./figs/loe_logo.png" alt="Laboratory of Organic Electronics" class="logo-loe" />
      </div>
      <div class="slide-num">1 / {total}</div>
    </section>'''


def roadmap_slide(title: str, cards: List[Tuple[str, str, List[str], str]],
                  tk_label: str, tk_text: str, notes_cn: str, num: int, total: int) -> str:
    cards_html = []
    for idx, (tag, heading, bullets, col) in enumerate(cards, 1):
        lis = "".join(f"<li>{html.escape(item)}</li>" for item in bullets)
        cards_html.append(f'''
        <div class="grid-card" data-step="{idx}">
          <div class="card-tag">{html.escape(tag)}</div>
          <div class="card-heading" style="color:{col};">{html.escape(heading)}</div>
          <div class="card-rule"></div>
          <ul class="card-list">{lis}</ul>
        </div>''')
    return f'''
    <section class="slide slide-content has-steps" data-title="{html.escape(title)}" data-notes="{html.escape(notes_cn)}">
      <h2 class="slide-title">{html.escape(title)}</h2>
      <div class="grid-4">{"".join(cards_html)}</div>
      <div class="takeaway" data-step="5">
        <div class="takeaway-rule"></div>
        <div class="takeaway-text"><span class="tk-label">{html.escape(tk_label)} · </span>{html.escape(tk_text)}</div>
      </div>
      <div class="slide-num">{num} / {total}</div>
    </section>'''


def section_divider_slide(part_idx: int, part_tag: str, title: str, subtitle: str,
                          desc: str, parts: List[Tuple[int, str]],
                          notes_cn: str, num: int, total: int) -> str:
    accent = NAVY if part_idx % 2 == 1 else CORAL
    steps_html = []
    for idx, label in parts:
        active = (idx == part_idx)
        cls = "div-step is-active" if active else "div-step"
        style = f'style="border-color:{accent}; color:{accent};"' if active else ""
        steps_html.append(f'<div class="{cls}" {style}>{html.escape(label)}</div>')
    return f'''
    <section class="slide slide-divider" data-title="{html.escape(part_tag + ' · ' + title)}" data-notes="{html.escape(notes_cn)}">
      <div class="top-bar" style="background:{accent};"></div>
      <div class="div-body">
        <div class="part-pill" style="color:{accent}; border-color:{accent};">{html.escape(part_tag)}</div>
        <h1 class="div-title">{html.escape(title)}</h1>
        <div class="div-rule" style="background:{accent};"></div>
        <p class="div-sub">{html.escape(subtitle)}</p>
        <p class="div-desc">{html.escape(desc)}</p>
      </div>
      <div class="div-progress">{"".join(steps_html)}</div>
      <div class="slide-num">{num} / {total}</div>
    </section>'''


def split_slide(title: str, svg_html: str, code_html: str,
                tk_label: str, tk_text: str, notes_cn: str, num: int, total: int) -> str:
    return f'''
    <section class="slide slide-content has-steps" data-title="{html.escape(title)}" data-notes="{html.escape(notes_cn)}">
      <h2 class="slide-title">{html.escape(title)}</h2>
      <div class="split-stage">
        <div class="stage-fig">{svg_html}</div>
        <div class="stage-code">{code_html}</div>
      </div>
      <div class="takeaway" data-step="1">
        <div class="takeaway-rule"></div>
        <div class="takeaway-text"><span class="tk-label">{html.escape(tk_label)} · </span>{html.escape(tk_text)}</div>
      </div>
      <div class="slide-num">{num} / {total}</div>
    </section>'''


def summary_slide(title: str, cards: List[Tuple[str, str, List[str], str]],
                  next_tag: str, next_text: str,
                  tk_label: str, tk_text: str, notes_cn: str, num: int, total: int) -> str:
    sc_html = []
    for idx, (tag, hd, bullets, col) in enumerate(cards, 1):
        lis = "".join(f"<li>{html.escape(item)}</li>" for item in bullets)
        sc_html.append(f'''
        <div class="grid-card sum-card" data-step="{idx}">
          <div class="card-tag">{html.escape(tag)}</div>
          <div class="card-heading" style="color:{col};">{html.escape(hd)}</div>
          <div class="card-rule"></div>
          <ul class="card-list">{lis}</ul>
        </div>''')
    return f'''
    <section class="slide slide-content has-steps" data-title="{html.escape(title)}" data-notes="{html.escape(notes_cn)}">
      <h2 class="slide-title">{html.escape(title)}</h2>
      <div class="grid-4 sum-grid">{"".join(sc_html)}</div>
      <div class="next-bar" data-step="5">
        <span class="next-tag">{html.escape(next_tag)}</span>
        <span class="next-text">{html.escape(next_text)}</span>
      </div>
      <div class="takeaway" data-step="5">
        <div class="takeaway-rule"></div>
        <div class="takeaway-text"><span class="tk-label">{html.escape(tk_label)} · </span>{html.escape(tk_text)}</div>
      </div>
      <div class="slide-num">{num} / {total}</div>
    </section>'''


def render_deck_html(page_title: str, overview_title: str, slides_list: List[str]) -> str:
    total = len(slides_list)
    slides_html = "\n".join(slides_list)
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html.escape(page_title)}</title>
  <style>
    :root {{
      --navy: {NAVY};
      --navy-mid: {NAVY_MID};
      --navy-tint: {NAVY_TINT};
      --coral: {CORAL};
      --coral-mid: {CORAL_MID};
      --coral-tint: {CORAL_TINT};
      --ink: {INK};
      --muted: {MUTED};
      --border: {BORDER};
      --white: {WHITE};
      --stage-bg: #F3F5F8;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; font-weight: 400 !important; }}
    html, body {{
      width: 100%; height: 100%;
      background: var(--stage-bg); color: var(--ink);
      font-family: 'Arial', sans-serif;
      overflow: hidden; -webkit-font-smoothing: antialiased;
    }}
    .deck-viewport {{
      position: fixed; inset: 0;
      display: flex; align-items: center; justify-content: center;
      padding: 16px 16px 52px 16px;
    }}
    .deck-stage {{
      position: relative; width: 1280px; height: 720px;
      background: var(--white);
      box-shadow: 0 12px 36px rgba(31, 78, 121, 0.09), 0 0 0 1px rgba(203, 213, 225, 0.85);
      transform-origin: center center; overflow: hidden;
    }}
    .slide {{
      position: absolute; inset: 0; width: 1280px; height: 720px;
      background: var(--white); opacity: 0; pointer-events: none;
      display: flex; flex-direction: column;
    }}
    body.transitions-ready .slide {{ transition: opacity 0.35s ease; }}
    .slide.is-active {{ opacity: 1; pointer-events: auto; z-index: 2; }}
    .top-bar {{ width: 100%; height: 8px; flex-shrink: 0; }}
    .slide-num {{
      position: absolute; right: 36px; bottom: 18px;
      font-size: 13px; color: var(--muted); letter-spacing: 0.02em;
    }}
    .slide-cover {{ justify-content: space-between; }}
    .cover-inner {{
      flex: 1; display: flex; flex-direction: column;
      align-items: center; justify-content: center; padding: 0 80px; text-align: center;
    }}
    .cover-kicker {{ font-size: 16px; letter-spacing: 0.14em; color: var(--navy); margin-bottom: 34px; }}
    .cover-title {{ font-size: 48px; color: #000000; letter-spacing: -0.01em; margin-bottom: 18px; }}
    .cover-sub {{ font-size: 23px; color: var(--ink); margin-bottom: 36px; }}
    .cover-rule {{ width: 360px; height: 1.5px; background: var(--border); margin-bottom: 30px; }}
    .cover-meta {{ font-size: 17px; color: var(--ink); margin-bottom: 10px; font-family: 'Consolas', 'Courier New', monospace; }}
    .cover-source {{ font-size: 15px; color: var(--muted); }}
    .cover-logos {{ display: flex; align-items: center; justify-content: center; gap: 44px; padding-bottom: 32px; }}
    .logo-liu {{ height: 32px; opacity: 0.9; }}
    .logo-loe {{ height: 34px; opacity: 0.9; }}
    .slide-divider {{ justify-content: space-between; }}
    .div-body {{
      flex: 1; display: flex; flex-direction: column;
      align-items: center; justify-content: center; text-align: center; padding: 0 96px;
    }}
    .part-pill {{
      display: inline-block; padding: 6px 22px; border-radius: 999px;
      border: 1.4px solid var(--navy); font-size: 14px; letter-spacing: 0.12em;
      background: var(--white); margin-bottom: 28px;
    }}
    .div-title {{ font-size: 40px; color: #000000; margin-bottom: 18px; }}
    .div-rule {{ width: 84px; height: 2px; margin-bottom: 22px; }}
    .div-sub {{ font-size: 21px; color: var(--ink); margin-bottom: 14px; }}
    .div-desc {{ font-size: 15px; color: var(--muted); }}
    .div-progress {{
      display: grid; grid-template-columns: repeat(4, 1fr);
      gap: 16px; padding: 0 56px 52px 56px;
    }}
    .div-step {{
      text-align: center; padding: 11px 12px; border: 1px solid var(--border);
      border-radius: 8px; background: var(--white); font-size: 13.5px; color: var(--muted);
    }}
    .div-step.is-active {{ border-width: 1.5px; }}
    .slide-content {{ padding: 28px 46px 24px 46px; }}
    .slide-title {{
      text-align: center; font-size: 28px; color: #000000;
      line-height: 1.2; margin-bottom: 18px; flex-shrink: 0;
    }}
    .split-stage {{
      flex: 1; display: grid; grid-template-columns: 720px 1fr;
      gap: 20px; align-items: center; min-height: 0;
    }}
    .stage-fig {{ width: 720px; height: 468px; display: flex; align-items: center; justify-content: center; }}
    .fig-svg {{ width: 100%; height: 100%; display: block; }}
    .fig-svg text {{ font-family: 'Arial', sans-serif; font-weight: 400; }}
    .stage-code {{ height: 468px; display: flex; flex-direction: column; justify-content: center; }}
    .code-card {{
      background: var(--white); border: 1.2px solid var(--border); border-radius: 10px;
      overflow: hidden; box-shadow: 0 2px 10px rgba(31, 78, 121, 0.035);
      display: flex; flex-direction: column;
    }}
    .code-head {{
      display: flex; align-items: center; justify-content: space-between;
      padding: 12px 16px; border-bottom: 1px solid var(--border); background: var(--white);
    }}
    .code-title {{ font-size: 14px; letter-spacing: 0.01em; }}
    .code-badge {{
      font-size: 10.5px; letter-spacing: 0.08em; padding: 2px 8px;
      border-radius: 4px; border: 1px solid var(--navy); background: var(--white);
    }}
    .code-body {{
      padding: 13px 15px; font-family: 'Consolas', 'Courier New', monospace;
      font-size: 13px; line-height: 1.54; color: var(--ink);
      background: var(--white); white-space: pre; overflow-x: auto;
    }}
    .tok-kw  {{ color: var(--navy); }}
    .tok-bi  {{ color: var(--navy-mid); }}
    .tok-st  {{ color: var(--coral); }}
    .tok-num {{ color: var(--coral); }}
    .tok-cm  {{ color: #7A8699; }}
    .code-out {{ border-top: 1px dashed var(--border); padding: 10px 15px 12px 15px; background: var(--white); }}
    .code-out-label {{ font-size: 10px; letter-spacing: 0.1em; color: var(--muted); margin-bottom: 5px; }}
    .code-out pre {{
      font-family: 'Consolas', 'Courier New', monospace; font-size: 12.2px;
      line-height: 1.45; color: var(--navy); white-space: pre-wrap;
    }}
    .code-out.is-err .code-out-label, .code-out.is-err pre {{ color: var(--coral); }}
    .grid-4 {{
      flex: 1; display: grid; grid-template-columns: repeat(4, 1fr);
      gap: 20px; align-items: stretch; padding: 16px 0 18px 0;
    }}
    .sum-grid {{ padding: 8px 0 14px 0; }}
    .grid-card {{
      background: var(--white); border: 1.2px solid var(--border);
      border-radius: 11px; padding: 24px 22px; display: flex; flex-direction: column;
    }}
    .sum-card {{ padding: 20px 20px; }}
    .card-tag {{ font-size: 11.5px; letter-spacing: 0.08em; color: var(--muted); margin-bottom: 10px; }}
    .card-heading {{ font-size: 20px; margin-bottom: 14px; }}
    .card-rule {{ height: 1px; background: var(--border); margin-bottom: 16px; }}
    .card-list {{
      list-style: none; display: flex; flex-direction: column; gap: 13px;
      font-size: 14.5px; color: var(--ink); line-height: 1.42;
    }}
    .card-list li::before {{ content: "· "; color: var(--muted); }}
    .next-bar {{
      display: flex; align-items: center; justify-content: center; gap: 16px;
      padding: 13px 22px; border: 1.2px solid var(--navy); border-radius: 9px;
      background: var(--white); margin-bottom: 14px;
    }}
    .next-tag {{ font-size: 13px; letter-spacing: 0.08em; color: var(--navy); }}
    .next-text {{ font-size: 15px; color: var(--ink); }}
    .takeaway {{ flex-shrink: 0; padding-top: 10px; padding-bottom: 14px; }}
    .takeaway-rule {{ height: 1px; background: var(--border); margin-bottom: 11px; }}
    .takeaway-text {{ font-size: 15.5px; color: #000000; line-height: 1.4; padding-right: 68px; }}
    .tk-label {{ font-size: 13.5px; letter-spacing: 0.06em; color: var(--navy); }}
    [data-step] {{ transition: opacity 0.32s ease, transform 0.32s ease; }}
    [data-step].is-hidden {{ opacity: 0; transform: translateY(6px); pointer-events: none; }}
    .controls {{
      position: fixed; left: 50%; bottom: 10px; transform: translateX(-50%);
      display: flex; align-items: center; gap: 10px; background: var(--white);
      border: 1px solid var(--border); border-radius: 999px; padding: 5px 14px;
      box-shadow: 0 4px 16px rgba(31, 78, 121, 0.08); z-index: 20; font-size: 12.5px; color: var(--muted);
    }}
    .controls button {{
      background: var(--white); border: 1px solid var(--border); color: var(--ink);
      border-radius: 999px; padding: 3px 11px; font-family: 'Arial', sans-serif;
      font-size: 12px; cursor: pointer;
    }}
    .controls button:hover {{ border-color: var(--navy); color: var(--navy); }}
    .controls button.is-on {{ border-color: var(--navy); color: var(--navy); background: var(--navy-tint); }}
    .prog-track {{ width: 110px; height: 4px; background: #E2E8F0; border-radius: 999px; overflow: hidden; }}
    .prog-fill {{ height: 100%; background: var(--navy); width: 0%; transition: width 0.25s ease; }}
    .notes-drawer {{
      position: fixed; left: 50%; bottom: 54px; transform: translateX(-50%);
      width: min(920px, 92vw); background: var(--white); border: 1.2px solid var(--navy);
      border-radius: 10px; padding: 16px 22px; box-shadow: 0 12px 32px rgba(31, 78, 121, 0.14);
      z-index: 25; display: none;
    }}
    .notes-drawer.is-open {{ display: block; }}
    .notes-head {{
      display: flex; justify-content: space-between; align-items: center;
      margin-bottom: 8px; padding-bottom: 6px; border-bottom: 1px solid var(--border);
      font-size: 12px; color: var(--navy); letter-spacing: 0.06em;
    }}
    .notes-body {{
      font-family: 'Microsoft YaHei', 'PingFang SC', 'Arial', sans-serif;
      font-size: 14.5px; line-height: 1.68; color: var(--ink);
    }}
    .grid-modal {{
      position: fixed; inset: 0; background: rgba(243, 245, 248, 0.96);
      z-index: 30; display: none; padding: 32px 48px; overflow-y: auto;
    }}
    .grid-modal.is-open {{ display: block; }}
    .grid-modal-head {{
      display: flex; justify-content: space-between; align-items: center;
      margin-bottom: 20px; font-size: 18px; color: var(--navy);
    }}
    .thumb-list {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 14px; }}
    .thumb-item {{ background: var(--white); border: 1px solid var(--border); border-radius: 8px; padding: 14px 16px; cursor: pointer; }}
    .thumb-item:hover, .thumb-item.is-cur {{ border-color: var(--navy); }}
    .thumb-num {{ font-size: 11px; color: var(--muted); margin-bottom: 4px; }}
    .thumb-title {{ font-size: 14px; color: var(--ink); }}
    @media print {{
      body {{ background: #fff; overflow: visible; }}
      .controls, .notes-drawer, .grid-modal {{ display: none !important; }}
      .deck-viewport {{ position: static; padding: 0; display: block; }}
      .deck-stage {{ width: auto; height: auto; transform: none !important; box-shadow: none; }}
      .slide {{ position: relative; opacity: 1 !important; page-break-after: always; }}
      [data-step].is-hidden {{ opacity: 1 !important; transform: none !important; }}
    }}
  </style>
</head>
<body>
  <div class="deck-viewport">
    <div class="deck-stage" id="stage">
      {slides_html}
    </div>
  </div>
  <div class="notes-drawer" id="notesDrawer">
    <div class="notes-head">
      <span id="notesTitle">SPEAKER NOTES (中文讲稿)</span>
      <span style="cursor:pointer;" onclick="toggleNotes()">ESC / N 关闭</span>
    </div>
    <div class="notes-body" id="notesBody"></div>
  </div>
  <div class="grid-modal" id="gridModal">
    <div class="grid-modal-head">
      <span>{html.escape(overview_title)}</span>
      <button onclick="toggleGrid()" style="padding:5px 14px;border:1px solid var(--border);border-radius:6px;background:#fff;cursor:pointer;">Close (G)</button>
    </div>
    <div class="thumb-list" id="thumbList"></div>
  </div>
  <div class="controls">
    <button onclick="prev()">← Prev</button>
    <span id="counter">1 / {total}</span>
    <div class="prog-track"><div class="prog-fill" id="progFill"></div></div>
    <button onclick="next()">Next →</button>
    <button id="btnNotes" onclick="toggleNotes()">Notes (N)</button>
    <button onclick="toggleGrid()">Grid (G)</button>
    <button onclick="revealAllCurrent()">Show All</button>
  </div>
  <script>
    const slides = Array.from(document.querySelectorAll('.slide'));
    const stage = document.getElementById('stage');
    const counter = document.getElementById('counter');
    const progFill = document.getElementById('progFill');
    const notesDrawer = document.getElementById('notesDrawer');
    const notesBody = document.getElementById('notesBody');
    const notesTitle = document.getElementById('notesTitle');
    const btnNotes = document.getElementById('btnNotes');
    const gridModal = document.getElementById('gridModal');
    const thumbList = document.getElementById('thumbList');
    let cur = 0, step = 0;
    const params = new URLSearchParams(location.search);
    const showAllMode = params.get('all') === '1';
    function scaleStage() {{
      const s = Math.min((window.innerWidth - 32) / 1280, (window.innerHeight - 68) / 720, 1.35);
      stage.style.transform = `scale(${{s}})`;
    }}
    window.addEventListener('resize', scaleStage);
    scaleStage();
    function getMaxStep(slide) {{
      return Array.from(slide.querySelectorAll('[data-step]')).reduce((m, el) => Math.max(m, parseInt(el.dataset.step || '0', 10)), 0);
    }}
    function applySteps(slide, s) {{
      slide.querySelectorAll('[data-step]').forEach(el => {{
        const req = parseInt(el.dataset.step || '0', 10);
        el.classList.toggle('is-hidden', !showAllMode && req > s);
      }});
    }}
    function go(idx, revealAll = false) {{
      cur = Math.max(0, Math.min(slides.length - 1, idx));
      slides.forEach((sl, i) => sl.classList.toggle('is-active', i === cur));
      const maxS = getMaxStep(slides[cur]);
      step = (revealAll || showAllMode) ? maxS : 0;
      applySteps(slides[cur], step);
      counter.textContent = `${{cur + 1}} / ${{slides.length}}`;
      progFill.style.width = `${{((cur + 1) / slides.length) * 100}}%`;
      notesTitle.textContent = `SPEAKER NOTES · Slide ${{cur + 1}} — ${{slides[cur].dataset.title || ''}}`;
      notesBody.textContent = slides[cur].dataset.notes || '';
      location.hash = `#${{cur + 1}}`;
      renderGrid();
    }}
    function next() {{
      if (step < getMaxStep(slides[cur])) {{ step++; applySteps(slides[cur], step); }}
      else if (cur < slides.length - 1) go(cur + 1, false);
    }}
    function prev() {{
      if (step > 0) {{ step--; applySteps(slides[cur], step); }}
      else if (cur > 0) go(cur - 1, true);
    }}
    function revealAllCurrent() {{ step = getMaxStep(slides[cur]); applySteps(slides[cur], step); }}
    function toggleNotes() {{
      notesDrawer.classList.toggle('is-open');
      btnNotes.classList.toggle('is-on', notesDrawer.classList.contains('is-open'));
    }}
    function renderGrid() {{
      thumbList.innerHTML = slides.map((sl, i) => `
        <div class="thumb-item ${{i === cur ? 'is-cur' : ''}}" onclick="go(${{i}}, true); toggleGrid();">
          <div class="thumb-num">SLIDE ${{String(i + 1).padStart(2, '0')}}</div>
          <div class="thumb-title">${{sl.dataset.title || ''}}</div>
        </div>`).join('');
    }}
    function toggleGrid() {{ gridModal.classList.toggle('is-open'); }}
    document.addEventListener('keydown', e => {{
      if (e.key === 'ArrowRight' || e.key === ' ' || e.key === 'PageDown') {{ e.preventDefault(); next(); }}
      else if (e.key === 'ArrowLeft' || e.key === 'PageUp') {{ e.preventDefault(); prev(); }}
      else if (e.key === 'n' || e.key === 'N') toggleNotes();
      else if (e.key === 'g' || e.key === 'G') toggleGrid();
      else if (e.key === 'Escape') {{
        notesDrawer.classList.remove('is-open'); btnNotes.classList.remove('is-on'); gridModal.classList.remove('is-open');
      }}
    }});
    const q = parseInt(params.get('slide') || '', 10);
    const h = parseInt(location.hash.replace('#', ''), 10);
    go(!isNaN(q) ? q - 1 : (!isNaN(h) ? h - 1 : 0), showAllMode);
    if (!showAllMode) requestAnimationFrame(() => document.body.classList.add('transitions-ready'));
  </script>
</body>
</html>'''
