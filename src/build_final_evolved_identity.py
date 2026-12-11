"""Evolve the original ACU PharmaceutX Hub logo emblem with luxury studio polish and pair it
seamlessly with the approved Archival Ivory Facebook Cover Banner.

Preserves the exact beloved original emblem from brand/logo_pharmaceutx_hub.png
(Book + Mortar & Pestle + Botanical Leaf + Molecular Cluster) while elevating:
  - Color harmony & paper-integrated seamless compositing (zero cold white box)
  - Museum-grade Cormorant Garamond & Cinzel typography matching cover_c2_archival_ivory.png
  - Optical circular framing & small-size legibility for Facebook Profile Avatars

Outputs in output/final_brand_identity/:
  - facebook_cover_banner_FINAL.png          (1640x624 — approved Archival Ivory Cover, exact match)
  - logo_edition_A_archival_ivory.png        (1080x1080 — Clean Double-Hairline Ivory Seal ★)
  - logo_edition_B_university_seal.png       (1080x1080 — Classical Curved University Seal)
  - logo_edition_C_emerald_bezel.png         (1080x1080 — High-Contrast Deep Emerald Bezel)
  - logo_master_print_lockup.png             (2000x760 — Horizontal Master Lockup with refined emblem)
  - FINAL_LOGO_EVOLUTION_BOARD.png           (Before vs. 3 Refined Editions + Small-Size Stress Test)
  - FINAL_FACEBOOK_LIVE_PREVIEW.png          (Live Desktop & Mobile Pairings with Approved Ivory Cover)
"""

from __future__ import annotations

import base64
import io
import shutil
from pathlib import Path

import numpy as np
from jinja2 import Environment
from PIL import Image, ImageCms, ImageEnhance, ImageFilter
from playwright.sync_api import sync_playwright

from brand_tokens import load_all_media_uris
from build_luxury_brand_identity import BASE_LUX_CSS, COVER_C2_TMPL, PHOTOS_DIR, load_luxury_fonts_css
from config import BRAND_LOGO_PATH, OUTPUT_DIR, get_logger

logger = get_logger("build_final_evolved_identity")

FINAL_DIR = OUTPUT_DIR / "final_brand_identity"
APPROVED_COVER_SRC = OUTPUT_DIR / "brand_redesign_v2/cover_c2_archival_ivory.png"


def extract_and_polish_original_emblem(logo_path: Path) -> tuple[str, Image.Image]:
    """Isolate ONLY the iconic emblem (y=196..732) from brand/logo_pharmaceutx_hub.png,
    cleanly normalize near-white background to pure white for seamless multiply printing on
    Warm Archival Ivory, and apply subtle studio color & crispness refinement.
    """
    im = Image.open(logo_path).convert("RGB")
    arr = np.array(im, dtype=np.float32)

    # Crop tight around emblem band (y=186..738) excluding old ChatGPT text (y>=744)
    band = arr[186:738, :, :]
    nonwhite = (band[:, :, 0] < 242) | (band[:, :, 1] < 242) | (band[:, :, 2] < 242)
    ys, xs = np.where(nonwhite)
    y0, y1 = max(0, int(ys.min()) - 12), min(band.shape[0], int(ys.max()) + 12)
    x0, x1 = max(0, int(xs.min()) - 14), min(band.shape[1], int(xs.max()) + 14)
    crop = band[y0:y1, x0:x1, :].copy()

    # Smoothly lift near-white canvas ([246..255]) to pure 255 so multiply blend leaves ZERO box edge
    luma = 0.299 * crop[:, :, 0] + 0.587 * crop[:, :, 1] + 0.114 * crop[:, :, 2]
    sat = crop.max(axis=2) - crop.min(axis=2)
    bg_mask = (luma > 243) & (sat < 14)
    crop[bg_mask] = 255.0
    # Smooth soft feathering for near-edge pixels (luma 232..243, low sat)
    soft_mask = (luma > 232) & (luma <= 243) & (sat < 16)
    if np.any(soft_mask):
        t = ((luma[soft_mask] - 232.0) / 11.0)[:, None]
        crop[soft_mask] = crop[soft_mask] * (1.0 - t) + 255.0 * t

    polished = Image.fromarray(np.clip(crop, 0, 255).astype(np.uint8), mode="RGB")
    # Subtle studio tonal refinement: slightly richer contrast & gentle editorial sharpening
    polished = ImageEnhance.Contrast(polished).enhance(1.06)
    polished = ImageEnhance.Color(polished).enhance(0.95)  # slightly calmer, more aristocratic brass/emerald
    polished = polished.filter(ImageFilter.UnsharpMask(radius=1.1, percent=65, threshold=3))

    buf = io.BytesIO()
    polished.save(buf, format="PNG", optimize=True)
    uri = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")
    return uri, polished


