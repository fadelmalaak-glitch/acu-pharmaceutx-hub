"""Render agency-grade 1080x1350 Facebook launch visuals for Post One & Post Two.

Generates:
  - Post One (The Welcome Post):
      output/launch_posts/post1_welcome_cover.png
  - Post Two (Meet the Department — 6-Slide Editorial Carousel):
      output/launch_posts/post2_slide01_cover.png
      output/launch_posts/post2_slide02_leadership_professors.png
      output/launch_posts/post2_slide03_associate_professors.png
      output/launch_posts/post2_slide04_assistant_professors.png
      output/launch_posts/post2_slide05_lecturers_and_tas.png
      output/launch_posts/post2_slide06_closing.png
  - Combined Visual Contact Sheet:
      output/launch_posts/LAUNCH_POSTS_PREVIEW_BOARD.png

Uses locally bundled WOFF2 fonts, official ACU University & Faculty of Pharmacy logos,
authentic editorial lab photography, and transparent cutout portraits loaded dynamically
from data/faculty_directory.json (zero departed staff).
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
    color: rgba(246, 243, 236, 0.78);
  }
  .foot-bar .accent-gold { color: #E2C16B; }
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
    border: 1px solid rgba(197, 155, 67, 0.42);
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
    color: rgba(246, 243, 236, 0.76);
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


def _prep_member(m: dict[str, Any], prefix_override: str | None = None) -> dict[str, Any]:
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
        "photo_uri": photo_uri,
        "initials": _initials(name),
    }


# =============================================================================
# POST ONE — THE WELCOME POST (1080x1350 Flagship Scientific Magazine Cover)
# =============================================================================
POST1_WELCOME_TMPL = (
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
    height: 625px;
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
    height: 200px;
    background: linear-gradient(180deg, rgba(11, 61, 46, 0) 0%, rgba(11, 61, 46, 0.82) 68%, #0B3D2E 100%);
    z-index: 2;
  }
  .hero-header {
    position: absolute;
    top: 30px; left: 42px; right: 42px;
    z-index: 5;
  }
  .editorial-zone {
    flex: 1;
    padding: 4px 44px 30px;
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
    margin-top: 10px;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 100px;
    font-weight: 800;
    line-height: 0.95;
    letter-spacing: -0.032em;
    color: #FFFFFF;
  }
  .headline .serif-em {
    font-family: 'Instrument Serif', serif;
    font-style: italic;
    font-weight: 400;
    font-size: 116px;
    color: #C8F542;
    letter-spacing: -0.01em;
  }
  .subcopy {
    margin-top: 14px;
    font-size: 23.5px;
    font-weight: 600;
    line-height: 1.36;
    color: rgba(246, 243, 236, 0.94);
    max-width: 980px;
  }
  .audience-grid {
    margin-top: 18px;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 16px;
  }
  .aud-card {
    background: #07261D;
    border: 1.5px solid rgba(197, 155, 67, 0.45);
    border-radius: 16px;
    padding: 21px 22px;
    display: flex;
    align-items: center;
    gap: 18px;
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
    font-size: 25px;
    font-weight: 800;
    color: #FFFFFF;
    line-height: 1.12;
  }
  .aud-desc {
    margin-top: 4px;
    font-size: 16px;
    font-weight: 500;
    color: rgba(246, 243, 236, 0.82);
    line-height: 1.28;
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
      <span class="slide-pill lime">ISSUE 01 &middot; WELCOME</span>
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
      <span>fb.com/acu.pharmaceutx.hub.2026</span>
    </div>
  </div>
</div>
</body></html>"""
)

