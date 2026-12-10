"""Render all 18 ACU PharmaceutX Hub brand identity concepts (6 Pathways x 3 Themes),
export reusable templates & design tokens, write BRAND_TRANSFORMATION_STRATEGY.md,
and build the interactive Agency Comparison Board (comparison_board.html).
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

from jinja2 import Environment
from playwright.sync_api import sync_playwright

from brand_templates_p1_p3 import TEMPLATES_P1_P3
from brand_templates_p4_p6 import TEMPLATES_P4_P6
from brand_tokens import (
    BRAND_SYSTEM_DIR,
    MASTER_BRAND_DNA,
    PATHWAYS,
    PHOTOS_DIR,
    PREVIEWS_DIR,
    TEMPLATES_DIR,
    load_all_media_uris,
    load_font_face_css,
)
from config import cairo_now, get_logger

logger = get_logger("brand_system_builder")

ALL_TEMPLATES: dict[str, str] = {**TEMPLATES_P1_P3, **TEMPLATES_P4_P6}

COMPARISON_BOARD_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ACU PharmaceutX Hub — Brand Identity Transformation Pitch Board (6 Pathways &times; 3 Themes)</title>
<style>
  {{ font_css | safe }}
  * { box-sizing: border-box; margin: 0; padding: 0; }
  :root {
    --emerald: #0B3D2E;
    --pine: #07261D;
    --paper: #F4F3EE;
    --card: #FFFFFF;
    --ink: #111614;
    --muted: #4E5F59;
    --lime: #C8F542;
    --gold: #C59B43;
    --border: #DCE2DF;
  }
  body {
    font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
    background: var(--paper);
    color: var(--ink);
    line-height: 1.5;
  }
  header.hero {
    background: var(--pine);
    color: #FFFFFF;
    border-bottom: 4px solid var(--lime);
    padding: 36px 40px 30px;
  }
  .hero-wrap {
    max-width: 1480px;
    margin: 0 auto;
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    gap: 28px;
    flex-wrap: wrap;
  }
  .hero-kicker {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    font-weight: 700;
    color: var(--lime);
    letter-spacing: 0.14em;
    text-transform: uppercase;
  }
  .hero h1 {
    margin-top: 8px;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 38px;
    font-weight: 800;
    letter-spacing: -0.03em;
    line-height: 1.06;
  }
  .hero p {
    margin-top: 8px;
    font-size: 15px;
    color: rgba(255, 255, 255, 0.8);
    max-width: 780px;
  }
  .dna-swatches {
    display: flex;
    gap: 8px;
    align-items: center;
    flex-wrap: wrap;
  }
  .sw-chip {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    background: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.18);
    padding: 6px 11px;
    border-radius: 999px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    color: #FFFFFF;
  }
  .sw-dot {
    width: 13px;
    height: 13px;
    border-radius: 50%;
    border: 1px solid rgba(255, 255, 255, 0.45);
  }
  .nav-bar {
    position: sticky;
    top: 0;
    z-index: 40;
    background: rgba(244, 243, 238, 0.94);
    backdrop-filter: blur(12px);
    border-bottom: 1px solid var(--border);
    padding: 14px 40px;
  }
  .nav-inner {
    max-width: 1480px;
    margin: 0 auto;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
    flex-wrap: wrap;
  }
  .tabs { display: flex; gap: 8px; flex-wrap: wrap; }
  .tab-btn {
    border: 1.5px solid #C8D2CE;
    background: #FFFFFF;
    color: var(--ink);
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 13px;
    font-weight: 700;
    padding: 8px 14px;
    border-radius: 999px;
    cursor: pointer;
    transition: all 0.15s ease;
  }
  .tab-btn.active {
    background: var(--emerald);
    color: #FFFFFF;
    border-color: var(--emerald);
  }
  .tab-btn.rec-btn {
    border-color: var(--emerald);
    background: #E8F5EE;
    color: var(--emerald);
  }
  .tab-btn.rec-btn.active {
    background: var(--lime);
    color: var(--emerald);
    border-color: var(--emerald);
  }
  main {
    max-width: 1480px;
    margin: 28px auto 72px;
    padding: 0 40px;
    display: flex;
    flex-direction: column;
    gap: 44px;
  }
  .pathway-block {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 20px;
    overflow: hidden;
    box-shadow: 0 10px 30px rgba(11, 61, 46, 0.05);
  }
  .pathway-head {
    background: #FAF9F5;
    border-bottom: 1px solid var(--border);
    padding: 24px 28px;
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 24px;
    flex-wrap: wrap;
  }
  .pw-code {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    font-weight: 700;
    color: var(--emerald);
    background: #E5F3EC;
    padding: 4px 11px;
    border-radius: 6px;
    display: inline-block;
  }
  .pathway-head h2 {
    margin-top: 8px;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 28px;
    font-weight: 800;
    color: var(--emerald);
    letter-spacing: -0.02em;
  }
  .pw-meta {
    margin-top: 6px;
    font-size: 14px;
    color: var(--muted);
    max-width: 920px;
  }
  .rec-callout {
    background: #F4F9F6;
    border: 1px solid #C5DFD1;
    border-left: 4px solid var(--emerald);
    border-radius: 10px;
    padding: 12px 16px;
    max-width: 440px;
    font-size: 13px;
    color: #20312B;
  }
  .rec-callout strong { color: var(--emerald); }
  .themes-row {
    padding: 26px 28px 30px;
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 24px;
  }
  @media (max-width: 1120px) { .themes-row { grid-template-columns: 1fr; } }
  .theme-card {
    border: 1.5px solid var(--border);
    border-radius: 16px;
    overflow: hidden;
    background: #FFFFFF;
    display: flex;
    flex-direction: column;
    transition: transform 0.15s ease, box-shadow 0.15s ease;
  }
  .theme-card.recommended {
    border: 2px solid var(--emerald);
    box-shadow: 0 12px 28px rgba(11, 61, 46, 0.12);
  }
  .theme-img-wrap {
    background: #EAECEB;
    cursor: zoom-in;
    position: relative;
  }
  .theme-img-wrap img {
    width: 100%;
    height: auto;
    display: block;
  }
  .rec-ribbon {
    position: absolute;
    top: 12px;
    left: 12px;
    background: var(--lime);
    color: var(--emerald);
    border: 1.5px solid var(--emerald);
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    font-weight: 700;
    padding: 5px 10px;
    border-radius: 999px;
    box-shadow: 0 6px 14px rgba(0, 0, 0, 0.16);
  }
  .theme-info {
    padding: 18px 20px 20px;
    display: flex;
    flex-direction: column;
    gap: 10px;
    flex: 1;
  }
  .t-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
  }
  .t-code {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    font-weight: 700;
    color: var(--emerald);
  }
  .sw-mini-row { display: flex; gap: 5px; }
  .sw-mini { width: 16px; height: 16px; border-radius: 4px; border: 1px solid rgba(0, 0, 0, 0.18); }
  .theme-info h3 {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 19px;
    font-weight: 800;
    color: var(--ink);
    line-height: 1.2;
  }
  .theme-info p { font-size: 13.5px; color: var(--muted); line-height: 1.48; }
  .spec-mini {
    margin-top: auto;
    padding-top: 10px;
    border-top: 1px solid #EDF0EE;
    font-size: 12px;
    color: #364943;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }
  .spec-mini strong { color: var(--emerald); }

  /* Unified Recommended Feed Simulation */
  .feed-sim {
    display: none;
    background: #FFFFFF;
    border: 1.5px solid var(--emerald);
    border-radius: 20px;
    padding: 28px;
  }
  .feed-sim.active { display: block; }
  .feed-sim h2 {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 26px;
    color: var(--emerald);
  }
  .feed-sim p { font-size: 14.5px; color: var(--muted); margin-top: 6px; margin-bottom: 22px; }
  .feed-grid-6 {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 18px;
  }
  @media (max-width: 960px) { .feed-grid-6 { grid-template-columns: 1fr; } }
  .feed-tile {
    border: 1px solid var(--border);
    border-radius: 12px;
    overflow: hidden;
    background: #FAF9F5;
  }
  .feed-tile img { width: 100%; height: auto; display: block; cursor: zoom-in; }
  .feed-tile .cap {
    padding: 10px 14px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 11.5px;
    font-weight: 700;
    color: var(--emerald);
    display: flex;
    justify-content: space-between;
  }

  /* Lightbox */
  .lightbox {
    display: none;
    position: fixed;
    inset: 0;
    z-index: 100;
    background: rgba(7, 38, 29, 0.92);
    align-items: center;
    justify-content: center;
    padding: 28px;
    cursor: zoom-out;
  }
  .lightbox.open { display: flex; }
  .lightbox img {
    max-width: 92vw;
    max-height: 92vh;
    border-radius: 12px;
    box-shadow: 0 24px 70px rgba(0, 0, 0, 0.55);
  }
</style>
</head>
<body>
  <header class="hero">
    <div class="hero-wrap">
      <div>
        <div class="hero-kicker">ACU PHARMACEUTX HUB &bull; BRAND IDENTITY TRANSFORMATION</div>
        <h1>6 Pathways &times; 3 Modern Agency Themes (18 Concepts)</h1>
        <p>Built for Gen-Z pharmacy students &amp; young pharmaceutical scientists &mdash; zero AI glossy spheres, 100% locally bundled agency typography, authentic documentary photography, and precision vector scientific graphics. Click any poster to zoom.</p>
      </div>
      <div class="dna-swatches">
        <span class="sw-chip"><span class="sw-dot" style="background:#0B3D2E"></span>ACU Emerald #0B3D2E</span>
        <span class="sw-chip"><span class="sw-dot" style="background:#F6F3EC"></span>Warm Paper #F6F3EC</span>
        <span class="sw-chip"><span class="sw-dot" style="background:#C8F542"></span>Gen-Z Lime #C8F542</span>
        <span class="sw-chip"><span class="sw-dot" style="background:#C59B43"></span>Antique Gold #C59B43</span>
        <span class="sw-chip"><span class="sw-dot" style="background:#9E2A2B"></span>ACU Maple #9E2A2B</span>
      </div>
    </div>
  </header>

  <nav class="nav-bar">
    <div class="nav-inner">
      <div class="tabs">
        <button class="tab-btn active" onclick="showAll(this)">All 6 Pathways (18)</button>
        <button class="tab-btn rec-btn" onclick="showRecommendedGrid(this)">&#9733; Recommended 6-Pathway Feed</button>
        {% for pw in pathways %}
        <button class="tab-btn" onclick="filterPathway('{{ pw.id }}', this)">{{ pw.id }}: {{ pw.short_name }}</button>
        {% endfor %}
      </div>
      <div style="font-family:'JetBrains Mono',monospace;font-size:12px;color:#4E5F59;">Generated {{ generated_at }}</div>
    </div>
  </nav>

  <main>
    <!-- Unified 6-Pathway Recommended Feed Preview -->
    <section id="recFeed" class="feed-sim">
      <h2>&#9733; Recommended Master Feed System (All 6 Pathways Working Together)</h2>
      <p>Notice how every pathway stays immediately distinct (Quiz vs. Research vs. Cheat-Sheet vs. Magazine Cover) while sharing the exact same ACU Emerald, Warm Paper, crisp typography, and real ACU PharmaceutX Hub brand DNA.</p>
      <div class="feed-grid-6">
        {% for rec in recommended_items %}
        <div class="feed-tile">
          <img src="{{ rec.rel_img }}" alt="{{ rec.code }}" onclick="openZoom(this.src)">
          <div class="cap"><span>{{ rec.pathway_id }} &bull; {{ rec.pathway_name }}</span><span>{{ rec.code }}</span></div>
        </div>
        {% endfor %}
      </div>
    </section>

    <!-- Pathway-by-Pathway Comparison Rows -->
    {% for pw in pathways %}
    <section class="pathway-block" data-pathway="{{ pw.id }}">
      <div class="pathway-head">
        <div>
          <span class="pw-code">{{ pw.id }} &bull; {{ pw.series_tags | join(' / ') }}</span>
          <h2>{{ pw.name }}</h2>
          <p class="pw-meta"><strong>Audience Goal:</strong> {{ pw.audience_goal }}<br><strong>File Audit Source:</strong> {{ pw.source_evidence }}</p>
        </div>
        <div class="rec-callout">
          <strong>&#9733; Agency Recommendation ({{ pw.recommended_theme }}):</strong> {{ pw.recommendation_rationale }}
        </div>
      </div>

      <div class="themes-row">
        {% for th in pw.themes %}
        <article class="theme-card {% if th.code == pw.recommended_theme %}recommended{% endif %}">
          <div class="theme-img-wrap" onclick="openZoom('{{ th.rel_img }}')">
            {% if th.code == pw.recommended_theme %}
            <span class="rec-ribbon">&#9733; AGENCY PICK</span>
            {% endif %}
            <img src="{{ th.rel_img }}" alt="{{ th.code }}: {{ th.title }}">
          </div>
          <div class="theme-info">
            <div class="t-top">
              <span class="t-code">{{ th.code }} &bull; {{ th.slug }}</span>
              <div class="sw-mini-row">
                {% for hex in th.palette %}<span class="sw-mini" style="background:{{ hex }}" title="{{ hex }}"></span>{% endfor %}
              </div>
            </div>
            <h3>{{ th.title }}</h3>
            <p>{{ th.concept }}</p>
            <div class="spec-mini">
              <div><strong>Type:</strong> {{ th.typography }}</div>
              <div><strong>Visuals:</strong> {{ th.photo_treatment }}</div>
              <div><strong>Post Types:</strong> {{ th.post_types }}</div>
            </div>
          </div>
        </article>
        {% endfor %}
      </div>
    </section>
    {% endfor %}
  </main>

  <div id="lightbox" class="lightbox" onclick="closeZoom()">
    <img id="zoomImg" src="" alt="Zoomed preview">
  </div>

<script>
  function setActive(btn) {
    document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
  }
  function showAll(btn) {
    setActive(btn);
    document.getElementById('recFeed').classList.remove('active');
    document.querySelectorAll('.pathway-block').forEach(el => el.style.display = '');
  }
  function showRecommendedGrid(btn) {
    setActive(btn);
    document.getElementById('recFeed').classList.add('active');
    document.querySelectorAll('.pathway-block').forEach(el => el.style.display = 'none');
  }
  function filterPathway(pid, btn) {
    setActive(btn);
    document.getElementById('recFeed').classList.remove('active');
    document.querySelectorAll('.pathway-block').forEach(el => {
      el.style.display = (el.dataset.pathway === pid) ? '' : 'none';
    });
  }
  function openZoom(src) {
    document.getElementById('zoomImg').src = src;
    document.getElementById('lightbox').classList.add('open');
  }
  function closeZoom() {
    document.getElementById('lightbox').classList.remove('open');
  }
  document.addEventListener('keydown', e => { if (e.key === 'Escape') closeZoom(); });
</script>
</body>
</html>
"""