def _file_uri(p: Path) -> str:
    if not p.exists():
        return ""
    mime = "image/jpeg" if p.suffix.lower() in (".jpg", ".jpeg") else "image/png"
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode("ascii")


# =============================================================================
# EDITION A (★ RECOMMENDED): ARCHIVAL IVORY STUDIO SEAL
# =============================================================================
EDITION_A_TMPL = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + BASE_LUX_CSS
    + """
  html, body, .canvas { width: 1080px; height: 1080px; position: relative; }
  .canvas {
    background: radial-gradient(circle at 46% 32%, #FBF9F4 0%, #F5F0E6 65%, #ECE4D5 100%);
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .outer-ring {
    width: 972px;
    height: 972px;
    border-radius: 50%;
    border: 3px solid #0E2F24;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .inner-ring {
    width: 944px;
    height: 944px;
    border-radius: 50%;
    border: 1.5px solid #B08A40;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 46px 64px 58px;
  }
  .emblem {
    width: 530px;
    height: auto;
    max-height: 365px;
    object-fit: contain;
    mix-blend-mode: multiply;
    display: block;
    margin-top: -12px;
  }
  .wordmark-acu {
    margin-top: 10px;
    font-family: 'Cormorant Garamond', serif;
    font-weight: 600;
    font-size: 118px;
    line-height: 0.84;
    letter-spacing: 0.08em;
    color: #0E2F24;
    padding-left: 0.08em;
  }
  .wordmark-hub {
    margin-top: 8px;
    font-family: 'Cormorant Garamond', serif;
    font-weight: 600;
    font-size: 98px;
    line-height: 0.94;
    letter-spacing: -0.015em;
    color: #0E2F24;
    white-space: nowrap;
  }
  .wordmark-hub .x-gold {
    font-style: italic;
    font-weight: 500;
    color: #A88136;
    display: inline-block;
    margin: 0 0.03em;
  }
  .mag-bar {
    margin-top: 24px;
    display: flex;
    align-items: center;
    gap: 18px;
  }
  .mag-bar .ln {
    width: 68px;
    height: 1.5px;
    background: #B08A40;
  }
  .mag-bar .txt {
    font-family: 'Cinzel', serif;
    font-weight: 600;
    font-size: 20px;
    letter-spacing: 0.28em;
    color: #936F2A;
    text-transform: uppercase;
    padding-left: 0.28em;
  }
</style></head>
<body>
<div class="canvas paper-grain">
  <div class="outer-ring">
    <div class="inner-ring">
      <img class="emblem" src="{{ emblem_uri }}" alt="ACU PharmaceutX Hub Emblem">
      <div class="wordmark-acu">ACU</div>
      <div class="wordmark-hub">Pharmaceut<span class="x-gold">X</span> Hub</div>
      <div class="mag-bar">
        <span class="ln"></span>
        <span class="txt">SCIENTIFIC MAGAZINE</span>
        <span class="ln"></span>
      </div>
    </div>
  </div>
</div>
</body></html>"""
)

# =============================================================================
# EDITION B: CLASSICAL UNIVERSITY SEAL EDITION (Curved Heritage Ring + Original Emblem)
# =============================================================================
EDITION_B_TMPL = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + BASE_LUX_CSS
    + """
  html, body, .canvas { width: 1080px; height: 1080px; position: relative; }
  .canvas {
    background: radial-gradient(circle at 46% 32%, #FBF9F4 0%, #F5F0E6 65%, #ECE4D5 100%);
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .seal-svg { position: absolute; inset: 0; width: 1080px; height: 1080px; display: block; pointer-events: none; }
  .core {
    position: relative;
    width: 670px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    margin-top: -10px;
  }
  .emblem {
    width: 450px;
    height: auto;
    max-height: 310px;
    object-fit: contain;
    mix-blend-mode: multiply;
    display: block;
  }
  .wordmark-acu {
    margin-top: 8px;
    font-family: 'Cormorant Garamond', serif;
    font-weight: 600;
    font-size: 98px;
    line-height: 0.84;
    letter-spacing: 0.08em;
    color: #0E2F24;
    padding-left: 0.08em;
  }
  .wordmark-hub {
    margin-top: 6px;
    font-family: 'Cormorant Garamond', serif;
    font-weight: 600;
    font-size: 78px;
    line-height: 0.94;
    letter-spacing: -0.015em;
    color: #0E2F24;
    white-space: nowrap;
  }
  .wordmark-hub .x-gold {
    font-style: italic;
    font-weight: 500;
    color: #A88136;
    display: inline-block;
    margin: 0 0.03em;
  }
  .hair { margin-top: 16px; width: 92px; height: 1.5px; background: #B08A40; }
</style></head>
<body>
<div class="canvas paper-grain">
  <svg class="seal-svg" viewBox="0 0 1080 1080" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <path id="topArcB" d="M 140,540 A 400,400 0 1,1 940,540"/>
      <path id="botArcB" d="M 112,540 A 428,428 0 0,0 968,540"/>
    </defs>
    <circle cx="540" cy="540" r="490" fill="none" stroke="#0E2F24" stroke-width="3"/>
    <circle cx="540" cy="540" r="476" fill="none" stroke="#B08A40" stroke-width="1.3"/>
    <circle cx="540" cy="540" r="356" fill="none" stroke="rgba(14, 47, 36, 0.24)" stroke-width="1.2"/>
    <polygon points="140,532 148,540 140,548 132,540" fill="#B08A40"/>
    <polygon points="940,532 948,540 940,548 932,540" fill="#B08A40"/>
    <text font-family="'Cinzel', serif" font-size="29" font-weight="600" letter-spacing="9" fill="#0E2F24">
      <textPath href="#topArcB" startOffset="50%" text-anchor="middle">AHRAM CANADIAN UNIVERSITY</textPath>
    </text>
    <text font-family="'Cinzel', serif" font-size="25" font-weight="600" letter-spacing="7" fill="#936F2A">
      <textPath href="#botArcB" startOffset="50%" text-anchor="middle">FACULTY OF PHARMACY · SCIENTIFIC MAGAZINE</textPath>
    </text>
  </svg>

  <div class="core">
    <img class="emblem" src="{{ emblem_uri }}" alt="ACU PharmaceutX Hub Emblem">
    <div class="wordmark-acu">ACU</div>
    <div class="wordmark-hub">Pharmaceut<span class="x-gold">X</span> Hub</div>
    <div class="hair"></div>
  </div>
</div>
</body></html>"""
)

