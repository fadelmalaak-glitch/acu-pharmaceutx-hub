"""Build 3 museum-grade, human-art-directed Brand Identity concepts for ACU PharmaceutX Hub.

Eliminates ALL programmer/machine/AI visual tells:
  - Zero coded clipart icons, zero fake 3D metallic gloss, zero neon lime accents,
    zero CSS rounded UI pills, zero coding monospace fonts, zero boxy column cuts.
  - Uses classical luxury editorial serif typography (Cormorant Garamond + Cinzel +
    Plus Jakarta Sans), sculptural Rx-inspired PX typographic ligatures, classical
    circular university seal typography, and seamless panoramic editorial photography.

Generates in output/brand_redesign_v2/ (preserving original brand/ untouched):
  - Concept 01 (★ Studio Pick — The Heritage Monogram):
      logo_c1_heritage_monogram.png         (1080x1080)
      cover_c1_heritage_emerald.png         (1640x624)
      logo_c1_master_lockup.png             (2000x800)
  - Concept 02 (The Archival Ivory Seal — University Press Monograph):
      logo_c2_archival_ivory_seal.png       (1080x1080)
      cover_c2_archival_ivory.png           (1640x624)
  - Concept 03 (Basel Modernist — Contemporary European Pharma):
      logo_c3_basel_modernist.png           (1080x1080)
      cover_c3_basel_modernist.png          (1640x624)
  - Executive Agency Presentation Boards:
      THREE_DIRECTIONS_PITCH_BOARD.png
      LIVE_FACEBOOK_MOCKUPS_C1_C2.png
"""

from __future__ import annotations

import base64
import shutil
from pathlib import Path

from jinja2 import Environment
from playwright.sync_api import sync_playwright

from brand_tokens import FONTS_DIR, PHOTOS_DIR, load_all_media_uris
from config import BRAND_BANNER_PATH, BRAND_LOGO_PATH, OUTPUT_DIR, get_logger

logger = get_logger("build_luxury_brand_identity")

OUT_DIR = OUTPUT_DIR / "brand_redesign_v2"


def load_luxury_fonts_css() -> str:
    """Embed Cormorant Garamond, Cinzel, and Plus Jakarta Sans WOFF2 deterministically."""
    specs = [
        ("Cormorant Garamond", 400, "normal", "cormorant-400.woff2"),
        ("Cormorant Garamond", 500, "normal", "cormorant-500.woff2"),
        ("Cormorant Garamond", 600, "normal", "cormorant-600.woff2"),
        ("Cormorant Garamond", 700, "normal", "cormorant-700.woff2"),
        ("Cormorant Garamond", 400, "italic", "cormorant-400-italic.woff2"),
        ("Cormorant Garamond", 500, "italic", "cormorant-500-italic.woff2"),
        ("Cormorant Garamond", 600, "italic", "cormorant-600-italic.woff2"),
        ("Cinzel", 400, "normal", "cinzel-400.woff2"),
        ("Cinzel", 500, "normal", "cinzel-500.woff2"),
        ("Cinzel", 600, "normal", "cinzel-600.woff2"),
        ("Cinzel", 700, "normal", "cinzel-700.woff2"),
        ("Plus Jakarta Sans", 400, "normal", "jakarta-400.woff2"),
        ("Plus Jakarta Sans", 500, "normal", "jakarta-500.woff2"),
        ("Plus Jakarta Sans", 600, "normal", "jakarta-600.woff2"),
        ("Plus Jakarta Sans", 700, "normal", "jakarta-700.woff2"),
    ]
    rules: list[str] = []
    for fam, weight, style, fname in specs:
        fp = FONTS_DIR / fname
        if fp.exists():
            b64 = base64.b64encode(fp.read_bytes()).decode("ascii")
            rules.append(
                f"@font-face {{ font-family: '{fam}'; font-weight: {weight}; font-style: {style}; "
                f"src: url('data:font/woff2;base64,{b64}') format('woff2'); font-display: block; }}"
            )
    return "\n".join(rules)


def _file_uri(p: Path) -> str:
    if not p.exists():
        return ""
    mime = "image/jpeg" if p.suffix.lower() in (".jpg", ".jpeg") else "image/png"
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode("ascii")


BASE_LUX_CSS = """
  {{ font_css | safe }}
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    overflow: hidden;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
    text-rendering: optimizeLegibility;
  }
  .paper-grain::after {
    content: "";
    position: absolute;
    inset: 0;
    pointer-events: none;
    opacity: 0.032;
    background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 240 240' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
    z-index: 50;
  }
"""

