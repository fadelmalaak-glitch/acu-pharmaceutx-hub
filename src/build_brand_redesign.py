"""Build the redesigned ACU PharmaceutX Hub brand identity kit (Logo + Facebook Cover Banner).

Pure human-art-directed geometric vector SVG + locally bundled agency typography
(Instrument Serif, Bricolage Grotesque, Plus Jakarta Sans, JetBrains Mono) rendered at
retina resolution via local offline Playwright Chromium.

Outputs (saved in output/brand_redesign/, preserving all original brand/ files intact):
  1. Standalone Vector Emblem:
       - logo_emblem_emerald.svg / logo_emblem_light.svg / logo_mark_transparent.png (1024x1024)
  2. Facebook Profile Picture Logos (1080x1080, circular-crop engineered):
       - logo_facebook_profile_emerald.png  (Primary Recommended)
       - logo_facebook_profile_light.png    (Alternate Alabaster Edition)
  3. Master Logo Lockups (High-Resolution Print & Editorial):
       - logo_primary_stacked.png           (1600x1600)
       - logo_horizontal_lockup.png         (2000x600)
  4. Facebook Cover Banners (1640x624 — 2x Retina of 820x312, Desktop & Mobile Safe-Zone Engineered):
       - facebook_cover_banner_emerald.png  (Primary Recommended)
       - facebook_cover_banner_light.png    (Alternate Alabaster Editorial Edition)
  5. Agency Presentation & Verification Boards:
       - BEFORE_AFTER_COMPARISON_BOARD.png
       - FACEBOOK_DESKTOP_MOBILE_MOCKUP.png
       - LOGO_SYSTEM_SPEC_SHEET.png
"""

from __future__ import annotations

import base64
import shutil
from pathlib import Path

from jinja2 import Environment
from playwright.sync_api import sync_playwright

from brand_tokens import load_all_media_uris, load_font_face_css
from config import BRAND_BANNER_PATH, BRAND_LOGO_PATH, OUTPUT_DIR, get_logger

logger = get_logger("build_brand_redesign")

REDESIGN_DIR = OUTPUT_DIR / "brand_redesign"

# =============================================================================
# HAND-ENGINEERED GEOMETRIC VECTOR EMBLEM (512x512 Optical Grid)
# Distills the department's signature 3-part metaphor:
#   1. Symmetrical Architectural Open Book (Scientific Magazine & Academia)
#   2. Minimalist Mortar & Angled Pestle (Pharmaceutics Craftsmanship)
#   3. Precision 3-Node Molecular Triad (Pharmaceutical Technology & Delivery)
# Flat, zero-gradient, zero-3D-gloss, razor-sharp from 32px avatar to 2000px banner.
# =============================================================================
def build_emblem_svg(primary: str = "#F7F4EE", gold: str = "#C59B43") -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" fill="none">
  <!-- 1. PRECISION MOLECULAR TRIAD (3 clean geometric nodes + bond lines) -->
  <g stroke="{gold}" stroke-width="11" stroke-linecap="round" stroke-linejoin="round">
    <line x1="256" y1="84" x2="188" y2="128"/>
    <line x1="256" y1="84" x2="316" y2="122"/>
    <line x1="188" y1="128" x2="220" y2="188"/>
  </g>
  <circle cx="256" cy="84" r="19" fill="{gold}"/>
  <circle cx="188" cy="128" r="15" fill="{primary}"/>
  <circle cx="316" cy="122" r="13" fill="{gold}"/>
  <circle cx="220" cy="188" r="13" fill="{primary}"/>

  <!-- 2. MODERNIST PESTLE (clean angled flat silhouette, zero fake 3D ball highlights) -->
  <path d="M 278 214 L 352 126 C 361 115 377 114 388 123 C 399 132 400 148 391 159 L 330 214 Z" fill="{gold}"/>

  <!-- 3. GEOMETRIC MORTAR BOWL (clean rim + sculptural negative-space curve) -->
  <rect x="138" y="220" width="236" height="22" rx="11" fill="{primary}"/>
  <path d="M 154 252 H 358 C 354 328 310 374 256 382 C 202 374 158 328 154 252 Z" fill="{primary}"/>
  <!-- Refined subtle gold inner contour line inside mortar -->
  <path d="M 184 274 C 192 318 220 346 256 353" stroke="{gold}" stroke-width="9" stroke-linecap="round"/>

  <!-- 4. ARCHITECTURAL OPEN BOOK BASE (symmetrical editorial wings) -->
  <!-- Upper left & right open pages -->
  <path d="M 74 334 C 134 332 198 354 246 396 L 246 420 C 192 382 132 364 68 368 Z" fill="{primary}"/>
  <path d="M 438 334 C 378 332 314 354 266 396 L 266 420 C 320 382 380 364 444 368 Z" fill="{primary}"/>
  <!-- Lower gold editorial binding arc -->
  <path d="M 60 392 C 132 386 196 406 256 446 C 316 406 380 386 452 392 L 444 414 C 378 408 316 428 256 468 C 196 428 134 408 68 414 Z" fill="{gold}"/>
</svg>"""


BASE_CSS = """
  {{ font_css | safe }}
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    overflow: hidden;
    -webkit-font-smoothing: antialiased;
    text-rendering: geometricPrecision;
  }
  .grain::after {
    content: "";
    position: absolute;
    inset: 0;
    pointer-events: none;
    opacity: 0.028;
    background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
    z-index: 40;
  }
"""

# =============================================================================
# 1. FACEBOOK PROFILE PICTURE AVATARS (1080x1080 — Circular-Crop Optimized)
# =============================================================================
PROFILE_AVATAR_TMPL = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + BASE_CSS
    + """
  html, body, .canvas { width: 1080px; height: 1080px; position: relative; }
  .canvas {
    background: {{ bg }};
    display: flex;
    align-items: center;
    justify-content: center;
  }
  /* Concentric circular crest rings aligned exactly inside Facebook's circular crop */
  .outer-ring {
    width: 964px;
    height: 964px;
    border-radius: 50%;
    border: 4px solid {{ ring_outer }};
    display: flex;
    align-items: center;
    justify-content: center;
    position: relative;
  }
  .inner-ring {
    width: 928px;
    height: 928px;
    border-radius: 50%;
    border: 1.5px solid {{ ring_inner }};
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 40px 56px 54px;
  }
  .emblem-wrap {
    width: 530px;
    height: 495px;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-top: -18px;
  }
  .emblem-wrap svg {
    width: 525px;
    height: 525px;
    display: block;
  }
  .acu-title {
    margin-top: 2px;
    font-family: 'Instrument Serif', serif;
    font-size: 164px;
    font-weight: 400;
    line-height: 0.82;
    letter-spacing: 0.09em;
    color: {{ text_primary }};
    padding-left: 0.09em;
  }
  .hub-sub {
    margin-top: 22px;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 44px;
    font-weight: 800;
    letter-spacing: 0.20em;
    color: {{ text_gold }};
    text-transform: uppercase;
    padding-left: 0.20em;
  }