# =============================================================================
# EDITION C: HIGH-CONTRAST DEEP EMERALD BEZEL (Pops Against Both Ivory Cover & White FB UI!)
# =============================================================================
EDITION_C_TMPL = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + BASE_LUX_CSS
    + """
  html, body, .canvas { width: 1080px; height: 1080px; position: relative; }
  .canvas {
    background: #0E2F24;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .seal-svg { position: absolute; inset: 0; width: 1080px; height: 1080px; display: block; z-index: 3; }
  .ivory-medallion {
    width: 744px;
    height: 744px;
    border-radius: 50%;
    background: radial-gradient(circle at 46% 32%, #FCFBF7 0%, #F5F0E6 70%, #EDE5D7 100%);
    border: 2.5px solid #C5A059;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 36px 52px 46px;
    position: relative;
    z-index: 5;
    box-shadow: inset 0 0 28px rgba(14, 47, 36, 0.06);
  }
  .emblem {
    width: 465px;
    height: auto;
    max-height: 315px;
    object-fit: contain;
    mix-blend-mode: multiply;
    display: block;
    margin-top: -12px;
  }
  .wordmark-acu {
    margin-top: 8px;
    font-family: 'Cormorant Garamond', serif;
    font-weight: 600;
    font-size: 98px;
    line-height: 0.84;
    letter-spacing: 0.08em;
    color: #0E2F24;
    padding-left: 0.08em;
  }
  .wordmark-hub {
    margin-top: 6px;
    font-family: 'Cormorant Garamond', serif;
    font-weight: 600;
    font-size: 78px;
    line-height: 0.94;
    letter-spacing: -0.015em;
    color: #0E2F24;
    white-space: nowrap;
  }
  .wordmark-hub .x-gold {
    font-style: italic;
    font-weight: 500;
    color: #A88136;
    display: inline-block;
    margin: 0 0.03em;
  }
  .hair { margin-top: 16px; width: 90px; height: 1.5px; background: #B08A40; }
</style></head>
<body>
<div class="canvas paper-grain">
  <svg class="seal-svg" viewBox="0 0 1080 1080" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <path id="topArcC" d="M 118,540 A 422,422 0 1,1 962,540"/>
      <path id="botArcC" d="M 94,540 A 446,446 0 0,0 986,540"/>
    </defs>
    <circle cx="540" cy="540" r="502" fill="none" stroke="#C5A059" stroke-width="2"/>
    <polygon points="118,532 126,540 118,548 110,540" fill="#C5A059"/>
    <polygon points="962,532 970,540 962,548 954,540" fill="#C5A059"/>
    <text font-family="'Cinzel', serif" font-size="29" font-weight="600" letter-spacing="9" fill="#F6F2E9">
      <textPath href="#topArcC" startOffset="50%" text-anchor="middle">AHRAM CANADIAN UNIVERSITY</textPath>
    </text>
    <text font-family="'Cinzel', serif" font-size="25" font-weight="500" letter-spacing="7" fill="#D4B575">
      <textPath href="#botArcC" startOffset="50%" text-anchor="middle">FACULTY OF PHARMACY · SCIENTIFIC MAGAZINE</textPath>
    </text>
  </svg>

  <div class="ivory-medallion">
    <img class="emblem" src="{{ emblem_uri }}" alt="ACU PharmaceutX Hub Emblem">
    <div class="wordmark-acu">ACU</div>
    <div class="wordmark-hub">Pharmaceut<span class="x-gold">X</span> Hub</div>
    <div class="hair"></div>
  </div>
</div>
</body></html>"""
)