# =============================================================================
# CONCEPT 01 (★ STUDIO PICK): THE HERITAGE MONOGRAM (Rx-Inspired PX Ligature)
# =============================================================================
LOGO_C1_TMPL = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + BASE_LUX_CSS
    + """
  html, body, .canvas { width: 1080px; height: 1080px; position: relative; }
  .canvas {
    background: radial-gradient(circle at 65% 24%, #143B2E 0%, #0D2B21 56%, #091E17 100%);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
  }
  /* Subtle whisper-thin museum border — sits cleanly inside Facebook circular crop */
  .crest-ring {
    position: absolute;
    width: 956px;
    height: 956px;
    border-radius: 50%;
    border: 1.5px solid rgba(200, 168, 106, 0.42);
    pointer-events: none;
  }
  /* Sculptural interlocking PX monogram echoing classic pharmacy Rx */
  .ligature-stage {
    position: relative;
    width: 680px;
    height: 500px;
    margin-top: -36px;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .glyph-p {
    position: absolute;
    left: 118px;
    top: -18px;
    font-family: 'Cormorant Garamond', serif;
    font-weight: 500;
    font-size: 540px;
    line-height: 0.85;
    color: #F7F3EA;
    user-select: none;
  }
  .glyph-x {
    position: absolute;
    left: 304px;
    top: 106px;
    font-family: 'Cormorant Garamond', serif;
    font-style: italic;
    font-weight: 500;
    font-size: 405px;
    line-height: 0.85;
    color: #C8A86A;
    /* Subtle dark halo separates the crossing calligraphic strokes cleanly */
    text-shadow: -8px 0 0 #0D2B21, 8px 0 0 #0D2B21, 0 -6px 0 #0D2B21, 0 6px 0 #0D2B21;
    user-select: none;
  }
  .hair-divider {
    margin-top: 26px;
    width: 110px;
    height: 1.5px;
    background: linear-gradient(90deg, transparent, #C8A86A, transparent);
  }
  .acu-mark {
    margin-top: 34px;
    font-family: 'Cinzel', serif;
    font-weight: 500;
    font-size: 56px;
    letter-spacing: 0.34em;
    color: #F7F3EA;
    padding-left: 0.34em;
  }
  .dept-mark {
    margin-top: 14px;
    font-family: 'Cinzel', serif;
    font-weight: 400;
    font-size: 24px;
    letter-spacing: 0.28em;
    color: #C8A86A;
    padding-left: 0.28em;
  }
</style></head>
<body>
<div class="canvas paper-grain">
  <div class="crest-ring"></div>
  <div class="ligature-stage">
    <span class="glyph-p">P</span>
    <span class="glyph-x">X</span>
  </div>
  <div class="hair-divider"></div>
  <div class="acu-mark">ACU</div>
  <div class="dept-mark">PHARMACEUTX HUB</div>
</div>
</body></html>"""
)

COVER_C1_TMPL = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + BASE_LUX_CSS
    + """
  html, body, .canvas { width: 1640px; height: 624px; position: relative; }
  .canvas {
    background: #0D261E;
    overflow: hidden;
  }
  /* Seamless full-bleed continuous studio editorial photograph (ZERO boxed dividers!) */
  .bg-photo {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center 72%;
    display: block;
    filter: contrast(1.03) saturate(0.96);
  }
  /* Soft organic directional light-falloff gradient — NOT a hard border! */
  .soft-vignette {
    position: absolute;
    inset: 0;
    background:
      linear-gradient(90deg, rgba(10, 32, 25, 0.88) 0%, rgba(10, 32, 25, 0.72) 44%, rgba(10, 32, 25, 0.26) 68%, rgba(10, 32, 25, 0.05) 100%),
      linear-gradient(180deg, rgba(9, 28, 22, 0.35) 0%, transparent 28%, transparent 78%, rgba(9, 28, 22, 0.45) 100%);
  }
  /* Quiet architectural institutional lockup aligned on the exact same Swiss left axis (visible on BOTH Desktop & Mobile!) */
  .top-inst {
    position: absolute;
    top: 48px;
    left: 276px;
    display: flex;
    align-items: center;
    gap: 16px;
    z-index: 15;
    opacity: 0.94;
  }
  .top-inst img.uni { height: 38px; width: auto; object-fit: contain; display: block; }
  .top-inst .v-hair { width: 1px; height: 28px; background: rgba(200, 168, 106, 0.45); }
  .seal-soft {
    width: 40px; height: 40px; border-radius: 50%; background: rgba(255, 255, 255, 0.95); padding: 2px;
    display: flex; align-items: center; justify-content: center;
  }
  .seal-soft img { width: 100%; height: 100%; object-fit: contain; border-radius: 50%; }
  .top-inst-lbl {
    font-family: 'Cinzel', serif;
    font-weight: 500;
    font-size: 13.5px;
    letter-spacing: 0.24em;
    color: #C8A86A;
    text-transform: uppercase;
  }

  /* UNIVERSAL DESKTOP + MOBILE SAFE TYPOGRAPHIC BLOCK (x = 276..950, y = 134..395 — zero glassware touch, zero mobile avatar touch!) */
  .editorial-type {
    position: absolute;
    left: 276px;
    top: 138px;
    width: 690px;
    z-index: 15;
  }
  .masthead {
    font-family: 'Cormorant Garamond', serif;
    font-weight: 500;
    font-size: 78px;
    line-height: 0.98;
    letter-spacing: -0.015em;
    color: #F7F3EA;
    white-space: nowrap;
  }
  .masthead .x-italic {
    font-style: italic;
    font-weight: 500;
    color: #D2B274;
    display: inline-block;
    margin-left: 0.03em;
    margin-right: 0.03em;
  }
  .brass-rule {
    margin-top: 26px;
    width: 78px;
    height: 1.5px;
    background: #C8A86A;
  }
  .dept-line {
    margin-top: 22px;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-weight: 400;
    font-size: 20.5px;
    letter-spacing: 0.015em;
    color: rgba(247, 243, 234, 0.92);
  }
  .mag-tagline {
    margin-top: 10px;
    font-family: 'Cormorant Garamond', serif;
    font-style: italic;
    font-weight: 400;
    font-size: 26px;
    letter-spacing: 0.02em;
    color: #D2B274;
  }
</style></head>
<body>
<div class="canvas paper-grain">
  <img class="bg-photo" src="{{ cover_em_uri }}" alt="Pharmaceutical Glassware Still Life">
  <div class="soft-vignette"></div>

  <div class="top-inst">
    <img class="uni" src="{{ media.acu_uni_white }}" alt="Ahram Canadian University">
    <span class="v-hair"></span>
    <div class="seal-soft"><img src="{{ media.faculty_seal }}" alt="Faculty of Pharmacy"></div>
    <span class="v-hair"></span>
    <span class="top-inst-lbl">Faculty of Pharmacy &middot; ACU</span>
  </div>

  <div class="editorial-type">
    <h1 class="masthead">ACU Pharmaceut<span class="x-italic">X</span> Hub</h1>
    <div class="brass-rule"></div>
    <div class="dept-line">Department of Pharmaceutics &amp; Pharmaceutical Technology</div>
    <div class="mag-tagline">Scientific Magazine &mdash; Education, Research &amp; Innovation</div>
  </div>
</div>
</body></html>"""
)