def write_strategy_markdown(pathways: list[dict[str, Any]]) -> Path:
    lines: list[str] = [
        "# ACU PharmaceutX Hub — Complete Brand Identity Transformation & 6-Pathway Design System",
        "",
        "**Client:** Department of Pharmaceutics & Pharmaceutical Technology, Faculty of Pharmacy, Ahram Canadian University (ACU)  ",
        "**Platform:** Facebook (`https://www.facebook.com/acu.pharmaceutx.hub.2026/`)  ",
        "**Primary Audience:** Gen-Z ACU pharmacy undergraduates & interns (ages 18–24), postgraduate researchers, alumni, and pharmaceutical peers  ",
        "**Visual Standard:** Human-crafted editorial graphic design — zero AI glossy spheres, zero generic neon gradients, zero cramped professor-only flyers.",
        "",
        "---",
        "",
        "## Step 1 — Deep Workspace & Facebook Audit",
        "",
        "- **Existing Facebook Page (`1558936497292928` / `acu.pharmaceutx.hub.2026`):** Newly launched Dec 9, 2026 with 2 live uploads (profile logo `logo_pharmaceutx_hub.png` and cover banner `banner_pharmaceutx_hub.png`).",
        "- **Brand Assets Audited:** Official ACU PharmaceutX Hub emerald-and-gold mortar/book/molecule logo (`1254×1254`), official cover banner (`2172×724`) featuring ACU's university crest (with maple-red & royal-blue institutional emblem), and earlier concept emblem (`doc_embedded_asset.png`).",
        "- **Editorial Documents & Queue Audited:** `ACU_Pharmaceutics_Review_Concept_Plan.docx`, `Pharmaceutics Review Editorial Magazine.docx` (explicitly defines *The Six Core Content* pillars + 50 starter post ideas), `acu_pharmaceutics_queue.csv` (68 peer-reviewed departmental papers), and `data/faculty_directory.json` (15 verified ACU faculty members).",
        "- **Six Grounded Pathways Identified (0 invented, 0 overlooked):**",
        "  1. **P1 — Pharmaceutics Updates & Future Frontiers** (*Pharmaceutics Update / Drug Delivery Frontiers / Pharm Future*)",
        "  2. **P2 — Research & Paper Spotlight** (*Paper Spotlight / From Our Labs / Meet the Researcher*)",
        "  3. **P3 — Pharmaceutics Learning Series** (*Formulation 101 / Pharm Insight / Pharm Explained / Instrument of the Month*)",
        "  4. **P4 — Student Corner & Interactive Challenges** (*Pharm Quiz / Formulation Challenge / Student Spotlight*)",
        "  5. **P5 — Career & Research Skills** (*Research Skills / Career / Courses & Workshops*)",
        "  6. **P6 — From Our Department & Quarterly Magazine** (*Department Highlights / Quarterly Digital Issue / Launch*)",
        "",
        "---",
        "",
        "## Step 2 — Creative Research & Antigravity Tool Evaluation",
        "",
        "### Why the First Prototype Felt 'AI-Generated for Professors'",
        "- Glossy AI-generated floating green spheres & dark glowing molecular cages look immediately synthetic to Gen-Z audiences.",
        "- System Windows fonts (Georgia + Segoe UI) + 30-word verbatim journal titles + tiny DOI footers mimic 2012 academic posters instead of modern science media.",
        "",
        "### Agency Creative Benchmarks Adopted",
        "- **Typography-first Gen-Z editorial systems** (*Vox Science*, *MIT Media Lab*, *Wellcome Collection*, *Monocle*, *The Ordinary*, *Braun/Dieter Rams*): tight-tracked expressive grotesques (`Bricolage Grotesque`, `Space Grotesk`, `Syne`), high-contrast editorial serif (`Instrument Serif`), crisp humanist sans (`Plus Jakarta Sans`), and scientific monospace (`JetBrains Mono`).",
        "- **Authentic documentary & clinical photography + hand-crafted precision SVG diagrams:** Real HPLC autosampler macro, real NCI laboratory photography, authentic Wellcome archival pharmacy plate, candid 35mm documentary Egyptian pharmacy students in lab coats, clinical matte tablet/capsule photography, and scientifically accurate custom SVG cross-sections (Liposome vs. Niosome, PDI bell curves, dispersed systems).",
        "- **Strict Copy Hierarchy:** The *graphic* carries a 1-second curiosity hook, visual proof, and clean credit; the *Facebook caption* carries the full paper title, verified abstract summary, and clickable DOI.",
        "",
        "### Antigravity Tooling Stack Selected",
        "| Stage | Tool Evaluated & Selected | Rationale |",
        "|---|---|---|",
        "| **Typography** | 16 locally bundled WOFF2 fonts via `@fontsource` (`brand/fonts/`) | 100% deterministic offline agency typography—eliminates generic OS fonts. |",
        "| **Photography** | Curated Wikimedia Commons / NCI public domain + candid documentary photography (`brand/editorial_photos/`) | Visually QA'd; rejected flash-lit jars, watermarks, and AI glossy clichés. |",
        "| **Design & Templating** | Local HTML/CSS/SVG + Playwright headless Chromium (`1080×1080`) | Pixel-exact Swiss grids, hand-crafted scientific SVGs, infinite reuse across all 68+ posts, zero Canva/Figma login bottlenecks. *(Note: Canva plugin is installed but unsigned-in; Figma MCP is available if the team later wants editable Figma frames.)* |",
        "| **Publishing & Comments** | Verified Composio Connect MCP (`FACEBOOK_LIST_MANAGED_PAGES`, `/photos`, `FACEBOOK_GET_COMMENTS`, `FACEBOOK_CREATE_COMMENT`) | 100% official Meta OAuth—zero browser automation on Facebook. |",
        "",
        "---",
        "",
        "## Step 3 — Master Brand Coherence & 6-Pathway Design Specifications",
        "",
        "**Unifying Department DNA (present on every pathway):** Deep ACU Emerald (`#0B3D2E`), Warm Editorial Paper (`#F6F3EC`), Crisp Charcoal Ink (`#111614`), real ACU PharmaceutX Hub emblem + ACU university crest, `JetBrains Mono` editorial indexing, and subtle tactile paper grain (zero cheap gradients).",
        "",
    ]

    for pw in pathways:
        lines.extend([
            f"### {pw['id']} — {pw['name']}",
            f"- **Series Covered:** {', '.join(pw['series_tags'])}",
            f"- **Source Support:** {pw['source_evidence']}",
            f"- **Audience Objective:** {pw['audience_goal']}",
            f"- **★ Recommended Concept:** **`{pw['recommended_theme']}`** — {pw['recommendation_rationale']}",
            "",
            "| Code | Theme Direction | Palette | Typography | Visual Treatment | Reusable Post Types |",
            "|---|---|---|---|---|---|",
        ])
        for th in pw["themes"]:
            star = " ★" if th["code"] == pw["recommended_theme"] else ""
            pal = " ".join(f"`{c}`" for c in th["palette"])
            lines.append(
                f"| **`{th['code']}`{star}** | {th['title']} | {pal} | {th['typography']} | {th['photo_treatment']} | {th['post_types']} |"
            )
        lines.append("")

    lines.extend([
        "---",
        "",
        "## Final Agency Recommendation — The Cohesive 6-Pathway Master System",
        "",
        "If you lock our 6 recommended directions together, your Facebook feed transforms immediately into a recognizable, cohesive, Gen-Z-magnetic scientific magazine:",
        "",
        "| Pathway | Recommended Theme | Role in the Facebook Feed |",
        "|---|---|---|",
        "| **P1 — Future Frontiers** | `P1_T1` — Swiss Tech Editorial | Modern Wired/MIT Tech Review credibility with bright lime accents |",
        "| **P2 — Research Spotlight** | `P2_T1` — Vox Science Explainer Hook | Turns Q1 faculty papers into 2-second student-friendly hooks + real lab photography |",
        "| **P3 — Learning 101 & Instruments** | `P3_T1` — Dot-Grid Study Cheat-Sheet *(+ `P3_T3` for Instruments)* | #1 most-SAVED midterm/final study cards with custom SVG diagrams |",
        "| **P4 — Student Corner & Quizzes** | `P4_T1` — High-Energy Bento Quiz Show | Drives high comment volume with bold A/B/C/D tiles on ACU emerald |",
        "| **P5 — Career & Research Skills** | `P5_T1` — Saveable Editorial Playbook *(+ `P5_T2` for Live Workshops)* | Evergreen bookmarked career/research checklists + campus workshop posters |",
        "| **P6 — Department & Magazine** | `P6_T1` — Iconic Newsstand Magazine Cover *(+ `P6_T2` for Campus News)* | Positions ACU PharmaceutX Hub as an iconic quarterly university publication |",
    ])

    out = BRAND_SYSTEM_DIR / "BRAND_TRANSFORMATION_STRATEGY.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    logger.info("Wrote strategy document -> %s", out)
    return out