# =============================================================================
# MASTER HORIZONTAL PRINT & MAGAZINE LOCKUP (2000x760)
# =============================================================================
MASTER_HORIZ_TMPL = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + BASE_LUX_CSS
    + """
  html, body, .canvas { width: 2000px; height: 760px; position: relative; }
  .canvas {
    background: #F6F2E9;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 72px;
    padding: 70px 110px;
  }
  .emb-wrap {
    width: 440px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }
  .emb-wrap img {
    width: 440px;
    height: auto;
    object-fit: contain;
    mix-blend-mode: multiply;
    display: block;
  }
  .v-sep { width: 1.5px; height: 340px; background: rgba(14, 47, 36, 0.22); flex-shrink: 0; }
  .txt-col { display: flex; flex-direction: column; justify-content: center; }
  .kicker {
    font-family: 'Cinzel', serif;
    font-weight: 600;
    font-size: 20px;
    letter-spacing: 0.26em;
    color: #936F2A;
    text-transform: uppercase;
  }
  .title {
    margin-top: 14px;
    font-family: 'Cormorant Garamond', serif;
    font-weight: 600;
    font-size: 112px;
    line-height: 0.96;
    letter-spacing: -0.015em;
    color: #0E2F24;
    white-space: nowrap;
  }
  .title .x-gold { font-style: italic; font-weight: 500; color: #A88136; display: inline-block; margin: 0 0.03em; }
  .rule { margin-top: 24px; width: 96px; height: 1.5px; background: #B08A40; }
  .dept { margin-top: 20px; font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 500; font-size: 25px; color: #263B34; }
  .sub { margin-top: 8px; font-family: 'Cormorant Garamond', serif; font-style: italic; font-weight: 500; font-size: 32px; color: #8F6C2B; }
</style></head>
<body>
<div class="canvas paper-grain">
  <div class="emb-wrap"><img src="{{ emblem_uri }}" alt="ACU PharmaceutX Hub Emblem"></div>
  <div class="v-sep"></div>
  <div class="txt-col">
    <div class="kicker">Ahram Canadian University &nbsp;&middot;&nbsp; Faculty of Pharmacy</div>
    <div class="title">ACU Pharmaceut<span class="x-gold">X</span> Hub</div>
    <div class="rule"></div>
    <div class="dept">Department of Pharmaceutics &amp; Pharmaceutical Technology</div>
    <div class="sub">Scientific Magazine &mdash; Education, Research &amp; Innovation</div>
  </div>
</div>
</body></html>"""
)