# Master Horizontal Lockup for Concept 01 (Print, Quarterly Magazine PDF, Official Docs)
MASTER_LOCKUP_C1_TMPL = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + BASE_LUX_CSS
    + """
  html, body, .canvas { width: 2000px; height: 760px; position: relative; }
  .canvas {
    background: #F7F3EA;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 82px;
    padding: 80px 120px;
  }
  .monogram-medallion {
    width: 440px;
    height: 440px;
    border-radius: 50%;
    background: radial-gradient(circle at 65% 24%, #143B2E 0%, #0D2B21 60%, #091E17 100%);
    border: 2px solid #C8A86A;
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }
  .m-p {
    position: absolute;
    left: 88px;
    top: 38px;
    font-family: 'Cormorant Garamond', serif;
    font-weight: 500;
    font-size: 315px;
    line-height: 0.85;
    color: #F7F3EA;
  }
  .m-x {
    position: absolute;
    left: 196px;
    top: 112px;
    font-family: 'Cormorant Garamond', serif;
    font-style: italic;
    font-weight: 500;
    font-size: 235px;
    line-height: 0.85;
    color: #C8A86A;
    text-shadow: -5px 0 0 #0D2B21, 5px 0 0 #0D2B21, 0 -4px 0 #0D2B21, 0 4px 0 #0D2B21;
  }
  .v-sep {
    width: 1.5px;
    height: 360px;
    background: rgba(13, 43, 33, 0.22);
    flex-shrink: 0;
  }
  .txt-block { display: flex; flex-direction: column; justify-content: center; }
  .kicker {
    font-family: 'Cinzel', serif;
    font-weight: 500;
    font-size: 22px;
    letter-spacing: 0.28em;
    color: #9A7735;
    text-transform: uppercase;
  }
  .wordmark {
    margin-top: 14px;
    font-family: 'Cormorant Garamond', serif;
    font-weight: 600;
    font-size: 132px;
    line-height: 0.92;
    letter-spacing: -0.015em;
    color: #0D2B21;
  }
  .wordmark .x-gold { font-style: italic; color: #B28B42; display: inline-block; margin: 0 0.03em; }
  .dept {
    margin-top: 24px;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-weight: 500;
    font-size: 26px;
    color: #364B43;
  }
  .sub {
    margin-top: 10px;
    font-family: 'Cormorant Garamond', serif;
    font-style: italic;
    font-weight: 500;
    font-size: 34px;
    color: #9A7735;
  }
</style></head>
<body>
<div class="canvas paper-grain">
  <div class="monogram-medallion">
    <span class="m-p">P</span>
    <span class="m-x">X</span>
  </div>
  <div class="v-sep"></div>
  <div class="txt-block">
    <div class="kicker">Ahram Canadian University &nbsp;&middot;&nbsp; Faculty of Pharmacy</div>
    <div class="wordmark">ACU Pharmaceut<span class="x-gold">X</span> Hub</div>
    <div class="dept">Department of Pharmaceutics &amp; Pharmaceutical Technology</div>
    <div class="sub">Scientific Magazine &mdash; Research, Education &amp; Innovation</div>
  </div>
</div>
</body></html>"""
)