def main() -> None:
    BRAND_SYSTEM_DIR.mkdir(parents=True, exist_ok=True)
    PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)
    TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)

    # Copy newly completed student desk editorial shot if present
    desk_src = Path(r"C:\Users\Fady\.gemini\antigravity\brain\b6a0eff8-b507-4ed8-bd20-7b522c864fa0\pharmacy_student_desk_editorial_1796928437381.jpg")
    if desk_src.exists():
        shutil.copy2(desk_src, PHOTOS_DIR / "photo_student_desk.jpg")

    font_css = load_font_face_css()
    media = load_all_media_uris()
    env = Environment(autoescape=True)

    short_names = {
        "P1": "Future Frontiers",
        "P2": "Research Spotlight",
        "P3": "Learning 101",
        "P4": "Student Quizzes",
        "P5": "Career & Skills",
        "P6": "Dept & Magazine",
    }

    board_pathways: list[dict[str, Any]] = []
    recommended_items: list[dict[str, Any]] = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(device_scale_factor=1)
        try:
            for pw in PATHWAYS:
                pw_dir = PREVIEWS_DIR / pw["folder"]
                pw_dir.mkdir(parents=True, exist_ok=True)
                pw_copy = {**pw, "short_name": short_names[pw["id"]], "themes": []}

                for th in pw["themes"]:
                    code = th["code"]
                    slug = th["slug"]
                    raw_tmpl = ALL_TEMPLATES[code]

                    # Save reusable standalone HTML template
                    tmpl_file = TEMPLATES_DIR / f"{code}_{slug}.html"
                    tmpl_file.write_text(raw_tmpl, encoding="utf-8")

                    rendered_html = env.from_string(raw_tmpl).render(
                        font_css=font_css,
                        media=media,
                    )

                    out_png = pw_dir / f"{code}_{slug}.png"
                    page = context.new_page()
                    page.set_viewport_size({"width": 1080, "height": 1080})
                    try:
                        page.set_content(rendered_html, wait_until="load")
                        page.evaluate("() => document.fonts.ready")
                        page.screenshot(path=str(out_png), type="png")
                    finally:
                        page.close()

                    rel_img = out_png.relative_to(BRAND_SYSTEM_DIR).as_posix()
                    th_copy = {**th, "rel_img": rel_img}
                    pw_copy["themes"].append(th_copy)
                    logger.info("Rendered %s (%s) -> %s", code, th["title"], rel_img)

                    if code == pw["recommended_theme"]:
                        recommended_items.append(
                            {
                                "pathway_id": pw["id"],
                                "pathway_name": short_names[pw["id"]],
                                "code": code,
                                "title": th["title"],
                                "rel_img": rel_img,
                            }
                        )

                board_pathways.append(pw_copy)
        finally:
            context.close()
            browser.close()

    # Export machine-readable design tokens JSON
    tokens_out = BRAND_SYSTEM_DIR / "design_tokens.json"
    tokens_out.write_text(
        json.dumps({"master_brand": MASTER_BRAND_DNA, "pathways": PATHWAYS}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    # Export comprehensive strategy & specification markdown
    write_strategy_markdown(PATHWAYS)

    # Build interactive Agency Pitch Comparison Board
    board_html = env.from_string(COMPARISON_BOARD_HTML).render(
        font_css=font_css,
        pathways=board_pathways,
        recommended_items=recommended_items,
        generated_at=cairo_now().strftime("%Y-%m-%d %H:%M %Z"),
    )
    board_path = BRAND_SYSTEM_DIR / "comparison_board.html"
    board_path.write_text(board_html, encoding="utf-8")
    logger.info("Built interactive Comparison Board (18 concepts) -> %s", board_path)


if __name__ == "__main__":
    main()
