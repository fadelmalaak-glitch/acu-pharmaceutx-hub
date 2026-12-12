"""Render agency-grade 1080x1350 Facebook launch visuals for Post One & Post Two.

Generates:
  - Post One (The Welcome Post — 2-Slide Flagship Launch Set):
      output/launch_posts/post1_slide01_welcome_cover.png  (also mirrored as post1_welcome_cover.png)
      output/launch_posts/post1_slide02_six_pathways.png   (All 6 Pathways Clear, Highlighted & Photo-Matched)
  - Post Two (Meet the Department — 7-Slide Editorial Carousel, 25 Active Staff in Official Seniority Order):
      output/launch_posts/post2_slide01_cover.png                (Real Department Portrait Mosaic Hero)
      output/launch_posts/post2_slide02_leadership_professors.png (Head of Dept + 2 Professors)
      output/launch_posts/post2_slide03_associate_professors.png  (3 Assoc. Profs — Seniority Triptych)
      output/launch_posts/post2_slide04_assistant_professors.png  (8 Ass. Profs — 2x4 Seniority Grid)
      output/launch_posts/post2_slide05_assistant_lecturers.png   (3 Ass. Lects — Seniority Triptych)
      output/launch_posts/post2_slide06_teaching_assistants.png   (8 TAs — 2x4 Seniority Grid)
      output/launch_posts/post2_slide07_closing.png               (Closing Community CTA)
  - Combined Visual Contact Sheet:
      output/launch_posts/LAUNCH_POSTS_PREVIEW_BOARD.png

Uses locally bundled WOFF2 fonts, official ACU University & Faculty of Pharmacy logos,
content-matched editorial photography, and transparent cutout portraits loaded dynamically
from data/faculty_directory.json in exact departmental seniority order.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

from jinja2 import Environment
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

from brand_tokens import load_all_media_uris, load_faculty_photo_uri, load_font_face_css
from config import FACULTY_DIRECTORY_PATH, OUTPUT_DIR, QUEUE_CSV_PATH, get_logger, load_queue

logger = get_logger("generate_launch_visuals")

LAUNCH_DIR = OUTPUT_DIR / "launch_posts"
W, H = 1080, 1350

PORTRAIT_BASE_CSS = """
  {{ font_css | safe }}
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 1080px;
    height: 1350px;
    overflow: hidden;
    -webkit-font-smoothing: antialiased;
    text-rendering: geometricPrecision;
  }
  .canvas {
    width: 1080px;
    height: 1350px;
    position: relative;
    overflow: hidden;
  }
  .grain::after {
    content: "";
    position: absolute;
    inset: 0;
    pointer-events: none;
    opacity: 0.032;
    background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
    z-index: 60;
  }
  .top-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    flex-shrink: 0;
  }
  .inst-lockup {
    display: inline-flex;
    align-items: center;
    gap: 14px;
    flex-shrink: 0;
  }
  .inst-lockup img.uni-logo {
    height: 46px;
    width: auto;
    object-fit: contain;
    display: block;
  }
  .inst-div {
    width: 1.5px;
    height: 36px;
    background: rgba(11, 61, 46, 0.25);
    flex-shrink: 0;
  }
  .inst-lockup.dark .inst-div {
    background: rgba(246, 243, 236, 0.35);
  }
  .seal-wrap {
    width: 52px;
    height: 52px;
    border-radius: 50%;
    background: #FFFFFF;
    padding: 2px;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 2px 10px rgba(7, 38, 29, 0.16);
    flex-shrink: 0;
  }
  .seal-wrap img {
    width: 100%;
    height: 100%;
    object-fit: contain;
    border-radius: 50%;
    display: block;
  }
  .slide-pill {
    font-family: 'JetBrains Mono', monospace;
    font-size: 14px;
    font-weight: 700;
    letter-spacing: 0.10em;
    padding: 9px 18px;
    border-radius: 999px;
    text-transform: uppercase;
    white-space: nowrap;
  }
  .slide-pill.lime {
    background: #C8F542;
    color: #07261D;
  }
  .slide-pill.emerald {
    background: #0B3D2E;
    color: #C8F542;
  }
  .slide-pill.outline-gold {
    background: rgba(7, 38, 29, 0.72);
    color: #E2C16B;
    border: 1.5px solid #C59B43;
  }
  .foot-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-top: 14px;
    border-top: 1.5px solid rgba(11, 61, 46, 0.16);
    font-family: 'JetBrains Mono', monospace;
    font-size: 13.5px;
    font-weight: 700;
    letter-spacing: 0.08em;
    color: #4E5F59;
    flex-shrink: 0;
  }
  .foot-bar.dark {
    border-top-color: rgba(197, 155, 67, 0.42);
    color: rgba(246, 243, 236, 0.80);
  }
  .foot-bar .accent-gold { color: #E2C16B; }
  .foot-bar .accent-lime { color: #C8F542; }
  .foot-bar .accent-emerald { color: #0B3D2E; }
  .monogram-stage {
    width: 100%;
    height: 100%;
    background: radial-gradient(circle at 30% 25%, #125440 0%, #0B3D2E 58%, #07261D 100%);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    position: relative;
    overflow: hidden;
  }
  .monogram-stage::before {
    content: "";
    position: absolute;
    inset: 10px;
    border: 1px solid rgba(197, 155, 67, 0.45);
    border-radius: 10px;
    pointer-events: none;
  }
  .monogram-initials {
    font-family: 'Instrument Serif', serif;
    font-style: italic;
    color: #E2C16B;
    line-height: 1;
    letter-spacing: 0.02em;
  }
  .monogram-sub {
    margin-top: 6px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.14em;
    color: rgba(246, 243, 236, 0.78);
    text-transform: uppercase;
  }
"""


def _initials(name: str) -> str:
    parts = [p for p in name.replace(".", " ").split() if p]
    if not parts:
        return "AC"
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[-1][0]).upper()


def _prep_member(m: dict[str, Any], prefix_override: str | None = None, rank_index: int = 1) -> dict[str, Any]:
    prefix = prefix_override if prefix_override is not None else m.get("prefix", "")
    name = m["canonical_name"]
    display_name = f"{prefix} {name}".strip() if prefix and prefix != "TA" else name
    photo_uri = load_faculty_photo_uri(m.get("photo", ""))
    return {
        "canonical_name": name,
        "display_name": display_name,
        "prefix": prefix,
        "academic_title": m.get("academic_title", ""),
        "administrative_role": m.get("administrative_role", ""),
        "research_focus": m.get("research_focus", ""),
        "photo_uri": photo_uri,
        "initials": _initials(name),
        "rank_idx": f"{rank_index:02d}",
    }


# =============================================================================
# POST ONE — SLIDE 01: FLAGSHIP WELCOME COVER (1080x1350)
# =============================================================================
POST1_SLIDE01_TMPL = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + PORTRAIT_BASE_CSS
    + """
  .canvas {
    background: #0B3D2E;
    color: #FFFFFF;
    font-family: 'Plus Jakarta Sans', sans-serif;
    display: flex;
    flex-direction: column;
  }
  .photo-zone {
    position: relative;
    width: 1080px;
    height: 615px;
    flex-shrink: 0;
    overflow: hidden;
    background: #07261D;
  }
  .photo-zone img.hero-photo {
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center 22%;
    display: block;
    filter: contrast(1.04) saturate(1.02);
  }
  .scrim-top {
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 185px;
    background: linear-gradient(180deg, rgba(7, 38, 29, 0.86) 0%, rgba(7, 38, 29, 0.45) 55%, rgba(7, 38, 29, 0) 100%);
    z-index: 2;
  }
  .scrim-bottom {
    position: absolute;
    bottom: 0; left: 0; right: 0;
    height: 205px;
    background: linear-gradient(180deg, rgba(11, 61, 46, 0) 0%, rgba(11, 61, 46, 0.84) 68%, #0B3D2E 100%);
    z-index: 2;
  }
  .hero-header {
    position: absolute;
    top: 30px; left: 42px; right: 42px;
    z-index: 5;
  }
  .editorial-zone {
    flex: 1;
    padding: 4px 44px 28px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    position: relative;
    z-index: 5;
  }
  .kicker {
    font-family: 'JetBrains Mono', monospace;
    font-size: 14.5px;
    font-weight: 700;
    letter-spacing: 0.14em;
    color: #C8F542;
    text-transform: uppercase;
  }
  .headline {
    margin-top: 8px;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 98px;
    font-weight: 800;
    line-height: 0.95;
    letter-spacing: -0.032em;
    color: #FFFFFF;
  }
  .headline .serif-em {
    font-family: 'Instrument Serif', serif;
    font-style: italic;
    font-weight: 400;
    font-size: 114px;
    color: #C8F542;
    letter-spacing: -0.01em;
  }
  .subcopy {
    margin-top: 14px;
    font-size: 23px;
    font-weight: 600;
    line-height: 1.35;
    color: rgba(246, 243, 236, 0.94);
    max-width: 980px;
  }
  .audience-grid {
    margin-top: 16px;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 15px;
  }
  .aud-card {
    background: #07261D;
    border: 1.5px solid rgba(197, 155, 67, 0.45);
    border-radius: 16px;
    padding: 19px 22px;
    display: flex;
    align-items: center;
    gap: 16px;
  }
  .aud-num {
    font-family: 'JetBrains Mono', monospace;
    font-size: 17px;
    font-weight: 700;
    color: #07261D;
    background: #C8F542;
    width: 44px;
    height: 44px;
    border-radius: 11px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }
  .aud-title {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 24px;
    font-weight: 800;
    color: #FFFFFF;
    line-height: 1.12;
  }
  .aud-desc {
    margin-top: 3px;
    font-size: 15.5px;
    font-weight: 500;
    color: rgba(246, 243, 236, 0.82);
    line-height: 1.26;
  }
</style></head>
<body>
<div class="canvas grain">
  <div class="photo-zone">
    <img class="hero-photo" src="{{ media.students }}" alt="ACU Pharmacy Students in Formulation Lab">
    <div class="scrim-top"></div>
    <div class="scrim-bottom"></div>
    <div class="top-bar hero-header">
      <div class="inst-lockup dark">
        <img class="uni-logo" src="{{ media.acu_uni_white }}" alt="Ahram Canadian University">
        <span class="inst-div"></span>
        <div class="seal-wrap"><img src="{{ media.faculty_seal }}" alt="Faculty of Pharmacy Seal"></div>
      </div>
      <span class="slide-pill lime">01 / 02 &middot; WELCOME</span>
    </div>
  </div>

  <div class="editorial-zone">
    <div>
      <div class="kicker">ACU PHARMACEUTX HUB // OFFICIAL SCIENTIFIC MAGAZINE</div>
      <h1 class="headline">Where Molecules<br>Become <span class="serif-em">Medicines.</span></h1>
      <p class="subcopy">Welcome to the Department of Pharmaceutics &amp; Pharmaceutical Technology — Faculty of Pharmacy, Ahram Canadian University.</p>
    </div>

    <div class="audience-grid">
      <div class="aud-card">
        <div class="aud-num">01</div>
        <div>
          <div class="aud-title">Undergraduates</div>
          <div class="aud-desc">Connecting lectures to real formulation science</div>
        </div>
      </div>
      <div class="aud-card">
        <div class="aud-num">02</div>
        <div>
          <div class="aud-title">Postgraduates</div>
          <div class="aud-desc">Bench research, methodology &amp; drug delivery</div>
        </div>
      </div>
      <div class="aud-card">
        <div class="aud-num">03</div>
        <div>
          <div class="aud-title">Professors &amp; Staff</div>
          <div class="aud-desc">Honoring mentorship &amp; peer-reviewed scholarship</div>
        </div>
      </div>
      <div class="aud-card">
        <div class="aud-num">04</div>
        <div>
          <div class="aud-title">Scientific Community</div>
          <div class="aud-desc">Open dialogue, collaboration &amp; academic rigor</div>
        </div>
      </div>
    </div>

    <div class="foot-bar dark">
      <span class="accent-gold">EDUCATION &bull; RESEARCH &bull; INNOVATION &bull; COMMUNITY</span>
      <span class="accent-lime">SWIPE FOR OUR 6 PATHWAYS &rarr;</span>
    </div>
  </div>
</div>
</body></html>"""
)

# =============================================================================
# POST ONE — SLIDE 02: ALL SIX CONTENT PATHWAYS HIGHLIGHTED & PHOTO-MATCHED
# =============================================================================
POST1_SLIDE02_PATHWAYS_TMPL = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + PORTRAIT_BASE_CSS
    + """
  .canvas {
    background: #F6F3EC;
    color: #111614;
    font-family: 'Plus Jakarta Sans', sans-serif;
    padding: 30px 40px 26px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 16px;
  }
  .head-banner {
    background: #0B3D2E;
    border-radius: 20px;
    padding: 22px 28px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 20px;
    border-bottom: 4px solid #C8F542;
    flex-shrink: 0;
  }
  .hb-kicker {
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    font-weight: 700;
    color: #C8F542;
    letter-spacing: 0.14em;
    text-transform: uppercase;
  }
  .hb-title {
    margin-top: 4px;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 48px;
    font-weight: 800;
    line-height: 1.0;
    letter-spacing: -0.028em;
    color: #FFFFFF;
  }
  .hb-title em {
    font-family: 'Instrument Serif', serif;
    font-style: italic;
    font-weight: 400;
    font-size: 56px;
    color: #E2C16B;
  }
  .hb-count {
    text-align: right;
    flex-shrink: 0;
  }
  .hb-num {
    font-family: 'Instrument Serif', serif;
    font-style: italic;
    font-size: 70px;
    line-height: 0.85;
    color: #C8F542;
  }
  .hb-lbl {
    margin-top: 4px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 11.5px;
    font-weight: 700;
    letter-spacing: 0.10em;
    color: rgba(246, 243, 236, 0.82);
  }
  .pw-grid {
    flex: 1;
    display: grid;
    grid-template-columns: 1fr 1fr;
    grid-template-rows: repeat(3, 1fr);
    gap: 16px;
    min-height: 0;
  }
  .pw-card {
    background: #FFFFFF;
    border-radius: 18px;
    overflow: hidden;
    border: 1.5px solid #D5D0C3;
    display: flex;
    flex-direction: column;
    box-shadow: 0 8px 20px rgba(11, 61, 46, 0.06);
  }
  .pw-media {
    position: relative;
    height: 168px;
    overflow: hidden;
    flex-shrink: 0;
    background: #0B3D2E;
  }
  .pw-media img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
    filter: contrast(1.04);
  }
  .pw-scrim {
    position: absolute;
    inset: 0;
    background: linear-gradient(180deg, rgba(7, 38, 29, 0.52) 0%, rgba(7, 38, 29, 0.05) 55%, rgba(7, 38, 29, 0.45) 100%);
  }
  .pw-pill {
    position: absolute;
    top: 12px;
    left: 14px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 12.5px;
    font-weight: 700;
    letter-spacing: 0.10em;
    padding: 6px 13px;
    border-radius: 999px;
    text-transform: uppercase;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.22);
  }
  .pw-bar {
    height: 5px;
    width: 100%;
    flex-shrink: 0;
  }
  .pw-body {
    flex: 1;
    padding: 14px 18px 14px;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }
  .pw-name {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 25px;
    font-weight: 800;
    line-height: 1.08;
    letter-spacing: -0.02em;
    color: #0B3D2E;
  }
  .pw-desc {
    margin-top: 6px;
    font-size: 14.5px;
    font-weight: 600;
    line-height: 1.32;
    color: #465751;
  }
</style></head>
<body>
<div class="canvas grain">
  <div class="top-bar">
    <div class="inst-lockup">
      <img class="uni-logo" src="{{ media.acu_uni_full }}" alt="Ahram Canadian University">
      <span class="inst-div"></span>
      <div class="seal-wrap"><img src="{{ media.faculty_seal }}" alt="Faculty of Pharmacy Seal"></div>
    </div>
    <span class="slide-pill emerald">02 / 02 &middot; 6 EDITORIAL PATHWAYS</span>
  </div>

  <div class="head-banner">
    <div>
      <div class="hb-kicker">WHAT YOU WILL FIND ON ACU PHARMACEUTX HUB</div>
      <h1 class="hb-title">Six Pathways. <em>One Magazine.</em></h1>
    </div>
    <div class="hb-count">
      <div class="hb-num">06</div>
      <div class="hb-lbl">DISTINCT SERIES</div>
    </div>
  </div>

  <div class="pw-grid">
    <!-- PATHWAY 01 -->
    <div class="pw-card">
      <div class="pw-media">
        <img src="{{ media.pharma_3d }}" style="object-position: center 55%;" alt="3D-Printed Medicines">
        <div class="pw-scrim"></div>
        <span class="pw-pill" style="background: #C8F542; color: #07261D;">PATHWAY 01</span>
      </div>
      <div class="pw-bar" style="background: #C8F542;"></div>
      <div class="pw-body">
        <div class="pw-name">Future Frontiers</div>
        <div class="pw-desc">3D-printed tablets, AI-guided formulation, microneedles &amp; next-gen drug delivery.</div>
      </div>
    </div>

    <!-- PATHWAY 02 -->
    <div class="pw-card">
      <div class="pw-media">
        <img src="{{ media.pulmonary }}" style="object-position: center 45%;" alt="Pulmonary Nanomedicine Research">
        <div class="pw-scrim"></div>
        <span class="pw-pill" style="background: #0B3D2E; color: #C8F542;">PATHWAY 02</span>
      </div>
      <div class="pw-bar" style="background: #0B3D2E;"></div>
      <div class="pw-body">
        <div class="pw-name">Research Spotlight</div>
        <div class="pw-desc">Peer-reviewed Q1 &amp; Q2 publications and discoveries directly from ACU faculty labs.</div>
      </div>
    </div>

    <!-- PATHWAY 03 -->
    <div class="pw-card">
      <div class="pw-media">
        <img src="{{ media.hplc }}" style="object-position: center 50%;" alt="HPLC Lab Instrument">
        <div class="pw-scrim"></div>
        <span class="pw-pill" style="background: #2454FF; color: #FFFFFF;">PATHWAY 03</span>
      </div>
      <div class="pw-bar" style="background: #2454FF;"></div>
      <div class="pw-body">
        <div class="pw-name">Learning 101 &amp; Instruments</div>
        <div class="pw-desc">Saveable study cheat-sheets plus HPLC, Zetasizer, DSC, XRD &amp; FTIR breakdowns.</div>
      </div>
    </div>

    <!-- PATHWAY 04 -->
    <div class="pw-card">
      <div class="pw-media">
        <img src="{{ media.students }}" style="object-position: center 22%;" alt="ACU Pharmacy Students">
        <div class="pw-scrim"></div>
        <span class="pw-pill" style="background: #E8563A; color: #FFFFFF;">PATHWAY 04</span>
      </div>
      <div class="pw-bar" style="background: #E8563A;"></div>
      <div class="pw-body">
        <div class="pw-name">Student Corner &amp; Quizzes</div>
        <div class="pw-desc">Weekly formulation challenges, interactive polls &amp; standout graduation projects.</div>
      </div>
    </div>

    <!-- PATHWAY 05 -->
    <div class="pw-card">
      <div class="pw-media">
        <img src="{{ media.desk }}" style="object-position: center 45%;" alt="Research Skills and Workshops">
        <div class="pw-scrim"></div>
        <span class="pw-pill" style="background: #C59B43; color: #07261D;">PATHWAY 05</span>
      </div>
      <div class="pw-bar" style="background: #C59B43;"></div>
      <div class="pw-body">
        <div class="pw-name">Career &amp; Research Skills</div>
        <div class="pw-desc">PubMed mastery, DoE workshops, paper-reading guides &amp; MSc/PhD career prep.</div>
      </div>
    </div>

    <!-- PATHWAY 06 -->
    <div class="pw-card">
      <div class="pw-media">
        <img src="{{ media.colon_capsules }}" style="object-position: center 65%;" alt="Department Magazine & Highlights">
        <div class="pw-scrim"></div>
        <span class="pw-pill" style="background: #9E2A2B; color: #FFFFFF;">PATHWAY 06</span>
      </div>
      <div class="pw-bar" style="background: #9E2A2B;"></div>
      <div class="pw-body">
        <div class="pw-name">Department &amp; Magazine</div>
        <div class="pw-desc">Faculty spotlights, MSc/PhD defenses, events &amp; quarterly digital magazine issues.</div>
      </div>
    </div>
  </div>

  <div class="foot-bar">
    <span class="accent-emerald">FOLLOW ACU PHARMACEUTX HUB &middot; NEVER MISS A PATHWAY</span>
    <span>fb.com/acu.pharmaceutx.hub.2026</span>
  </div>
</div>
</body></html>"""
)

# =============================================================================
# POST TWO — SLIDE 01: COVER WITH REAL ACU DEPARTMENT PORTRAIT MOSAIC HERO
# =============================================================================
POST2_SLIDE01_TMPL = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + PORTRAIT_BASE_CSS
    + """
  .canvas {
    background: #0B3D2E;
    color: #FFFFFF;
    font-family: 'Plus Jakarta Sans', sans-serif;
    padding: 32px 42px 28px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .kicker {
    font-family: 'JetBrains Mono', monospace;
    font-size: 14.5px;
    font-weight: 700;
    letter-spacing: 0.14em;
    color: #C8F542;
    text-transform: uppercase;
  }
  .headline {
    margin-top: 8px;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 86px;
    font-weight: 800;
    line-height: 0.96;
    letter-spacing: -0.03em;
    color: #FFFFFF;
  }
  .headline .serif-gold {
    font-family: 'Instrument Serif', serif;
    font-style: italic;
    font-weight: 400;
    font-size: 100px;
    color: #E2C16B;
  }
  .subcopy {
    margin-top: 12px;
    font-size: 20.5px;
    font-weight: 600;
    color: rgba(246, 243, 236, 0.90);
    line-height: 1.35;
  }
  .mosaic-frame {
    position: relative;
    height: 430px;
    border-radius: 20px;
    overflow: hidden;
    border: 2px solid #C59B43;
    background: #07261D;
    padding: 14px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .mosaic-grid {
    flex: 1;
    display: grid;
    grid-template-columns: repeat(6, 1fr);
    grid-template-rows: repeat(3, 1fr);
    gap: 9px;
    min-height: 0;
  }
  .m-tile {
    background: linear-gradient(180deg, #E8EFEA 0%, #D5E2DB 100%);
    border-radius: 11px;
    overflow: hidden;
    display: flex;
    align-items: flex-end;
    justify-content: center;
    padding: 4px 4px 0;
    border: 1px solid rgba(197, 155, 67, 0.38);
  }
  .m-tile img {
    height: 98%;
    max-width: 96%;
    object-fit: contain;
    object-position: bottom center;
    display: block;
  }
  .m-tile.count-tile {
    background: linear-gradient(135deg, #0B3D2E 0%, #125440 100%);
    border: 1.5px solid #C8F542;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 6px;
    text-align: center;
  }
  .m-tile.count-tile .big {
    font-family: 'Instrument Serif', serif;
    font-style: italic;
    font-size: 46px;
    line-height: 0.9;
    color: #C8F542;
  }
  .m-tile.count-tile .sm {
    margin-top: 4px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 9.5px;
    font-weight: 700;
    letter-spacing: 0.08em;
    color: #F6F3EC;
  }
  .mosaic-caption {
    margin-top: 10px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-family: 'JetBrains Mono', monospace;
    font-size: 12.5px;
    font-weight: 700;
    letter-spacing: 0.08em;
    color: #E2C16B;
  }
  .mosaic-caption span { color: #C8F542; }
  .tier-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
  }
  .tier-chip {
    background: #07261D;
    border: 1.5px solid rgba(197, 155, 67, 0.38);
    border-radius: 12px;
    padding: 13px 16px;
  }
  .tier-idx {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    font-weight: 700;
    color: #C8F542;
    letter-spacing: 0.10em;
  }
  .tier-name {
    margin-top: 4px;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 20px;
    font-weight: 800;
    color: #FFFFFF;
    line-height: 1.12;
  }
  .tier-meta {
    margin-top: 3px;
    font-size: 13.5px;
    font-weight: 500;
    color: rgba(246, 243, 236, 0.76);
  }
  .swipe-bar {
    background: #C8F542;
    color: #07261D;
    border-radius: 14px;
    padding: 17px 26px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .swipe-txt {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 23.5px;
    font-weight: 800;
    letter-spacing: -0.01em;
  }
  .swipe-arrow {
    font-family: 'JetBrains Mono', monospace;
    font-size: 16px;
    font-weight: 700;
    background: #07261D;
    color: #C8F542;
    padding: 7px 14px;
    border-radius: 8px;
  }
</style></head>
<body>
<div class="canvas grain">
  <div class="top-bar">
    <div class="inst-lockup dark">
      <img class="uni-logo" src="{{ media.acu_uni_white }}" alt="Ahram Canadian University">
      <span class="inst-div"></span>
      <div class="seal-wrap"><img src="{{ media.faculty_seal }}" alt="Faculty of Pharmacy Seal"></div>
    </div>
    <span class="slide-pill outline-gold">01 / 07 &middot; OFFICIAL ROSTER</span>
  </div>

  <div>
    <div class="kicker">MEET THE DEPARTMENT // ACU PHARMACEUTX HUB</div>
    <h1 class="headline">The Minds Behind<br>ACU <span class="serif-gold">Pharmaceutics.</span></h1>
    <p class="subcopy">Department of Pharmaceutics &amp; Pharmaceutical Technology &middot; Faculty of Pharmacy, Ahram Canadian University</p>
  </div>

  <div class="mosaic-frame">
    <div class="mosaic-grid">
      {% for uri in mosaic_uris %}
      <div class="m-tile"><img src="{{ uri }}" alt="ACU Pharmaceutics Staff Member"></div>
      {% endfor %}
      <div class="m-tile count-tile">
        <div class="big">{{ total_staff }}</div>
        <div class="sm">ACTIVE<br>MEMBERS</div>
      </div>
    </div>
    <div class="mosaic-caption">
      <span>OUR ACADEMIC &amp; TEACHING TEAM</span>
      <span>ORDERED BY OFFICIAL DEPARTMENTAL SENIORITY</span>
    </div>
  </div>

  <div class="tier-grid">
    <div class="tier-chip">
      <div class="tier-idx">TIER 01</div>
      <div class="tier-name">Head of Dept.</div>
      <div class="tier-meta">Prof. Shahinaze Amry</div>
    </div>
    <div class="tier-chip">
      <div class="tier-idx">TIER 02</div>
      <div class="tier-name">Professors</div>
      <div class="tier-meta">{{ counts.professors }} Senior Scholars</div>
    </div>
    <div class="tier-chip">
      <div class="tier-idx">TIER 03</div>
      <div class="tier-name">Assoc. Professors</div>
      <div class="tier-meta">{{ counts.assoc_profs }} Faculty Leaders</div>
    </div>
    <div class="tier-chip">
      <div class="tier-idx">TIER 04</div>
      <div class="tier-name">Ass. Professors</div>
      <div class="tier-meta">{{ counts.ass_profs }} Ph.D. Researchers</div>
    </div>
    <div class="tier-chip">
      <div class="tier-idx">TIER 05</div>
      <div class="tier-name">Ass. Lecturers</div>
      <div class="tier-meta">{{ counts.ass_lects }} M.Sc. Educators</div>
    </div>
    <div class="tier-chip">
      <div class="tier-idx">TIER 06</div>
      <div class="tier-name">Teaching Assts.</div>
      <div class="tier-meta">{{ counts.tas }} Lab Mentors</div>
    </div>
  </div>

  <div class="swipe-bar">
    <span class="swipe-txt">Swipe to meet every member in seniority order</span>
    <span class="swipe-arrow">SWIPE &rarr;</span>
  </div>
</div>
</body></html>"""
)

# =============================================================================
# POST TWO — SLIDE 02: HEAD OF DEPARTMENT & PROFESSORS (02 / 07)
# =============================================================================
POST2_SLIDE02_TMPL = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + PORTRAIT_BASE_CSS
    + """
  .canvas {
    background: #F6F3EC;
    color: #111614;
    font-family: 'Plus Jakarta Sans', sans-serif;
    padding: 32px 44px 28px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 20px;
  }
  .hod-card {
    background: #0B3D2E;
    border: 2.5px solid #C59B43;
    border-radius: 22px;
    padding: 26px 30px;
    display: flex;
    align-items: stretch;
    gap: 28px;
    height: 350px;
    flex-shrink: 0;
    box-shadow: 0 12px 30px rgba(7, 38, 29, 0.14);
  }
  .hod-visual {
    width: 242px;
    border-radius: 16px;
    overflow: hidden;
    border: 2px solid #C59B43;
    background: radial-gradient(circle at 50% 34%, #155943 0%, #092E22 72%, #062118 100%);
    flex-shrink: 0;
    display: flex;
    align-items: flex-end;
    justify-content: center;
  }
  .hod-visual img {
    width: 98%;
    height: 97%;
    object-fit: contain;
    object-position: bottom center;
    display: block;
  }
  .hod-body {
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }
  .gold-pill {
    align-self: flex-start;
    background: #C59B43;
    color: #07261D;
    font-family: 'JetBrains Mono', monospace;
    font-size: 13.5px;
    font-weight: 700;
    letter-spacing: 0.11em;
    padding: 7px 16px;
    border-radius: 999px;
    text-transform: uppercase;
  }
  .hod-name {
    margin-top: 14px;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 46px;
    font-weight: 800;
    line-height: 1.06;
    letter-spacing: -0.025em;
    color: #FFFFFF;
    text-wrap: balance;
  }
  .hod-rank {
    margin-top: 10px;
    font-size: 20px;
    font-weight: 700;
    color: #C8F542;
  }
  .hod-rule {
    margin-top: 16px;
    width: 72px;
    height: 2px;
    background: #C59B43;
  }
  .hod-note {
    margin-top: 12px;
    font-size: 16.5px;
    font-weight: 500;
    line-height: 1.4;
    color: rgba(246, 243, 236, 0.85);
  }
  .section-head {
    display: flex;
    align-items: center;
    gap: 18px;
    flex-shrink: 0;
  }
  .section-title {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 40px;
    font-weight: 800;
    color: #0B3D2E;
    letter-spacing: -0.025em;
    white-space: nowrap;
  }
  .section-title span {
    font-family: 'JetBrains Mono', monospace;
    font-size: 22px;
    color: #C59B43;
    margin-right: 6px;
  }
  .section-line {
    flex: 1;
    height: 2px;
    background: linear-gradient(90deg, #C59B43 0%, rgba(197, 155, 67, 0.15) 100%);
  }
  .prof-grid {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 22px;
    min-height: 0;
  }
  .prof-card {
    flex: 1;
    background: #FFFFFF;
    border: 1.5px solid #D7D3C7;
    border-radius: 22px;
    overflow: hidden;
    display: flex;
    flex-direction: row;
    align-items: stretch;
    box-shadow: 0 8px 24px rgba(11, 61, 46, 0.06);
    position: relative;
  }
  .prof-num {
    position: absolute;
    top: 16px;
    left: 16px;
    z-index: 3;
    background: #0B3D2E;
    color: #C8F542;
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    font-weight: 700;
    padding: 4px 10px;
    border-radius: 7px;
  }
  .prof-photo-stage {
    width: 248px;
    flex-shrink: 0;
    background: linear-gradient(180deg, #E8EFEA 0%, #D9E5DF 100%);
    display: flex;
    align-items: flex-end;
    justify-content: center;
    padding: 16px 16px 0;
    border-right: 4px solid #0B3D2E;
    overflow: hidden;
  }
  .prof-photo-stage img {
    height: 96%;
    max-width: 92%;
    object-fit: contain;
    object-position: bottom center;
    display: block;
  }
  .prof-info {
    flex: 1;
    padding: 24px 32px;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }
  .prof-kicker {
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 0.1em;
    color: #B48A34;
    text-transform: uppercase;
  }
  .prof-name {
    margin-top: 8px;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 36px;
    font-weight: 800;
    line-height: 1.1;
    letter-spacing: -0.02em;
    color: #0B3D2E;
  }
  .prof-title {
    margin-top: 8px;
    font-size: 20px;
    font-weight: 600;
    color: #4E5F59;
  }
  .prof-focus {
    margin-top: 10px;
    font-size: 16px;
    font-weight: 500;
    line-height: 1.4;
    color: #5C6D67;
  }
  .admin-badge {
    margin-top: 12px;
    align-self: flex-start;
    background: #0B3D2E;
    color: #F6F3EC;
    border-left: 4px solid #C59B43;
    border-radius: 8px;
    padding: 9px 15px;
    font-size: 15px;
    font-weight: 700;
    line-height: 1.3;
  }
</style></head>
<body>
<div class="canvas grain">
  <div class="top-bar">
    <div class="inst-lockup">
      <img class="uni-logo" src="{{ media.acu_uni_full }}" alt="Ahram Canadian University">
      <span class="inst-div"></span>
      <div class="seal-wrap"><img src="{{ media.faculty_seal }}" alt="Faculty of Pharmacy Seal"></div>
    </div>
    <span class="slide-pill emerald">02 / 07 &middot; LEADERSHIP</span>
  </div>

  <div class="hod-card">
    <div class="hod-visual">
      {% if hod.photo_uri %}
      <img src="{{ hod.photo_uri }}" alt="{{ hod.display_name }}">
      {% else %}
      <div class="monogram-stage">
        <div class="monogram-initials" style="font-size: 98px;">{{ hod.initials }}</div>
        <div class="monogram-sub">HEAD OF DEPT.</div>
      </div>
      {% endif %}
    </div>
    <div class="hod-body">
      <span class="gold-pill">01 &middot; HEAD OF DEPARTMENT</span>
      <h2 class="hod-name">{{ hod.display_name }}</h2>
      <div class="hod-rank">{{ hod.academic_title }} &amp; Pharmaceutical Technology</div>
      <div class="hod-rule"></div>
      <div class="hod-note">Department of Pharmaceutics &amp; Pharmaceutical Technology, Faculty of Pharmacy, Ahram Canadian University.</div>
    </div>
  </div>

  <div class="section-head">
    <h2 class="section-title"><span>02</span> PROFESSORS</h2>
    <div class="section-line"></div>
  </div>

  <div class="prof-grid">
    {% for m in professors %}
    <div class="prof-card">
      <span class="prof-num">{{ m.rank_idx }}</span>
      <div class="prof-photo-stage">
        {% if m.photo_uri %}
        <img src="{{ m.photo_uri }}" alt="{{ m.display_name }}">
        {% else %}
        <div class="monogram-stage" style="border-radius: 12px; margin-bottom: 14px;">
          <div class="monogram-initials" style="font-size: 76px;">{{ m.initials }}</div>
          <div class="monogram-sub">PROFESSOR</div>
        </div>
        {% endif %}
      </div>
      <div class="prof-info">
        <div class="prof-kicker">{{ m.rank_idx }} &middot; PROFESSOR &middot; PH.D.</div>
        <div class="prof-name">{{ m.display_name }}</div>
        <div class="prof-title">{{ m.academic_title }}</div>
        {% if m.administrative_role %}
        <div class="admin-badge">{{ m.administrative_role }}</div>
        {% endif %}
        {% if m.research_focus %}
        <div class="prof-focus">{{ m.research_focus }}</div>
        {% endif %}
      </div>
    </div>
    {% endfor %}
  </div>

  <div class="foot-bar">
    <span class="accent-emerald">ACU PHARMACEUTX HUB &middot; MEET THE DEPARTMENT</span>
    <span>NEXT: ASSOCIATE PROFESSORS &rarr;</span>
  </div>
</div>
</body></html>"""
)

# =============================================================================
# POST TWO — SLIDE 03: ASSOCIATE PROFESSORS (3-Row Horizontal Prestige Cards)
# =============================================================================
POST2_SLIDE03_TMPL = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + PORTRAIT_BASE_CSS
    + """
  .canvas {
    background: #F6F3EC;
    color: #111614;
    font-family: 'Plus Jakarta Sans', sans-serif;
    padding: 32px 44px 28px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 18px;
  }
  .tier-header {
    border-bottom: 2.5px solid #0B3D2E;
    padding-bottom: 14px;
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
  }
  .tier-kicker {
    font-family: 'JetBrains Mono', monospace;
    font-size: 14px;
    font-weight: 700;
    color: #C59B43;
    letter-spacing: 0.12em;
  }
  .tier-title {
    margin-top: 4px;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 54px;
    font-weight: 800;
    line-height: 1.0;
    letter-spacing: -0.028em;
    color: #0B3D2E;
  }
  .tier-count {
    font-family: 'Instrument Serif', serif;
    font-style: italic;
    font-size: 44px;
    color: #0B3D2E;
    line-height: 1;
  }
  .stack-3 {
    flex: 1;
    display: grid;
    grid-template-rows: repeat(3, 1fr);
    gap: 20px;
    min-height: 0;
  }
  .row-card {
    background: #FFFFFF;
    border: 1.5px solid #D7D3C7;
    border-radius: 22px;
    overflow: hidden;
    display: flex;
    align-items: stretch;
    box-shadow: 0 10px 26px rgba(11, 61, 46, 0.07);
  }
  .row-stage {
    position: relative;
    width: 285px;
    background: linear-gradient(180deg, #E8EFEA 0%, #D5E2DB 100%);
    display: flex;
    align-items: flex-end;
    justify-content: center;
    padding: 14px 12px 0;
    border-right: 4px solid #0B3D2E;
    overflow: hidden;
    flex-shrink: 0;
  }
  .row-stage img {
    height: 98%;
    max-width: 96%;
    object-fit: contain;
    object-position: bottom center;
    display: block;
  }
  .rank-tag {
    position: absolute;
    top: 14px;
    left: 14px;
    z-index: 5;
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    font-weight: 700;
    background: #0B3D2E;
    color: #C8F542;
    padding: 5px 11px;
    border-radius: 8px;
  }
  .row-info {
    flex: 1;
    padding: 24px 32px;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }
  .row-kicker {
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 0.11em;
    color: #C59B43;
    text-transform: uppercase;
  }
  .row-name {
    margin-top: 8px;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 38px;
    font-weight: 800;
    line-height: 1.08;
    letter-spacing: -0.025em;
    color: #0B3D2E;
  }
  .row-role {
    margin-top: 8px;
    font-size: 19px;
    font-weight: 600;
    color: #4E5F59;
  }
  .row-focus {
    margin-top: 10px;
    font-size: 15.5px;
    font-weight: 500;
    line-height: 1.38;
    color: #364842;
  }
  .admin-pill {
    margin-top: 12px;
    align-self: flex-start;
    background: #0B3D2E;
    color: #E2C16B;
    border-left: 4px solid #C59B43;
    border-radius: 8px;
    padding: 8px 14px;
    font-size: 14.5px;
    font-weight: 700;
  }
</style></head>
<body>
<div class="canvas grain">
  <div class="top-bar">
    <div class="inst-lockup">
      <img class="uni-logo" src="{{ media.acu_uni_full }}" alt="Ahram Canadian University">
      <span class="inst-div"></span>
      <div class="seal-wrap"><img src="{{ media.faculty_seal }}" alt="Faculty of Pharmacy Seal"></div>
    </div>
    <span class="slide-pill emerald">03 / 07 &middot; FACULTY</span>
  </div>

  <div class="tier-header">
    <div>
      <div class="tier-kicker">TIER 03 // ORDERED BY DEPARTMENTAL SENIORITY</div>
      <h1 class="tier-title">Associate Professors</h1>
    </div>
    <div class="tier-count">03 Scholars</div>
  </div>

  <div class="stack-3">
    {% for m in assoc_profs %}
    <div class="row-card">
      <div class="row-stage">
        <span class="rank-tag">{{ m.rank_idx }}</span>
        {% if m.photo_uri %}
        <img src="{{ m.photo_uri }}" alt="{{ m.display_name }}">
        {% else %}
        <div class="monogram-stage" style="border-radius: 14px; margin-bottom: 14px;">
          <div class="monogram-initials" style="font-size: 92px;">{{ m.initials }}</div>
          <div class="monogram-sub">ASSOC. PROF.</div>
        </div>
        {% endif %}
      </div>
      <div class="row-info">
        <div class="row-kicker">{{ m.rank_idx }} &middot; ASSOCIATE PROFESSOR &middot; PH.D.</div>
        <div class="row-name">{{ m.display_name }}</div>
        <div class="row-role">{{ m.academic_title }}</div>
        {% if m.administrative_role %}
        <div class="admin-pill">{{ m.administrative_role }}</div>
        {% elif m.research_focus %}
        <div class="row-focus">{{ m.research_focus }}</div>
        {% endif %}
      </div>
    </div>
    {% endfor %}
  </div>

  <div class="foot-bar">
    <span class="accent-emerald">ACU PHARMACEUTX HUB &middot; MEET THE DEPARTMENT</span>
    <span>NEXT: ASSISTANT PROFESSORS &rarr;</span>
  </div>
</div>
</body></html>"""
)

# =============================================================================
# POST TWO — SLIDE 04: ASSISTANT PROFESSORS (8 Scholars, Exact 2x4 Grid!)
# =============================================================================
POST2_SLIDE04_TMPL = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + PORTRAIT_BASE_CSS
    + """
  .canvas {
    background: #F6F3EC;
    color: #111614;
    font-family: 'Plus Jakarta Sans', sans-serif;
    padding: 32px 42px 26px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 18px;
  }
  .tier-header {
    border-bottom: 2.5px solid #0B3D2E;
    padding-bottom: 14px;
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
  }
  .tier-kicker {
    font-family: 'JetBrains Mono', monospace;
    font-size: 14px;
    font-weight: 700;
    color: #C59B43;
    letter-spacing: 0.12em;
  }
  .tier-title {
    margin-top: 4px;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 54px;
    font-weight: 800;
    line-height: 1.0;
    letter-spacing: -0.028em;
    color: #0B3D2E;
  }
  .tier-count {
    font-family: 'Instrument Serif', serif;
    font-style: italic;
    font-size: 44px;
    color: #0B3D2E;
    line-height: 1;
  }
  .grid-2x4 {
    flex: 1;
    display: grid;
    grid-template-columns: 1fr 1fr;
    grid-template-rows: repeat(4, 1fr);
    gap: 16px;
    min-height: 0;
  }
  .h-card {
    background: #FFFFFF;
    border: 1.5px solid #D7D3C7;
    border-radius: 18px;
    overflow: hidden;
    display: flex;
    align-items: stretch;
    box-shadow: 0 6px 18px rgba(11, 61, 46, 0.05);
  }
  .h-stage {
    width: 174px;
    background: linear-gradient(180deg, #E8EFEA 0%, #D9E5DF 100%);
    display: flex;
    align-items: flex-end;
    justify-content: center;
    padding: 10px 8px 0;
    border-right: 3px solid #0B3D2E;
    flex-shrink: 0;
    overflow: hidden;
  }
  .h-stage img {
    height: 100%;
    max-width: 96%;
    object-fit: contain;
    object-position: bottom center;
    display: block;
  }
  .h-info {
    flex: 1;
    padding: 14px 20px;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }
  .h-tag {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.10em;
    color: #C59B43;
    text-transform: uppercase;
  }
  .h-name {
    margin-top: 6px;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 24.5px;
    font-weight: 800;
    line-height: 1.13;
    letter-spacing: -0.02em;
    color: #0B3D2E;
  }
  .h-role {
    margin-top: 6px;
    font-size: 14.5px;
    font-weight: 600;
    color: #4E5F59;
  }
</style></head>
<body>
<div class="canvas grain">
  <div class="top-bar">
    <div class="inst-lockup">
      <img class="uni-logo" src="{{ media.acu_uni_full }}" alt="Ahram Canadian University">
      <span class="inst-div"></span>
      <div class="seal-wrap"><img src="{{ media.faculty_seal }}" alt="Faculty of Pharmacy Seal"></div>
    </div>
    <span class="slide-pill emerald">04 / 07 &middot; FACULTY</span>
  </div>

  <div class="tier-header">
    <div>
      <div class="tier-kicker">TIER 04 // ORDERED BY DEPARTMENTAL SENIORITY</div>
      <h1 class="tier-title">Assistant Professors</h1>
    </div>
    <div class="tier-count">08 Scholars</div>
  </div>

  <div class="grid-2x4">
    {% for m in ass_profs %}
    <div class="h-card">
      <div class="h-stage" {% if not m.photo_uri %}style="padding: 10px; align-items: stretch;"{% endif %}>
        {% if m.photo_uri %}
        <img src="{{ m.photo_uri }}" alt="{{ m.display_name }}">
        {% else %}
        <div class="monogram-stage" style="border-radius: 12px;">
          <div class="monogram-initials" style="font-size: 62px;">{{ m.initials }}</div>
          <div class="monogram-sub" style="font-size: 9.5px;">ASS. PROF.</div>
        </div>
        {% endif %}
      </div>
      <div class="h-info">
        <div class="h-tag">{{ m.rank_idx }} &middot; ASS. PROF. &middot; PH.D.</div>
        <div class="h-name">{{ m.display_name }}</div>
        <div class="h-role">Assistant Professor of Pharmaceutics</div>
      </div>
    </div>
    {% endfor %}
  </div>

  <div class="foot-bar">
    <span class="accent-emerald">ACU PHARMACEUTX HUB &middot; MEET THE DEPARTMENT</span>
    <span>NEXT: ASSISTANT LECTURERS &rarr;</span>
  </div>
</div>
</body></html>"""
)

# =============================================================================
# POST TWO — SLIDE 05: ASSISTANT LECTURERS (3-Row Horizontal Prestige Cards)
# =============================================================================
POST2_SLIDE05_TMPL = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + PORTRAIT_BASE_CSS
    + """
  .canvas {
    background: #F6F3EC;
    color: #111614;
    font-family: 'Plus Jakarta Sans', sans-serif;
    padding: 32px 44px 28px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 18px;
  }
  .tier-header {
    border-bottom: 2.5px solid #0B3D2E;
    padding-bottom: 14px;
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
  }
  .tier-kicker {
    font-family: 'JetBrains Mono', monospace;
    font-size: 14px;
    font-weight: 700;
    color: #C59B43;
    letter-spacing: 0.12em;
  }
  .tier-title {
    margin-top: 4px;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 54px;
    font-weight: 800;
    line-height: 1.0;
    letter-spacing: -0.028em;
    color: #0B3D2E;
  }
  .tier-count {
    font-family: 'Instrument Serif', serif;
    font-style: italic;
    font-size: 44px;
    color: #0B3D2E;
    line-height: 1;
  }
  .stack-3 {
    flex: 1;
    display: grid;
    grid-template-rows: repeat(3, 1fr);
    gap: 18px;
    min-height: 0;
  }
  .row-card {
    background: #FFFFFF;
    border: 1.5px solid #D7D3C7;
    border-radius: 22px;
    overflow: hidden;
    display: flex;
    align-items: stretch;
    box-shadow: 0 10px 26px rgba(11, 61, 46, 0.07);
  }
  .row-stage {
    position: relative;
    width: 265px;
    background: linear-gradient(180deg, #E8EFEA 0%, #D5E2DB 100%);
    display: flex;
    align-items: flex-end;
    justify-content: center;
    padding: 12px 12px 0;
    border-right: 4px solid #C59B43;
    overflow: hidden;
    flex-shrink: 0;
  }
  .row-stage img {
    height: 98%;
    max-width: 96%;
    object-fit: contain;
    object-position: bottom center;
    display: block;
  }
  .rank-tag {
    position: absolute;
    top: 14px;
    left: 14px;
    z-index: 5;
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    font-weight: 700;
    background: #C59B43;
    color: #07261D;
    padding: 5px 11px;
    border-radius: 8px;
  }
  .row-info {
    flex: 1;
    padding: 22px 32px;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }
  .row-kicker {
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 0.11em;
    color: #C59B43;
    text-transform: uppercase;
  }
  .row-name {
    margin-top: 8px;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 38px;
    font-weight: 800;
    line-height: 1.08;
    letter-spacing: -0.025em;
    color: #0B3D2E;
  }
  .row-role {
    margin-top: 8px;
    font-size: 19px;
    font-weight: 600;
    color: #4E5F59;
  }
  .row-focus {
    margin-top: 10px;
    font-size: 15.5px;
    font-weight: 500;
    line-height: 1.38;
    color: #364842;
  }
  .dept-note {
    background: #0B3D2E;
    color: #F6F3EC;
    border-left: 5px solid #C8F542;
    border-radius: 16px;
    padding: 18px 26px;
    flex-shrink: 0;
  }
  .dn-txt {
    font-size: 17.5px;
    font-weight: 600;
    line-height: 1.36;
  }
  .dn-txt strong { color: #C8F542; }
</style></head>
<body>
<div class="canvas grain">
  <div class="top-bar">
    <div class="inst-lockup">
      <img class="uni-logo" src="{{ media.acu_uni_full }}" alt="Ahram Canadian University">
      <span class="inst-div"></span>
      <div class="seal-wrap"><img src="{{ media.faculty_seal }}" alt="Faculty of Pharmacy Seal"></div>
    </div>
    <span class="slide-pill emerald">05 / 07 &middot; EDUCATORS</span>
  </div>

  <div class="tier-header">
    <div>
      <div class="tier-kicker">TIER 05 // ORDERED BY DEPARTMENTAL SENIORITY</div>
      <h1 class="tier-title">Assistant Lecturers</h1>
    </div>
    <div class="tier-count">03 Educators</div>
  </div>

  <div class="stack-3">
    {% for m in ass_lects %}
    <div class="row-card">
      <div class="row-stage" {% if not m.photo_uri %}style="padding: 14px; align-items: stretch;"{% endif %}>
        <span class="rank-tag">{{ m.rank_idx }}</span>
        {% if m.photo_uri %}
        <img src="{{ m.photo_uri }}" alt="{{ m.display_name }}">
        {% else %}
        <div class="monogram-stage" style="border-radius: 14px;">
          <div class="monogram-initials" style="font-size: 94px;">{{ m.initials }}</div>
          <div class="monogram-sub">ASS. LECT. &middot; M.SC.</div>
        </div>
        {% endif %}
      </div>
      <div class="row-info">
        <div class="row-kicker">{{ m.rank_idx }} &middot; ASSISTANT LECTURER &middot; M.SC.</div>
        <div class="row-name">{{ m.display_name }}</div>
        <div class="row-role">Assistant Lecturer of Pharmaceutics</div>
        {% if m.research_focus %}
        <div class="row-focus">{{ m.research_focus }}</div>
        {% endif %}
      </div>
    </div>
    {% endfor %}
  </div>

  <div class="dept-note">
    <div class="dn-txt"><strong>Bridging lectures &amp; bench-side mastery:</strong> Guiding practical pharmaceutics labs and contributing to peer-reviewed drug delivery research at ACU.</div>
  </div>

  <div class="foot-bar">
    <span class="accent-emerald">ACU PHARMACEUTX HUB &middot; MEET THE DEPARTMENT</span>
    <span>NEXT: TEACHING ASSISTANTS &rarr;</span>
  </div>
</div>
</body></html>"""
)

# =============================================================================
# POST TWO — SLIDE 06: TEACHING ASSISTANTS (8 Mentors, Exact 2x4 Grid, 06 / 07)
# =============================================================================
POST2_SLIDE06_TMPL = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + PORTRAIT_BASE_CSS
    + """
  .canvas {
    background: #F6F3EC;
    color: #111614;
    font-family: 'Plus Jakarta Sans', sans-serif;
    padding: 32px 42px 26px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 18px;
  }
  .tier-header {
    border-bottom: 2.5px solid #0B3D2E;
    padding-bottom: 14px;
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
  }
  .tier-kicker {
    font-family: 'JetBrains Mono', monospace;
    font-size: 14px;
    font-weight: 700;
    color: #C59B43;
    letter-spacing: 0.12em;
  }
  .tier-title {
    margin-top: 4px;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 54px;
    font-weight: 800;
    line-height: 1.0;
    letter-spacing: -0.028em;
    color: #0B3D2E;
  }
  .tier-count {
    font-family: 'Instrument Serif', serif;
    font-style: italic;
    font-size: 44px;
    color: #0B3D2E;
    line-height: 1;
  }
  .grid-2x4 {
    flex: 1;
    display: grid;
    grid-template-columns: 1fr 1fr;
    grid-template-rows: repeat(4, 1fr);
    gap: 16px;
    min-height: 0;
  }
  .h-card {
    background: #FFFFFF;
    border: 1.5px solid #D7D3C7;
    border-radius: 18px;
    overflow: hidden;
    display: flex;
    align-items: stretch;
    box-shadow: 0 6px 18px rgba(11, 61, 46, 0.05);
  }
  .h-stage {
    width: 174px;
    background: linear-gradient(180deg, #E8EFEA 0%, #D9E5DF 100%);
    display: flex;
    align-items: flex-end;
    justify-content: center;
    padding: 10px 8px 0;
    border-right: 3px solid #0B3D2E;
    flex-shrink: 0;
    overflow: hidden;
  }
  .h-stage img {
    height: 100%;
    max-width: 96%;
    object-fit: contain;
    object-position: bottom center;
    display: block;
  }
  .h-info {
    flex: 1;
    padding: 14px 20px;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }
  .h-tag {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.10em;
    color: #C59B43;
    text-transform: uppercase;
  }
  .h-name {
    margin-top: 6px;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 26px;
    font-weight: 800;
    line-height: 1.13;
    letter-spacing: -0.02em;
    color: #0B3D2E;
  }
  .h-role {
    margin-top: 6px;
    font-size: 15px;
    font-weight: 600;
    color: #4E5F59;
  }
</style></head>
<body>
<div class="canvas grain">
  <div class="top-bar">
    <div class="inst-lockup">
      <img class="uni-logo" src="{{ media.acu_uni_full }}" alt="Ahram Canadian University">
      <span class="inst-div"></span>
      <div class="seal-wrap"><img src="{{ media.faculty_seal }}" alt="Faculty of Pharmacy Seal"></div>
    </div>
    <span class="slide-pill emerald">06 / 07 &middot; TEACHING STAFF</span>
  </div>

  <div class="tier-header">
    <div>
      <div class="tier-kicker">TIER 06 // ORDERED BY DEPARTMENTAL SENIORITY</div>
      <h1 class="tier-title">Teaching Assistants</h1>
    </div>
    <div class="tier-count">08 Mentors</div>
  </div>

  <div class="grid-2x4">
    {% for m in tas %}
    <div class="h-card">
      <div class="h-stage" {% if not m.photo_uri %}style="padding: 10px; align-items: stretch;"{% endif %}>
        {% if m.photo_uri %}
        <img src="{{ m.photo_uri }}" alt="{{ m.display_name }}">
        {% else %}
        <div class="monogram-stage" style="border-radius: 12px;">
          <div class="monogram-initials" style="font-size: 62px;">{{ m.initials }}</div>
          <div class="monogram-sub" style="font-size: 9.5px;">TEACHING ASST.</div>
        </div>
        {% endif %}
      </div>
      <div class="h-info">
        <div class="h-tag">{{ m.rank_idx }} &middot; TEACHING ASSISTANT</div>
        <div class="h-name">{{ m.display_name }}</div>
        <div class="h-role">Pharmaceutics &amp; Pharmaceutical Technology</div>
      </div>
    </div>
    {% endfor %}
  </div>

  <div class="foot-bar">
    <span class="accent-emerald">ACU PHARMACEUTX HUB &middot; MEET THE DEPARTMENT</span>
    <span>NEXT: JOIN THE CONVERSATION &rarr;</span>
  </div>
</div>
</body></html>"""
)

# =============================================================================
# POST TWO — SLIDE 07: CLOSING COMMUNITY INVITATION (07 / 07)
# =============================================================================
POST2_SLIDE07_TMPL = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + PORTRAIT_BASE_CSS
    + """
  .canvas {
    background: radial-gradient(circle at 82% 18%, #12523E 0%, #0B3D2E 48%, #07261D 100%);
    color: #FFFFFF;
    font-family: 'Plus Jakarta Sans', sans-serif;
    padding: 36px 46px 32px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .kicker {
    font-family: 'JetBrains Mono', monospace;
    font-size: 14.5px;
    font-weight: 700;
    letter-spacing: 0.14em;
    color: #C8F542;
    text-transform: uppercase;
  }
  .hero-statement {
    margin-top: 16px;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 86px;
    font-weight: 800;
    line-height: 0.99;
    letter-spacing: -0.03em;
    color: #FFFFFF;
  }
  .hero-statement .serif-gold {
    font-family: 'Instrument Serif', serif;
    font-style: italic;
    font-weight: 400;
    font-size: 102px;
    color: #E2C16B;
  }
  .statement-sub {
    margin-top: 22px;
    font-size: 23px;
    font-weight: 500;
    line-height: 1.44;
    color: rgba(246, 243, 236, 0.88);
    max-width: 920px;
  }
  .stats-band {
    background: rgba(7, 38, 29, 0.85);
    border: 2px solid #C59B43;
    border-radius: 22px;
    padding: 34px 28px;
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 0;
  }
  .stat-col {
    padding: 0 24px;
    text-align: center;
    border-right: 1.5px solid rgba(197, 155, 67, 0.35);
  }
  .stat-col:last-child { border-right: none; }
  .stat-val {
    font-family: 'Instrument Serif', serif;
    font-style: italic;
    font-size: 86px;
    line-height: 0.92;
    color: #C8F542;
  }
  .stat-lbl {
    margin-top: 10px;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 20px;
    font-weight: 700;
    color: #FFFFFF;
    line-height: 1.2;
  }
  .cta-box {
    background: #C8F542;
    color: #07261D;
    border-radius: 22px;
    padding: 34px 38px;
  }
  .cta-kicker {
    font-family: 'JetBrains Mono', monospace;
    font-size: 14px;
    font-weight: 700;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #0B3D2E;
  }
  .cta-headline {
    margin-top: 10px;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 38px;
    font-weight: 800;
    line-height: 1.12;
    letter-spacing: -0.02em;
    color: #07261D;
  }
  .cta-sub {
    margin-top: 10px;
    font-size: 19px;
    font-weight: 600;
    color: #1B3B31;
  }
</style></head>
<body>
<div class="canvas grain">
  <div class="top-bar">
    <div class="inst-lockup dark">
      <img class="uni-logo" src="{{ media.acu_uni_white }}" alt="Ahram Canadian University">
      <span class="inst-div"></span>
      <div class="seal-wrap"><img src="{{ media.faculty_seal }}" alt="Faculty of Pharmacy Seal"></div>
    </div>
    <span class="slide-pill lime">07 / 07 &middot; JOIN US</span>
  </div>

  <div>
    <div class="kicker">DEPARTMENT OF PHARMACEUTICS &amp; PHARMACEUTICAL TECHNOLOGY</div>
    <h1 class="hero-statement">One Department.<br>Every Stage of Your<br><span class="serif-gold">Pharmacy Journey.</span></h1>
    <p class="statement-sub">Driving undergraduate instruction, postgraduate mentorship, and internationally published research across drug delivery, nanotechnology, and pharmaceutical technology.</p>
  </div>

  <div class="stats-band">
    <div class="stat-col">
      <div class="stat-val">{{ total_staff }}</div>
      <div class="stat-lbl">Active Faculty &amp;<br>Teaching Staff</div>
    </div>
    <div class="stat-col">
      <div class="stat-val">{{ paper_count }}+</div>
      <div class="stat-lbl">Peer-Reviewed<br>Department Papers</div>
    </div>
    <div class="stat-col">
      <div class="stat-val">06</div>
      <div class="stat-lbl">Distinct Editorial<br>Content Pathways</div>
    </div>
  </div>

  <div class="cta-box">
    <div class="cta-kicker">SHARE THE PRIDE IN THE COMMENTS</div>
    <div class="cta-headline">Who taught your favorite pharmaceutics lecture or lab at ACU?</div>
    <div class="cta-sub">Give your mentor a shout-out below and follow ACU PharmaceutX Hub for all six pathways ahead. &darr;</div>
  </div>

  <div class="foot-bar dark">
    <span class="accent-gold">ACU PHARMACEUTX HUB &middot; SCIENTIFIC MAGAZINE</span>
    <span>fb.com/acu.pharmaceutx.hub.2026</span>
  </div>
</div>
</body></html>"""
)


def _build_preview_board(post1_paths: list[Path], post2_paths: list[Path], out_path: Path) -> None:
    """Assemble a clean 3x3 executive showcase board showing Post One (2 slides) + Post Two (7 slides)."""
    thumb_w, thumb_h = 360, 450
    pad = 24
    header_h = 110
    sub_h = 46

    cols, rows = 3, 3
    board_w = pad + cols * (thumb_w + pad)
    board_h = header_h + pad + rows * (thumb_h + sub_h + pad) + 12

    board = Image.new("RGB", (board_w, board_h), (244, 241, 234))
    draw = ImageDraw.Draw(board)
    draw.rectangle([0, 0, board_w, header_h], fill=(11, 61, 46))

    try:
        f_h1 = ImageFont.truetype("arialbd.ttf", 32)
        f_sub = ImageFont.truetype("arial.ttf", 17)
        f_lbl = ImageFont.truetype("arialbd.ttf", 14)
    except Exception:
        f_h1 = f_sub = f_lbl = ImageFont.load_default()

    draw.text((28, 22), "ACU PHARMACEUTX HUB — LAUNCH SUITE (9 ARTWORKS · 25 STAFF)", fill=(255, 255, 255), font=f_h1)
    draw.text((28, 66), "Post 1 (2 Slides: Welcome + All 6 Pathways) · Post 2 (7 Slides: Official Seniority Order) · 1080×1350 PNG", fill=(200, 245, 66), font=f_sub)

    items = [
        ("POST 1 · SLIDE 01 (WELCOME)", post1_paths[0], True),
        ("POST 1 · SLIDE 02 (ALL 6 PATHWAYS)", post1_paths[1], True),
        ("POST 2 · SLIDE 01 (TEAM MOSAIC COVER)", post2_paths[0], False),
        ("POST 2 · SLIDE 02 (HOD & 2 PROFS)", post2_paths[1], False),
        ("POST 2 · SLIDE 03 (3 ASSOC. PROFS)", post2_paths[2], False),
        ("POST 2 · SLIDE 04 (8 ASS. PROFS)", post2_paths[3], False),
        ("POST 2 · SLIDE 05 (3 ASS. LECTS)", post2_paths[4], False),
        ("POST 2 · SLIDE 06 (8 TEACHING ASSTS)", post2_paths[5], False),
        ("POST 2 · SLIDE 07 (CLOSING CTA)", post2_paths[6], False),
    ]

    for idx, (label, path, is_p1) in enumerate(items):
        r, c = divmod(idx, cols)
        x0 = pad + c * (thumb_w + pad)
        y0 = header_h + pad + r * (thumb_h + sub_h + pad)
        draw.rounded_rectangle([x0 - 2, y0 - 2, x0 + thumb_w + 2, y0 + thumb_h + sub_h], radius=12, fill=(255, 255, 255), outline=(210, 206, 196), width=2)
        im = Image.open(path).convert("RGB").resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        board.paste(im, (x0, y0))
        tag_bg = (11, 61, 46) if is_p1 else (246, 243, 236)
        tag_fg = (200, 245, 66) if is_p1 else (11, 61, 46)
        draw.rectangle([x0, y0 + thumb_h, x0 + thumb_w, y0 + thumb_h + sub_h - 4], fill=tag_bg)
        draw.text((x0 + 12, y0 + thumb_h + 14), label, fill=tag_fg, font=f_lbl)

    board.save(out_path, "PNG", optimize=True)
    logger.info("Saved preview board -> %s", out_path)


def generate_all(artifact_preview_dir: Path | None = None) -> dict[str, Any]:
    LAUNCH_DIR.mkdir(parents=True, exist_ok=True)
    raw = json.loads(FACULTY_DIRECTORY_PATH.read_text(encoding="utf-8"))
    members = raw.get("members", [])
    raw_tas = raw.get("teaching_assistants", [])

    # Partition strictly in exact 6-tier hierarchy preserving seniority order in JSON
    hod_raw = next(m for m in members if m.get("administrative_role", "").lower() == "head of department")
    professors_raw = [m for m in members if m.get("prefix") == "Prof." and m is not hod_raw]
    assoc_profs_raw = [m for m in members if m.get("prefix") == "Assoc. Prof."]
    ass_profs_raw = [m for m in members if m.get("prefix") == "Ass. Prof."]
    ass_lects_raw = [m for m in members if m.get("prefix") in ("Asst. Lect.", "Ass. Lect.")]

    hod = _prep_member(hod_raw, rank_index=1)
    professors = [_prep_member(m, rank_index=i) for i, m in enumerate(professors_raw, 1)]
    assoc_profs = [_prep_member(m, rank_index=i) for i, m in enumerate(assoc_profs_raw, 1)]
    ass_profs = [_prep_member(m, rank_index=i) for i, m in enumerate(ass_profs_raw, 1)]
    ass_lects = [_prep_member(m, prefix_override="Ass. Lect.", rank_index=i) for i, m in enumerate(ass_lects_raw, 1)]
    tas = [_prep_member(t, prefix_override="", rank_index=i) for i, t in enumerate(raw_tas, 1)]

    total_staff = 1 + len(professors) + len(assoc_profs) + len(ass_profs) + len(ass_lects) + len(tas)
    assert total_staff == 25, f"Expected 25 active members, found {total_staff}"

    # Collect first 17 available verified real portraits for the 6x3 Cover Mosaic (slot 18 = '25 ACTIVE MEMBERS' badge)
    all_ordered = [hod, *professors, *assoc_profs, *ass_profs, *ass_lects, *tas]
    mosaic_uris = [m["photo_uri"] for m in all_ordered if m["photo_uri"]][:17]

    paper_count = len(load_queue(QUEUE_CSV_PATH)) if QUEUE_CSV_PATH.exists() else 105
    font_css = load_font_face_css()
    media = load_all_media_uris()
    env = Environment(autoescape=True)

    ctx = {
        "font_css": font_css,
        "media": media,
        "hod": hod,
        "professors": professors,
        "assoc_profs": assoc_profs,
        "ass_profs": ass_profs,
        "ass_lects": ass_lects,
        "tas": tas,
        "mosaic_uris": mosaic_uris,
        "total_staff": total_staff,
        "paper_count": paper_count,
        "counts": {
            "professors": len(professors),
            "assoc_profs": len(assoc_profs),
            "ass_profs": len(ass_profs),
            "ass_lects": len(ass_lects),
            "tas": len(tas),
        },
    }

    renders = [
        ("post1_slide01_welcome_cover.png", POST1_SLIDE01_TMPL),
        ("post1_slide02_six_pathways.png", POST1_SLIDE02_PATHWAYS_TMPL),
        ("post2_slide01_cover.png", POST2_SLIDE01_TMPL),
        ("post2_slide02_leadership_professors.png", POST2_SLIDE02_TMPL),
        ("post2_slide03_associate_professors.png", POST2_SLIDE03_TMPL),
        ("post2_slide04_assistant_professors.png", POST2_SLIDE04_TMPL),
        ("post2_slide05_assistant_lecturers.png", POST2_SLIDE05_TMPL),
        ("post2_slide06_teaching_assistants.png", POST2_SLIDE06_TMPL),
        ("post2_slide07_closing.png", POST2_SLIDE07_TMPL),
    ]

    # Remove old superseded 6-slide filenames cleanly if present
    for legacy in ("post2_slide05_lecturers_and_tas.png", "post2_slide06_closing.png"):
        lp = LAUNCH_DIR / legacy
        if lp.exists():
            lp.unlink()

    fb_hd_dir = LAUNCH_DIR / "fb_hd"
    fb_hd_dir.mkdir(parents=True, exist_ok=True)
    from PIL import ImageCms, ImageFilter
    srgb_icc = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
    HD_SIZE = (1638, 2048)  # Exact 4:5 portrait at Facebook's 2048px maximum HD tier

    output_paths: list[Path] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(device_scale_factor=2)
        try:
            for fname, tmpl in renders:
                html = env.from_string(tmpl).render(**ctx)
                out_png = LAUNCH_DIR / fname
                raw_2x = LAUNCH_DIR / f"_tmp_2x_{fname}"
                page = context.new_page()
                page.set_viewport_size({"width": W, "height": H})
                try:
                    page.set_content(html, wait_until="load")
                    page.evaluate("() => document.fonts.ready")
                    page.screenshot(path=str(raw_2x), type="png")
                finally:
                    page.close()

                im = Image.open(raw_2x).convert("RGB").resize(HD_SIZE, Image.Resampling.LANCZOS)
                im = im.filter(ImageFilter.UnsharpMask(radius=0.8, percent=35, threshold=2))
                im.save(out_png, format="PNG", optimize=True, icc_profile=srgb_icc)
                out_jpg = fb_hd_dir / f"{out_png.stem}.jpg"
                im.save(
                    out_jpg,
                    format="JPEG",
                    quality=95,
                    subsampling=0,
                    optimize=True,
                    progressive=True,
                    icc_profile=srgb_icc,
                )
                raw_2x.unlink(missing_ok=True)

                output_paths.append(out_png)
                logger.info("Rendered %s (%dx%d HD PNG + 4:4:4 sRGB JPG %.0f KB)", out_png.name, HD_SIZE[0], HD_SIZE[1], out_jpg.stat().st_size / 1024)
        finally:
            context.close()
            browser.close()

    # Keep backwards-compatible alias copy for post1_welcome_cover.png
    shutil.copy2(output_paths[0], LAUNCH_DIR / "post1_welcome_cover.png")

    board_path = LAUNCH_DIR / "LAUNCH_POSTS_PREVIEW_BOARD.png"
    _build_preview_board(output_paths[:2], output_paths[2:], board_path)

    if artifact_preview_dir is not None:
        artifact_preview_dir.mkdir(parents=True, exist_ok=True)
        for legacy in ("post2_slide05_lecturers_and_tas.png", "post2_slide06_closing.png"):
            lp = artifact_preview_dir / legacy
            if lp.exists():
                lp.unlink()
        for pth in [*output_paths, LAUNCH_DIR / "post1_welcome_cover.png", board_path]:
            shutil.copy2(pth, artifact_preview_dir / pth.name)

    return {
        "post1_slides": output_paths[:2],
        "post2_slides": output_paths[2:],
        "board": board_path,
        "total_staff": total_staff,
    }


if __name__ == "__main__":
    art_dir = Path(r"C:\Users\Fady\.gemini\antigravity\brain\b6a0eff8-b507-4ed8-bd20-7b522c864fa0\launch_posts_previews")
    res = generate_all(artifact_preview_dir=art_dir)
    print("GENERATED:", len(res["post1_slides"]), "Post1 slides +", len(res["post2_slides"]), "Post2 slides +", res["board"].name)