# =============================================================================
# COMPARISON BOARD: ORIGINAL VS. 3 REFINED STUDIO EDITIONS + SMALL-SIZE TEST
# =============================================================================
EVOLUTION_BOARD_TMPL = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + BASE_LUX_CSS
    + """
  html, body, .canvas { width: 1880px; height: 1140px; position: relative; }
  .canvas {
    background: #EFECE4;
    font-family: 'Plus Jakarta Sans', sans-serif;
    color: #141B18;
    display: flex;
    flex-direction: column;
  }
  .hdr {
    background: #0E2F24;
    color: #F6F2E9;
    padding: 36px 52px 32px;
    border-bottom: 2px solid #B08A40;
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
  }
  .hdr .k { font-family: 'Cinzel', serif; font-size: 14px; letter-spacing: 0.26em; color: #D2B274; }
  .hdr h1 { margin-top: 8px; font-family: 'Cormorant Garamond', serif; font-weight: 500; font-size: 56px; line-height: 0.96; }
  .hdr .r { text-align: right; font-family: 'Cormorant Garamond', serif; font-style: italic; font-size: 24px; color: #D2B274; line-height: 1.3; }
  .grid4 {
    flex: 1;
    padding: 34px 52px 38px;
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 24px;
  }
  .card {
    background: #FFFFFF;
    border: 1.5px solid #DCD6C9;
    border-radius: 18px;
    padding: 26px 24px 24px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: space-between;
    text-align: center;
    box-shadow: 0 10px 26px rgba(14, 47, 36, 0.06);
  }
  .card.rec { border: 2.5px solid #0E2F24; }
  .tag {
    font-family: 'Cinzel', serif;
    font-size: 12.5px;
    font-weight: 600;
    letter-spacing: 0.16em;
    padding: 7px 14px;
    border-radius: 999px;
  }
  .tag.old { background: #EFE6E4; color: #7C2B2B; }
  .tag.new { background: #0E2F24; color: #F6F2E9; }
  .tag.gold { background: #F2E8D2; color: #0E2F24; }
  .av-big {
    width: 318px;
    height: 318px;
    border-radius: 50%;
    overflow: hidden;
    border: 2px solid #E2DDD2;
    box-shadow: 0 12px 28px rgba(14, 47, 36, 0.14);
    background: #FFFFFF;
  }
  .av-big img { width: 100%; height: 100%; object-fit: cover; display: block; }
  .mini-row {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 18px;
    padding: 16px 0;
    border-top: 1px solid #ECE7DC;
    border-bottom: 1px solid #ECE7DC;
    width: 100%;
  }
  .mini-row .mi { display: flex; flex-direction: column; align-items: center; gap: 6px; }
  .mini-row img { border-radius: 50%; box-shadow: 0 4px 10px rgba(0, 0, 0, 0.14); border: 1px solid #DDD7C9; }
  .mini-row span { font-size: 11px; font-weight: 700; color: #566862; }
  .ttl { font-family: 'Cormorant Garamond', serif; font-weight: 600; font-size: 29px; color: #0E2F24; line-height: 1.08; }
  .desc { margin-top: 8px; font-size: 14.5px; font-weight: 500; color: #485A53; line-height: 1.42; }
</style></head>
<body>
<div class="canvas">
  <div class="hdr">
    <div>
      <div class="k">ORIGINAL EMBLEM ELEVATION &nbsp;&middot;&nbsp; MATCHED TO ARCHIVAL IVORY COVER</div>
      <h1>Your Beloved Emblem &mdash; Refined With Studio Craft</h1>
    </div>
    <div class="r">Exact Original Emblem Preserved<br>Upgraded Cormorant &amp; Cinzel Typography &middot; Archival Ivory Finish</div>
  </div>

  <div class="grid4">
    <div class="card">
      <span class="tag old">BEFORE &middot; ORIGINAL CHATGPT</span>
      <div class="av-big"><img src="{{ old_logo }}"></div>
      <div class="mini-row">
        <div class="mi"><img src="{{ old_logo }}" style="width:74px;height:74px;"><span>74px</span></div>
        <div class="mi"><img src="{{ old_logo }}" style="width:42px;height:42px;"><span>42px</span></div>
      </div>
      <div>
        <div class="ttl">Original Draft</div>
        <div class="desc">Cold white canvas, uneven AI serif kerning, and text nearly clipping the circle edges.</div>
      </div>
    </div>

    <div class="card rec">
      <span class="tag new">EDITION A &middot; CLEAN IVORY SEAL</span>
      <div class="av-big"><img src="{{ ed_a }}"></div>
      <div class="mini-row">
        <div class="mi"><img src="{{ ed_a }}" style="width:74px;height:74px;"><span>74px</span></div>
        <div class="mi"><img src="{{ ed_a }}" style="width:42px;height:42px;"><span>42px</span></div>
      </div>
      <div>
        <div class="ttl">Archival Ivory Studio</div>
        <div class="desc">Seamless warm ivory tone matching your cover, double emerald-brass seal &amp; crisp Cormorant serif.</div>
      </div>
    </div>

    <div class="card">
      <span class="tag gold">EDITION B &middot; UNIVERSITY SEAL</span>
      <div class="av-big"><img src="{{ ed_b }}"></div>
      <div class="mini-row">
        <div class="mi"><img src="{{ ed_b }}" style="width:74px;height:74px;"><span>74px</span></div>
        <div class="mi"><img src="{{ ed_b }}" style="width:42px;height:42px;"><span>42px</span></div>
      </div>
      <div>
        <div class="ttl">Heritage University Seal</div>
        <div class="desc">Adds authentic curved Ahram Canadian University &amp; Faculty of Pharmacy heritage rim lettering.</div>
      </div>
    </div>

    <div class="card rec">
      <span class="tag new">EDITION C ★ &middot; EMERALD BEZEL</span>
      <div class="av-big"><img src="{{ ed_c }}"></div>
      <div class="mini-row">
        <div class="mi"><img src="{{ ed_c }}" style="width:74px;height:74px;"><span>74px</span></div>
        <div class="mi"><img src="{{ ed_c }}" style="width:42px;height:42px;"><span>42px</span></div>
      </div>
      <div>
        <div class="ttl">Emerald Bezel Prestige</div>
        <div class="desc">Deep Botanical Emerald rim anchors the bright ivory emblem dramatically against your Ivory cover!</div>
      </div>
    </div>
  </div>
</div>
</body></html>"""
)