# =============================================================================
# CONCEPT 02: THE ARCHIVAL IVORY SEAL (Cambridge / Wellcome / Classical Press)
# =============================================================================
LOGO_C2_TMPL = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + BASE_LUX_CSS
    + """
  html, body, .canvas { width: 1080px; height: 1080px; position: relative; }
  .canvas {
    background: radial-gradient(circle at 42% 32%, #FBF9F4 0%, #F4EFE4 68%, #ECE5D6 100%);
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .seal-svg {
    position: absolute;
    inset: 0;
    width: 1080px;
    height: 1080px;
    display: block;
  }
  .center-mark {
    position: relative;
    width: 540px;
    height: 540px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    z-index: 5;
  }
  .ligature-box {
    position: relative;
    width: 440px;
    height: 360px;
    margin-top: -16px;
  }
  .c2-p {
    position: absolute;
    left: 66px;
    top: -14px;
    font-family: 'Cormorant Garamond', serif;
    font-weight: 600;
    font-size: 385px;
    line-height: 0.85;
    color: #0E2F24;
  }
  .c2-x {
    position: absolute;
    left: 204px;
    top: 78px;
    font-family: 'Cormorant Garamond', serif;
    font-style: italic;
    font-weight: 500;
    font-size: 295px;
    line-height: 0.85;
    color: #B08A40;
    text-shadow: -6px 0 0 #F6F2E9, 6px 0 0 #F6F2E9, 0 -5px 0 #F6F2E9, 0 5px 0 #F6F2E9;
  }
  .c2-sub {
    margin-top: 8px;
    font-family: 'Cinzel', serif;
    font-weight: 600;
    font-size: 30px;
    letter-spacing: 0.30em;
    color: #0E2F24;
    padding-left: 0.30em;
  }
</style></head>
<body>
<div class="canvas paper-grain">
  <svg class="seal-svg" viewBox="0 0 1080 1080" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <path id="topArc" d="M 155,540 A 385,385 0 1,1 925,540"/>
      <!-- Counter-clockwise bottom arc so circular seal text reads 100% right-side-up left-to-right -->
      <path id="botArc" d="M 122,540 A 418,418 0 0,0 958,540"/>
    </defs>
    <!-- Fine engraved concentric seal hairlines -->
    <circle cx="540" cy="540" r="478" fill="none" stroke="#0E2F24" stroke-width="2.5"/>
    <circle cx="540" cy="540" r="466" fill="none" stroke="#B08A40" stroke-width="1.2"/>
    <circle cx="540" cy="540" r="326" fill="none" stroke="rgba(14, 47, 36, 0.25)" stroke-width="1.2"/>
    <!-- Engraved side diamond stops -->
    <polygon points="154,532 162,540 154,548 146,540" fill="#B08A40"/>
    <polygon points="926,532 934,540 926,548 918,540" fill="#B08A40"/>

    <text font-family="'Cinzel', serif" font-size="31" font-weight="600" letter-spacing="10" fill="#0E2F24">
      <textPath href="#topArc" startOffset="50%" text-anchor="middle">AHRAM CANADIAN UNIVERSITY</textPath>
    </text>
    <text font-family="'Cinzel', serif" font-size="27" font-weight="600" letter-spacing="8" fill="#9A752E">
      <textPath href="#botArc" startOffset="50%" text-anchor="middle">PHARMACEUTX HUB · SCIENTIFIC MAGAZINE</textPath>
    </text>
  </svg>

  <div class="center-mark">
    <div class="ligature-box">
      <span class="c2-p">P</span>
      <span class="c2-x">X</span>
    </div>
    <div class="c2-sub">ACU</div>
  </div>
</div>
</body></html>"""
)

COVER_C2_TMPL = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + BASE_LUX_CSS
    + """
  html, body, .canvas { width: 1640px; height: 624px; position: relative; }
  .canvas {
    background: #F6F2E9;
    overflow: hidden;
  }
  .bg-photo {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center 54%;
    display: block;
    filter: contrast(1.02) brightness(1.01);
  }
  /* Subtle warm morning daylight scrim on left for effortless dark-ink legibility */
  .ivory-scrim {
    position: absolute;
    inset: 0;
    background: linear-gradient(90deg, rgba(246, 242, 233, 0.90) 0%, rgba(246, 242, 233, 0.78) 46%, rgba(246, 242, 233, 0.16) 72%, transparent 100%);
  }
  .top-hairline {
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 5px;
    background: #0E2F24;
    z-index: 20;
  }
  .top-inst {
    position: absolute;
    top: 48px;
    left: 276px;
    display: flex;
    align-items: center;
    gap: 16px;
    z-index: 15;
  }
  .top-inst img.uni { height: 38px; width: auto; object-fit: contain; display: block; }
  .top-inst .v-hair { width: 1px; height: 28px; background: rgba(14, 47, 36, 0.28); }
  .top-inst img.seal { width: 40px; height: 40px; object-fit: contain; display: block; }
  .top-inst-lbl {
    font-family: 'Cinzel', serif;
    font-weight: 600;
    font-size: 13.5px;
    letter-spacing: 0.24em;
    color: #8F6C2B;
    text-transform: uppercase;
  }

  .editorial-type {
    position: absolute;
    left: 276px;
    top: 138px;
    width: 690px;
    z-index: 15;
  }
  .masthead {
    font-family: 'Cormorant Garamond', serif;
    font-weight: 600;
    font-size: 78px;
    line-height: 0.98;
    letter-spacing: -0.015em;
    color: #0E2F24;
    white-space: nowrap;
  }
  .masthead .x-italic {
    font-style: italic;
    font-weight: 500;
    color: #A88136;
    display: inline-block;
    margin: 0 0.03em;
  }
  .brass-rule {
    margin-top: 26px;
    width: 78px;
    height: 1.5px;
    background: #B08A40;
  }
  .dept-line {
    margin-top: 22px;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-weight: 500;
    font-size: 20.5px;
    letter-spacing: 0.01em;
    color: #263B34;
  }
  .mag-tagline {
    margin-top: 10px;
    font-family: 'Cormorant Garamond', serif;
    font-style: italic;
    font-weight: 500;
    font-size: 26px;
    color: #8F6C2B;
  }
</style></head>
<body>
<div class="canvas paper-grain">
  <div class="top-hairline"></div>
  <img class="bg-photo" src="{{ cover_iv_uri }}" alt="Borosilicate Glass Mortar and Botanical Vial">
  <div class="ivory-scrim"></div>

  <div class="top-inst">
    <img class="uni" src="{{ media.acu_uni_full }}" alt="Ahram Canadian University">
    <span class="v-hair"></span>
    <img class="seal" src="{{ media.faculty_seal }}" alt="Faculty of Pharmacy">
    <span class="v-hair"></span>
    <span class="top-inst-lbl">Faculty of Pharmacy &middot; ACU</span>
  </div>

  <div class="editorial-type">
    <h1 class="masthead">ACU Pharmaceut<span class="x-italic">X</span> Hub</h1>
    <div class="brass-rule"></div>
    <div class="dept-line">Department of Pharmaceutics &amp; Pharmaceutical Technology</div>
    <div class="mag-tagline">Scientific Magazine &mdash; Education, Research &amp; Innovation</div>
  </div>
</div>
</body></html>"""
)