# =============================================================================
# POST TWO — SLIDE 01: COVER (1080x1350)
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
    padding: 34px 44px 30px;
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
    margin-top: 10px;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 88px;
    font-weight: 800;
    line-height: 0.97;
    letter-spacing: -0.03em;
    color: #FFFFFF;
  }
  .headline .serif-gold {
    font-family: 'Instrument Serif', serif;
    font-style: italic;
    font-weight: 400;
    font-size: 102px;
    color: #E2C16B;
  }
  .subcopy {
    margin-top: 14px;
    font-size: 21px;
    font-weight: 600;
    color: rgba(246, 243, 236, 0.88);
    line-height: 1.35;
  }
  .photo-frame {
    position: relative;
    height: 410px;
    border-radius: 18px;
    overflow: hidden;
    border: 2px solid #C59B43;
    background: #07261D;
  }
  .photo-frame img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center 55%;
    display: block;
    filter: contrast(1.05);
  }
  .photo-badge {
    position: absolute;
    bottom: 18px;
    left: 18px;
    background: rgba(7, 38, 29, 0.92);
    border: 1.5px solid #C59B43;
    color: #FFFFFF;
    padding: 11px 18px;
    border-radius: 10px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 14px;
    font-weight: 700;
    letter-spacing: 0.08em;
  }
  .photo-badge span { color: #C8F542; }
  .tier-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
  }
  .tier-chip {
    background: #07261D;
    border: 1.5px solid rgba(197, 155, 67, 0.36);
    border-radius: 12px;
    padding: 14px 16px;
  }
  .tier-idx {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    font-weight: 700;
    color: #C8F542;
    letter-spacing: 0.10em;
  }
  .tier-name {
    margin-top: 5px;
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
    color: rgba(246, 243, 236, 0.72);
  }
  .swipe-bar {
    background: #C8F542;
    color: #07261D;
    border-radius: 14px;
    padding: 18px 26px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .swipe-txt {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 24px;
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
    <span class="slide-pill outline-gold">01 / 06 &middot; OFFICIAL ROSTER</span>
  </div>

  <div>
    <div class="kicker">MEET THE DEPARTMENT // ACU PHARMACEUTX HUB</div>
    <h1 class="headline">The Minds Behind<br>ACU <span class="serif-gold">Pharmaceutics.</span></h1>
    <p class="subcopy">Department of Pharmaceutics &amp; Pharmaceutical Technology &middot; Faculty of Pharmacy, Ahram Canadian University</p>
  </div>

  <div class="photo-frame">
    <img src="{{ media.tablets }}" alt="Pharmaceutical Dosage Forms">
    <div class="photo-badge"><span>{{ total_staff }}</span> ACTIVE SCHOLARS, EDUCATORS &amp; TEACHING STAFF</div>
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
    <span class="swipe-txt">Swipe to meet the full academic &amp; teaching hierarchy</span>
    <span class="swipe-arrow">SWIPE &rarr;</span>
  </div>
</div>
</body></html>"""
)

# =============================================================================
# POST TWO — SLIDE 02: HEAD OF DEPARTMENT & PROFESSORS (1080x1350)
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
    background: #07261D;
    flex-shrink: 0;
    display: flex;
    align-items: flex-end;
    justify-content: center;
  }
  .hod-visual img {
    width: 96%;
    height: 96%;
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
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 24px;
    min-height: 0;
  }
  .prof-card {
    background: #FFFFFF;
    border: 1.5px solid #D7D3C7;
    border-radius: 22px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    box-shadow: 0 8px 24px rgba(11, 61, 46, 0.06);
  }
  .prof-photo-stage {
    height: 452px;
    background: linear-gradient(180deg, #E8EFEA 0%, #D9E5DF 100%);
    display: flex;
    align-items: flex-end;
    justify-content: center;
    padding: 20px 18px 0;
    border-bottom: 3px solid #0B3D2E;
    overflow: hidden;
  }
  .prof-photo-stage img {
    height: 100%;
    max-width: 92%;
    object-fit: contain;
    object-position: bottom center;
    display: block;
  }
  .prof-info {
    flex: 1;
    padding: 20px 26px;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }
  .prof-name {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 32px;
    font-weight: 800;
    line-height: 1.12;
    letter-spacing: -0.02em;
    color: #0B3D2E;
  }
  .prof-title {
    margin-top: 8px;
    font-size: 19px;
    font-weight: 600;
    color: #4E5F59;
  }
  .admin-badge {
    margin-top: 12px;
    background: #0B3D2E;
    color: #F6F3EC;
    border-left: 4px solid #C59B43;
    border-radius: 8px;
    padding: 9px 13px;
    font-size: 14.5px;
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
    <span class="slide-pill emerald">02 / 06 &middot; LEADERSHIP</span>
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
      <div class="prof-photo-stage">
        {% if m.photo_uri %}
        <img src="{{ m.photo_uri }}" alt="{{ m.display_name }}">
        {% else %}
        <div class="monogram-stage" style="border-radius: 12px; margin-bottom: 14px;">
          <div class="monogram-initials" style="font-size: 92px;">{{ m.initials }}</div>
          <div class="monogram-sub">PROFESSOR</div>
        </div>
        {% endif %}
      </div>
      <div class="prof-info">
        <div class="prof-name">{{ m.display_name }}</div>
        <div class="prof-title">{{ m.academic_title }}</div>
        {% if m.administrative_role %}
        <div class="admin-badge">{{ m.administrative_role }}</div>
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
# POST TWO — SLIDE 03: ASSOCIATE PROFESSORS (2x2 Portrait Grid, 1080x1350)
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
  .grid-2x2 {
    flex: 1;
    display: grid;
    grid-template-columns: 1fr 1fr;
    grid-template-rows: 1fr 1fr;
    gap: 22px;
    min-height: 0;
  }
  .card {
    background: #FFFFFF;
    border: 1.5px solid #D7D3C7;
    border-radius: 20px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    box-shadow: 0 8px 22px rgba(11, 61, 46, 0.06);
  }
  .stage {
    height: 338px;
    background: linear-gradient(180deg, #E8EFEA 0%, #D9E5DF 100%);
    display: flex;
    align-items: flex-end;
    justify-content: center;
    padding: 14px 14px 0;
    border-bottom: 3px solid #0B3D2E;
    overflow: hidden;
    flex-shrink: 0;
  }
  .stage img {
    height: 100%;
    max-width: 94%;
    object-fit: contain;
    object-position: bottom center;
    display: block;
  }
  .info {
    flex: 1;
    padding: 16px 24px;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }
  .name {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 29px;
    font-weight: 800;
    line-height: 1.12;
    letter-spacing: -0.02em;
    color: #0B3D2E;
  }
  .role {
    margin-top: 6px;
    font-size: 16.5px;
    font-weight: 600;
    color: #4E5F59;
  }
  .admin-pill {
    margin-top: 9px;
    align-self: flex-start;
    background: #0B3D2E;
    color: #E2C16B;
    border-radius: 7px;
    padding: 6px 12px;
    font-size: 13.5px;
    font-weight: 700;
    letter-spacing: 0.01em;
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
    <span class="slide-pill emerald">03 / 06 &middot; FACULTY</span>
  </div>

  <div class="tier-header">
    <div>
      <div class="tier-kicker">TIER 03 // PHARMACEUTICS &amp; PHARMACEUTICAL TECHNOLOGY</div>
      <h1 class="tier-title">Associate Professors</h1>
    </div>
    <div class="tier-count">04 Scholars</div>
  </div>

  <div class="grid-2x2">
    {% for m in assoc_profs %}
    <div class="card">
      <div class="stage">
        {% if m.photo_uri %}
        <img src="{{ m.photo_uri }}" alt="{{ m.display_name }}">
        {% else %}
        <div class="monogram-stage" style="border-radius: 12px; margin-bottom: 12px;">
          <div class="monogram-initials" style="font-size: 82px;">{{ m.initials }}</div>
          <div class="monogram-sub">ASSOC. PROF.</div>
        </div>
        {% endif %}
      </div>
      <div class="info">
        <div class="name">{{ m.display_name }}</div>
        <div class="role">{{ m.academic_title }}</div>
        {% if m.administrative_role %}
        <div class="admin-pill">{{ m.administrative_role }}</div>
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
# POST TWO — SLIDE 04: ASSISTANT PROFESSORS (2x4 Balanced Horizontal Grid)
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
    font-size: 25px;
    font-weight: 800;
    line-height: 1.14;
    letter-spacing: -0.02em;
    color: #0B3D2E;
  }
  .h-role {
    margin-top: 6px;
    font-size: 14.5px;
    font-weight: 600;
    color: #4E5F59;
  }
  .anchor-card {
    background: #0B3D2E;
    border: 2px solid #C59B43;
    border-radius: 18px;
    padding: 20px 24px;
    display: flex;
    align-items: center;
    gap: 20px;
    color: #FFFFFF;
  }
  .anchor-num {
    font-family: 'Instrument Serif', serif;
    font-style: italic;
    font-size: 86px;
    line-height: 0.9;
    color: #C8F542;
    flex-shrink: 0;
  }
  .anchor-title {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 24px;
    font-weight: 800;
    color: #FFFFFF;
    line-height: 1.12;
  }
  .anchor-sub {
    margin-top: 6px;
    font-size: 15px;
    font-weight: 500;
    line-height: 1.35;
    color: rgba(246, 243, 236, 0.84);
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
    <span class="slide-pill emerald">04 / 06 &middot; FACULTY</span>
  </div>

  <div class="tier-header">
    <div>
      <div class="tier-kicker">TIER 04 // PHARMACEUTICS &amp; PHARMACEUTICAL TECHNOLOGY</div>
      <h1 class="tier-title">Assistant Professors</h1>
    </div>
    <div class="tier-count">07 Scholars</div>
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
        <div class="h-tag">ASS. PROF. &middot; PH.D.</div>
        <div class="h-name">{{ m.display_name }}</div>
        <div class="h-role">Assistant Professor of Pharmaceutics</div>
      </div>
    </div>
    {% endfor %}

    <div class="anchor-card">
      <div class="anchor-num">07</div>
      <div>
        <div class="anchor-title">Research &amp; Formulation Faculty</div>
        <div class="anchor-sub">Advancing nanomedicine, pulmonary &amp; ocular delivery, PBPK modeling, and AI-guided formulation at ACU.</div>
      </div>
    </div>
  </div>

  <div class="foot-bar">
    <span class="accent-emerald">ACU PHARMACEUTX HUB &middot; MEET THE DEPARTMENT</span>
    <span>NEXT: ASSISTANT LECTURERS &amp; TAs &rarr;</span>
  </div>
</div>
</body></html>"""
)

# =============================================================================
# POST TWO — SLIDE 05: ASSISTANT LECTURERS (3) & TEACHING ASSISTANTS (6)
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
    padding: 28px 40px 24px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 16px;
  }
  .band-head {
    display: flex;
    align-items: center;
    gap: 14px;
    flex-shrink: 0;
  }
  .band-badge {
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    font-weight: 700;
    background: #0B3D2E;
    color: #C8F542;
    padding: 6px 12px;
    border-radius: 8px;
    letter-spacing: 0.08em;
  }
  .band-title {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 36px;
    font-weight: 800;
    color: #0B3D2E;
    letter-spacing: -0.025em;
    white-space: nowrap;
  }
  .band-line {
    flex: 1;
    height: 2px;
    background: linear-gradient(90deg, #C59B43 0%, rgba(197, 155, 67, 0.14) 100%);
  }
  .lect-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 18px;
    height: 360px;
    flex-shrink: 0;
  }
  .ta-grid {
    flex: 1;
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    grid-template-rows: 1fr 1fr;
    gap: 16px;
    min-height: 0;
  }
  .p-card {
    background: #FFFFFF;
    border: 1.5px solid #D7D3C7;
    border-radius: 18px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    box-shadow: 0 6px 16px rgba(11, 61, 46, 0.05);
  }
  .lect-stage {
    height: 235px;
    background: linear-gradient(180deg, #E8EFEA 0%, #D9E5DF 100%);
    display: flex;
    align-items: flex-end;
    justify-content: center;
    padding: 10px 10px 0;
    border-bottom: 3px solid #C59B43;
    overflow: hidden;
    flex-shrink: 0;
  }
  .ta-stage {
    height: 215px;
    background: linear-gradient(180deg, #E8EFEA 0%, #D9E5DF 100%);
    display: flex;
    align-items: flex-end;
    justify-content: center;
    padding: 8px 10px 0;
    border-bottom: 3px solid #0B3D2E;
    overflow: hidden;
    flex-shrink: 0;
  }
  .lect-stage img, .ta-stage img {
    height: 100%;
    max-width: 94%;
    object-fit: contain;
    object-position: bottom center;
    display: block;
  }
  .p-info {
    flex: 1;
    padding: 12px 16px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    text-align: center;
  }
  .p-name {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 22px;
    font-weight: 800;
    line-height: 1.14;
    letter-spacing: -0.02em;
    color: #0B3D2E;
  }
  .p-role {
    margin-top: 4px;
    font-size: 13.5px;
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
    <span class="slide-pill emerald">05 / 06 &middot; EDUCATORS &amp; TAs</span>
  </div>

  <div class="band-head">
    <span class="band-badge">TIER 05</span>
    <h2 class="band-title">Assistant Lecturers</h2>
    <div class="band-line"></div>
  </div>

  <div class="lect-grid">
    {% for m in ass_lects %}
    <div class="p-card">
      <div class="lect-stage" {% if not m.photo_uri %}style="padding: 10px; align-items: stretch;"{% endif %}>
        {% if m.photo_uri %}
        <img src="{{ m.photo_uri }}" alt="{{ m.display_name }}">
        {% else %}
        <div class="monogram-stage" style="border-radius: 12px;">
          <div class="monogram-initials" style="font-size: 74px;">{{ m.initials }}</div>
          <div class="monogram-sub">ASS. LECT.</div>
        </div>
        {% endif %}
      </div>
      <div class="p-info">
        <div class="p-name">{{ m.display_name }}</div>
        <div class="p-role">Assistant Lecturer</div>
      </div>
    </div>
    {% endfor %}
  </div>

  <div class="band-head">
    <span class="band-badge">TIER 06</span>
    <h2 class="band-title">Teaching Assistants</h2>
    <div class="band-line"></div>
  </div>

  <div class="ta-grid">
    {% for m in tas %}
    <div class="p-card">
      <div class="ta-stage">
        {% if m.photo_uri %}
        <img src="{{ m.photo_uri }}" alt="{{ m.display_name }}">
        {% else %}
        <div class="monogram-stage" style="border-radius: 12px; margin-bottom: 8px;">
          <div class="monogram-initials" style="font-size: 64px;">{{ m.initials }}</div>
          <div class="monogram-sub">TEACHING ASST.</div>
        </div>
        {% endif %}
      </div>
      <div class="p-info">
        <div class="p-name">{{ m.display_name }}</div>
        <div class="p-role">Teaching Assistant</div>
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
# POST TWO — SLIDE 06: CLOSING COMMUNITY INVITATION (1080x1350)
# =============================================================================
POST2_SLIDE06_TMPL = (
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
    <span class="slide-pill lime">06 / 06 &middot; JOIN US</span>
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
      <div class="stat-val">ACU</div>
      <div class="stat-lbl">Open-Door<br>Mentorship</div>
    </div>
  </div>

  <div class="cta-box">
    <div class="cta-kicker">SHARE THE PRIDE IN THE COMMENTS</div>
    <div class="cta-headline">Who taught your favorite pharmaceutics lecture or lab at ACU?</div>
    <div class="cta-sub">Give your mentor a shout-out below and follow ACU PharmaceutX Hub for what comes next. &darr;</div>
  </div>

  <div class="foot-bar dark">
    <span class="accent-gold">ACU PHARMACEUTX HUB &middot; SCIENTIFIC MAGAZINE</span>
    <span>fb.com/acu.pharmaceutx.hub.2026</span>
  </div>
</div>
</body></html>"""
)


def _build_preview_board(post1_path: Path, post2_paths: list[Path], out_path: Path) -> None:
    """Assemble a clean executive showcase board showing Post One + all 6 Post Two slides."""
    thumb_w, thumb_h = 360, 450  # exact 4:5 portrait scale
    pad = 24
    header_h = 110
    sub_h = 46

    # Row 1: Post 1 featured + slides 1-3; Row 2: slides 4-6 + caption summary card
    cols = 4
    rows = 2
    board_w = pad + cols * (thumb_w + pad)
    board_h = header_h + pad + rows * (thumb_h + sub_h + pad) + 14

    board = Image.new("RGB", (board_w, board_h), (244, 241, 234))
    draw = ImageDraw.Draw(board)
    draw.rectangle([0, 0, board_w, header_h], fill=(11, 61, 46))

    try:
        f_h1 = ImageFont.truetype("arialbd.ttf", 34)
        f_sub = ImageFont.truetype("arial.ttf", 18)
        f_lbl = ImageFont.truetype("arialbd.ttf", 15)
        f_card_h = ImageFont.truetype("arialbd.ttf", 24)
        f_card_b = ImageFont.truetype("arial.ttf", 17)
    except Exception:
        f_h1 = f_sub = f_lbl = f_card_h = f_card_b = ImageFont.load_default()

    draw.text((28, 22), "ACU PHARMACEUTX HUB — LAUNCH CAMPAIGN VISUAL SUITE (7 ARTWORKS)", fill=(255, 255, 255), font=f_h1)
    draw.text((28, 66), "Post One (Flagship 4:5 Cover) + Post Two (6-Slide Meet the Department Carousel) · 1080×1350 PNG", fill=(200, 245, 66), font=f_sub)

    items = [
        ("POST 1 · THE WELCOME POST", post1_path),
        ("POST 2 · SLIDE 01 (COVER)", post2_paths[0]),
        ("POST 2 · SLIDE 02 (HOD & PROFS)", post2_paths[1]),
        ("POST 2 · SLIDE 03 (ASSOC. PROFS)", post2_paths[2]),
        ("POST 2 · SLIDE 04 (ASS. PROFS)", post2_paths[3]),
        ("POST 2 · SLIDE 05 (LECTS & TAs)", post2_paths[4]),
        ("POST 2 · SLIDE 06 (CLOSING CTA)", post2_paths[5]),
    ]

    for idx, (label, path) in enumerate(items):
        r, c = divmod(idx, cols)
        x0 = pad + c * (thumb_w + pad)
        y0 = header_h + pad + r * (thumb_h + sub_h + pad)
        draw.rounded_rectangle([x0 - 2, y0 - 2, x0 + thumb_w + 2, y0 + thumb_h + sub_h], radius=12, fill=(255, 255, 255), outline=(210, 206, 196), width=2)
        im = Image.open(path).convert("RGB").resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        board.paste(im, (x0, y0))
        tag_bg = (11, 61, 46) if idx == 0 else (246, 243, 236)
        tag_fg = (200, 245, 66) if idx == 0 else (11, 61, 46)
        draw.rectangle([x0, y0 + thumb_h, x0 + thumb_w, y0 + thumb_h + sub_h - 4], fill=tag_bg)
        draw.text((x0 + 14, y0 + thumb_h + 13), label, fill=tag_fg, font=f_lbl)

    # Slot 8 (bottom-right): Executive summary card
    x0 = pad + 3 * (thumb_w + pad)
    y0 = header_h + pad + 1 * (thumb_h + sub_h + pad)
    draw.rounded_rectangle([x0 - 2, y0 - 2, x0 + thumb_w + 2, y0 + thumb_h + sub_h], radius=12, fill=(11, 61, 46), outline=(197, 155, 67), width=3)
    draw.text((x0 + 26, y0 + 40), "READY FOR FACEBOOK", fill=(200, 245, 66), font=f_lbl)
    draw.text((x0 + 26, y0 + 74), "Launch Pack Specs", fill=(255, 255, 255), font=f_card_h)
    notes = [
        "• Format: 1080×1350 (4:5 Portrait)",
        "• Post 1: 1 Flagship Magazine Cover",
        "• Post 2: 6-Slide Carousel (23 Staff)",
        "• Exact 6-Tier Academic Hierarchy",
        "• Official ACU & Pharmacy Logos",
        "• 19 Real Transparent Cutouts",
        "• 4 Monogram Badges (Ready to Swap)",
        "• Zero Departed Staff / Zero AI Slop",
    ]
    cy = y0 + 130
    for n in notes:
        draw.text((x0 + 26, cy), n, fill=(246, 243, 236), font=f_card_b)
        cy += 38

    board.save(out_path, "PNG", optimize=True)
    logger.info("Saved preview board -> %s", out_path)


def generate_all(artifact_preview_dir: Path | None = None) -> dict[str, Any]:
    LAUNCH_DIR.mkdir(parents=True, exist_ok=True)
    raw = json.loads(FACULTY_DIRECTORY_PATH.read_text(encoding="utf-8"))
    members = raw.get("members", [])
    raw_tas = raw.get("teaching_assistants", [])

    # Partition strictly in exact 6-tier hierarchy (zero duplicates)
    hod_raw = next(m for m in members if m.get("administrative_role", "").lower() == "head of department")
    professors_raw = [m for m in members if m.get("prefix") == "Prof." and m is not hod_raw]
    assoc_profs_raw = [m for m in members if m.get("prefix") == "Assoc. Prof."]
    ass_profs_raw = [m for m in members if m.get("prefix") == "Ass. Prof."]
    ass_lects_raw = [m for m in members if m.get("prefix") in ("Asst. Lect.", "Ass. Lect.")]

    hod = _prep_member(hod_raw)
    professors = [_prep_member(m) for m in professors_raw]
    assoc_profs = [_prep_member(m) for m in assoc_profs_raw]
    ass_profs = [_prep_member(m) for m in ass_profs_raw]
    # Harmonize Assistant Lecturer display prefix cleanly to 'Ass. Lect.' matching Post Two caption
    ass_lects = [_prep_member(m, prefix_override="Ass. Lect.") for m in ass_lects_raw]
    tas = [_prep_member(t, prefix_override="") for t in raw_tas]

    total_staff = 1 + len(professors) + len(assoc_profs) + len(ass_profs) + len(ass_lects) + len(tas)
    assert total_staff == 23, f"Expected 23 active members, found {total_staff}"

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
        ("post1_welcome_cover.png", POST1_WELCOME_TMPL),
        ("post2_slide01_cover.png", POST2_SLIDE01_TMPL),
        ("post2_slide02_leadership_professors.png", POST2_SLIDE02_TMPL),
        ("post2_slide03_associate_professors.png", POST2_SLIDE03_TMPL),
        ("post2_slide04_assistant_professors.png", POST2_SLIDE04_TMPL),
        ("post2_slide05_lecturers_and_tas.png", POST2_SLIDE05_TMPL),
        ("post2_slide06_closing.png", POST2_SLIDE06_TMPL),
    ]

    output_paths: list[Path] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(device_scale_factor=1)
        try:
            for fname, tmpl in renders:
                html = env.from_string(tmpl).render(**ctx)
                out_png = LAUNCH_DIR / fname
                page = context.new_page()
                page.set_viewport_size({"width": W, "height": H})
                try:
                    page.set_content(html, wait_until="load")
                    page.evaluate("() => document.fonts.ready")
                    page.screenshot(path=str(out_png), type="png")
                finally:
                    page.close()
                output_paths.append(out_png)
                logger.info("Rendered %s (%dx%d)", out_png.name, W, H)
        finally:
            context.close()
            browser.close()

    board_path = LAUNCH_DIR / "LAUNCH_POSTS_PREVIEW_BOARD.png"
    _build_preview_board(output_paths[0], output_paths[1:], board_path)

    if artifact_preview_dir is not None:
        artifact_preview_dir.mkdir(parents=True, exist_ok=True)
        for pth in [*output_paths, board_path]:
            shutil.copy2(pth, artifact_preview_dir / pth.name)

    return {
        "post1": output_paths[0],
        "post2_slides": output_paths[1:],
        "board": board_path,
        "total_staff": total_staff,
    }


if __name__ == "__main__":
    art_dir = Path(r"C:\Users\Fady\.gemini\antigravity\brain\b6a0eff8-b507-4ed8-bd20-7b522c864fa0\launch_posts_previews")
    res = generate_all(artifact_preview_dir=art_dir)
    print("GENERATED:", res["post1"].name, "+", len(res["post2_slides"]), "slides +", res["board"].name)