# =============================================================================
# LIVE FACEBOOK PAGE PAIRING MOCKUPS (APPROVED IVORY COVER + EDITIONS A & C!)
# =============================================================================
LIVE_PAIRING_TMPL = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + BASE_LUX_CSS
    + """
  html, body, .canvas { width: 1800px; height: 1410px; position: relative; }
  .canvas {
    background: #EAE6DD;
    font-family: 'Plus Jakarta Sans', sans-serif;
    color: #141B18;
    display: flex;
    flex-direction: column;
  }
  .hdr {
    background: #0E2F24;
    color: #F6F2E9;
    padding: 28px 46px;
    border-bottom: 2px solid #B08A40;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .hdr .k { font-family: 'Cinzel', serif; font-size: 13px; letter-spacing: 0.24em; color: #D2B274; }
  .hdr h1 { margin-top: 6px; font-family: 'Cormorant Garamond', serif; font-weight: 500; font-size: 46px; line-height: 1.0; }
  .stage {
    flex: 1;
    padding: 32px 46px;
    display: grid;
    grid-template-columns: 1.48fr 0.52fr;
    gap: 34px;
    align-items: center;
  }
  .desk-col { display: flex; flex-direction: column; gap: 26px; }
  .fb-card {
    background: #FFFFFF;
    border-radius: 16px;
    overflow: hidden;
    box-shadow: 0 14px 36px rgba(14, 47, 36, 0.11);
    border: 1px solid #D8D3C8;
  }
  .fb-top {
    background: #F7F8FA;
    padding: 10px 20px;
    border-bottom: 1px solid #E4E6EB;
    font-size: 12px;
    font-weight: 700;
    color: #3E514A;
    letter-spacing: 0.06em;
    display: flex;
    justify-content: space-between;
  }
  .fb-cover { width: 100%; aspect-ratio: 1640 / 624; overflow: hidden; }
  .fb-cover img { width: 100%; height: 100%; object-fit: cover; display: block; }
  .fb-bar {
    padding: 0 34px 20px;
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
  }
  .fb-l { display: flex; align-items: flex-end; gap: 22px; }
  .fb-av {
    width: 148px; height: 148px; border-radius: 50%; border: 5px solid #FFFFFF;
    overflow: hidden; margin-top: -76px; background: #F6F2E9;
    box-shadow: 0 8px 22px rgba(0, 0, 0, 0.18); position: relative; z-index: 10; flex-shrink: 0;
  }
  .fb-av img { width: 100%; height: 100%; object-fit: cover; display: block; }
  .fb-name { font-size: 27px; font-weight: 800; color: #050505; }
  .fb-meta { margin-top: 3px; font-size: 14px; font-weight: 500; color: #65676B; }
  .fb-btns { display: flex; gap: 10px; padding-bottom: 8px; }
  .btn { padding: 9px 18px; border-radius: 8px; font-size: 14px; font-weight: 700; }
  .btn.pri { background: #1877F2; color: #FFFFFF; }
  .btn.sec { background: #E4E6EB; color: #050505; }
  .phone-wrap { display: flex; justify-content: center; }
  .phone {
    width: 452px; height: 940px; background: #141A18; border-radius: 46px; padding: 16px;
    box-shadow: 0 24px 54px rgba(9, 30, 23, 0.28); display: flex;
  }
  .screen {
    flex: 1; background: #FFFFFF; border-radius: 32px; overflow: hidden;
    display: flex; flex-direction: column;
  }
  .stbar { padding: 12px 22px 8px; font-size: 12px; font-weight: 700; color: #141A18; display: flex; justify-content: space-between; }
  .mob-cov { width: 100%; height: 236px; overflow: hidden; }
  .mob-cov img { width: 100%; height: 100%; object-fit: cover; object-position: center center; display: block; }
  .mob-body { padding: 0 22px; }
  .mob-av {
    width: 132px; height: 132px; border-radius: 50%; border: 5px solid #FFFFFF;
    overflow: hidden; margin-top: -66px; background: #0E2F24; box-shadow: 0 6px 18px rgba(0, 0, 0, 0.22); position: relative; z-index: 10;
  }
  .mob-av img { width: 100%; height: 100%; object-fit: cover; display: block; }
  .mob-t { margin-top: 12px; font-size: 24px; font-weight: 800; color: #050505; }
  .mob-s { margin-top: 4px; font-size: 13.5px; color: #65676B; line-height: 1.42; }
  .mob-btns { margin-top: 16px; display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
  .mob-btns .btn { text-align: center; }
  .mob-feed { margin: 20px 22px 0; border-top: 6px solid #F0F2F5; padding-top: 14px; }
  .mob-fh { display: flex; align-items: center; gap: 10px; }
  .mob-mini { width: 38px; height: 38px; border-radius: 50%; overflow: hidden; }
  .mob-mini img { width: 100%; height: 100%; object-fit: cover; }
  .mob-img { margin-top: 10px; width: 100%; height: 240px; border-radius: 12px; overflow: hidden; }
  .mob-img img { width: 100%; height: 100%; object-fit: cover; object-position: center 14%; display: block; }
</style></head>
<body>
<div class="canvas">
  <div class="hdr">
    <div>
      <div class="k">LIVE FACEBOOK PAIRING PREVIEW &nbsp;&middot;&nbsp; APPROVED ARCHIVAL IVORY COVER</div>
      <h1>Your Approved Archival Ivory Banner + Refined Original Emblem</h1>
    </div>
    <div style="font-family:'Cormorant Garamond',serif;font-style:italic;font-size:24px;color:#D2B274;">Desktop (820&times;312) &amp; Mobile Safe-Zone Verified</div>
  </div>

  <div class="stage">
    <div class="desk-col">
      <div class="fb-card">
        <div class="fb-top"><span>PAIRING 1 ★ (HIGH-CONTRAST) &middot; EDITION C EMERALD BEZEL + ARCHIVAL IVORY COVER</span><span>fb.com/acu.pharmaceutx.hub.2026</span></div>
        <div class="fb-cover"><img src="{{ cover_uri }}"></div>
        <div class="fb-bar">
          <div class="fb-l">
            <div class="fb-av" style="background:#0E2F24;"><img src="{{ ed_c }}"></div>
            <div>
              <div class="fb-name">ACU PharmaceutX Hub</div>
              <div class="fb-meta">Department of Pharmaceutics &amp; Pharmaceutical Technology &middot; Faculty of Pharmacy, ACU</div>
            </div>
          </div>
          <div class="fb-btns"><span class="btn pri">Follow</span><span class="btn sec">Message</span></div>
        </div>
      </div>

      <div class="fb-card">
        <div class="fb-top"><span>PAIRING 2 (SEAMLESS TONAL) &middot; EDITION A ARCHIVAL IVORY SEAL + ARCHIVAL IVORY COVER</span><span>fb.com/acu.pharmaceutx.hub.2026</span></div>
        <div class="fb-cover"><img src="{{ cover_uri }}"></div>
        <div class="fb-bar">
          <div class="fb-l">
            <div class="fb-av"><img src="{{ ed_a }}"></div>
            <div>
              <div class="fb-name">ACU PharmaceutX Hub</div>
              <div class="fb-meta">Department of Pharmaceutics &amp; Pharmaceutical Technology &middot; Faculty of Pharmacy, ACU</div>
            </div>
          </div>
          <div class="fb-btns"><span class="btn pri">Follow</span><span class="btn sec">Message</span></div>
        </div>
      </div>
    </div>

    <div class="phone-wrap">
      <div class="phone">
        <div class="screen">
          <div class="stbar"><span>9:41</span><span>MOBILE PREVIEW</span></div>
          <div class="mob-cov"><img src="{{ cover_uri }}"></div>
          <div class="mob-body">
            <div class="mob-av"><img src="{{ ed_c }}"></div>
            <div class="mob-t">ACU PharmaceutX Hub</div>
            <div class="mob-s">Official Scientific Magazine &middot; Dept. of Pharmaceutics &amp; Pharmaceutical Technology, Faculty of Pharmacy, ACU</div>
            <div class="mob-btns"><span class="btn pri">Follow</span><span class="btn sec">Message</span></div>
          </div>
          <div class="mob-feed">
            <div class="mob-fh">
              <div class="mob-mini"><img src="{{ ed_c }}"></div>
              <div>
                <div style="font-size:14px;font-weight:800;color:#050505;">ACU PharmaceutX Hub</div>
                <div style="font-size:11.5px;color:#65676B;">Just now &middot; Public</div>
              </div>
            </div>
            <div class="mob-img"><img src="{{ welcome_uri }}"></div>
          </div>
        </div>
      </div>
    </div>
  </div>
</div>
</body></html>"""
)