# =============================================================================
# CONCEPT 03: BASEL MODERNIST (Contemporary European Pharma — Novartis / ETH)
# =============================================================================
LOGO_C3_TMPL = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + BASE_LUX_CSS
    + """
  html, body, .canvas { width: 1080px; height: 1080px; position: relative; }
  .canvas {
    background: #0A221B;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
  }
  /* Razor-sharp Swiss minimalist architectural frame */
  .swiss-glyph {
    display: flex;
    align-items: baseline;
    justify-content: center;
    margin-top: -16px;
  }
  .sw-p {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-weight: 700;
    font-size: 380px;
    line-height: 0.82;
    letter-spacing: -0.06em;
    color: #FFFFFF;
  }
  .sw-x {
    font-family: 'Cormorant Garamond', serif;
    font-style: italic;
    font-weight: 400;
    font-size: 410px;
    line-height: 0.82;
    color: #CCA863;
    margin-left: -24px;
  }
  .sw-bar {
    margin-top: 38px;
    width: 430px;
    height: 1.5px;
    background: rgba(255, 255, 255, 0.22);
    position: relative;
  }
  .sw-bar::after {
    content: "";
    position: absolute;
    left: 0; top: 0;
    width: 112px;
    height: 1.5px;
    background: #CCA863;
  }
  .sw-label {
    margin-top: 28px;
    width: 430px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-weight: 600;
    font-size: 22px;
    letter-spacing: 0.22em;
    color: rgba(255, 255, 255, 0.90);
    text-transform: uppercase;
  }
  .sw-label span.g { color: #CCA863; }
</style></head>
<body>
<div class="canvas paper-grain">
  <div class="swiss-glyph">
    <span class="sw-p">P</span>
    <span class="sw-x">X</span>
  </div>
  <div class="sw-bar"></div>
  <div class="sw-label"><span>ACU</span><span class="g">PHARMACEUTICS</span></div>
</div>
</body></html>"""
)

COVER_C3_TMPL = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + BASE_LUX_CSS
    + """
  html, body, .canvas { width: 1640px; height: 624px; position: relative; }
  .canvas {
    background: #F4F4F0;
    overflow: hidden;
  }
  /* Seamless sunlit laboratory photograph fading organically into Swiss mineral alabaster */
  .bg-photo {
    position: absolute;
    right: 0; top: 0; bottom: 0;
    width: 56%;
    height: 100%;
    object-fit: cover;
    object-position: center 62%;
    display: block;
    filter: contrast(1.03) saturate(0.92);
  }
  .swiss-fade {
    position: absolute;
    inset: 0;
    background: linear-gradient(90deg, #F4F4F0 0%, #F4F4F0 45%, rgba(244, 244, 240, 0.88) 54%, rgba(244, 244, 240, 0.12) 74%, transparent 100%);
  }
  .top-inst {
    position: absolute;
    top: 48px;
    left: 276px;
    display: flex;
    align-items: center;
    gap: 16px;
    z-index: 15;
  }
  .top-inst img.uni { height: 38px; width: auto; object-fit: contain; display: block; }
  .top-inst .v-hair { width: 1px; height: 28px; background: rgba(10, 34, 27, 0.24); }
  .top-inst img.seal { width: 40px; height: 40px; object-fit: contain; display: block; }
  .sw-kicker {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-weight: 700;
    font-size: 13px;
    letter-spacing: 0.22em;
    color: #9A7735;
    text-transform: uppercase;
  }

  .editorial-type {
    position: absolute;
    left: 276px;
    top: 138px;
    width: 690px;
    z-index: 15;
  }
  .sw-title {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-weight: 700;
    font-size: 58px;
    line-height: 1.0;
    letter-spacing: -0.035em;
    color: #0A221B;
    white-space: nowrap;
  }
  .sw-title .x-ser {
    font-family: 'Cormorant Garamond', serif;
    font-style: italic;
    font-weight: 600;
    font-size: 74px;
    color: #B08B42;
    margin: 0 0.02em;
  }
  .sw-rule {
    margin-top: 26px;
    width: 260px;
    height: 1.5px;
    background: rgba(10, 34, 27, 0.18);
    position: relative;
  }
  .sw-rule::after {
    content: "";
    position: absolute;
    left: 0; top: 0;
    width: 72px; height: 1.5px;
    background: #B08B42;
  }
  .sw-dept {
    margin-top: 22px;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-weight: 500;
    font-size: 20px;
    color: #243932;
  }
  .sw-sub {
    margin-top: 10px;
    font-family: 'Cormorant Garamond', serif;
    font-style: italic;
    font-weight: 500;
    font-size: 26px;
    color: #7A5C22;
  }
</style></head>
<body>
<div class="canvas paper-grain">
  <img class="bg-photo" src="{{ media.green_ai }}" alt="Modern University Pharmaceutical Lab">
  <div class="swiss-fade"></div>

  <div class="top-inst">
    <img class="uni" src="{{ media.acu_uni_full }}" alt="Ahram Canadian University">
    <span class="v-hair"></span>
    <img class="seal" src="{{ media.faculty_seal }}" alt="Faculty of Pharmacy">
    <span class="v-hair"></span>
    <span class="sw-kicker">Faculty of Pharmacy &middot; ACU</span>
  </div>

  <div class="editorial-type">
    <h1 class="sw-title">ACU Pharmaceut<span class="x-ser">X</span> Hub</h1>
    <div class="sw-rule"></div>
    <div class="sw-dept">Department of Pharmaceutics &amp; Pharmaceutical Technology</div>
    <div class="sw-sub">Scientific Magazine &mdash; Research, Formulation &amp; Innovation</div>
  </div>
</div>
</body></html>"""
)

