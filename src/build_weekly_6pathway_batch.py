"""Build the 6-Pathway Master Weekly Editorial Queue (12 posts / 6 weeks / 2 full cycles)
and render every post at 2x Retina 2048x2048 HD (4:4:4 sRGB JPEG + PNG).

Cadence: Strictly 2 days/week — Monday & Thursday (7:00-8:30 PM Cairo time + 7-38 min jitter).
Pathway Rotation (3 weeks = 1 full 6-pathway cycle):
  Week 1: Mon P02 (Research Spotlight)  | Thu P03 (Learning 101 Cheat-Sheet)
  Week 2: Mon P01 (Future Frontiers)    | Thu P04 (Student Corner Quiz)
  Week 3: Mon P05 (Career & Skills)     | Thu P06 (Department & Magazine)
  Week 4-6: Cycle 2 repeats cleanly across all 6 pathways.

Compliance:
  - Every caption is checked through src/draft_posts.lint_caption() (0 AI clichés, 0 'Journal' misuse).
  - Every post defaults to Approval_Status = PENDING_APPROVAL (Human Approval Gate).
  - Locked Edition C emerald-bezel seal + full-res ACU University & Faculty of Pharmacy logos in every footer.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path
from typing import Any

import pandas as pd
from jinja2 import Environment
from PIL import Image, ImageCms, ImageDraw, ImageFilter, ImageFont
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))

from brand_templates_p1_p3 import BASE_RESET, TEMPLATES_P1_P3
from brand_templates_p4_p6 import TEMPLATES_P4_P6
from brand_tokens import load_all_media_uris, load_font_face_css
from config import (
    FACEBOOK_PAGE_URL,
    IMAGES_DIR,
    QUEUE_CSV_PATH,
    ROOT_DIR,
    WEEKLY_IMAGES_DIR,
    WEEKLY_PREVIEW_PATH,
    WEEKLY_QUEUE_COLUMNS,
    WEEKLY_QUEUE_CSV_PATH,
    cairo_now,
    ensure_dirs,
    get_logger,
    load_queue,
    save_queue,
    save_weekly_queue,
)
from draft_posts import lint_caption
from generate_visuals import render_cards

logger = get_logger("build_weekly_6pathway_batch")

# =============================================================================
# PARAMETERIZED AGENCY-APPROVED TEMPLATES (P1_T1, P4_T1, P5_T1, P6_T1)
# (P3_T1, P3_T3, P6_T2 render directly from our approved template dictionaries;
#  P2_T1 renders directly via src/generate_visuals.py with real faculty portraits)
# =============================================================================

P1_T1_DYNAMIC = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + BASE_RESET
    + """
  .canvas {
    background: #F7F6F2;
    color: #111614;
    font-family: 'Plus Jakarta Sans', sans-serif;
    display: flex;
    flex-direction: column;
    padding: 30px 34px 24px;
  }
  .top-meta {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-bottom: 14px;
    border-bottom: 2px solid #111614;
  }
  .tag-lime {
    background: #C8F542;
    color: #0B3D2E;
    font-family: 'JetBrains Mono', monospace;
    font-size: 13.5px;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 7px 15px;
    border-radius: 5px;
    border: 1.5px solid #0B3D2E;
  }
  .issue-idx {
    font-family: 'JetBrains Mono', monospace;
    font-size: 13.5px;
    font-weight: 700;
    color: #4E5F59;
    letter-spacing: 0.08em;
  }
  .headline {
    margin-top: 20px;
    font-family: 'Space Grotesk', sans-serif;
    font-size: {{ headline_size | default(68) }}px;
    font-weight: 700;
    line-height: 1.02;
    letter-spacing: -0.035em;
    color: #0B3D2E;
  }
  .headline span.ink { color: #111614; }
  .mid-grid {
    margin-top: 22px;
    flex: 1;
    display: grid;
    grid-template-columns: 1.32fr 0.68fr;
    gap: 20px;
    min-height: 0;
  }
  .photo-frame {
    border-radius: 12px;
    overflow: hidden;
    border: 1.5px solid #111614;
    position: relative;
    background: #E5E8E6;
  }
  .photo-frame img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
    filter: contrast(1.04) saturate(0.96);
  }
  .photo-caption {
    position: absolute;
    bottom: 14px;
    left: 14px;
    background: rgba(17, 22, 20, 0.86);
    color: #F7F6F2;
    font-family: 'JetBrains Mono', monospace;
    font-size: 11.5px;
    padding: 6px 11px;
    border-radius: 4px;
    letter-spacing: 0.05em;
  }
  .side-col {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 18px;
  }
  .stat-card {
    background: #0B3D2E;
    color: #F7F6F2;
    border-radius: 12px;
    padding: 24px 22px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    flex: 1;
  }
  .stat-k {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    color: #C8F542;
    letter-spacing: 0.1em;
    text-transform: uppercase;
  }
  .stat-big {
    font-family: 'Space Grotesk', sans-serif;
    font-size: {{ stat_size | default(62) }}px;
    font-weight: 700;
    line-height: 1;
    letter-spacing: -0.03em;
    margin: 12px 0 10px;
    color: #FFFFFF;
  }
  .stat-desc {
    font-size: 18.5px;
    line-height: 1.42;
    color: rgba(247, 246, 242, 0.92);
    font-weight: 500;
  }
  .takeaway-mini {
    background: #FFFFFF;
    border: 1.5px solid #111614;
    border-radius: 12px;
    padding: 20px 20px;
  }
  .takeaway-mini .lbl {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: #0B3D2E;
  }
  .takeaway-mini p {
    margin-top: 8px;
    font-size: 17px;
    line-height: 1.44;
    color: #1F2B27;
    font-weight: 600;
  }
  .foot {
    margin-top: 18px;
    padding-top: 14px;
    border-top: 1.5px solid rgba(17, 22, 20, 0.18);
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .brand-txt { font-weight: 800; font-size: 15px; color: #0B3D2E; letter-spacing: -0.01em; }
  .brand-sub { font-family: 'JetBrains Mono', monospace; font-size: 11.5px; color: #4E5F59; }
</style></head>
<body>
<div class="canvas grain">
  <div class="top-meta">
    <span class="tag-lime">PATHWAY 01 &middot; FUTURE FRONTIERS</span>
    <span class="issue-idx">{{ issue_idx }}</span>
  </div>

  <h1 class="headline">{{ headline_html | safe }}</h1>

  <div class="mid-grid">
    <div class="photo-frame">
      <img src="{{ photo_uri }}" alt="{{ photo_alt }}">
      <div class="photo-caption">{{ photo_caption }}</div>
    </div>
    <div class="side-col">
      <div class="stat-card">
        <div class="stat-k">{{ stat_k }}</div>
        <div class="stat-big">{{ stat_big }}</div>
        <div class="stat-desc">{{ stat_desc }}</div>
      </div>
      <div class="takeaway-mini">
        <div class="lbl">{{ takeaway_lbl }}</div>
        <p>{{ takeaway_text }}</p>
      </div>
    </div>
  </div>

  <div class="foot">
    <div class="brand-mini">
      <img class="emb" src="{{ media.logo_emblem }}" alt="">
      <div>
        <div class="brand-txt">ACU PharmaceutX Hub</div>
        <div class="brand-sub">fb.com/acu.pharmaceutx.hub.2026</div>
      </div>
    </div>
    <div class="inst-lockup">
      <img class="uni-logo" src="{{ media.acu_uni_full }}" alt="Ahram Canadian University">
      <span class="inst-div"></span>
      <img class="fac-seal" src="{{ media.faculty_seal }}" alt="Faculty of Pharmacy ACU">
    </div>
  </div>
</div>
</body></html>"""
)

P4_T1_DYNAMIC = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + BASE_RESET
    + """
  .canvas {
    background: #0B3D2E;
    color: #FFFFFF;
    font-family: 'Plus Jakarta Sans', sans-serif;
    padding: 30px 34px 24px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .top { display: flex; align-items: center; justify-content: space-between; }
  .q-tag {
    background: #E8563A;
    color: #FFFFFF;
    font-family: 'JetBrains Mono', monospace;
    font-size: 13.5px;
    font-weight: 700;
    padding: 8px 16px;
    border-radius: 999px;
    letter-spacing: 0.08em;
  }
  .counter {
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    color: #C8F542;
    font-weight: 700;
  }
  .prompt {
    margin-top: 18px;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: {{ prompt_size | default(62) }}px;
    font-weight: 800;
    line-height: 1.03;
    letter-spacing: -0.03em;
    color: #FFFFFF;
  }
  .prompt span { color: #C8F542; }
  .context {
    margin-top: 12px;
    font-size: 21.5px;
    color: rgba(255, 255, 255, 0.88);
    font-weight: 600;
  }
  .options {
    margin-top: 20px;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 16px;
    flex: 1;
  }
  .opt {
    background: #FFFFFF;
    color: #111614;
    border-radius: 16px;
    padding: 24px 26px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 14px;
  }
  .opt-letter {
    width: 52px;
    height: 52px;
    border-radius: 11px;
    background: #0B3D2E;
    color: #C8F542;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 26px;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .opt-title {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 32px;
    font-weight: 800;
    color: #0B3D2E;
    line-height: 1.12;
  }
  .opt-sub {
    margin-top: 6px;
    font-size: 18.5px;
    color: #32443E;
    font-weight: 600;
    line-height: 1.38;
  }
  .cta-bar {
    margin-top: 22px;
    background: #07261D;
    border: 1.5px solid #C8F542;
    border-radius: 12px;
    padding: 16px 24px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .cta-txt {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 20.5px;
    font-weight: 700;
    color: #C8F542;
  }
  .foot { margin-top: 18px; display: flex; align-items: center; justify-content: space-between; }
</style></head>
<body>
<div class="canvas grain">
  <div class="top">
    <span class="q-tag">{{ quiz_tag }}</span>
    <span class="counter">{{ series_meta }}</span>
  </div>
  <div>
    <h1 class="prompt">{{ prompt_html | safe }}</h1>
    <div class="context">{{ context_line }}</div>
  </div>
  <div class="options">
    {% for opt in options %}
    <div class="opt">
      <div class="opt-letter">{{ opt.letter }}</div>
      <div>
        <div class="opt-title">{{ opt.title }}</div>
        <div class="opt-sub">{{ opt.sub }}</div>
      </div>
    </div>
    {% endfor %}
  </div>
  <div class="cta-bar">
    <span class="cta-txt">{{ cta_text }}</span>
    <span style="font-family:'JetBrains Mono',monospace;font-size:12px;color:#FFFFFF;">{{ cta_hash }}</span>
  </div>
  <div class="foot">
    <div class="brand-mini brand-mini-dark">
      <img class="emb" src="{{ media.logo_emblem }}" alt="">
      <div>
        <div style="font-weight:800;font-size:15px;color:#FFFFFF;">ACU PharmaceutX Hub</div>
        <div style="font-family:'JetBrains Mono',monospace;font-size:11px;color:rgba(255,255,255,0.72);">fb.com/acu.pharmaceutx.hub.2026</div>
      </div>
    </div>
    <div class="inst-lockup dark">
      <img class="uni-logo" src="{{ media.acu_uni_white }}" alt="Ahram Canadian University">
      <span class="inst-div"></span>
      <img class="fac-seal" src="{{ media.faculty_seal }}" alt="Faculty of Pharmacy ACU">
    </div>
  </div>
</div>
</body></html>"""
)

P5_T1_DYNAMIC = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + BASE_RESET
    + """
  .canvas {
    background: #FFFFFF;
    color: #111614;
    font-family: 'Plus Jakarta Sans', sans-serif;
    padding: 30px 36px 24px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .top { display: flex; align-items: center; justify-content: space-between; }
  .tag {
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    font-weight: 700;
    color: #07261D;
    background: #C59B43;
    padding: 7px 14px;
    border-radius: 6px;
    letter-spacing: 0.08em;
  }
  .headline {
    margin-top: 16px;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: {{ headline_size | default(62) }}px;
    font-weight: 800;
    line-height: 1.02;
    letter-spacing: -0.03em;
    color: #111614;
  }
  .headline span { color: #0B3D2E; }
  .timeline {
    margin-top: 20px;
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    position: relative;
    padding-left: 26px;
    border-left: 3.5px solid #0B3D2E;
    margin-left: 14px;
    gap: 14px;
  }
  .step {
    flex: 1;
    position: relative;
    background: #F4F7F5;
    border: 1.5px solid #D2DDD7;
    border-radius: 14px;
    padding: 18px 24px;
    display: flex;
    align-items: center;
    gap: 22px;
  }
  .step::before {
    content: "";
    position: absolute;
    left: -35px;
    top: 50%;
    transform: translateY(-50%);
    width: 15px;
    height: 15px;
    border-radius: 50%;
    background: #C59B43;
    border: 3px solid #0B3D2E;
  }
  .step-num {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 40px;
    font-weight: 700;
    color: #0B3D2E;
    min-width: 60px;
  }
  .step-t { font-size: 24px; font-weight: 800; color: #111614; line-height: 1.18; }
  .step-d { font-size: 18px; color: #364842; margin-top: 5px; font-weight: 600; line-height: 1.38; }
  .pro-tip {
    margin-top: 16px;
    background: #F6EFE0;
    border: 1.5px solid #C59B43;
    border-radius: 10px;
    padding: 15px 22px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
  }
  .pro-tip .k { font-family: 'JetBrains Mono', monospace; font-size: 13px; font-weight: 700; color: #8A6216; white-space: nowrap; }
  .pro-tip .v { font-size: 18px; font-weight: 800; color: #1A221F; }
  .foot { margin-top: 16px; display: flex; align-items: center; justify-content: space-between; }
</style></head>
<body>
<div class="canvas">
  <div class="top">
    <span class="tag">{{ playbook_tag }}</span>
    <span style="font-family:'JetBrains Mono',monospace;font-size:12.5px;font-weight:700;color:#0B3D2E;">SAVE THIS GUIDE</span>
  </div>
  <h1 class="headline">{{ headline_html | safe }}</h1>
  <div class="timeline">
    {% for s in steps %}
    <div class="step">
      <div class="step-num">{{ s.num }}</div>
      <div>
        <div class="step-t">{{ s.title }}</div>
        <div class="step-d">{{ s.desc }}</div>
      </div>
    </div>
    {% endfor %}
  </div>
  <div class="pro-tip">
    <span class="k">PRO TIP //</span>
    <span class="v">{{ pro_tip }}</span>
  </div>
  <div class="foot">
    <div class="brand-mini">
      <img class="emb" src="{{ media.logo_emblem }}" alt="">
      <div>
        <div style="font-weight:800;font-size:15px;color:#0B3D2E;">ACU PharmaceutX Hub</div>
        <div style="font-family:'JetBrains Mono',monospace;font-size:11px;color:#4E5F59;">fb.com/acu.pharmaceutx.hub.2026</div>
      </div>
    </div>
    <div class="inst-lockup">
      <img class="uni-logo" src="{{ media.acu_uni_full }}" alt="Ahram Canadian University">
      <span class="inst-div"></span>
      <img class="fac-seal" src="{{ media.faculty_seal }}" alt="Faculty of Pharmacy ACU">
    </div>
  </div>
</div>
</body></html>"""
)

# Clean P6_T1 Magazine Cover Preview (avoids promising a PDF download link before Issue 01 compiles in Jan 2027)
P6_T1_ISSUE_PREVIEW = TEMPLATES_P4_P6["P6_T1"].replace(
    "DOWNLOAD FULL PDF IN CAPTION &bull; fb.com/acu.pharmaceutx.hub.2026",
    "QUARTERLY SCIENTIFIC MAGAZINE &bull; ISSUE 01 PREVIEW",
)

# =============================================================================
# 12-POST MASTER WEEKLY SCHEDULE (6 WEEKS = 2 FULL CYCLES OF ALL 6 PATHWAYS)
# Mon & Thu · 7:00-8:30 PM Cairo Time (+ 7-38 min randomized anti-bot jitter)
# =============================================================================


def _build_batch_specs(phx_captions: dict[str, str]) -> list[dict[str, Any]]:
    return [
        # ---------------- CYCLE 1 (WEEKS 1-3) ----------------
        {
            "Schedule_ID": "W01-MON",
            "Week": "Week 01",
            "Day": "Mon",
            "Planned_Publish_Date": "2026-12-14",
            "Pathway_Code": "P02",
            "Pathway_Name": "Research Spotlight",
            "Template_Code": "P2_T1",
            "Source_Post_ID": "PHX-001",
            "Series_Label": "PAPER SPOTLIGHT // PHX-001",
            "Topic": "AI & Green Nanomedicine (Fady Adel Malaak & Nabil A. Shoman)",
            "Facebook_Caption": phx_captions["PHX-001"],
            "render_mode": "p2_existing",
        },
        {
            "Schedule_ID": "W01-THU",
            "Week": "Week 01",
            "Day": "Thu",
            "Planned_Publish_Date": "2026-12-17",
            "Pathway_Code": "P03",
            "Pathway_Name": "Learning 101 & Lab Instruments",
            "Template_Code": "P3_T1",
            "Source_Post_ID": "",
            "Series_Label": "FORMULATION 101 // CHEAT-SHEET #01",
            "Topic": "Liposome vs. Niosome — Bilayer Structure, Stability & Cost",
            "Facebook_Caption": (
                "Save this card before your next Pharmaceutics quiz. Both liposomes and niosomes form "
                "microscopic spherical vesicles capable of carrying hydrophilic drugs in their aqueous core "
                "and lipophilic drugs inside their bilayer wall — yet one material choice separates them completely.\n\n"
                "Liposomes rely on natural or synthetic phospholipids paired with cholesterol, which gives "
                "excellent biocompatibility but increases sensitivity to oxidative degradation and cold-chain costs. "
                "Niosomes replace phospholipids with non-ionic surfactants such as Span or Tween alongside cholesterol, "
                "producing vesicles with stronger chemical stability, longer shelf life, and simpler industrial scale-up.\n\n"
                "Quick exam anchor: Niosome = Non-ionic surfactant. Bookmark this comparison for revision and tag a "
                "classmate who always mixes the two up.\n\n"
                "#ACUPharmaceutXHub #ACUPharmacy #Formulation101 #Pharmaceutics"
            ),
            "render_mode": "static_template",
            "static_html": TEMPLATES_P1_P3["P3_T1"],
        },
        {
            "Schedule_ID": "W02-MON",
            "Week": "Week 02",
            "Day": "Mon",
            "Planned_Publish_Date": "2026-12-21",
            "Pathway_Code": "P01",
            "Pathway_Name": "Future Frontiers",
            "Template_Code": "P1_T1",
            "Source_Post_ID": "",
            "Series_Label": "PHARM FUTURE // 01",
            "Topic": "3D-Printed Medicines & Personalized Dosage Forms",
            "Facebook_Caption": (
                "What if a hospital pharmacy could print a tablet tailored to one patient's exact dose and release "
                "curve instead of splitting a standard factory pill? Three-dimensional printing in pharmaceutics is "
                "moving additive manufacturing from prototypes into clinical reality.\n\n"
                "Using techniques like binder jetting and fused deposition modeling, formulators can deposit active "
                "ingredients layer by layer to control porosity, disintegration speed, and even multi-drug combinations "
                "inside a single polypill. FDA-approved levetiracetam (Spritam) proved that porous 3D-printed tablets "
                "can disperse in seconds with a sip of water — a major advantage for pediatric and dysphagic patients.\n\n"
                "Do you see hospital-side 3D printing becoming standard pharmacy practice within the next decade? "
                "Share your view below.\n\n"
                "#ACUPharmaceutXHub #ACUPharmacy #Pharmaceutics #3DPrintedMedicine"
            ),
            "render_mode": "p1_dynamic",
            "template_ctx": {
                "issue_idx": "PHARM FUTURE // 01 • ACU",
                "headline_size": 68,
                "headline_html": 'Your next prescription <span class="ink">might come out of a 3D printer.</span>',
                "photo_key": "pharma_3d",
                "photo_alt": "3D-Printed Pharmaceutical Tablets",
                "photo_caption": "FIG 01 — LAYER-BY-LAYER 3D TABLET EXTRUSION",
                "stat_k": "WHY IT MATTERS",
                "stat_big": "1 Pill",
                "stat_size": 64,
                "stat_desc": "Personalized multi-drug release profiles printed to match a single patient's exact dose.",
                "takeaway_lbl": "FDA PRECEDENT",
                "takeaway_text": "Spritam® proved 3D-printed fast-melt tablets can dissolve in seconds—opening the door for hospital-side compounding.",
            },
        },
        {
            "Schedule_ID": "W02-THU",
            "Week": "Week 02",
            "Day": "Thu",
            "Planned_Publish_Date": "2026-12-24",
            "Pathway_Code": "P04",
            "Pathway_Name": "Student Corner & Quizzes",
            "Template_Code": "P4_T1",
            "Source_Post_ID": "",
            "Series_Label": "STUDENT CORNER // QUIZ #01",
            "Topic": "Formulation Challenge: BCS Class II Dissolution Rate",
            "Facebook_Caption": (
                "Formulation Challenge 01 for our ACU Pharmacy students and graduates: your candidate drug is "
                "BCS Class II — high permeability, but stubbornly low water solubility — so dissolution is your "
                "rate-limiting step for oral absorption.\n\n"
                "Three of the four formulation tactics on the card genuinely improve dissolution performance. "
                "One of them actually slows water penetration and hurts disintegration when overused. "
                "Read all four tiles carefully and drop A, B, C, or D in the comments with a one-line explanation.\n\n"
                "We will share the full pharmaceutical rationale in the comments later tonight.\n\n"
                "#ACUPharmaceutXHub #ACUPharmacy #PharmQuiz #Pharmaceutics"
            ),
            "render_mode": "p4_dynamic",
            "template_ctx": {
                "quiz_tag": "PATHWAY 04 · STUDENT CORNER // QUIZ #01",
                "series_meta": "FORMULATION CHALLENGE • ACU",
                "prompt_size": 62,
                "prompt_html": "Your BCS Class II drug <span>won't dissolve</span> in water. What's your move?",
                "context_line": "Pick the strategy that does NOT actually help boost dissolution rate:",
                "options": [
                    {"letter": "A", "title": "Solid Dispersion", "sub": "Amorphous polymer matrix to improve wettability."},
                    {"letter": "B", "title": "Nanosizing / Milling", "sub": "Shrink particle size to raise surface area sharply."},
                    {"letter": "C", "title": "Heavy Hydrophobic Lubricant", "sub": "Increase magnesium stearate & blending time."},
                    {"letter": "D", "title": "SNEDDS / Lipid Carrier", "sub": "Keep drug pre-solubilized in fine emulsion droplets."},
                ],
                "cta_text": "Drop A, B, C, or D in the comments — rationale posted tonight!",
                "cta_hash": "#PHARMQUIZ",
            },
        },
        {
            "Schedule_ID": "W03-MON",
            "Week": "Week 03",
            "Day": "Mon",
            "Planned_Publish_Date": "2026-12-28",
            "Pathway_Code": "P05",
            "Pathway_Name": "Career & Research Skills",
            "Template_Code": "P5_T1",
            "Source_Post_ID": "",
            "Series_Label": "RESEARCH SKILLS // PLAYBOOK #01",
            "Topic": "How to Read Any Scientific Paper in 10 Minutes Flat",
            "Facebook_Caption": (
                "Most undergraduate and MSc students lose hours trying to read a 14-page pharmaceutics paper "
                "from line one to the final reference like a novel. Experienced researchers read strategically "
                "in passes so they evaluate the real evidence before committing an hour to fine details.\n\n"
                "Start with the title, abstract, and key figures (2 minutes) to verify whether the data actually "
                "matches the claim. Next, jump straight to the final paragraph of the Introduction to identify the "
                "exact formulation gap. Spend 3 minutes auditing controls, sample size, and preclinical models, then "
                "finish with the limitations and conclusion to separate measured wins from future speculation.\n\n"
                "Save this 4-step workflow for your next seminar, graduation project, or literature review.\n\n"
                "#ACUPharmaceutXHub #ACUPharmacy #ResearchSkills #PharmacyStudents"
            ),
            "render_mode": "p5_dynamic",
            "template_ctx": {
                "playbook_tag": "PATHWAY 05 · CAREER & SKILLS // PLAYBOOK 01",
                "headline_size": 62,
                "headline_html": "Read any scientific paper in <span>10 minutes flat.</span>",
                "steps": [
                    {"num": "01", "title": "Read Title, Abstract & Figures First (2 min)", "desc": "Skip the intro wall of text—figures reveal the actual evidence immediately."},
                    {"num": "02", "title": "Spot the Formulation Question (2 min)", "desc": "Jump to the last paragraph of the Introduction to see what gap they solved."},
                    {"num": "03", "title": "Audit Methods & Controls (3 min)", "desc": "Check sample size, in vitro vs. in vivo model, and whether a proper control existed."},
                    {"num": "04", "title": "Read Limitations & Conclusion Last (3 min)", "desc": "Separate real statistical wins from cautious future-work speculation."},
                ],
                "pro_tip": "Never read a research paper from page 1 to page 12 like a novel.",
            },
        },
        {
            "Schedule_ID": "W03-THU",
            "Week": "Week 03",
            "Day": "Thu",
            "Planned_Publish_Date": "2026-12-31",
            "Pathway_Code": "P06",
            "Pathway_Name": "Department & Magazine",
            "Template_Code": "P6_T1",
            "Source_Post_ID": "",
            "Series_Label": "SCIENTIFIC MAGAZINE // ISSUE 01 PREVIEW",
            "Topic": "ACU PharmaceutX Hub — Vol. 01 · Issue 01 (January 2027 Preview)",
            "Facebook_Caption": (
                "As we close out 2026, our department is curating the inaugural quarterly digital edition of "
                "ACU PharmaceutX Hub — the non-commercial Scientific Magazine of the Department of Pharmaceutics "
                "and Pharmaceutical Technology, Faculty of Pharmacy, Ahram Canadian University.\n\n"
                "Issue 01 brings together our strongest 2026 faculty research highlights in green nanomedicine, "
                "pulmonary chitosomes, and targeted drug delivery alongside student formulation challenges, "
                "laboratory instrument guides, and our upcoming 2027 workshop calendar — creating a permanent "
                "departmental archive accessible to students, alumni, and colleagues.\n\n"
                "Which pharmaceutics topic or lab skill would you like featured in Issue 01 this January? "
                "Let us know in the comments.\n\n"
                "#ACUPharmaceutXHub #ACUPharmacy #AhramCanadianUniversity #Pharmaceutics"
            ),
            "render_mode": "static_template",
            "static_html": P6_T1_ISSUE_PREVIEW,
        },
        # ---------------- CYCLE 2 (WEEKS 4-6) ----------------
        {
            "Schedule_ID": "W04-MON",
            "Week": "Week 04",
            "Day": "Mon",
            "Planned_Publish_Date": "2027-01-04",
            "Pathway_Code": "P02",
            "Pathway_Name": "Research Spotlight",
            "Template_Code": "P2_T1",
            "Source_Post_ID": "PHX-002",
            "Series_Label": "PAPER SPOTLIGHT // PHX-002",
            "Topic": "Inhalable Ambrisentan Chitosomes (Moustafa Said Ibrahim Ali)",
            "Facebook_Caption": phx_captions["PHX-002"],
            "render_mode": "p2_existing",
        },
        {
            "Schedule_ID": "W04-THU",
            "Week": "Week 04",
            "Day": "Thu",
            "Planned_Publish_Date": "2027-01-07",
            "Pathway_Code": "P03",
            "Pathway_Name": "Learning 101 & Lab Instruments",
            "Template_Code": "P3_T3",
            "Source_Post_ID": "",
            "Series_Label": "LAB INSTRUMENTS // HPLC EXPLAINED",
            "Topic": "HPLC Basics — Retention Time, Peak Area & Assay Precision",
            "Facebook_Caption": (
                "If you plan to work in pharmaceutical R&D, quality control, or postgraduate formulation labs, "
                "HPLC (High-Performance Liquid Chromatography) is the instrument you will meet almost every day.\n\n"
                "HPLC pumps a liquid mobile phase under high pressure through a packed stationary-phase column, "
                "separating mixture components based on their affinity for each phase. Two outputs answer almost "
                "every analytical question: retention time identifies which compound is eluting, while peak area "
                "quantifies exact drug concentration — from tablet dissolution samples to nanocarrier entrapment assays.\n\n"
                "Save this hardware breakdown for practical exams and pharma QC interview prep. Which instrument "
                "should we break down next: Zetasizer, DSC, or FTIR?\n\n"
                "#ACUPharmaceutXHub #ACUPharmacy #HPLC #PharmaceuticalAnalysis"
            ),
            "render_mode": "static_template",
            "static_html": TEMPLATES_P1_P3["P3_T3"],
        },
        {
            "Schedule_ID": "W05-MON",
            "Week": "Week 05",
            "Day": "Mon",
            "Planned_Publish_Date": "2027-01-11",
            "Pathway_Code": "P01",
            "Pathway_Name": "Future Frontiers",
            "Template_Code": "P1_T1",
            "Source_Post_ID": "",
            "Series_Label": "PHARM FUTURE // 02",
            "Topic": "AI & Machine Learning in Pharmaceutical Formulation Design",
            "Facebook_Caption": (
                "Traditional formulation optimization often requires dozens of trial-and-error wet-lab batches, "
                "high solvent consumption, and weeks of stability screening. Today, machine learning models paired "
                "with Quality by Design (QbD) are changing how pharmaceutics teams narrow down excipient ratios "
                "before preparing their first beaker.\n\n"
                "By training algorithms on physicochemical descriptors — molecular weight, logP, solubility, and "
                "polymer compatibility — researchers can predict particle size, entrapment efficiency, and dissolution "
                "behavior in silico. Wet-lab validation remains essential, of course, but predictive screening lets "
                "formulators focus laboratory time on the strongest candidates while cutting material waste.\n\n"
                "Would you take a hands-on department workshop combining Design of Experiments with Python/ML tools? "
                "Tell us in the comments.\n\n"
                "#ACUPharmaceutXHub #ACUPharmacy #Pharmaceutics #FormulationDesign"
            ),
            "render_mode": "p1_dynamic",
            "template_ctx": {
                "issue_idx": "PHARM FUTURE // 02 • ACU",
                "headline_size": 66,
                "headline_html": 'Can machine learning <span class="ink">cut months off formulation trials?</span>',
                "photo_key": "green_ai",
                "photo_alt": "AI-Guided Pharmaceutical Formulation Bench",
                "photo_caption": "FIG 02 — PREDICTIVE FORMULATION & QBD SCREENING",
                "stat_k": "LAB ADVANTAGE",
                "stat_big": "In Silico",
                "stat_size": 58,
                "stat_desc": "Screen excipient compatibility and predict particle size before wasting solvents at the bench.",
                "takeaway_lbl": "HUMAN + DATA",
                "takeaway_text": "Algorithms narrow the design space fast—while pharmacists still validate stability, safety, and release in the lab.",
            },
        },
        {
            "Schedule_ID": "W05-THU",
            "Week": "Week 05",
            "Day": "Thu",
            "Planned_Publish_Date": "2027-01-14",
            "Pathway_Code": "P04",
            "Pathway_Name": "Student Corner & Quizzes",
            "Template_Code": "P4_T1",
            "Source_Post_ID": "",
            "Series_Label": "STUDENT CORNER // QUIZ #02",
            "Topic": "Nanocarrier Stability Quiz: Zeta Potential & Polydispersity Index (PDI)",
            "Facebook_Caption": (
                "Student Corner Quiz 02: you just ran four freshly prepared nanosuspensions on the Zetasizer. "
                "Two measurements tell you immediately whether your nanoparticles will stay evenly dispersed or "
                "clump together on the shelf: Zeta potential (electrostatic repulsion) and PDI (size uniformity).\n\n"
                "Look carefully at all four Zetasizer readouts on the card — and watch out for the sign trap on "
                "Zeta potential! Which batch is heading straight for rapid aggregation and sedimentation?\n\n"
                "Comment A, B, C, or D along with your reasoning. Full explanation drops in the comments tonight.\n\n"
                "#ACUPharmaceutXHub #ACUPharmacy #PharmQuiz #Nanomedicine"
            ),
            "render_mode": "p4_dynamic",
            "template_ctx": {
                "quiz_tag": "PATHWAY 04 · STUDENT CORNER // QUIZ #02",
                "series_meta": "NANOCARRIER STABILITY • ACU",
                "prompt_size": 58,
                "prompt_html": "Which nanosuspension will <span>aggregate first</span> on the shelf?",
                "context_line": "Inspect both Zeta potential (surface charge) and PDI (size uniformity):",
                "options": [
                    {"letter": "A", "title": "Zeta -36 mV · PDI 0.14", "sub": "Strong negative repulsion with a tight monodisperse peak."},
                    {"letter": "B", "title": "Zeta +32 mV · PDI 0.18", "sub": "High positive surface charge and narrow size distribution."},
                    {"letter": "C", "title": "Zeta -4 mV · PDI 0.68", "sub": "Near-neutral charge with wide polydisperse populations."},
                    {"letter": "D", "title": "Zeta -28 mV · PDI 0.21", "sub": "Good electrostatic stability and acceptable uniformity."},
                ],
                "cta_text": "Comment A, B, C, or D (watch the +/- sign trap!) — answer tonight!",
                "cta_hash": "#PHARMQUIZ",
            },
        },
        {
            "Schedule_ID": "W06-MON",
            "Week": "Week 06",
            "Day": "Mon",
            "Planned_Publish_Date": "2027-01-18",
            "Pathway_Code": "P05",
            "Pathway_Name": "Career & Research Skills",
            "Template_Code": "P5_T1",
            "Source_Post_ID": "",
            "Series_Label": "RESEARCH SKILLS // PLAYBOOK #02",
            "Topic": "Master PubMed Search in 5 Minutes (4-Step Student Playbook)",
            "Facebook_Caption": (
                "Typing a full sentence into PubMed usually returns either zero relevant papers or 40,000 noisy hits. "
                "A structured search string takes less than five minutes to build and gives you cleaner references for "
                "graduation projects, assignments, and postgraduate proposals.\n\n"
                "Break your topic into 2 or 3 core concepts (drug, carrier, and disease), pair synonyms with OR "
                "inside parentheses, connect concepts with AND, and append [tiab] so PubMed prioritizes titles and "
                "abstracts. Finally, apply the 5-year and Review filters when you want a fast orientation before reading "
                "original experimental articles.\n\n"
                "Save this PubMed playbook for your next literature assignment and share it with your project team.\n\n"
                "#ACUPharmaceutXHub #ACUPharmacy #PubMed #ResearchSkills"
            ),
            "render_mode": "p5_dynamic",
            "template_ctx": {
                "playbook_tag": "PATHWAY 05 · CAREER & SKILLS // PLAYBOOK 02",
                "headline_size": 62,
                "headline_html": "Master PubMed search in <span>5 minutes flat.</span>",
                "steps": [
                    {"num": "01", "title": "Split Your Topic Into 2–3 Core Concepts", "desc": "Combine Drug + Carrier + Target instead of typing a full sentence."},
                    {"num": "02", "title": "Use Boolean AND / OR With Parentheses", "desc": 'Example: ("niosomes" OR "liposomes") AND ("pulmonary" OR "inhalation").'},
                    {"num": "03", "title": "Add [tiab] Field Tags & MeSH Terms", "desc": "Restricting keywords to Title/Abstract removes thousands of off-topic hits."},
                    {"num": "04", "title": "Filter by Last 5 Years & Review First", "desc": "Start with 2 recent reviews to map the field, then inspect original trials."},
                ],
                "pro_tip": "Save your exact search string in your lab notebook so your thesis methods stay reproducible.",
            },
        },
        {
            "Schedule_ID": "W06-THU",
            "Week": "Week 06",
            "Day": "Thu",
            "Planned_Publish_Date": "2027-01-21",
            "Pathway_Code": "P06",
            "Pathway_Name": "Department & Magazine",
            "Template_Code": "P6_T2",
            "Source_Post_ID": "",
            "Series_Label": "FROM OUR LABS // STUDENT COMMUNITY",
            "Topic": "Where Textbook Pharmaceutics Turns Into Real Lab Craftsmanship",
            "Facebook_Caption": (
                "Formulation science really clicks the moment a student moves from equations on a slide to "
                "preparing, evaluating, and troubleshooting a real dosage form at the laboratory bench.\n\n"
                "Across the Department of Pharmaceutics and Pharmaceutical Technology at Ahram Canadian University, "
                "our faculty and teaching assistants mentor undergraduate and postgraduate students through practical "
                "compounding, nanocarrier characterization, dissolution testing, and scientific writing — building both "
                "technical precision and clear scientific communication.\n\n"
                "Interested in joining future student science-communication initiatives or graduation research projects "
                "with our department? Drop your academic year in the comments and stay tuned for our next call.\n\n"
                "#ACUPharmaceutXHub #ACUPharmacy #AhramCanadianUniversity #PharmacyEducation"
            ),
            "render_mode": "static_template",
            "static_html": TEMPLATES_P4_P6["P6_T2"],
        },
    ]


def _save_2x_to_hd(raw_2x: Path, out_png: Path, out_jpg: Path, srgb_icc: bytes) -> None:
    im = Image.open(raw_2x).convert("RGB").resize((2048, 2048), Image.Resampling.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=0.8, percent=35, threshold=2))
    im.save(out_png, format="PNG", optimize=True, icc_profile=srgb_icc)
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


def _build_12_post_board(rows: list[dict[str, Any]], board_path: Path) -> None:
    """Build a crisp 4x3 executive visual audit contact sheet showing all 12 weekly posts."""
    cols, rows_n = 4, 3
    cell = 500
    pad = 24
    hdr = 104
    lbl_h = 34
    W = cols * cell + (cols + 1) * pad
    H = hdr + rows_n * (cell + lbl_h) + (rows_n + 1) * pad

    board = Image.new("RGB", (W, H), (244, 242, 237))
    draw = ImageDraw.Draw(board)
    draw.rectangle([0, 0, W, hdr], fill=(11, 61, 46))

    font_candidates = list((ROOT_DIR / "brand" / "fonts").glob("*.ttf")) + list(Path("C:/Windows/Fonts").glob("georgia*.ttf"))
    f_title = ImageFont.truetype(str(font_candidates[0]), 38) if font_candidates else ImageFont.load_default()
    f_sub = ImageFont.truetype(str(font_candidates[0]), 20) if font_candidates else ImageFont.load_default()
    f_lbl = ImageFont.truetype(str(font_candidates[0]), 16) if font_candidates else ImageFont.load_default()

    draw.text((pad, 18), "ACU PharmaceutX Hub — 6-Week Automated Calendar (12 Posts · All 6 Pathways)", fill=(246, 242, 233), font=f_title)
    draw.text((pad, 64), "Mon & Thu · 7:00–8:30 PM Cairo Time (+ 7–38 min jitter) · 2048×2048 HD · Status: PENDING_APPROVAL", fill=(200, 245, 66), font=f_sub)

    for idx, r in enumerate(rows):
        c_i = idx % cols
        r_i = idx // cols
        x = pad + c_i * (cell + pad)
        y = hdr + pad + r_i * (cell + lbl_h + pad)
        img_p = ROOT_DIR / r["Image_Path"]
        if img_p.exists():
            tile = Image.open(img_p).convert("RGB").resize((cell, cell), Image.Resampling.LANCZOS)
            board.paste(tile, (x, y))
        draw.rectangle([x, y + cell, x + cell, y + cell + lbl_h], fill=(14, 47, 36))
        cap = f"{r['Schedule_ID']} · {r['Planned_Publish_Date']} ({r['Day']}) · {r['Pathway_Code']} {r['Pathway_Name']}"
        draw.text((x + 10, y + cell + 7), cap[:56], fill=(246, 242, 233), font=f_lbl)

    board.save(board_path, format="PNG", optimize=True)
    logger.info("Built 12-post weekly review board -> %s (%dx%d)", board_path, W, H)


def _build_weekly_html_preview(rows: list[dict[str, Any]]) -> None:
    """Create a clean local HTML review gallery for all 12 scheduled weekly posts."""
    env = Environment(autoescape=True)
    tmpl = env.from_string(
        """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>ACU PharmaceutX Hub — 6-Pathway Weekly Cloud Schedule Preview</title>
<style>
  body { margin:0; font-family: system-ui, -apple-system, Segoe UI, sans-serif; background:#F4F2ED; color:#111614; }
  header { background:#0B3D2E; color:#F6F2E9; padding:28px 36px; border-bottom:4px solid #C59B43; }
  header h1 { margin:0; font-size:28px; }
  header p { margin:8px 0 0; opacity:0.9; font-size:15px; }
  .grid { display:grid; grid-template-columns: repeat(auto-fill, minmax(460px, 1fr)); gap:24px; padding:28px 36px; max-width:1540px; margin:0 auto; }
  .card { background:#FFFFFF; border-radius:14px; overflow:hidden; box-shadow:0 6px 20px rgba(11,61,46,0.08); border:1px solid #D9D5C9; display:flex; flex-direction:column; }
  .meta { background:#0E2F24; color:#F6F2E9; padding:12px 18px; display:flex; justify-content:space-between; align-items:center; font-size:13px; font-weight:700; }
  .badge { background:#C8F542; color:#0B3D2E; padding:4px 10px; border-radius:999px; font-size:11.5px; }
  .status { background:#F5D547; color:#141A18; padding:3px 9px; border-radius:4px; font-size:11px; }
  .card img { width:100%; aspect-ratio:1/1; object-fit:cover; display:block; border-bottom:1px solid #E5E2D8; }
  .body { padding:18px 20px; flex:1; }
  .topic { font-weight:800; font-size:17px; color:#0B3D2E; margin-bottom:10px; }
  .caption { white-space:pre-wrap; font-size:14px; line-height:1.5; color:#24302C; background:#FAF9F5; padding:14px; border-radius:8px; border:1px solid #E8E4D8; }
</style></head><body>
<header>
  <h1>ACU PharmaceutX Hub — 6-Week Automated Facebook Calendar (All 6 Pathways)</h1>
  <p>Cloud Schedule: Monday &amp; Thursday · 7:00–8:30 PM Africa/Cairo (+ 7–38 min anti-bot jitter) · 2048×2048 HD · Generated {{ generated_at }}</p>
</header>
<div class="grid">
  {% for r in rows %}
  <div class="card">
    <div class="meta">
      <span>{{ r.Schedule_ID }} &bull; {{ r.Planned_Publish_Date }} ({{ r.Day }})</span>
      <span class="badge">{{ r.Pathway_Code }} &middot; {{ r.Pathway_Name }}</span>
      <span class="status">{{ r.Approval_Status }}</span>
    </div>
    <img src="{{ r.img_rel }}" alt="{{ r.Topic }}">
    <div class="body">
      <div class="topic">{{ r.Topic }}</div>
      <div class="caption">{{ r.Facebook_Caption }}</div>
    </div>
  </div>
  {% endfor %}
</div>
</body></html>"""
    )
    rendered_rows = []
    for r in rows:
        item = dict(r)
        rel_p = Path(r["Image_Path"]).as_posix()
        item["img_rel"] = rel_p.replace("output/", "", 1) if rel_p.startswith("output/") else "../" + rel_p
        rendered_rows.append(item)
    html = tmpl.render(rows=rendered_rows, generated_at=cairo_now().strftime("%Y-%m-%d %H:%M %Z"))
    WEEKLY_PREVIEW_PATH.write_text(html, encoding="utf-8")
    logger.info("Built interactive weekly HTML preview -> %s", WEEKLY_PREVIEW_PATH)


def main() -> None:
    ensure_dirs()
    WEEKLY_IMAGES_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Polish PHX-001 redundant title wording in acu_pharmaceutics_queue.csv & re-render PHX-001/PHX-002 at 2048x2048 HD
    qdf = load_queue()
    phx_captions: dict[str, str] = {}
    for idx, row in qdf.iterrows():
        pid = str(row["Post_ID"]).strip()
        if pid == "PHX-001":
            cap = str(row["Facebook_Caption"]).strip()
            cap = cap.replace(
                "Assistant Professor of Pharmaceutics Ass. Prof. Fady Adel Malaak and Associate Professor of Pharmaceutics Assoc. Prof. Nabil A. Shoman",
                "Ass. Prof. Fady Adel Malaak and Assoc. Prof. Nabil A. Shoman from our Department of Pharmaceutics and Pharmaceutical Technology",
            )
            qdf.at[idx, "Facebook_Caption"] = cap
            phx_captions["PHX-001"] = cap
        elif pid == "PHX-002":
            phx_captions["PHX-002"] = str(row["Facebook_Caption"]).strip()
    save_queue(qdf)

    if not (IMAGES_DIR / "PHX-001_facebook_hd.jpg").exists() or not (IMAGES_DIR / "PHX-002_facebook_hd.jpg").exists():
        logger.info("Re-rendering PHX-001 and PHX-002 at 2x Retina 2048x2048 HD...")
        render_cards(ids=["PHX-001", "PHX-002"], force=True)

    # 2. Validate ALL 12 captions through our strict AI-cliché & positioning linter
    specs = _build_batch_specs(phx_captions)
    for sp in specs:
        violations = lint_caption(sp["Facebook_Caption"])
        if violations:
            raise ValueError(f"Linter failed for {sp['Schedule_ID']} ({sp['Topic']}): {violations}")
    logger.info("ALL 12 captions PASSED strict human-voice & anti-cliché linting (0 violations).")

    # 3. Render non-P2 cards at 2x Retina (2160x2160) -> 2048x2048 HD (4:4:4 sRGB JPEG + PNG)
    font_css = load_font_face_css()
    media = load_all_media_uris()
    env = Environment(autoescape=True)
    srgb_icc = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()

    rows_out: list[dict[str, Any]] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(device_scale_factor=2)
        try:
            for sp in specs:
                sid = sp["Schedule_ID"]
                out_png = WEEKLY_IMAGES_DIR / f"{sid}_{sp['Pathway_Code']}.png"
                out_jpg = WEEKLY_IMAGES_DIR / f"{sid}_{sp['Pathway_Code']}_hd.jpg"

                if sp["render_mode"] == "p2_existing":
                    src_pid = sp["Source_Post_ID"]
                    src_jpg = IMAGES_DIR / f"{src_pid}_facebook_hd.jpg"
                    src_png = IMAGES_DIR / f"{src_pid}_facebook.png"
                    shutil.copy2(src_jpg, out_jpg)
                    shutil.copy2(src_png, out_png)
                    logger.info("Copied 2048x2048 HD P02 card %s -> %s (%.0f KB)", src_pid, out_jpg.name, out_jpg.stat().st_size / 1024)
                else:
                    if sp["render_mode"] == "static_template":
                        html = env.from_string(sp["static_html"]).render(font_css=font_css, media=media)
                    elif sp["render_mode"] == "p1_dynamic":
                        tctx = dict(sp["template_ctx"])
                        tctx["photo_uri"] = media.get(tctx["photo_key"], "")
                        html = env.from_string(P1_T1_DYNAMIC).render(font_css=font_css, media=media, **tctx)
                    elif sp["render_mode"] == "p4_dynamic":
                        html = env.from_string(P4_T1_DYNAMIC).render(font_css=font_css, media=media, **sp["template_ctx"])
                    elif sp["render_mode"] == "p5_dynamic":
                        html = env.from_string(P5_T1_DYNAMIC).render(font_css=font_css, media=media, **sp["template_ctx"])
                    else:
                        raise ValueError(f"Unknown render_mode: {sp['render_mode']}")

                    raw_2x = WEEKLY_IMAGES_DIR / f"_tmp_2x_{sid}.png"
                    pg = context.new_page()
                    pg.set_viewport_size({"width": 1080, "height": 1080})
                    try:
                        pg.set_content(html, wait_until="load")
                        pg.evaluate("() => document.fonts.ready")
                        pg.screenshot(path=str(raw_2x), type="png")
                    finally:
                        pg.close()
                    _save_2x_to_hd(raw_2x, out_png, out_jpg, srgb_icc)
                    logger.info("Rendered %s (%s) -> 2048x2048 HD JPG (%.0f KB)", sid, sp["Template_Code"], out_jpg.stat().st_size / 1024)

                rows_out.append(
                    {
                        "Schedule_ID": sid,
                        "Week": sp["Week"],
                        "Day": sp["Day"],
                        "Planned_Publish_Date": sp["Planned_Publish_Date"],
                        "Pathway_Code": sp["Pathway_Code"],
                        "Pathway_Name": sp["Pathway_Name"],
                        "Template_Code": sp["Template_Code"],
                        "Source_Post_ID": sp["Source_Post_ID"],
                        "Series_Label": sp["Series_Label"],
                        "Topic": sp["Topic"],
                        "Approval_Status": "PENDING_APPROVAL",
                        "Facebook_Caption": sp["Facebook_Caption"],
                        "Image_Path": out_jpg.relative_to(ROOT_DIR).as_posix(),
                        "FB_Post_ID": "",
                        "Permalink_URL": "",
                        "Published_At_UTC": "",
                    }
                )
        finally:
            context.close()
            browser.close()

    # 4. Save weekly_editorial_queue.csv (preserving any already-published rows if re-run)
    df_new = pd.DataFrame(rows_out, columns=WEEKLY_QUEUE_COLUMNS)
    save_weekly_queue(df_new)
    logger.info("Saved 12-post 6-pathway master schedule -> %s", WEEKLY_QUEUE_CSV_PATH)

    # 5. Build visual audit board + interactive HTML preview
    board_path = WEEKLY_IMAGES_DIR / "WEEKLY_12_POSTS_REVIEW_BOARD.png"
    _build_12_post_board(rows_out, board_path)
    _build_weekly_html_preview(rows_out)
    print(f"SUCCESS: Built 12 HD weekly posts (6 weeks, all 6 pathways) -> {WEEKLY_QUEUE_CSV_PATH}")


if __name__ == "__main__":
    main()