def _save_fb_hd_pair(raw_png: Path, target_size: tuple[int, int], out_png: Path, out_jpg: Path) -> None:
    """Downsample a 2x Retina Playwright render cleanly to Facebook's 2048px HD tier
    as both lossless PNG and sRGB 4:4:4 (subsampling=0) high-quality JPEG."""
    srgb_icc = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
    im = Image.open(raw_png).convert("RGB")
    if im.size != target_size:
        im = im.resize(target_size, Image.Resampling.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=0.8, percent=38, threshold=2))
    im.save(out_png, format="PNG", optimize=True, icc_profile=srgb_icc)
    im.save(
        out_jpg,
        format="JPEG",
        quality=96,
        subsampling=0,
        optimize=True,
        progressive=True,
        icc_profile=srgb_icc,
    )


def build_final(artifact_dir: Path | None = None) -> dict[str, Path]:
    FINAL_DIR.mkdir(parents=True, exist_ok=True)
    emblem_uri, _ = extract_and_polish_original_emblem(BRAND_LOGO_PATH)
    font_css = load_luxury_fonts_css()
    media = load_all_media_uris()
    cover_iv_uri = _file_uri(PHOTOS_DIR / "photo_cover_editorial_ivory.jpg")
    env = Environment(autoescape=True)

    final_cover = FINAL_DIR / "facebook_cover_banner_FINAL.png"
    final_cover_jpg = FINAL_DIR / "facebook_cover_banner_FINAL_FB_HD.jpg"
    final_profile = FINAL_DIR / "facebook_profile_logo_FINAL.png"
    final_profile_jpg = FINAL_DIR / "facebook_profile_logo_FINAL_FB_HD.jpg"

    outputs: dict[str, Path] = {
        "cover_final": final_cover,
        "cover_final_jpg": final_cover_jpg,
        "profile_final": final_profile,
        "profile_final_jpg": final_profile_jpg,
    }

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context_2x = browser.new_context(device_scale_factor=2)
        context_1x = browser.new_context(device_scale_factor=1)
        try:
            def snap(html: str, w: int, h: int, fname: str, dpr: int = 1) -> Path:
                out_p = FINAL_DIR / fname
                ctx = context_2x if dpr == 2 else context_1x
                pg = ctx.new_page()
                pg.set_viewport_size({"width": w, "height": h})
                try:
                    pg.set_content(html, wait_until="load")
                    pg.evaluate("() => document.fonts.ready")
                    pg.screenshot(path=str(out_p), type="png")
                finally:
                    pg.close()
                logger.info("Rendered %s (%dx%d @ %dx)", fname, w, h, dpr)
                return out_p

            # Render Approved Archival Ivory Cover at 2x Retina (3280x1248) -> Facebook HD 2048x780
            raw_cover = snap(
                env.from_string(COVER_C2_TMPL).render(font_css=font_css, media=media, cover_iv_uri=cover_iv_uri),
                1640,
                624,
                "_tmp_cover_2x.png",
                dpr=2,
            )
            _save_fb_hd_pair(raw_cover, (2048, 780), final_cover, final_cover_jpg)
            raw_cover.unlink(missing_ok=True)
            shutil.copy2(final_cover, APPROVED_COVER_SRC)

            outputs["ed_a"] = snap(env.from_string(EDITION_A_TMPL).render(font_css=font_css, emblem_uri=emblem_uri), 1080, 1080, "logo_edition_A_archival_ivory.png", dpr=1)
            outputs["ed_b"] = snap(env.from_string(EDITION_B_TMPL).render(font_css=font_css, emblem_uri=emblem_uri), 1080, 1080, "logo_edition_B_university_seal.png", dpr=1)

            # Render Locked Edition C Profile Picture at 2x Retina (2160x2160) -> Facebook HD 2048x2048
            raw_ed_c = snap(
                env.from_string(EDITION_C_TMPL).render(font_css=font_css, emblem_uri=emblem_uri),
                1080,
                1080,
                "_tmp_ed_c_2x.png",
                dpr=2,
            )
            ed_c_out = FINAL_DIR / "logo_edition_C_emerald_bezel.png"
            _save_fb_hd_pair(raw_ed_c, (2048, 2048), ed_c_out, final_profile_jpg)
            raw_ed_c.unlink(missing_ok=True)
            shutil.copy2(ed_c_out, final_profile)
            outputs["ed_c"] = ed_c_out

            outputs["master_horiz"] = snap(env.from_string(MASTER_HORIZ_TMPL).render(font_css=font_css, emblem_uri=emblem_uri), 2000, 760, "logo_master_print_lockup.png", dpr=1)

            outputs["evolution_board"] = snap(
                env.from_string(EVOLUTION_BOARD_TMPL).render(
                    font_css=font_css,
                    old_logo=_file_uri(BRAND_LOGO_PATH),
                    ed_a=_file_uri(outputs["ed_a"]),
                    ed_b=_file_uri(outputs["ed_b"]),
                    ed_c=_file_uri(outputs["ed_c"]),
                ),
                1880,
                1140,
                "FINAL_LOGO_EVOLUTION_BOARD.png",
                dpr=1,
            )

            welcome_uri = _file_uri(OUTPUT_DIR / "launch_posts/post1_slide01_welcome_cover.png")
            outputs["live_pairing"] = snap(
                env.from_string(LIVE_PAIRING_TMPL).render(
                    font_css=font_css,
                    cover_uri=_file_uri(final_cover),
                    ed_a=_file_uri(outputs["ed_a"]),
                    ed_c=_file_uri(outputs["ed_c"]),
                    welcome_uri=welcome_uri,
                ),
                1800,
                1410,
                "FINAL_FACEBOOK_LIVE_PREVIEW.png",
                dpr=1,
            )
        finally:
            context_2x.close()
            context_1x.close()
            browser.close()

    if artifact_dir is not None:
        artifact_dir.mkdir(parents=True, exist_ok=True)
        for pth in outputs.values():
            shutil.copy2(pth, artifact_dir / pth.name)

    return outputs


if __name__ == "__main__":
    art = Path(r"C:\Users\Fady\.gemini\antigravity\brain\b6a0eff8-b507-4ed8-bd20-7b522c864fa0\final_identity_previews")
    res = build_final(artifact_dir=art)
    print("BUILT FINAL EVOLVED IDENTITY:", len(res), "assets in", FINAL_DIR)