# =============================================================================
# AGENCY PITCH PRESENTATION BOARD (ALL 3 HUMAN-CRAFTED DIRECTIONS SIDE-BY-SIDE)
# =============================================================================
PITCH_BOARD_TMPL = (
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
"""
    + BASE_LUX_CSS
    + """
  html, body, .canvas { width: 1920px; height: 1960px; position: relative; }
  .canvas {
    background: #EFECE5;
    font-family: 'Plus Jakarta Sans', sans-serif;
    color: #141B18;
    display: flex;
    flex-direction: column;
  }
  .studio-head {
    background: #0D2920;
    color: #F7F3EA;
    padding: 40px 56px 36px;
    border-bottom: 2px solid #C8A86A;
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
  }
  .sh-k { font-family: 'Cinzel', serif; font-size: 15px; letter-spacing: 0.28em; color: #C8A86A; }
  .sh-h { margin-top: 8px; font-family: 'Cormorant Garamond', serif; font-weight: 500; font-size: 62px; line-height: 0.96; }
  .sh-r { text-align: right; font-family: 'Cormorant Garamond', serif; font-style: italic; font-size: 26px; color: #D4B77A; line-height: 1.3; }
  .rows {
    flex: 1;
    padding: 36px 56px 42px;
    display: grid;
    grid-template-rows: repeat(3, 1fr);
    gap: 28px;
  }
  .concept-row {
    background: #FFFFFF;
    border: 1px solid #DCD6C9;
    border-radius: 18px;
    padding: 26px 32px;
    display: flex;
    flex-direction: column;
    gap: 18px;
    box-shadow: 0 10px 30px rgba(13, 41, 32, 0.05);
  }
  .concept-row.featured { border: 2px solid #0D2920; }
  .cr-top {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    border-bottom: 1px solid #ECE7DC;
    padding-bottom: 12px;
  }
  .cr-title { font-family: 'Cormorant Garamond', serif; font-weight: 600; font-size: 36px; color: #0D2920; }
  .cr-title span.star { color: #A88136; font-size: 24px; margin-left: 10px; font-family: 'Cinzel', serif; letter-spacing: 0.14em; }
  .cr-note { font-size: 16px; color: #4A5C55; font-weight: 500; }
  .cr-body {
    flex: 1;
    display: grid;
    grid-template-columns: 330px 185px 1fr;
    gap: 28px;
    align-items: center;
  }
  .logo-showcase {
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .avatar-lg {
    width: 310px;
    height: 310px;
    border-radius: 50%;
    overflow: hidden;
    box-shadow: 0 12px 30px rgba(13, 41, 32, 0.14);
    border: 2px solid #E5DFD3;
  }
  .avatar-lg img { width: 100%; height: 100%; object-fit: cover; display: block; }
  .mini-stack {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 18px;
    border-left: 1px solid #ECE7DC;
    border-right: 1px solid #ECE7DC;
    height: 100%;
    padding: 0 16px;
  }
  .mini-lbl { font-family: 'Cinzel', serif; font-size: 11px; letter-spacing: 0.18em; color: #8A6A2C; text-align: center; }
  .mini-row { display: flex; align-items: center; gap: 14px; }
  .mini-row img { border-radius: 50%; box-shadow: 0 4px 12px rgba(0, 0, 0, 0.14); border: 1px solid #E0DACD; }
  .cover-box {
    width: 100%;
    aspect-ratio: 1640 / 624;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 14px 32px rgba(13, 41, 32, 0.13);
    border: 1px solid #DDD7CA;
  }
  .cover-box img { width: 100%; height: 100%; object-fit: cover; display: block; }
</style></head>
<body>
<div class="canvas">
  <div class="studio-head">
    <div>
      <div class="sh-k">BRAND IDENTITY STUDIO PITCH &nbsp;&middot;&nbsp; THREE TIMELESS DIRECTIONS</div>
      <div class="sh-h">ACU PharmaceutX Hub &mdash; Executive Redesign</div>
    </div>
    <div class="sh-r">Crafted Editorial Typography &amp; Seamless Still-Life<br>Zero Clipart &middot; Zero Machine UI &middot; Zero AI Gloss</div>
  </div>

  <div class="rows">
    <!-- CONCEPT 01 -->
    <div class="concept-row featured">
      <div class="cr-top">
        <div class="cr-title">01 &middot; The Heritage Monogram <span class="star">&#9733; STUDIO PICK</span></div>
        <div class="cr-note">Sculptural Rx-inspired PX typographic ligature on velvety Forest Emerald &amp; sunlit borosilicate still-life</div>
      </div>
      <div class="cr-body">
        <div class="logo-showcase"><div class="avatar-lg"><img src="{{ c1_logo }}"></div></div>
        <div class="mini-stack">
          <div class="mini-lbl">SMALL-SIZE CLARITY</div>
          <div class="mini-row"><img src="{{ c1_logo }}" style="width:92px;height:92px;"><img src="{{ c1_logo }}" style="width:46px;height:46px;"></div>
          <div class="mini-lbl">170PX &middot; 92PX &middot; 46PX</div>
        </div>
        <div class="cover-box"><img src="{{ c1_cover }}"></div>
      </div>
    </div>

    <!-- CONCEPT 02 -->
    <div class="concept-row">
      <div class="cr-top">
        <div class="cr-title">02 &middot; The Archival Ivory Seal</div>
        <div class="cr-note">Classical University Press engraved circular seal on luminous cotton ivory &amp; sunlit glass mortar still-life</div>
      </div>
      <div class="cr-body">
        <div class="logo-showcase"><div class="avatar-lg"><img src="{{ c2_logo }}"></div></div>
        <div class="mini-stack">
          <div class="mini-lbl">SMALL-SIZE CLARITY</div>
          <div class="mini-row"><img src="{{ c2_logo }}" style="width:92px;height:92px;"><img src="{{ c2_logo }}" style="width:46px;height:46px;"></div>
          <div class="mini-lbl">170PX &middot; 92PX &middot; 46PX</div>
        </div>
        <div class="cover-box"><img src="{{ c2_cover }}"></div>
      </div>
    </div>

    <!-- CONCEPT 03 -->
    <div class="concept-row">
      <div class="cr-top">
        <div class="cr-title">03 &middot; Basel Modernist Pharma</div>
        <div class="cr-note">Contemporary Swiss biotech typographic rigor (Novartis / ETH standard) paired with sunlit lab glassware</div>
      </div>
      <div class="cr-body">
        <div class="logo-showcase"><div class="avatar-lg"><img src="{{ c3_logo }}"></div></div>
        <div class="mini-stack">
          <div class="mini-lbl">SMALL-SIZE CLARITY</div>
          <div class="mini-row"><img src="{{ c3_logo }}" style="width:92px;height:92px;"><img src="{{ c3_logo }}" style="width:46px;height:46px;"></div>
          <div class="mini-lbl">170PX &middot; 92PX &middot; 46PX</div>
        </div>
        <div class="cover-box"><img src="{{ c3_cover }}"></div>
      </div>
    </div>
  </div>
</div>
</body></html>"""
)

# =============================================================================
# LIVE FACEBOOK DESKTOP + MOBILE PAGE MOCKUP (CONCEPT 01 & CONCEPT 02)
# =============================================================================
LIVE_MOCKUP_TMPL = (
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
    background: #0D2920;
    color: #F7F3EA;
    padding: 28px 46px;
    border-bottom: 2px solid #C8A86A;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .hdr .k { font-family: 'Cinzel', serif; font-size: 13px; letter-spacing: 0.24em; color: #C8A86A; }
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
    box-shadow: 0 14px 36px rgba(13, 41, 32, 0.11);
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
    overflow: hidden; margin-top: -76px; background: #0D2920;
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
    width: 130px; height: 130px; border-radius: 50%; border: 5px solid #FFFFFF;
    overflow: hidden; margin-top: -66px; background: #0D2920; box-shadow: 0 6px 18px rgba(0, 0, 0, 0.22); position: relative; z-index: 10;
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
      <div class="k">LIVE FACEBOOK PAGE VERIFICATION &nbsp;&middot;&nbsp; DESKTOP &amp; MOBILE</div>
      <h1>Seamless Institutional Presence Across Desktop &amp; Mobile</h1>
    </div>
    <div style="font-family:'Cormorant Garamond',serif;font-style:italic;font-size:24px;color:#D2B274;">Concept 01 (Heritage Emerald) &amp; Concept 02 (Archival Ivory)</div>
  </div>

  <div class="stage">
    <div class="desk-col">
      <div class="fb-card">
        <div class="fb-top"><span>CONCEPT 01 ★ &middot; THE HERITAGE MONOGRAM (DEEP EMERALD + STILL-LIFE)</span><span>fb.com/acu.pharmaceutx.hub.2026</span></div>
        <div class="fb-cover"><img src="{{ c1_cover }}"></div>
        <div class="fb-bar">
          <div class="fb-l">
            <div class="fb-av"><img src="{{ c1_logo }}"></div>
            <div>
              <div class="fb-name">ACU PharmaceutX Hub</div>
              <div class="fb-meta">Department of Pharmaceutics &amp; Pharmaceutical Technology &middot; Faculty of Pharmacy, ACU</div>
            </div>
          </div>
          <div class="fb-btns"><span class="btn pri">Follow</span><span class="btn sec">Message</span></div>
        </div>
      </div>

      <div class="fb-card">
        <div class="fb-top"><span>CONCEPT 02 &middot; THE ARCHIVAL IVORY SEAL (UNIVERSITY PRESS MONOGRAPH)</span><span>fb.com/acu.pharmaceutx.hub.2026</span></div>
        <div class="fb-cover"><img src="{{ c2_cover }}"></div>
        <div class="fb-bar">
          <div class="fb-l">
            <div class="fb-av" style="background:#F6F2E9;"><img src="{{ c2_logo }}"></div>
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
          <div class="mob-cov"><img src="{{ c1_cover }}"></div>
          <div class="mob-body">
            <div class="mob-av"><img src="{{ c1_logo }}"></div>
            <div class="mob-t">ACU PharmaceutX Hub</div>
            <div class="mob-s">Official Scientific Magazine &middot; Dept. of Pharmaceutics &amp; Pharmaceutical Technology, Faculty of Pharmacy, ACU</div>
            <div class="mob-btns"><span class="btn pri">Follow</span><span class="btn sec">Message</span></div>
          </div>
          <div class="mob-feed">
            <div class="mob-fh">
              <div class="mob-mini"><img src="{{ c1_logo }}"></div>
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


def build_all(artifact_dir: Path | None = None) -> dict[str, Path]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    font_css = load_luxury_fonts_css()
    media = load_all_media_uris()
    cover_em_uri = _file_uri(PHOTOS_DIR / "photo_cover_editorial_emerald.jpg")
    cover_iv_uri = _file_uri(PHOTOS_DIR / "photo_cover_editorial_ivory.jpg")
    env = Environment(autoescape=True)
    outputs: dict[str, Path] = {}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(device_scale_factor=1)
        try:
            def snap(html: str, w: int, h: int, fname: str) -> Path:
                out_p = OUT_DIR / fname
                pg = context.new_page()
                pg.set_viewport_size({"width": w, "height": h})
                try:
                    pg.set_content(html, wait_until="load")
                    pg.evaluate("() => document.fonts.ready")
                    pg.screenshot(path=str(out_p), type="png")
                finally:
                    pg.close()
                logger.info("Rendered %s (%dx%d)", fname, w, h)
                return out_p

            outputs["c1_logo"] = snap(env.from_string(LOGO_C1_TMPL).render(font_css=font_css), 1080, 1080, "logo_c1_heritage_monogram.png")
            outputs["c1_cover"] = snap(env.from_string(COVER_C1_TMPL).render(font_css=font_css, media=media, cover_em_uri=cover_em_uri), 1640, 624, "cover_c1_heritage_emerald.png")
            outputs["c1_master"] = snap(env.from_string(MASTER_LOCKUP_C1_TMPL).render(font_css=font_css), 2000, 760, "logo_c1_master_lockup.png")

            outputs["c2_logo"] = snap(env.from_string(LOGO_C2_TMPL).render(font_css=font_css), 1080, 1080, "logo_c2_archival_ivory_seal.png")
            outputs["c2_cover"] = snap(env.from_string(COVER_C2_TMPL).render(font_css=font_css, media=media, cover_iv_uri=cover_iv_uri), 1640, 624, "cover_c2_archival_ivory.png")

            outputs["c3_logo"] = snap(env.from_string(LOGO_C3_TMPL).render(font_css=font_css), 1080, 1080, "logo_c3_basel_modernist.png")
            outputs["c3_cover"] = snap(env.from_string(COVER_C3_TMPL).render(font_css=font_css, media=media), 1640, 624, "cover_c3_basel_modernist.png")

            outputs["pitch_board"] = snap(
                env.from_string(PITCH_BOARD_TMPL).render(
                    font_css=font_css,
                    c1_logo=_file_uri(outputs["c1_logo"]),
                    c1_cover=_file_uri(outputs["c1_cover"]),
                    c2_logo=_file_uri(outputs["c2_logo"]),
                    c2_cover=_file_uri(outputs["c2_cover"]),
                    c3_logo=_file_uri(outputs["c3_logo"]),
                    c3_cover=_file_uri(outputs["c3_cover"]),
                ),
                1920,
                1960,
                "THREE_DIRECTIONS_PITCH_BOARD.png",
            )

            welcome_uri = _file_uri(OUTPUT_DIR / "launch_posts/post1_slide01_welcome_cover.png")
            outputs["live_mockups"] = snap(
                env.from_string(LIVE_MOCKUP_TMPL).render(
                    font_css=font_css,
                    c1_logo=_file_uri(outputs["c1_logo"]),
                    c1_cover=_file_uri(outputs["c1_cover"]),
                    c2_logo=_file_uri(outputs["c2_logo"]),
                    c2_cover=_file_uri(outputs["c2_cover"]),
                    welcome_uri=welcome_uri,
                ),
                1800,
                1410,
                "LIVE_FACEBOOK_MOCKUPS_C1_C2.png",
            )
        finally:
            context.close()
            browser.close()

    if artifact_dir is not None:
        artifact_dir.mkdir(parents=True, exist_ok=True)
        for pth in outputs.values():
            shutil.copy2(pth, artifact_dir / pth.name)

    return outputs


if __name__ == "__main__":
    art = Path(r"C:\Users\Fady\.gemini\antigravity\brain\b6a0eff8-b507-4ed8-bd20-7b522c864fa0\brand_redesign_v2_previews")
    res = build_all(artifact_dir=art)
    print("BUILT V2 LUXURY BRAND IDENTITY SUITE:", len(res), "assets in", OUT_DIR)