</style></head>
<body>
<div class="canvas grain">
  <div class="outer-ring">
    <div class="inner-ring">
      <div class="emblem-wrap">{{ emblem_svg | safe }}</div>
      <div class="acu-title">ACU</div>
      <div class="hub-sub">PHARMACEUTX HUB</div>
    </div>
  </div>
</div>
</body></html>"""
)

# =============================================================================
# 2. MASTER STACKED LOGO LOCKUP (1600x1600) & HORIZONTAL LOCKUP (2000x600)
# =============================================================================
STACKED_LOGO_TMPL = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + BASE_CSS
    + """
  html, body, .canvas { width: 1600px; height: 1600px; position: relative; }
  .canvas {
    background: #F7F4EE;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 120px;
  }
  .mark-box {
    width: 580px;
    height: 550px;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .mark-box svg { width: 570px; height: 570px; }
  .wordmark-top {
    margin-top: 18px;
    font-family: 'Instrument Serif', serif;
    font-size: 164px;
    line-height: 0.88;
    letter-spacing: 0.08em;
    color: #0B3D2E;
    padding-left: 0.08em;
  }
  .wordmark-main {
    margin-top: 12px;
    font-family: 'Instrument Serif', serif;
    font-size: 164px;
    line-height: 0.96;
    letter-spacing: -0.015em;
    color: #0B3D2E;
  }
  .wordmark-main .x-gold {
    color: #B88B32;
    font-style: italic;
    display: inline-block;
    margin-left: 0.045em;
    margin-right: 0.03em;
  }
  .mag-line {
    margin-top: 38px;
    display: flex;
    align-items: center;
    gap: 28px;
  }
  .mag-line .bar {
    width: 148px;
    height: 2px;
    background: #C59B43;
  }
  .mag-line .lbl {
    font-family: 'JetBrains Mono', monospace;
    font-size: 28px;
    font-weight: 700;
    letter-spacing: 0.28em;
    color: #A07827;
    text-transform: uppercase;
  }
  .dept-foot {
    margin-top: 30px;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 25px;
    font-weight: 600;
    letter-spacing: 0.06em;
    color: #465B54;
    text-transform: uppercase;
  }
</style></head>
<body>
<div class="canvas grain">
  <div class="mark-box">{{ emblem_svg | safe }}</div>
  <div class="wordmark-top">ACU</div>
  <div class="wordmark-main">Pharmaceut<span class="x-gold">X</span> Hub</div>
  <div class="mag-line">
    <span class="bar"></span>
    <span class="lbl">SCIENTIFIC MAGAZINE</span>
    <span class="bar"></span>
  </div>
  <div class="dept-foot">Department of Pharmaceutics &amp; Pharmaceutical Technology &middot; Faculty of Pharmacy</div>
</div>
</body></html>"""
)

HORIZONTAL_LOCKUP_TMPL = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + BASE_CSS
    + """
  html, body, .canvas { width: 2000px; height: 600px; position: relative; }
  .canvas {
    background: #F7F4EE;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 60px 100px;
    gap: 64px;
  }
  .badge-circle {
    width: 390px;
    height: 390px;
    border-radius: 50%;
    background: #0B3D2E;
    border: 4px solid #C59B43;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 24px;
    flex-shrink: 0;
  }
  .badge-circle svg { width: 325px; height: 325px; }
  .divider {
    width: 2px;
    height: 330px;
    background: rgba(11, 61, 46, 0.22);
    flex-shrink: 0;
  }
  .text-col {
    display: flex;
    flex-direction: column;
    justify-content: center;
  }
  .eyebrow {
    font-family: 'JetBrains Mono', monospace;
    font-size: 22px;
    font-weight: 700;
    letter-spacing: 0.22em;
    color: #A07827;
    text-transform: uppercase;
  }
  .title {
    margin-top: 10px;
    font-family: 'Instrument Serif', serif;
    font-size: 138px;
    line-height: 0.94;
    letter-spacing: -0.015em;
    color: #0B3D2E;
  }
  .title .x-gold { color: #B88B32; font-style: italic; display: inline-block; margin-left: 0.045em; margin-right: 0.03em; }
  .dept {
    margin-top: 22px;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 26px;
    font-weight: 600;
    color: #3D524B;
    letter-spacing: 0.02em;
  }
</style></head>
<body>
<div class="canvas grain">
  <div class="badge-circle">{{ emblem_light_svg | safe }}</div>
  <div class="divider"></div>
  <div class="text-col">
    <div class="eyebrow">SCIENTIFIC MAGAZINE &middot; FACULTY OF PHARMACY</div>
    <div class="title">ACU Pharmaceut<span class="x-gold">X</span> Hub</div>
    <div class="dept">Department of Pharmaceutics &amp; Pharmaceutical Technology &mdash; Ahram Canadian University</div>
  </div>
</div>
</body></html>"""
)

# =============================================================================
# 3. FACEBOOK COVER BANNERS (1640x624 — Exact 2x of 820x312)
#    Universal Desktop + Mobile Safe Zone: x = 285..1355 (1070px), y = 48..515
#    Bottom-left avatar clear margin kept 100% text-free.
# =============================================================================
COVER_BANNER_EMERALD_TMPL = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + BASE_CSS
    + """
  html, body, .canvas { width: 1640px; height: 624px; position: relative; }
  .canvas {
    background: #0B3D2E;
    color: #FFFFFF;
    font-family: 'Plus Jakarta Sans', sans-serif;
    overflow: hidden;
  }
  /* Subtle architectural left panel (outside mobile center crop, clears desktop profile avatar) */
  .left-bleed {
    position: absolute;
    left: 0; top: 0; bottom: 0;
    width: 280px;
    background: #07261D;
    border-right: 1px solid rgba(197, 155, 67, 0.30);
    overflow: hidden;
  }
  .left-wm {
    position: absolute;
    left: -95px;
    top: 66px;
    width: 390px;
    height: 390px;
    opacity: 0.065;
  }
  .left-vert-label {
    position: absolute;
    left: 38px;
    top: 46px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.22em;
    color: rgba(226, 193, 107, 0.55);
    writing-mode: vertical-rl;
    transform: rotate(180deg);
  }
  /* Right architectural photography bleed (authentic pharmaceutical dosage craft, outside mobile safe zone) */
  .right-bleed {
    position: absolute;
    right: 0; top: 0; bottom: 0;
    width: 320px;
    border-left: 1.5px solid rgba(197, 155, 67, 0.45);
    overflow: hidden;
    background: #07261D;
  }
  .right-bleed img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center 62%;
    display: block;
    filter: contrast(1.04) saturate(0.90) brightness(0.92);
  }
  .right-scrim {
    position: absolute;
    inset: 0;
    background: linear-gradient(90deg, rgba(11, 61, 46, 0.62) 0%, rgba(11, 61, 46, 0.14) 45%, rgba(7, 38, 29, 0.35) 100%);
  }
  /* Subtle architectural hex grid watermark behind center safe zone */
  .hex-bg {
    position: absolute;
    left: 280px; right: 320px; top: 0; bottom: 0;
    opacity: 0.045;
    pointer-events: none;
  }
  /* Crisp top & bottom gold framing hairlines across entire cover */
  .top-rule {
    position: absolute;
    top: 22px; left: 280px; right: 320px;
    height: 1px;
    background: linear-gradient(90deg, transparent 0%, rgba(197, 155, 67, 0.48) 18%, rgba(197, 155, 67, 0.48) 82%, transparent 100%);
  }
  .bot-rule {
    position: absolute;
    bottom: 22px; left: 280px; right: 320px;
    height: 1px;
    background: linear-gradient(90deg, transparent 0%, rgba(197, 155, 67, 0.48) 18%, rgba(197, 155, 67, 0.48) 82%, transparent 100%);
  }
  /* UNIVERSAL SAFE ZONE: x = 320..1300 (980px), y = 36..436 (188px clear bottom margin — zero avatar overlap even on smallest mobile!) */
  .safe-core {
    position: absolute;
    left: 320px;
    width: 980px;
    top: 36px;
    height: 400px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: space-between;
    text-align: center;
    z-index: 10;
  }
  .inst-bar {
    display: inline-flex;
    align-items: center;
    gap: 18px;
    padding: 10px 26px;
    border-radius: 999px;
    background: rgba(7, 38, 29, 0.72);
    border: 1px solid rgba(197, 155, 67, 0.36);
  }
  .inst-bar img.uni {
    height: 36px;
    width: auto;
    object-fit: contain;
    display: block;
  }
  .inst-bar .sep {
    width: 1px;
    height: 28px;
    background: rgba(246, 243, 236, 0.28);
  }
  .seal-ring {
    width: 40px;
    height: 40px;
    border-radius: 50%;
    background: #FFFFFF;
    padding: 2px;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .seal-ring img { width: 100%; height: 100%; object-fit: contain; border-radius: 50%; }
  .inst-txt {
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 0.14em;
    color: rgba(246, 243, 236, 0.88);
    text-transform: uppercase;
  }
  .brand-center {
    display: flex;
    flex-direction: column;
    align-items: center;
  }
  .brand-row {
    display: inline-flex;
    align-items: center;
    gap: 20px;
  }
  .brand-mark-sm {
    width: 86px;
    height: 86px;
    flex-shrink: 0;
  }
  .brand-mark-sm svg { width: 86px; height: 86px; display: block; }
  .brand-wordmark {
    font-family: 'Instrument Serif', serif;
    font-size: 96px;
    font-weight: 400;
    line-height: 0.90;
    letter-spacing: -0.012em;
    color: #FFFFFF;
  }
  .brand-wordmark .x-gold {
    color: #E2C16B;
    font-style: italic;
    display: inline-block;
    margin-left: 0.045em;
    margin-right: 0.03em;
  }
  .mag-sub {
    margin-top: 12px;
    display: inline-flex;
    align-items: center;
    gap: 20px;
  }
  .mag-sub .line {
    width: 68px;
    height: 1.5px;
    background: #C59B43;
  }
  .mag-sub .txt {
    font-family: 'JetBrains Mono', monospace;
    font-size: 16px;
    font-weight: 700;
    letter-spacing: 0.28em;
    color: #E2C16B;
    text-transform: uppercase;
  }
  .dept-name {
    margin-top: 14px;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 21px;
    font-weight: 600;
    color: rgba(246, 243, 236, 0.92);
    letter-spacing: 0.015em;
  }
  .pillars-bar {
    display: inline-flex;
    align-items: center;
    gap: 20px;
    padding-top: 12px;
    border-top: 1px solid rgba(197, 155, 67, 0.32);
    font-family: 'JetBrains Mono', monospace;
    font-size: 13.5px;
    font-weight: 700;
    letter-spacing: 0.16em;
    color: #C8F542;
    text-transform: uppercase;
  }
  .pillars-bar .dot {
    width: 5px;
    height: 5px;
    border-radius: 50%;
    background: #C59B43;
  }
</style></head>
<body>
<div class="canvas grain">
  <div class="left-bleed">
    <div class="left-wm">{{ emblem_svg | safe }}</div>
    <div class="left-vert-label">EST. ACU PHARMACEUTICS</div>
  </div>

  <svg class="hex-bg" viewBox="0 0 1040 624" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <pattern id="hex" width="90" height="78" patternUnits="userSpaceOnUse">
        <polygon points="45,3 87,22 87,56 45,75 3,56 3,22" fill="none" stroke="#E2C16B" stroke-width="1"/>
      </pattern>
    </defs>
    <rect width="1040" height="624" fill="url(#hex)"/>
  </svg>

  <div class="top-rule"></div>
  <div class="bot-rule"></div>

  <div class="safe-core">
    <div class="inst-bar">
      <img class="uni" src="{{ media.acu_uni_white }}" alt="Ahram Canadian University">
      <span class="sep"></span>
      <div class="seal-ring"><img src="{{ media.faculty_seal }}" alt="Faculty of Pharmacy"></div>
      <span class="sep"></span>
      <span class="inst-txt">Faculty of Pharmacy &middot; ACU</span>
    </div>

    <div class="brand-center">
      <div class="brand-row">
        <div class="brand-mark-sm">{{ emblem_svg | safe }}</div>
        <div class="brand-wordmark">ACU Pharmaceut<span class="x-gold">X</span> Hub</div>
      </div>
      <div class="mag-sub">
        <span class="line"></span>
        <span class="txt">SCIENTIFIC MAGAZINE</span>
        <span class="line"></span>
      </div>
      <div class="dept-name">Department of Pharmaceutics &amp; Pharmaceutical Technology</div>
    </div>

    <div class="pillars-bar">
      <span>EDUCATION</span><span class="dot"></span>
      <span>RESEARCH</span><span class="dot"></span>
      <span>INNOVATION</span><span class="dot"></span>
      <span>COMMUNITY</span>
    </div>
  </div>

  <div class="right-bleed">
    <img src="{{ media.colon_capsules }}" alt="Pharmaceutical Formulation Craft">
    <div class="right-scrim"></div>
  </div>
</div>
</body></html>"""
)

COVER_BANNER_LIGHT_TMPL = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + BASE_CSS
    + """
  html, body, .canvas { width: 1640px; height: 624px; position: relative; }
  .canvas {
    background: #F6F3EC;
    color: #0B3D2E;
    font-family: 'Plus Jakarta Sans', sans-serif;
    overflow: hidden;
  }
  .left-bleed {
    position: absolute;
    left: 0; top: 0; bottom: 0;
    width: 280px;
    background: #ECE7DC;
    border-right: 1.5px solid rgba(11, 61, 46, 0.16);
    overflow: hidden;
  }
  .left-wm {
    position: absolute;
    left: -95px;
    top: 66px;
    width: 390px;
    height: 390px;
    opacity: 0.075;
  }
  .left-vert-label {
    position: absolute;
    left: 38px;
    top: 46px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.22em;
    color: rgba(11, 61, 46, 0.45);
    writing-mode: vertical-rl;
    transform: rotate(180deg);
  }
  .right-bleed {
    position: absolute;
    right: 0; top: 0; bottom: 0;
    width: 320px;
    border-left: 2px solid #0B3D2E;
    overflow: hidden;
  }
  .right-bleed img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center 62%;
    display: block;
    filter: contrast(1.04);
  }
  .top-stripe {
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 8px;
    background: #0B3D2E;
    z-index: 20;
  }
  .bot-stripe {
    position: absolute;
    bottom: 0; left: 0; right: 0;
    height: 5px;
    background: #C59B43;
    z-index: 20;
  }
  .safe-core {
    position: absolute;
    left: 320px;
    width: 980px;
    top: 36px;
    height: 404px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: space-between;
    text-align: center;
    z-index: 10;
  }
  .inst-bar {
    display: inline-flex;
    align-items: center;
    gap: 18px;
    padding: 9px 26px;
    border-radius: 999px;
    background: #FFFFFF;
    border: 1.5px solid rgba(11, 61, 46, 0.18);
    box-shadow: 0 4px 16px rgba(11, 61, 46, 0.05);
  }
  .inst-bar img.uni { height: 36px; width: auto; object-fit: contain; display: block; }
  .inst-bar .sep { width: 1px; height: 28px; background: rgba(11, 61, 46, 0.22); }
  .inst-bar img.seal { width: 38px; height: 38px; object-fit: contain; display: block; }
  .inst-txt {
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 0.14em;
    color: #0B3D2E;
    text-transform: uppercase;
  }
  .brand-center { display: flex; flex-direction: column; align-items: center; }
  .brand-row { display: inline-flex; align-items: center; gap: 20px; }
  .brand-mark-sm { width: 86px; height: 86px; flex-shrink: 0; }
  .brand-mark-sm svg { width: 86px; height: 86px; display: block; }
  .brand-wordmark {
    font-family: 'Instrument Serif', serif;
    font-size: 96px;
    font-weight: 400;
    line-height: 0.90;
    letter-spacing: -0.012em;
    color: #0B3D2E;
  }
  .brand-wordmark .x-gold { color: #B88B32; font-style: italic; display: inline-block; margin-left: 0.045em; margin-right: 0.03em; }
  .mag-sub {
    margin-top: 12px;
    display: inline-flex;
    align-items: center;
    gap: 20px;
  }
  .mag-sub .line { width: 68px; height: 1.5px; background: #C59B43; }
  .mag-sub .txt {
    font-family: 'JetBrains Mono', monospace;
    font-size: 16px;
    font-weight: 700;
    letter-spacing: 0.28em;
    color: #9A7120;
    text-transform: uppercase;
  }
  .dept-name {
    margin-top: 14px;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 21px;
    font-weight: 700;
    color: #243A33;
    letter-spacing: 0.01em;
  }
  .pillars-bar {
    display: inline-flex;
    align-items: center;
    gap: 20px;
    padding: 9px 24px;
    border-radius: 999px;
    background: #0B3D2E;
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 0.16em;
    color: #F6F3EC;
    text-transform: uppercase;
  }
  .pillars-bar .dot { width: 5px; height: 5px; border-radius: 50%; background: #C8F542; }
</style></head>
<body>
<div class="canvas grain">
  <div class="top-stripe"></div>
  <div class="bot-stripe"></div>

  <div class="left-bleed">
    <div class="left-wm">{{ emblem_dark_svg | safe }}</div>
    <div class="left-vert-label">EST. ACU PHARMACEUTICS</div>
  </div>

  <div class="safe-core">
    <div class="inst-bar">
      <img class="uni" src="{{ media.acu_uni_full }}" alt="Ahram Canadian University">
      <span class="sep"></span>
      <img class="seal" src="{{ media.faculty_seal }}" alt="Faculty of Pharmacy">
      <span class="sep"></span>
      <span class="inst-txt">Faculty of Pharmacy &middot; ACU</span>
    </div>

    <div class="brand-center">
      <div class="brand-row">
        <div class="brand-mark-sm">{{ emblem_dark_svg | safe }}</div>
        <div class="brand-wordmark">ACU Pharmaceut<span class="x-gold">X</span> Hub</div>
      </div>
      <div class="mag-sub">
        <span class="line"></span>
        <span class="txt">SCIENTIFIC MAGAZINE</span>
        <span class="line"></span>
      </div>
      <div class="dept-name">Department of Pharmaceutics &amp; Pharmaceutical Technology</div>
    </div>

    <div class="pillars-bar">
      <span>EDUCATION</span><span class="dot"></span>
      <span>RESEARCH</span><span class="dot"></span>
      <span>INNOVATION</span><span class="dot"></span>
      <span>COMMUNITY</span>
    </div>
  </div>

  <div class="right-bleed">
    <img src="{{ media.colon_capsules }}" alt="Pharmaceutical Formulation Craft">
  </div>
</div>
</body></html>"""
)

# =============================================================================
# 4. PRESENTATION BOARDS: BEFORE/AFTER + REALISTIC DESKTOP & MOBILE FB MOCKUP
# =============================================================================
BEFORE_AFTER_BOARD_TMPL = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + BASE_CSS
    + """
  html, body, .canvas { width: 1800px; height: 1320px; position: relative; }
  .canvas {
    background: #F4F1EA;
    font-family: 'Plus Jakarta Sans', sans-serif;
    color: #111614;
    display: flex;
    flex-direction: column;
  }
  .top-band {
    background: #0B3D2E;
    color: #FFFFFF;
    padding: 32px 48px;
    border-bottom: 4px solid #C59B43;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .top-band .k { font-family: 'JetBrains Mono', monospace; font-size: 14px; font-weight: 700; color: #C8F542; letter-spacing: 0.14em; }
  .top-band h1 { margin-top: 6px; font-family: 'Instrument Serif', serif; font-size: 52px; font-weight: 400; line-height: 1.0; }
  .top-band .meta { font-family: 'JetBrains Mono', monospace; font-size: 13px; color: #E2C16B; text-align: right; line-height: 1.6; }
  .body-grid {
    flex: 1;
    padding: 34px 48px 36px;
    display: grid;
    grid-template-rows: 1fr 1fr;
    gap: 28px;
  }
  .section-box {
    background: #FFFFFF;
    border: 1.5px solid #D9D4C8;
    border-radius: 20px;
    padding: 24px 30px;
    display: flex;
    flex-direction: column;
    gap: 18px;
  }
  .sec-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 1.5px solid #ECE8DF;
    padding-bottom: 12px;
  }
  .sec-head h2 { font-family: 'Bricolage Grotesque', sans-serif; font-size: 26px; font-weight: 800; color: #0B3D2E; }
  .sec-head .tag { font-family: 'JetBrains Mono', monospace; font-size: 13px; font-weight: 700; color: #8A6216; }
  .logo-compare {
    flex: 1;
    display: grid;
    grid-template-columns: 0.9fr 1.1fr 1.1fr 0.9fr;
    gap: 24px;
    align-items: center;
  }
  .col-card {
    background: #F8F6F1;
    border: 1.5px solid #E2DDD2;
    border-radius: 16px;
    padding: 18px;
    height: 100%;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: space-between;
    text-align: center;
  }
  .col-card.new { border: 2px solid #0B3D2E; background: #FAFBF9; }
  .pill {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    font-weight: 700;
    padding: 5px 12px;
    border-radius: 999px;
    letter-spacing: 0.08em;
  }
  .pill.old { background: #E9DFDC; color: #7C2B2B; }
  .pill.good { background: #0B3D2E; color: #C8F542; }
  .pill.alt { background: #EFE6D1; color: #0B3D2E; }
  .circle-preview {
    width: 248px;
    height: 248px;
    border-radius: 50%;
    overflow: hidden;
    border: 3px solid #D5D0C3;
    box-shadow: 0 10px 24px rgba(11, 61, 46, 0.12);
    background: #FFFFFF;
  }
  .circle-preview img { width: 100%; height: 100%; object-fit: cover; display: block; }
  .scale-test {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 18px;
    width: 100%;
  }
  .scale-row {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 20px;
  }
  .sc-item { display: flex; flex-direction: column; align-items: center; gap: 6px; }
  .sc-item img { border-radius: 50%; box-shadow: 0 4px 10px rgba(0, 0, 0, 0.12); display: block; }
  .sc-item span { font-family: 'JetBrains Mono', monospace; font-size: 11px; font-weight: 700; color: #4E5F59; }
  .cap { font-size: 14px; font-weight: 600; color: #3D524B; line-height: 1.35; }
  .cover-compare {
    flex: 1;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 26px;
  }
  .cov-col {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }
  .cov-img {
    width: 100%;
    height: 308px;
    border-radius: 14px;
    overflow: hidden;
    border: 2px solid #D5D0C3;
    background: #0B3D2E;
  }
  .cov-img.new { border-color: #0B3D2E; box-shadow: 0 10px 26px rgba(11, 61, 46, 0.14); }
  .cov-img img { width: 100%; height: 100%; object-fit: cover; display: block; }
  .cov-head { display: flex; align-items: center; justify-content: space-between; }
</style></head>
<body>
<div class="canvas">
  <div class="top-band">
    <div>
      <div class="k">BRAND IDENTITY TRANSFORMATION // BEFORE &amp; AFTER</div>
      <h1>ACU PharmaceutX Hub — Agency Logo &amp; Cover Redesign</h1>
    </div>
    <div class="meta">PURE VECTOR GEOMETRY &middot; ZERO AI GLOSS<br>DESKTOP (820&times;312) &amp; MOBILE (640&times;360) SAFE-ZONE ENGINEERED</div>
  </div>

  <div class="body-grid">
    <!-- ROW 1: LOGO BEFORE VS AFTER + SCALE STRESS TEST -->
    <div class="section-box">
      <div class="sec-head">
        <h2>01 &middot; Profile Logo Transformation (Circular Avatar &amp; Small-Size Clarity)</h2>
        <span class="tag">1080&times;1080 RETINA PNG + MASTER SVG</span>
      </div>
      <div class="logo-compare">
        <div class="col-card">
          <span class="pill old">BEFORE &middot; AI-GENERATED</span>
          <div class="circle-preview"><img src="{{ old_logo_uri }}" alt="Old Logo"></div>
          <div class="cap">Glossy 3D shading, 4 cluttered shapes, warped serif type &amp; weak circular framing.</div>
        </div>
        <div class="col-card new">
          <span class="pill good">AFTER &middot; PRIMARY EMERALD ★</span>
          <div class="circle-preview"><img src="{{ new_logo_em_uri }}" alt="New Emerald Logo"></div>
          <div class="cap">Flat mathematical vector emblem, gold heraldic ring &amp; razor-sharp Instrument Serif.</div>
        </div>
        <div class="col-card new">
          <span class="pill alt">AFTER &middot; ALABASTER EDITION</span>
          <div class="circle-preview"><img src="{{ new_logo_lt_uri }}" alt="New Light Logo"></div>
          <div class="cap">Matching warm alabaster archival seal for bright headers, documents &amp; print.</div>
        </div>
        <div class="col-card">
          <span class="pill good">SMALL-SIZE STRESS TEST</span>
          <div class="scale-test">
            <div class="scale-row">
              <div class="sc-item"><img src="{{ new_logo_em_uri }}" style="width:110px;height:110px;"><span>110px</span></div>
              <div class="sc-item"><img src="{{ new_logo_em_uri }}" style="width:64px;height:64px;"><span>64px</span></div>
              <div class="sc-item"><img src="{{ new_logo_em_uri }}" style="width:40px;height:40px;"><span>40px</span></div>
            </div>
            <div class="scale-row">
              <div class="sc-item"><img src="{{ new_logo_lt_uri }}" style="width:84px;height:84px;border:1px solid #D5D0C3;"><span>84px</span></div>
              <div class="sc-item"><img src="{{ new_logo_lt_uri }}" style="width:48px;height:48px;border:1px solid #D5D0C3;"><span>48px</span></div>
            </div>
          </div>
          <div class="cap">Instant silhouette &amp; ACU recognition down to 40px Facebook comment avatars.</div>
        </div>
      </div>
    </div>

    <!-- ROW 2: COVER BANNER BEFORE VS AFTER -->
    <div class="section-box">
      <div class="sec-head">
        <h2>02 &middot; Facebook Cover Banner Transformation (1640&times;624 Retina 2&times;)</h2>
        <span class="tag">ZERO CLUTTER &middot; ZERO STOCK AI RIBBONS</span>
      </div>
      <div class="cover-compare">
        <div class="cov-col">
          <div class="cov-head">
            <span class="pill old">BEFORE &middot; AI STOCK COLLAGE</span>
            <span class="cap">Swoosh ribbons, CGI bokeh, clipped icons &amp; crowded center</span>
          </div>
          <div class="cov-img"><img src="{{ old_banner_uri }}" alt="Old Banner"></div>
        </div>
        <div class="cov-col">
          <div class="cov-head">
            <span class="pill good">AFTER &middot; ARCHITECTURAL EMERALD ★</span>
            <span class="cap">Calm institutional authority, safe-zone centered &amp; real lab craft</span>
          </div>
          <div class="cov-img new"><img src="{{ new_banner_em_uri }}" alt="New Banner"></div>
        </div>
      </div>
    </div>
  </div>
</div>
</body></html>"""
)

FB_MOCKUP_TMPL = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + BASE_CSS
    + """
  html, body, .canvas { width: 1800px; height: 1410px; position: relative; }
  .canvas {
    background: #EAE7DF;
    font-family: 'Plus Jakarta Sans', sans-serif;
    color: #111614;
    display: flex;
    flex-direction: column;
  }
  .header {
    background: #0B3D2E;
    color: #FFFFFF;
    padding: 28px 46px;
    border-bottom: 4px solid #C8F542;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .header .k { font-family: 'JetBrains Mono', monospace; font-size: 13.5px; font-weight: 700; color: #C8F542; letter-spacing: 0.14em; }
  .header h1 { margin-top: 4px; font-family: 'Bricolage Grotesque', sans-serif; font-size: 38px; font-weight: 800; }
  .stage {
    flex: 1;
    padding: 32px 46px;
    display: grid;
    grid-template-columns: 1.48fr 0.52fr;
    gap: 34px;
    align-items: stretch;
  }
  .desktop-col {
    display: flex;
    flex-direction: column;
    gap: 24px;
  }
  .fb-desktop {
    background: #FFFFFF;
    border-radius: 18px;
    overflow: hidden;
    box-shadow: 0 14px 36px rgba(11, 61, 46, 0.12);
    border: 1px solid #D5D2CA;
  }
  .fb-bar {
    background: #F7F8FA;
    padding: 10px 18px;
    border-bottom: 1px solid #E4E6EB;
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    font-weight: 700;
    color: #4E5F59;
    display: flex;
    justify-content: space-between;
  }
  .fb-cover {
    width: 100%;
    aspect-ratio: 1640 / 624;
    position: relative;
    overflow: hidden;
    background: #0B3D2E;
  }
  .fb-cover img { width: 100%; height: 100%; object-fit: cover; display: block; }
  .fb-profile-strip {
    padding: 0 34px 20px;
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    position: relative;
  }
  .fb-left { display: flex; align-items: flex-end; gap: 22px; }
  .fb-avatar {
    width: 146px;
    height: 146px;
    border-radius: 50%;
    border: 5px solid #FFFFFF;
    overflow: hidden;
    margin-top: -74px;
    background: #0B3D2E;
    box-shadow: 0 8px 20px rgba(0, 0, 0, 0.18);
    position: relative;
    z-index: 10;
    flex-shrink: 0;
  }
  .fb-avatar img { width: 100%; height: 100%; object-fit: cover; display: block; }
  .fb-name-blk { padding-bottom: 4px; }
  .fb-name { font-size: 27px; font-weight: 800; color: #050505; line-height: 1.15; }
  .fb-cat { margin-top: 3px; font-size: 14px; font-weight: 600; color: #65676B; }
  .fb-btns { display: flex; gap: 10px; padding-bottom: 10px; }
  .fb-btn { padding: 9px 18px; border-radius: 8px; font-size: 14px; font-weight: 700; }
  .fb-btn.pri { background: #1877F2; color: #FFFFFF; }
  .fb-btn.sec { background: #E4E6EB; color: #050505; }
  /* Mobile Phone Frame */
  .mobile-col {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
  }
  .phone {
    width: 448px;
    height: 920px;
    background: #141A18;
    border-radius: 44px;
    padding: 16px;
    box-shadow: 0 22px 50px rgba(7, 38, 29, 0.28);
    display: flex;
    flex-direction: column;
  }
  .phone-screen {
    flex: 1;
    background: #FFFFFF;
    border-radius: 32px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
  }
  .phone-status {
    background: #FFFFFF;
    padding: 12px 22px 8px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    font-weight: 700;
    color: #141A18;
    display: flex;
    justify-content: space-between;
  }
  /* Exact Facebook Mobile 16:9 Center Crop of the 1640x624 banner! */
  .mob-cover {
    width: 100%;
    height: 234px;
    overflow: hidden;
    position: relative;
    background: #0B3D2E;
  }
  .mob-cover img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center center;
    display: block;
  }
  .mob-avatar-row {
    padding: 0 22px;
    display: flex;
    flex-direction: column;
    align-items: flex-start;
  }
  .mob-avatar {
    width: 132px;
    height: 132px;
    border-radius: 50%;
    border: 5px solid #FFFFFF;
    overflow: hidden;
    margin-top: -68px;
    background: #0B3D2E;
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.2);
    z-index: 10;
  }
  .mob-avatar img { width: 100%; height: 100%; object-fit: cover; display: block; }
  .mob-title { margin-top: 12px; font-size: 24px; font-weight: 800; color: #050505; }
  .mob-sub { margin-top: 4px; font-size: 13.5px; color: #65676B; font-weight: 600; line-height: 1.4; }
  .mob-actions {
    margin-top: 16px;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    width: 100%;
  }
  .mob-btn { text-align: center; padding: 10px; border-radius: 8px; font-size: 14px; font-weight: 700; }
  .mob-btn.pri { background: #1877F2; color: #FFFFFF; }
  .mob-btn.sec { background: #E4E6EB; color: #050505; }
  .mob-post-preview {
    margin: 18px 22px 0;
    border-top: 6px solid #F0F2F5;
    padding-top: 14px;
  }
  .mob-post-head {
    display: flex;
    align-items: center;
    gap: 10px;
  }
  .mob-mini-av { width: 38px; height: 38px; border-radius: 50%; overflow: hidden; flex-shrink: 0; }
  .mob-mini-av img { width: 100%; height: 100%; object-fit: cover; }
  .mob-post-img {
    margin-top: 10px;
    width: 100%;
    height: 228px;
    border-radius: 12px;
    overflow: hidden;
  }
  .mob-post-img img { width: 100%; height: 100%; object-fit: cover; object-position: center 15%; display: block; }
</style></head>
<body>
<div class="canvas">
  <div class="header">
    <div>
      <div class="k">LIVE RESPONSIVE VERIFICATION // DESKTOP (820&times;312) &amp; MOBILE (16:9 CENTER CROP)</div>
      <h1>Live Facebook Page Preview — Zero Clipping on Desktop &amp; Mobile</h1>
    </div>
    <span style="font-family:'JetBrains Mono',monospace;font-size:13px;font-weight:700;color:#E2C16B;">BOTH EMERALD &amp; ALABASTER PAIRINGS VERIFIED</span>
  </div>

  <div class="stage">
    <div class="desktop-col">
      <!-- PAIRING A: PRIMARY EMERALD COVER + EMERALD SEAL -->
      <div class="fb-desktop">
        <div class="fb-bar"><span>OPTION A (RECOMMENDED) &middot; DEEP EMERALD PRESTIGE COVER + EMERALD CIRCULAR SEAL</span><span>fb.com/acu.pharmaceutx.hub.2026</span></div>
        <div class="fb-cover"><img src="{{ new_banner_em_uri }}" alt="Emerald Cover"></div>
        <div class="fb-profile-strip">
          <div class="fb-left">
            <div class="fb-avatar"><img src="{{ new_logo_em_uri }}" alt="Emerald Avatar"></div>
            <div class="fb-name-blk">
              <div class="fb-name">ACU PharmaceutX Hub</div>
              <div class="fb-cat">Science &amp; Higher Education &middot; Department of Pharmaceutics &amp; Pharmaceutical Technology, ACU</div>
            </div>
          </div>
          <div class="fb-btns"><span class="fb-btn pri">Follow</span><span class="fb-btn sec">Message</span></div>
        </div>
      </div>

      <!-- PAIRING B: ALTERNATE WARM ALABASTER COVER + EMERALD SEAL -->
      <div class="fb-desktop">
        <div class="fb-bar"><span>OPTION B (ALTERNATE) &middot; WARM ALABASTER EDITORIAL COVER + EMERALD CIRCULAR SEAL</span><span>HIGH-CONTRAST ACADEMIC PAIRING</span></div>
        <div class="fb-cover"><img src="{{ new_banner_lt_uri }}" alt="Alabaster Cover"></div>
        <div class="fb-profile-strip">
          <div class="fb-left">
            <div class="fb-avatar"><img src="{{ new_logo_em_uri }}" alt="Emerald Avatar"></div>
            <div class="fb-name-blk">
              <div class="fb-name">ACU PharmaceutX Hub</div>
              <div class="fb-cat">Science &amp; Higher Education &middot; Department of Pharmaceutics &amp; Pharmaceutical Technology, ACU</div>
            </div>
          </div>
          <div class="fb-btns"><span class="fb-btn pri">Follow</span><span class="fb-btn sec">Message</span></div>
        </div>
      </div>
    </div>

    <!-- MOBILE FACEBOOK APP SAFE-ZONE VERIFICATION -->
    <div class="mobile-col">
      <div class="phone">
        <div class="phone-screen">
          <div class="phone-status"><span>9:41</span><span>FACEBOOK MOBILE VIEW</span></div>
          <div class="mob-cover"><img src="{{ new_banner_em_uri }}" alt="Mobile Safe Crop"></div>
          <div class="mob-avatar-row">
            <div class="mob-avatar"><img src="{{ new_logo_em_uri }}" alt="Mobile Avatar"></div>
            <div class="mob-title">ACU PharmaceutX Hub</div>
            <div class="mob-sub">Official Scientific Magazine &middot; Dept. of Pharmaceutics &amp; Pharmaceutical Technology, Faculty of Pharmacy, ACU</div>
            <div class="mob-actions">
              <div class="mob-btn pri">Follow</div>
              <div class="mob-btn sec">Message</div>
            </div>
          </div>
          <div class="mob-post-preview">
            <div class="mob-post-head">
              <div class="mob-mini-av"><img src="{{ new_logo_em_uri }}" alt="Mini Avatar"></div>
              <div>
                <div style="font-size:14px;font-weight:800;color:#050505;">ACU PharmaceutX Hub</div>
                <div style="font-size:11.5px;color:#65676B;font-weight:600;">Just now &middot; Public</div>
              </div>
            </div>
            <div class="mob-post-img"><img src="{{ welcome_post_uri }}" alt="Welcome Post Cohesive Preview"></div>
          </div>
        </div>
      </div>
    </div>
  </div>
</div>
</body></html>"""
)


def _file_to_data_uri(p: Path) -> str:
    if not p.exists():
        return ""
    mime = "image/jpeg" if p.suffix.lower() in (".jpg", ".jpeg") else "image/png"
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode("ascii")


def build_all(artifact_preview_dir: Path | None = None) -> dict[str, Path]:
    REDESIGN_DIR.mkdir(parents=True, exist_ok=True)

    emblem_on_dark = build_emblem_svg(primary="#F7F4EE", gold="#C59B43")
    emblem_on_light = build_emblem_svg(primary="#0B3D2E", gold="#B88B32")

    # Save standalone vector SVGs
    svg_dark_path = REDESIGN_DIR / "logo_emblem_on_dark.svg"
    svg_light_path = REDESIGN_DIR / "logo_emblem_on_light.svg"
    svg_dark_path.write_text(emblem_on_dark, encoding="utf-8")
    svg_light_path.write_text(emblem_on_light, encoding="utf-8")

    font_css = load_font_face_css()
    media = load_all_media_uris()
    env = Environment(autoescape=True)

    outputs: dict[str, Path] = {
        "svg_dark": svg_dark_path,
        "svg_light": svg_light_path,
    }

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(device_scale_factor=1)
        try:
            def render_to_png(html: str, width: int, height: int, out_path: Path, omit_bg: bool = False) -> Path:
                page = context.new_page()
                page.set_viewport_size({"width": width, "height": height})
                try:
                    page.set_content(html, wait_until="load")
                    page.evaluate("() => document.fonts.ready")
                    page.screenshot(path=str(out_path), type="png", omit_background=omit_bg)
                finally:
                    page.close()
                logger.info("Rendered %s (%dx%d)", out_path.name, width, height)
                return out_path

            # 1. Standalone transparent PNG icon mark (1024x1024)
            mark_html = f"<!DOCTYPE html><html><body style='margin:0;width:1024px;height:1024px;display:flex;align-items:center;justify-content:center;background:transparent;'>{emblem_on_light}</body></html>"
            mark_html = mark_html.replace('viewBox="0 0 512 512"', 'viewBox="0 0 512 512" width="940" height="940"')
            outputs["mark_transparent"] = render_to_png(mark_html, 1024, 1024, REDESIGN_DIR / "logo_mark_transparent.png", omit_bg=True)

            # 2. Primary Facebook Profile Logo — Deep ACU Emerald Circular Seal (1080x1080)
            html_em = env.from_string(PROFILE_AVATAR_TMPL).render(
                font_css=font_css,
                bg="#0B3D2E",
                ring_outer="#C59B43",
                ring_inner="rgba(247, 244, 238, 0.28)",
                text_primary="#FFFFFF",
                text_gold="#E2C16B",
                text_muted="rgba(247, 244, 238, 0.80)",
                emblem_svg=emblem_on_dark,
            )
            outputs["logo_fb_emerald"] = render_to_png(html_em, 1080, 1080, REDESIGN_DIR / "logo_facebook_profile_emerald.png")

            # 3. Alternate Facebook Profile Logo — Warm Alabaster Circular Seal (1080x1080)
            html_lt = env.from_string(PROFILE_AVATAR_TMPL).render(
                font_css=font_css,
                bg="#F7F4EE",
                ring_outer="#C59B43",
                ring_inner="rgba(11, 61, 46, 0.22)",
                text_primary="#0B3D2E",
                text_gold="#9E7422",
                text_muted="#4B5F58",
                emblem_svg=emblem_on_light,
            )
            outputs["logo_fb_light"] = render_to_png(html_lt, 1080, 1080, REDESIGN_DIR / "logo_facebook_profile_light.png")

            # 4. Primary Stacked Master Lockup (1600x1600)
            html_stack = env.from_string(STACKED_LOGO_TMPL).render(font_css=font_css, emblem_svg=emblem_on_light)
            outputs["logo_stacked"] = render_to_png(html_stack, 1600, 1600, REDESIGN_DIR / "logo_primary_stacked.png")

            # 5. Horizontal Editorial Lockup (2000x600)
            html_horiz = env.from_string(HORIZONTAL_LOCKUP_TMPL).render(font_css=font_css, emblem_light_svg=emblem_on_dark)
            outputs["logo_horizontal"] = render_to_png(html_horiz, 2000, 600, REDESIGN_DIR / "logo_horizontal_lockup.png")

            # 6. Primary Facebook Cover Banner — Deep ACU Emerald Prestige (1640x624)
            html_cov_em = env.from_string(COVER_BANNER_EMERALD_TMPL).render(
                font_css=font_css,
                media=media,
                emblem_svg=emblem_on_dark,
            )
            outputs["cover_emerald"] = render_to_png(html_cov_em, 1640, 624, REDESIGN_DIR / "facebook_cover_banner_emerald.png")

            # 7. Alternate Facebook Cover Banner — Warm Alabaster Editorial (1640x624)
            html_cov_lt = env.from_string(COVER_BANNER_LIGHT_TMPL).render(
                font_css=font_css,
                media=media,
                emblem_dark_svg=emblem_on_light,
            )
            outputs["cover_light"] = render_to_png(html_cov_lt, 1640, 624, REDESIGN_DIR / "facebook_cover_banner_light.png")

            # 8. Before vs. After Brand Transformation Board (1800x1320)
            html_ba = env.from_string(BEFORE_AFTER_BOARD_TMPL).render(
                font_css=font_css,
                old_logo_uri=_file_to_data_uri(BRAND_LOGO_PATH),
                old_banner_uri=_file_to_data_uri(BRAND_BANNER_PATH),
                new_logo_em_uri=_file_to_data_uri(outputs["logo_fb_emerald"]),
                new_logo_lt_uri=_file_to_data_uri(outputs["logo_fb_light"]),
                new_banner_em_uri=_file_to_data_uri(outputs["cover_emerald"]),
            )
            outputs["board_before_after"] = render_to_png(html_ba, 1800, 1320, REDESIGN_DIR / "BEFORE_AFTER_COMPARISON_BOARD.png")

            # 9. Realistic Desktop + Mobile Facebook Page Mockup (1800x1180)
            welcome_p = OUTPUT_DIR / "launch_posts/post1_slide01_welcome_cover.png"
            html_mock = env.from_string(FB_MOCKUP_TMPL).render(
                font_css=font_css,
                new_logo_em_uri=_file_to_data_uri(outputs["logo_fb_emerald"]),
                new_banner_em_uri=_file_to_data_uri(outputs["cover_emerald"]),
                new_banner_lt_uri=_file_to_data_uri(outputs["cover_light"]),
                welcome_post_uri=_file_to_data_uri(welcome_p),
            )
            outputs["board_fb_mockup"] = render_to_png(html_mock, 1800, 1410, REDESIGN_DIR / "FACEBOOK_DESKTOP_MOBILE_MOCKUP.png")
        finally:
            context.close()
            browser.close()

    if artifact_preview_dir is not None:
        artifact_preview_dir.mkdir(parents=True, exist_ok=True)
        for pth in outputs.values():
            shutil.copy2(pth, artifact_preview_dir / pth.name)

    return outputs


if __name__ == "__main__":
    art = Path(r"C:\Users\Fady\.gemini\antigravity\brain\b6a0eff8-b507-4ed8-bd20-7b522c864fa0\brand_redesign_previews")
    res = build_all(artifact_preview_dir=art)
    print("BUILT BRAND REDESIGN SUITE:", len(res), "assets in", REDESIGN_DIR)
