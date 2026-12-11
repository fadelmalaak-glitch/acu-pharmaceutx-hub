"""Agency-grade 1080x1080 HTML/CSS/SVG templates for Pathways 1, 2, and 3 (9 concepts)."""

from __future__ import annotations

BASE_RESET = """
  {{ font_css | safe }}
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 1080px;
    height: 1080px;
    overflow: hidden;
    -webkit-font-smoothing: antialiased;
    text-rendering: geometricPrecision;
  }
  .canvas {
    width: 1080px;
    height: 1080px;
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
    z-index: 50;
  }
  .brand-mini {
    display: inline-flex;
    align-items: center;
    gap: 10px;
  }
  .brand-mini img.emb {
    width: 42px;
    height: 42px;
    object-fit: contain;
    border-radius: 50%;
    mix-blend-mode: normal;
  }
  .brand-mini-dark img.emb {
    width: 42px;
    height: 42px;
    object-fit: contain;
    border-radius: 50%;
    mix-blend-mode: normal !important;
    background: transparent;
    padding: 0;
  }
  .crest-mini {
    height: 36px;
    width: auto;
    object-fit: contain;
    display: block;
    mix-blend-mode: normal !important;
  }
  .inst-lockup {
    display: inline-flex;
    align-items: center;
    gap: 12px;
    flex-shrink: 0;
  }
  .inst-lockup img.uni-logo {
    height: 36px;
    width: auto;
    object-fit: contain;
    display: block;
    mix-blend-mode: normal !important;
  }
  .inst-lockup img.fac-seal {
    width: 40px;
    height: 40px;
    object-fit: contain;
    display: block;
    mix-blend-mode: normal !important;
  }
  .inst-div {
    width: 1px;
    height: 28px;
    background: rgba(11, 61, 46, 0.24);
    flex-shrink: 0;
  }
  .inst-lockup.dark .inst-div {
    background: rgba(246, 243, 236, 0.3);
  }
"""

TEMPLATES_P1_P3: dict[str, str] = {
    # =========================================================================
    # PATHWAY 1 — PHARMACEUTICS UPDATES & FUTURE FRONTIERS
    # =========================================================================
    "P1_T1": """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
""" + BASE_RESET + """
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
    font-size: 70px;
    font-weight: 700;
    line-height: 1.01;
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
    filter: contrast(1.04) saturate(0.95);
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
    font-size: 66px;
    font-weight: 700;
    line-height: 1;
    letter-spacing: -0.03em;
    margin: 12px 0 10px;
    color: #FFFFFF;
  }
  .stat-desc {
    font-size: 19px;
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
    font-size: 17.5px;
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
    <span class="issue-idx">PHARM FUTURE // 03 &bull; ACU</span>
  </div>

  <h1 class="headline">Your next prescription <span class="ink">might come out of a 3D printer.</span></h1>

  <div class="mid-grid">
    <div class="photo-frame">
      <img src="{{ media.pharma_3d }}" alt="3D-Printed Pharmaceutical Tablets">
      <div class="photo-caption">FIG 01 &mdash; LAYER-BY-LAYER 3D TABLET EXTRUSION</div>
    </div>
    <div class="side-col">
      <div class="stat-card">
        <div class="stat-k">WHY IT MATTERS</div>
        <div class="stat-big">1 Pill</div>
        <div class="stat-desc">Personalized multi-drug release profiles printed to match a single patient's exact dose.</div>
      </div>
      <div class="takeaway-mini">
        <div class="lbl">FDA PRECEDENT</div>
        <p>Spritam&reg; proved 3D-printed fast-melt tablets can dissolve in seconds—opening the door for hospital-side compounding.</p>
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
</body></html>""",

    "P1_T2": """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
""" + BASE_RESET + """
  .canvas {
    background: #EFECE3;
    color: #151917;
    font-family: 'Plus Jakarta Sans', sans-serif;
    padding: 46px 50px 38px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .top-strip {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .stamp {
    display: inline-block;
    border: 2px solid #0B3D2E;
    color: #0B3D2E;
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    font-weight: 700;
    padding: 6px 14px;
    letter-spacing: 0.12em;
    text-transform: uppercase;
  }
  .zine-head {
    margin-top: 26px;
    font-family: 'Instrument Serif', serif;
    font-size: 82px;
    line-height: 0.96;
    font-weight: 400;
    letter-spacing: -0.02em;
    color: #151917;
  }
  .zine-head em {
    color: #0B3D2E;
    font-style: italic;
  }
  .collage-row {
    margin-top: 28px;
    flex: 1;
    display: grid;
    grid-template-columns: 1.15fr 0.85fr;
    gap: 32px;
    align-items: center;
  }
  .pinned-photo {
    background: #FFFFFF;
    padding: 14px 14px 36px;
    box-shadow: 0 18px 40px rgba(21, 25, 23, 0.13);
    transform: rotate(-1.6deg);
    position: relative;
  }
  .tape {
    position: absolute;
    top: -12px;
    left: 50%;
    transform: translateX(-50%) rotate(1.5deg);
    width: 112px;
    height: 26px;
    background: rgba(232, 86, 58, 0.82);
  }
  .pinned-photo img {
    width: 100%;
    height: 375px;
    object-fit: cover;
    display: block;
    filter: contrast(1.06) saturate(0.92);
  }
  .pinned-photo .cap {
    margin-top: 12px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    color: #4E5F59;
    display: flex;
    justify-content: space-between;
  }
  .editorial-notes {
    display: flex;
    flex-direction: column;
    gap: 20px;
  }
  .callout-coral {
    background: #E8563A;
    color: #FAF8F3;
    padding: 18px 22px;
    border-radius: 4px;
  }
  .callout-coral .k {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11.5px;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    opacity: 0.9;
  }
  .callout-coral .v {
    margin-top: 6px;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 25px;
    font-weight: 700;
    line-height: 1.2;
  }
  .body-copy {
    font-size: 18px;
    line-height: 1.56;
    color: #252E2A;
    font-weight: 500;
  }
  .bullet-tag {
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    color: #0B3D2E;
    font-weight: 700;
    border-top: 1.5px dashed rgba(11, 61, 46, 0.35);
    padding-top: 14px;
  }
  .foot {
    padding-top: 18px;
    border-top: 1.5px solid #151917;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .mono-sm { font-family: 'JetBrains Mono', monospace; font-size: 12px; color: #3D4B46; font-weight: 700; }
</style></head>
<body>
<div class="canvas grain">
  <div class="top-strip">
    <span class="stamp">PHARMACEUTICS UPDATE // NO. 12</span>
    <span class="mono-sm">ACU SCIENTIFIC MAGAZINE</span>
  </div>

  <h1 class="zine-head">One injection.<br><em>Six months</em> of steady therapy.</h1>

  <div class="collage-row">
    <div class="pinned-photo">
      <div class="tape"></div>
      <img src="{{ media.hplc }}" alt="Analytical lab">
      <div class="cap"><span>LAB NOTE: DEPOT RELEASE</span><span>ARCHIVE // 2026</span></div>
    </div>
    <div class="editorial-notes">
      <div class="callout-coral">
        <div class="k">THE FORMULATION SHIFT</div>
        <div class="v">No more missed daily pills for chronic care.</div>
      </div>
      <p class="body-copy">Long-acting injectables use biodegradable polymer depots and nanocrystal suspensions to release exact micro-doses over weeks or months.</p>
      <div class="bullet-tag">&rarr; FULL BREAKDOWN IN CAPTION</div>
    </div>
  </div>

  <div class="foot">
    <div class="brand-mini">
      <img class="emb" src="{{ media.logo_emblem }}" alt="">
      <div>
        <div style="font-weight:800;font-size:15px;color:#0B3D2E;">ACU PharmaceutX Hub</div>
        <div class="mono-sm">fb.com/acu.pharmaceutx.hub.2026</div>
      </div>
    </div>
    <div class="inst-lockup">
      <img class="uni-logo" src="{{ media.acu_uni_full }}" alt="Ahram Canadian University">
      <span class="inst-div"></span>
      <img class="fac-seal" src="{{ media.faculty_seal }}" alt="Faculty of Pharmacy ACU">
    </div>
  </div>
</div>
</body></html>""",

    "P1_T3": """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
""" + BASE_RESET + """
  .canvas {
    background: #0B1814;
    color: #F6F3EC;
    font-family: 'Plus Jakarta Sans', sans-serif;
    padding: 46px 50px 38px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .top-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-bottom: 22px;
    border-bottom: 1px solid rgba(246, 243, 236, 0.18);
  }
  .pill {
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    font-weight: 700;
    color: #0B1814;
    background: #C8F542;
    padding: 6px 14px;
    border-radius: 999px;
    letter-spacing: 0.08em;
  }
  .right-code {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12.5px;
    color: rgba(246, 243, 236, 0.65);
    letter-spacing: 0.1em;
  }
  .hero-type {
    margin-top: 34px;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 72px;
    font-weight: 800;
    line-height: 1.01;
    letter-spacing: -0.035em;
    color: #FFFFFF;
  }
  .hero-type span.lime { color: #C8F542; }
  .sub-lead {
    margin-top: 22px;
    font-size: 21px;
    line-height: 1.48;
    color: rgba(246, 243, 236, 0.8);
    max-width: 820px;
    font-weight: 500;
  }
  .visual-band {
    margin-top: 32px;
    display: grid;
    grid-template-columns: 1.4fr 1fr;
    gap: 22px;
    height: 315px;
  }
  .photo-box {
    border-radius: 14px;
    overflow: hidden;
    border: 1px solid rgba(246, 243, 236, 0.2);
  }
  .photo-box img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    filter: contrast(1.08) saturate(0.85) brightness(0.92);
  }
  .signal-card {
    background: #132821;
    border: 1px solid rgba(200, 245, 66, 0.35);
    border-radius: 14px;
    padding: 26px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .signal-item {
    border-bottom: 1px solid rgba(246, 243, 236, 0.12);
    padding-bottom: 14px;
  }
  .signal-item:last-child { border-bottom: none; padding-bottom: 0; }
  .signal-item .k {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    color: #C8F542;
    letter-spacing: 0.1em;
    text-transform: uppercase;
  }
  .signal-item .v {
    margin-top: 4px;
    font-size: 18px;
    font-weight: 700;
    color: #FFFFFF;
  }
  .foot {
    padding-top: 20px;
    border-top: 1px solid rgba(246, 243, 236, 0.16);
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
</style></head>
<body>
<div class="canvas grain">
  <div class="top-row">
    <span class="pill">PHARM FUTURE // AI LABS</span>
    <span class="right-code">ACU PHARMACEUTICS &bull; 2026</span>
  </div>

  <div>
    <h1 class="hero-type">AI is predicting <span class="lime">drug stability</span> before a single tablet is pressed.</h1>
    <p class="sub-lead">Machine learning models now screen thousands of excipient ratios in hours—cutting months of trial-and-error in the pharmaceutics lab.</p>
  </div>

  <div class="visual-band">
    <div class="photo-box"><img src="{{ media.tablets }}" alt="Pharmaceutical tablets"></div>
    <div class="signal-card">
      <div class="signal-item"><div class="k">01 // SCREENING</div><div class="v">Excipient Compatibility</div></div>
      <div class="signal-item"><div class="k">02 // PREDICTION</div><div class="v">Dissolution &amp; Particle Size</div></div>
      <div class="signal-item"><div class="k">03 // GREEN LABS</div><div class="v">Less Solvent &amp; Material Waste</div></div>
    </div>
  </div>

  <div class="foot">
    <div class="brand-mini brand-mini-dark">
      <img class="emb" src="{{ media.logo_emblem }}" alt="">
      <div>
        <div style="font-weight:800;font-size:15px;color:#FFFFFF;">ACU PharmaceutX Hub</div>
        <div style="font-family:'JetBrains Mono',monospace;font-size:11px;color:rgba(246,243,236,0.62);">fb.com/acu.pharmaceutx.hub.2026</div>
      </div>
    </div>
    <div class="inst-lockup dark">
      <img class="uni-logo" src="{{ media.acu_uni_white }}" alt="Ahram Canadian University">
      <span class="inst-div"></span>
      <img class="fac-seal" src="{{ media.faculty_seal }}" alt="Faculty of Pharmacy ACU">
    </div>
  </div>
</div>
</body></html>""",

    # =========================================================================
    # PATHWAY 2 — RESEARCH & PAPER SPOTLIGHT (REAL ACU PAPERS!)
    # =========================================================================
    "P2_T1": """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
""" + BASE_RESET + """
  .canvas {
    background: #F6F3EC;
    color: #111614;
    font-family: 'Plus Jakarta Sans', sans-serif;
    padding: 28px 32px 24px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .top-bar { display: flex; align-items: center; justify-content: space-between; gap: 12px; }
  .series-tag {
    display: inline-flex; align-items: center; gap: 10px;
    background: #0B3D2E; color: #FFFFFF;
    font-family: 'JetBrains Mono', monospace; font-size: 13.5px; font-weight: 700;
    padding: 8px 16px; border-radius: 999px; letter-spacing: 0.07em;
  }
  .series-tag .dot { width: 9px; height: 9px; border-radius: 50%; background: #C8F542; }
  .q-pill {
    font-family: 'JetBrains Mono', monospace; font-size: 14px; font-weight: 700;
    color: #0B3D2E; background: #C8F542; padding: 8px 16px; border-radius: 999px;
  }
  .hero-header { margin-top: 16px; }
  .big-q {
    font-family: 'Bricolage Grotesque', sans-serif; font-size: 64px; font-weight: 800;
    line-height: 1.01; letter-spacing: -0.032em; color: #111614;
  }
  .big-q mark { background: #C8F542; color: #0B3D2E; padding: 1px 10px; border-radius: 7px; -webkit-box-decoration-break: clone; box-decoration-break: clone; }
  .micro-specs { display: flex; gap: 10px; flex-wrap: wrap; margin-top: 14px; }
  .micro-chip {
    font-family: 'JetBrains Mono', monospace; font-size: 12.5px; font-weight: 700;
    color: #0B3D2E; background: #E2F1E9; border: 1.5px solid rgba(11, 61, 46, 0.28);
    padding: 7px 13px; border-radius: 7px;
  }
  .main-stage {
    margin-top: 18px; flex: 1; min-height: 0;
    display: grid; grid-template-columns: 1.12fr 0.88fr; gap: 20px; align-items: stretch;
  }
  .left-stack { display: flex; flex-direction: column; gap: 16px; min-height: 0; }
  .what-solved {
    flex: 1; min-height: 0; background: #FFFFFF;
    border-left: 6px solid #0B3D2E; border-radius: 0 16px 16px 0;
    padding: 26px 26px; box-shadow: 0 8px 24px rgba(11, 61, 46, 0.07);
    display: flex; flex-direction: column; justify-content: center;
  }
  .what-solved .k { font-family: 'JetBrains Mono', monospace; font-size: 13.5px; font-weight: 700; color: #0B3D2E; letter-spacing: 0.11em; }
  .what-solved p { margin-top: 12px; font-size: 26px; line-height: 1.35; color: #15221E; font-weight: 700; }
  .author-card {
    background: #0B3D2E; color: #FFFFFF; border-radius: 16px; padding: 22px 24px; flex-shrink: 0;
  }
  .author-card .ey { font-family: 'JetBrains Mono', monospace; font-size: 12px; font-weight: 700; color: #C8F542; letter-spacing: 0.11em; margin-bottom: 12px; }
  .author-row { display: flex; align-items: center; gap: 18px; }
  .avatar-box {
    width: 132px; height: 132px; border-radius: 16px; flex-shrink: 0;
    background: radial-gradient(circle at 50% 35%, #F2F8F4 0%, #C8DFD3 100%);
    border: 2.5px solid #C8F542; overflow: hidden;
  }
  .avatar-box img { width: 100%; height: 100%; object-fit: cover; object-position: center 14%; display: block; mix-blend-mode: normal !important; }
  .au-name { font-family: 'Bricolage Grotesque', sans-serif; font-size: 27px; font-weight: 800; line-height: 1.14; color: #FFFFFF; }
  .au-role { margin-top: 4px; font-size: 15.5px; color: rgba(246, 243, 236, 0.82); font-weight: 500; }
  .photo-stage {
    border-radius: 16px; overflow: hidden; border: 2px solid rgba(11, 61, 46, 0.22);
    position: relative; min-height: 0;
  }
  .photo-stage img { width: 100%; height: 100%; object-fit: cover; object-position: center 22%; display: block; }
  .journal-dock {
    position: absolute; left: 0; right: 0; bottom: 0;
    background: linear-gradient(180deg, rgba(7,38,29,0) 0%, rgba(7,38,29,0.88) 36%, rgba(7,38,29,0.96) 100%);
    padding: 36px 20px 18px; color: #FFFFFF;
  }
  .journal-dock .jk { font-family: 'JetBrains Mono', monospace; font-size: 11px; font-weight: 700; color: #C8F542; letter-spacing: 0.12em; }
  .journal-dock .jv { margin-top: 4px; font-size: 17.5px; font-weight: 700; }
  .foot {
    margin-top: 16px; padding-top: 12px; border-top: 1.5px solid rgba(17, 22, 20, 0.16);
    display: flex; align-items: center; justify-content: space-between;
  }
  .cta-note { font-family: 'JetBrains Mono', monospace; font-size: 11.5px; font-weight: 700; color: #4E5F59; margin-top: 2px; }
</style></head>
<body>
<div class="canvas grain">
  <div class="top-bar">
    <span class="series-tag"><span class="dot"></span>PATHWAY 02 &middot; RESEARCH SPOTLIGHT &bull; PHX-002</span>
    <span class="q-pill">Q1 &bull; IF 6.0 &bull; 2026</span>
  </div>
  <div class="hero-header">
    <h1 class="big-q">Why swallow a pill when you can <mark>breathe it</mark> straight to the lungs?</h1>
    <div class="micro-specs">
      <span class="micro-chip">ROUTE // DRY POWDER INHALER</span>
      <span class="micro-chip">CARRIER // CHITOSOMES</span>
      <span class="micro-chip">TARGET // PULMONARY HYPERTENSION</span>
    </div>
  </div>
  <div class="main-stage">
    <div class="left-stack">
      <div class="what-solved">
        <div class="k">THE ACU BREAKTHROUGH</div>
        <p>Oral ambrisentan causes whole-body side effects in pulmonary hypertension. Our lab engineered <strong>breath-activated chitosomes</strong>—inhalable lipid-chitosan nanocarriers aimed right at lung tissue.</p>
      </div>
      <div class="author-card">
        <div class="ey">ACU RESEARCHER</div>
        <div class="author-row">
          <div class="avatar-box"><img src="{{ media.fac_moustafa_said }}" alt="Ass. Prof. Moustafa Said Ibrahim Ali"></div>
          <div>
            <div class="au-name">Ass. Prof. Moustafa Said Ibrahim Ali</div>
            <div class="au-role">Assistant Professor of Pharmaceutics</div>
          </div>
        </div>
      </div>
    </div>
    <div class="photo-stage">
      <img src="{{ media.pulmonary }}" alt="Dry-powder inhaler and nebulizer formulation">
      <div class="journal-dock">
        <div class="jk">PUBLISHED IN // 2026</div>
        <div class="jv">International Journal of Pharmaceutics</div>
      </div>
    </div>
  </div>
  <div class="foot">
    <div class="brand-mini">
      <img class="emb" src="{{ media.logo_emblem }}" alt="">
      <div>
        <div style="font-weight:800;font-size:16px;color:#0B3D2E;">ACU PharmaceutX Hub</div>
        <div class="cta-note">READ FULL PAPER &amp; DOI IN CAPTION &darr;</div>
      </div>
    </div>
    <div class="inst-lockup">
      <img class="uni-logo" src="{{ media.acu_uni_full }}" alt="Ahram Canadian University">
      <span class="inst-div"></span>
      <img class="fac-seal" src="{{ media.faculty_seal }}" alt="Faculty of Pharmacy ACU">
    </div>
  </div>
</div>
</body></html>""",

    "P2_T2": """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
""" + BASE_RESET + """
  .canvas {
    background: #F4F0E8;
    color: #1A221F;
    font-family: 'Plus Jakarta Sans', sans-serif;
    display: grid;
    grid-template-columns: 74px 1fr;
  }
  .spine {
    background: #0B3D2E;
    color: #F4F0E8;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: space-between;
    padding: 34px 0;
    border-right: 3px solid #C59B43;
  }
  .spine-text {
    writing-mode: vertical-rl;
    transform: rotate(180deg);
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 0.22em;
    color: #DFC077;
    text-transform: uppercase;
  }
  .main {
    padding: 42px 46px 34px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .top-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-bottom: 18px;
    border-bottom: 1px solid rgba(11, 61, 46, 0.2);
  }
  .kicker {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12.5px;
    font-weight: 700;
    letter-spacing: 0.14em;
    color: #0B3D2E;
    text-transform: uppercase;
  }
  .serif-hero {
    margin-top: 24px;
    font-family: 'Instrument Serif', serif;
    font-size: 74px;
    line-height: 0.98;
    font-weight: 400;
    color: #151C19;
    letter-spacing: -0.015em;
  }
  .serif-hero em { color: #0B3D2E; font-style: italic; }
  .photo-banner {
    margin-top: 26px;
    height: 360px;
    border-radius: 10px;
    overflow: hidden;
    position: relative;
  }
  .photo-banner img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center 22%;
    display: block;
  }
  .photo-tag {
    position: absolute;
    top: 16px;
    right: 16px;
    background: #F4F0E8;
    color: #0B3D2E;
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    font-weight: 700;
    padding: 6px 12px;
    border-radius: 4px;
    border: 1px solid #C59B43;
  }
  .authors-row {
    margin-top: 22px;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 16px;
  }
  .au-box {
    background: #FFFFFF;
    border-top: 3px solid #C59B43;
    padding: 15px 18px;
    border-radius: 0 0 8px 8px;
  }
  .au-box .r { font-family: 'JetBrains Mono', monospace; font-size: 10.5px; color: #8F6B20; font-weight: 700; text-transform: uppercase; letter-spacing: 0.08em; }
  .au-box .n { font-size: 18px; font-weight: 800; color: #0B3D2E; margin-top: 4px; }
  .foot {
    margin-top: 18px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 13.5px;
    color: #4E5F59;
    font-weight: 600;
  }
</style></head>
<body>
<div class="canvas grain">
  <aside class="spine">
    <img class="crest-mini" src="{{ media.acu_crest }}" alt="ACU">
    <div class="spine-text">JOINT DEPARTMENTAL FEATURE &bull; PHX-001</div>
    <div style="font-family:'JetBrains Mono',monospace;font-size:12px;color:#DFC077;font-weight:700;">01</div>
  </aside>
  <main class="main">
    <div class="top-row">
      <span class="kicker">PAPER SPOTLIGHT &bull; INT. J. PHARMACEUTICS</span>
      <span class="kicker" style="color:#8F6B20;">Q1 &middot; IF 6.0 &middot; 2026</span>
    </div>

    <h1 class="serif-hero">Can AI design <em>plastic-free</em>, biodegradable nanomedicines?</h1>

    <div class="photo-banner">
      <img src="{{ media.students }}" alt="ACU Pharmaceutics students and lab">
      <div class="photo-tag">JOINT ACU PUBLICATION</div>
    </div>

    <div class="authors-row">
      <div class="au-box">
        <div class="r">Assistant Professor</div>
        <div class="n">Ass. Prof. Fady Adel Malaak</div>
      </div>
      <div class="au-box">
        <div class="r">Associate Professor</div>
        <div class="n">Assoc. Prof. Nabil A. Shoman</div>
      </div>
    </div>

    <div class="foot">
      <div class="brand-mini">
        <img class="emb" src="{{ media.logo_emblem }}" alt="">
        <div>
          <div style="color:#0B3D2E;font-weight:800;font-size:15px;">ACU PharmaceutX Hub</div>
          <div style="font-family:'JetBrains Mono',monospace;font-size:11px;color:#4E5F59;">fb.com/acu.pharmaceutx.hub.2026</div>
        </div>
      </div>
      <div class="inst-lockup">
        <img class="uni-logo" src="{{ media.acu_uni_full }}" alt="Ahram Canadian University">
        <span class="inst-div"></span>
        <img class="fac-seal" src="{{ media.faculty_seal }}" alt="Faculty of Pharmacy ACU">
      </div>
    </div>
  </main>
</div>
</body></html>""",

    "P2_T3": """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
""" + BASE_RESET + """
  .canvas {
    background: #FFFFFF;
    color: #111614;
    font-family: 'Plus Jakarta Sans', sans-serif;
    padding: 44px 48px 36px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-bottom: 18px;
    border-bottom: 2px solid #0B3D2E;
  }
  .label-mono {
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 0.12em;
    color: #0B3D2E;
    text-transform: uppercase;
  }
  .metric-hero {
    margin-top: 26px;
    display: flex;
    align-items: baseline;
    gap: 22px;
  }
  .metric-num {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 112px;
    font-weight: 700;
    line-height: 0.9;
    letter-spacing: -0.05em;
    color: #0B3D2E;
  }
  .metric-side {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 36px;
    font-weight: 700;
    line-height: 1.1;
    letter-spacing: -0.025em;
    color: #111614;
  }
  .strip-photo {
    margin-top: 24px;
    height: 225px;
    border-radius: 6px;
    overflow: hidden;
    border: 1px solid #D4DDD9;
  }
  .strip-photo img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center 62%;
  }
  .spec-table {
    margin-top: 24px;
    border-top: 2px solid #111614;
    border-bottom: 2px solid #111614;
    display: grid;
    grid-template-columns: 1fr 1fr;
  }
  .spec-cell {
    padding: 16px 18px;
    border-bottom: 1px solid #DCE3DF;
  }
  .spec-cell:nth-child(odd) { border-right: 1px solid #DCE3DF; }
  .spec-cell:nth-last-child(-n+2) { border-bottom: none; }
  .spec-cell .k {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    font-weight: 700;
    color: #4E5F59;
    letter-spacing: 0.12em;
    text-transform: uppercase;
  }
  .spec-cell .v {
    margin-top: 5px;
    font-size: 17px;
    font-weight: 700;
    color: #111614;
    line-height: 1.28;
  }
  .foot {
    margin-top: 20px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
</style></head>
<body>
<div class="canvas">
  <div class="header">
    <span class="label-mono">CLINICAL SPEC SHEET // PHX-018</span>
    <span class="label-mono">JOINT ACU STUDY &bull; 2025</span>
  </div>

  <div class="metric-hero">
    <div class="metric-num">6.7&times;</div>
    <div class="metric-side">Higher bioavailability via nebulized etoposide proniosomes.</div>
  </div>

  <div class="strip-photo">
    <img src="{{ media.tablets }}" alt="Minimalist pharmaceutical formulation">
  </div>

  <div class="spec-table">
    <div class="spec-cell">
      <div class="k">THERAPEUTIC FOCUS</div>
      <div class="v">Small Cell Lung Cancer (Preclinical A-549 &amp; In Vivo)</div>
    </div>
    <div class="spec-cell">
      <div class="k">DELIVERY PLATFORM</div>
      <div class="v">Nebulized Proniosomes (Box-Behnken Optimized)</div>
    </div>
    <div class="spec-cell">
      <div class="k">ACU FACULTY AUTHORS</div>
      <div class="v">Prof. Amal Saber &amp; Asst. Lect. Shaimaa Hassan AbdElaziz</div>
    </div>
    <div class="spec-cell">
      <div class="k">PUBLISHED IN</div>
      <div class="v">Journal of Pharmaceutical Sciences (Q2, IF 3.97)</div>
    </div>
  </div>

  <div class="foot">
    <div class="brand-mini">
      <img class="emb" src="{{ media.logo_emblem }}" alt="">
      <div>
        <div style="font-weight:800;font-size:15px;color:#0B3D2E;">ACU PharmaceutX Hub</div>
        <div style="font-family:'JetBrains Mono',monospace;font-size:11px;color:#4E5F59;">doi.org/10.1016/j.xphs.2025.103853</div>
      </div>
    </div>
    <div class="inst-lockup">
      <img class="uni-logo" src="{{ media.acu_uni_full }}" alt="Ahram Canadian University">
      <span class="inst-div"></span>
      <img class="fac-seal" src="{{ media.faculty_seal }}" alt="Faculty of Pharmacy ACU">
    </div>
  </div>
</div>
</body></html>""",

    # =========================================================================
    # PATHWAY 3 — PHARMACEUTICS LEARNING SERIES (FORMULATION 101 & INSTRUMENTS)
    # =========================================================================
    "P3_T1": """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
""" + BASE_RESET + """
  .canvas {
    background-color: #FBF9F3;
    background-image: radial-gradient(rgba(11, 61, 46, 0.16) 1.25px, transparent 1.25px);
    background-size: 24px 24px;
    color: #141A18;
    font-family: 'Plus Jakarta Sans', sans-serif;
    padding: 28px 34px 24px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .top {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .nb-tag {
    background: #0B3D2E;
    color: #F5D547;
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    font-weight: 700;
    padding: 7px 14px;
    border-radius: 6px;
    letter-spacing: 0.08em;
  }
  .save-pill {
    background: #F5D547;
    color: #141A18;
    font-family: 'JetBrains Mono', monospace;
    font-size: 12.5px;
    font-weight: 700;
    padding: 7px 14px;
    border-radius: 999px;
    border: 1.5px solid #141A18;
  }
  .title {
    margin-top: 14px;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 68px;
    font-weight: 800;
    line-height: 1.0;
    letter-spacing: -0.03em;
    color: #141A18;
  }
  .title span { color: #0B3D2E; }
  .subtitle {
    margin-top: 8px;
    font-size: 21px;
    font-weight: 600;
    color: #4A5C56;
  }
  .vs-grid {
    margin-top: 18px;
    flex: 1;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 20px;
  }
  .card {
    background: #FFFFFF;
    border: 2px solid #141A18;
    border-radius: 16px;
    padding: 20px 22px 18px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    box-shadow: 6px 6px 0 #0B3D2E;
  }
  .card.nio { box-shadow: 6px 6px 0 #C59B43; }
  .card-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .card-name {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 38px;
    font-weight: 800;
    color: #0B3D2E;
  }
  .svg-wrap {
    margin: 4px 0;
    display: flex;
    justify-content: center;
    align-items: center;
    flex: 1;
    min-height: 295px;
  }
  .facts {
    list-style: none;
    display: flex;
    flex-direction: column;
    gap: 10px;
    border-top: 1.5px dashed rgba(20, 26, 24, 0.2);
    padding-top: 14px;
  }
  .facts li {
    font-size: 18px;
    line-height: 1.35;
    font-weight: 600;
    color: #1D2824;
  }
  .facts li strong { color: #0B3D2E; }
  .exam-bar {
    margin-top: 18px;
    background: #F5D547;
    border: 2px solid #141A18;
    border-radius: 10px;
    padding: 15px 20px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
  }
  .exam-bar .k {
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    font-weight: 700;
    background: #141A18;
    color: #F5D547;
    padding: 6px 11px;
    border-radius: 5px;
    white-space: nowrap;
  }
  .exam-bar .v {
    font-size: 18px;
    font-weight: 800;
    color: #141A18;
  }
  .foot {
    margin-top: 18px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
</style></head>
<body>
<div class="canvas">
  <div class="top">
    <span class="nb-tag" style="background:#2454FF;color:#FFFFFF;">PATHWAY 03 &middot; LEARNING 101 // CHEAT-SHEET #16</span>
    <span class="save-pill">SAVE FOR FINALS</span>
  </div>

  <div>
    <h1 class="title">Liposome <span>vs.</span> Niosome</h1>
    <div class="subtitle">Same bilayer idea. Totally different building blocks &amp; stability.</div>
  </div>

  <div class="vs-grid">
    <!-- LIPOSOME CARD -->
    <div class="card">
      <div class="card-head">
        <div class="card-name">Liposome</div>
        <span style="font-family:'JetBrains Mono',monospace;font-size:12px;font-weight:700;color:#4E5F59;">01</span>
      </div>
      <div class="svg-wrap">
        <svg width="310" height="315" viewBox="0 0 240 265">
          <!-- Outer phospholipid bilayer ring -->
          <circle cx="120" cy="118" r="98" fill="#E6F4EC" stroke="#0B3D2E" stroke-width="5"/>
          <circle cx="120" cy="118" r="84" fill="none" stroke="#0B3D2E" stroke-width="10" stroke-dasharray="3 11"/>
          <circle cx="120" cy="118" r="68" fill="#FFFFFF" stroke="#0B3D2E" stroke-width="4.5"/>
          <!-- Inner aqueous core -->
          <circle cx="120" cy="118" r="52" fill="#CFEADF"/>
          <text x="120" y="113" text-anchor="middle" font-family="JetBrains Mono" font-size="12.5" font-weight="700" fill="#0B3D2E">HYDROPHILIC</text>
          <text x="120" y="131" text-anchor="middle" font-family="JetBrains Mono" font-size="12.5" font-weight="700" fill="#0B3D2E">CORE</text>
          <!-- Phospholipid head markers around perimeter -->
          <circle cx="120" cy="20" r="7" fill="#0B3D2E"/><circle cx="189" cy="49" r="7" fill="#0B3D2E"/>
          <circle cx="218" cy="118" r="7" fill="#0B3D2E"/><circle cx="189" cy="187" r="7" fill="#0B3D2E"/>
          <circle cx="120" cy="216" r="7" fill="#0B3D2E"/><circle cx="51" cy="187" r="7" fill="#0B3D2E"/>
          <circle cx="22" cy="118" r="7" fill="#0B3D2E"/><circle cx="51" cy="49" r="7" fill="#0B3D2E"/>
          <text x="120" y="250" text-anchor="middle" font-family="JetBrains Mono" font-size="11.5" font-weight="700" fill="#0B3D2E">PHOSPHOLIPID BILAYER</text>
        </svg>
      </div>
      <ul class="facts">
        <li><strong>Wall:</strong> Natural phospholipids + cholesterol</li>
        <li><strong>Stability:</strong> Sensitive to oxidation &amp; hydrolysis</li>
        <li><strong>Cost:</strong> Higher raw-material &amp; cold-chain cost</li>
      </ul>
    </div>

    <!-- NIOSOME CARD -->
    <div class="card nio">
      <div class="card-head">
        <div class="card-name" style="color:#8F681A;">Niosome</div>
        <span style="font-family:'JetBrains Mono',monospace;font-size:12px;font-weight:700;color:#4E5F59;">02</span>
      </div>
      <div class="svg-wrap">
        <svg width="310" height="315" viewBox="0 0 240 265">
          <!-- Outer non-ionic surfactant bilayer -->
          <circle cx="120" cy="118" r="98" fill="#F8F0DB" stroke="#C59B43" stroke-width="6"/>
          <circle cx="120" cy="118" r="84" fill="none" stroke="#C59B43" stroke-width="10" stroke-dasharray="4 10"/>
          <circle cx="120" cy="118" r="68" fill="#FFFFFF" stroke="#C59B43" stroke-width="5"/>
          <!-- Inner aqueous core -->
          <circle cx="120" cy="118" r="52" fill="#EFE0B6"/>
          <text x="120" y="113" text-anchor="middle" font-family="JetBrains Mono" font-size="12.5" font-weight="700" fill="#6E4E0E">AQUEOUS</text>
          <text x="120" y="131" text-anchor="middle" font-family="JetBrains Mono" font-size="12.5" font-weight="700" fill="#6E4E0E">CORE</text>
          <!-- Non-ionic surfactant square head markers -->
          <rect x="114" y="14" width="12" height="12" rx="2" fill="#0B3D2E"/>
          <rect x="183" y="43" width="12" height="12" rx="2" fill="#0B3D2E"/>
          <rect x="212" y="112" width="12" height="12" rx="2" fill="#0B3D2E"/>
          <rect x="183" y="181" width="12" height="12" rx="2" fill="#0B3D2E"/>
          <rect x="114" y="210" width="12" height="12" rx="2" fill="#0B3D2E"/>
          <rect x="45" y="181" width="12" height="12" rx="2" fill="#0B3D2E"/>
          <rect x="16" y="112" width="12" height="12" rx="2" fill="#0B3D2E"/>
          <rect x="45" y="43" width="12" height="12" rx="2" fill="#0B3D2E"/>
          <text x="120" y="250" text-anchor="middle" font-family="JetBrains Mono" font-size="11.5" font-weight="700" fill="#6E4E0E">NON-IONIC SURFACTANT</text>
        </svg>
      </div>
      <ul class="facts">
        <li><strong>Wall:</strong> Non-ionic surfactants (Span/Tween) + chol.</li>
        <li><strong>Stability:</strong> Higher chemical stability &amp; shelf life</li>
        <li><strong>Cost:</strong> More economical &amp; easier to scale</li>
      </ul>
    </div>
  </div>

  <div class="exam-bar">
    <span class="k">EXAM RULE</span>
    <span class="v">Remember: <strong>N</strong>iosome = <strong>N</strong>on-ionic surfactant &bull; Both carry hydrophilic &amp; lipophilic drugs!</span>
  </div>

  <div class="foot">
    <div class="brand-mini">
      <img class="emb" src="{{ media.logo_emblem }}" alt="">
      <div>
        <div style="font-weight:800;font-size:15px;color:#0B3D2E;">ACU PharmaceutX Hub &bull; Learning Series</div>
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
</body></html>""",

    "P3_T2": """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
""" + BASE_RESET + """
  .canvas {
    background: #F3F6F4;
    color: #111614;
    font-family: 'Plus Jakarta Sans', sans-serif;
    padding: 40px 44px 32px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .top {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .pill {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12.5px;
    font-weight: 700;
    background: #2454FF;
    color: #FFFFFF;
    padding: 7px 14px;
    border-radius: 6px;
    letter-spacing: 0.08em;
  }
  .h1 {
    margin-top: 20px;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 54px;
    font-weight: 700;
    line-height: 1.04;
    letter-spacing: -0.03em;
    color: #0B3D2E;
  }
  .h1 span { color: #111614; }
  .bento {
    margin-top: 24px;
    flex: 1;
    display: grid;
    grid-template-columns: 1.35fr 0.65fr;
    grid-template-rows: 1.25fr 0.75fr;
    gap: 18px;
  }
  .tile {
    background: #FFFFFF;
    border-radius: 16px;
    border: 1.5px solid #D7E0DC;
    padding: 24px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .tile.dark {
    background: #0B3D2E;
    color: #FFFFFF;
    border-color: #0B3D2E;
  }
  .tile.span2 {
    grid-column: 1 / -1;
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
    padding: 18px;
  }
  .tile-k {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11.5px;
    font-weight: 700;
    letter-spacing: 0.1em;
    color: #4E5F59;
    text-transform: uppercase;
  }
  .zone {
    border-radius: 12px;
    padding: 18px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .zone.good { background: #E3F6EC; border: 1.5px solid #0B3D2E; }
  .zone.mid { background: #FFF6DC; border: 1.5px solid #C59B43; }
  .zone.bad { background: #FDECE9; border: 1.5px solid #E8563A; }
  .zone .num { font-family: 'Space Grotesk', sans-serif; font-size: 32px; font-weight: 700; }
  .zone .lbl { font-size: 14.5px; font-weight: 700; margin-top: 4px; }
  .zone .sub { font-size: 13px; color: #3D4E48; margin-top: 4px; line-height: 1.35; }
  .foot {
    margin-top: 18px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
</style></head>
<body>
<div class="canvas">
  <div class="top">
    <span class="pill">FORMULATION 101 // PDI EXPLAINED</span>
    <span style="font-family:'JetBrains Mono',monospace;font-size:12.5px;color:#4E5F59;font-weight:700;">NANOTECH SERIES &bull; 05</span>
  </div>

  <h1 class="h1">What is PDI&mdash;<span>and why does your lab report care?</span></h1>

  <div class="bento">
    <div class="tile">
      <div class="tile-k">PARTICLE SIZE DISTRIBUTION CURVE</div>
      <svg width="100%" height="230" viewBox="0 0 560 220">
        <line x1="35" y1="185" x2="535" y2="185" stroke="#111614" stroke-width="2"/>
        <line x1="35" y1="20" x2="35" y2="185" stroke="#111614" stroke-width="2"/>
        <!-- Narrow monodisperse peak -->
        <path d="M 70 185 Q 150 182 175 40 Q 200 182 280 185" fill="rgba(11,61,46,0.16)" stroke="#0B3D2E" stroke-width="4"/>
        <!-- Broad polydisperse curve -->
        <path d="M 180 185 Q 320 95 390 120 Q 450 140 520 185" fill="rgba(232,86,58,0.14)" stroke="#E8563A" stroke-width="3.5" stroke-dasharray="8 6"/>
        <text x="175" y="28" text-anchor="middle" font-family="JetBrains Mono" font-size="13" font-weight="700" fill="#0B3D2E">PDI &lt; 0.2 (Uniform)</text>
        <text x="395" y="96" text-anchor="middle" font-family="JetBrains Mono" font-size="13" font-weight="700" fill="#E8563A">PDI &gt; 0.5 (Broad / Unstable)</text>
        <text x="285" y="210" text-anchor="middle" font-family="JetBrains Mono" font-size="12" fill="#4E5F59">PARTICLE DIAMETER (nm) &rarr;</text>
      </svg>
    </div>

    <div class="tile dark">
      <div class="tile-k" style="color:#C8F542;">PLAIN ENGLISH</div>
      <div style="font-family:'Bricolage Grotesque',sans-serif;font-size:28px;font-weight:700;line-height:1.18;">Polydispersity Index measures how evenly sized your nanoparticles are.</div>
      <div style="font-size:14.5px;color:rgba(255,255,255,0.8);line-height:1.45;">Uniform particles mean predictable drug release, better stability, and reproducible results.</div>
    </div>

    <div class="tile span2">
      <div class="zone good">
        <div class="num" style="color:#0B3D2E;">&lt; 0.20</div>
        <div class="lbl" style="color:#0B3D2E;">Monodisperse (Gold Standard)</div>
        <div class="sub">Tight, uniform nanocarrier population ideal for targeted delivery.</div>
      </div>
      <div class="zone mid">
        <div class="num" style="color:#8F681A;">0.20&ndash;0.40</div>
        <div class="lbl" style="color:#8F681A;">Moderately Polydisperse</div>
        <div class="sub">Often acceptable for polymeric &amp; lipid vesicles; check stability.</div>
      </div>
      <div class="zone bad">
        <div class="num" style="color:#C23B22;">&gt; 0.50</div>
        <div class="lbl" style="color:#C23B22;">Broad / Aggregating</div>
        <div class="sub">Re-optimize sonication time, surfactant ratio, or preparation method.</div>
      </div>
    </div>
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
</body></html>""",

    "P3_T3": """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
""" + BASE_RESET + """
  .canvas {
    background: #ECEEEB;
    color: #151917;
    font-family: 'Plus Jakarta Sans', sans-serif;
    padding: 28px 34px 24px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .top-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-bottom: 14px;
    border-bottom: 2px solid #151917;
  }
  .dot-ind {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 13.5px;
    font-weight: 700;
    letter-spacing: 0.1em;
    color: #151917;
  }
  .dot-ind .led { width: 12px; height: 12px; border-radius: 50%; background: #E8563A; }
  .title-block {
    margin-top: 16px;
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    gap: 20px;
  }
  .inst-name {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 106px;
    font-weight: 700;
    line-height: 0.88;
    letter-spacing: -0.04em;
    color: #0B3D2E;
  }
  .inst-sub {
    max-width: 580px;
    font-size: 23px;
    font-weight: 700;
    line-height: 1.28;
    color: #151917;
    text-align: right;
  }
  .macro-frame {
    margin-top: 18px;
    flex: 1;
    min-height: 0;
    border-radius: 12px;
    overflow: hidden;
    border: 2px solid #151917;
    position: relative;
  }
  .macro-frame img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
  }
  .hud-tag {
    position: absolute;
    bottom: 16px;
    right: 16px;
    background: #151917;
    color: #ECEEEB;
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    padding: 7px 12px;
    border-radius: 4px;
  }
  .specs-3 {
    margin-top: 18px;
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 14px;
  }
  .sp {
    background: #FFFFFF;
    border: 1.5px solid #151917;
    border-radius: 10px;
    padding: 18px 20px;
  }
  .sp .k {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    font-weight: 700;
    color: #E8563A;
    letter-spacing: 0.1em;
    text-transform: uppercase;
  }
  .sp .v {
    margin-top: 6px;
    font-size: 21px;
    font-weight: 800;
    color: #0B3D2E;
  }
  .sp .d {
    margin-top: 5px;
    font-size: 16px;
    color: #2F3E39;
    line-height: 1.38;
    font-weight: 500;
  }
  .foot {
    margin-top: 18px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
</style></head>
<body>
<div class="canvas grain">
  <div class="top-head">
    <span class="dot-ind" style="background:#2454FF;color:#FFFFFF;padding:8px 16px;border-radius:6px;"><span class="led" style="background:#C8F542;"></span>PATHWAY 03 &middot; LAB INSTRUMENTS // HPLC</span>
    <span style="font-family:'JetBrains Mono',monospace;font-size:12.5px;font-weight:700;color:#0B3D2E;">SPEC 02 &bull; ACU LAB HARDWARE</span>
  </div>

  <div class="title-block">
    <div class="inst-name">HPLC</div>
    <div class="inst-sub">High-Performance Liquid Chromatography &mdash; separating &amp; quantifying drugs down to nanograms.</div>
  </div>

  <div class="macro-frame">
    <img src="{{ media.hplc }}" alt="HPLC Autosampler close-up">
    <div class="hud-tag">AUTOSAMPLER &bull; HIGH-PRESSURE SEPARATION</div>
  </div>

  <div class="specs-3">
    <div class="sp">
      <div class="k">01 // WHAT IT DOES</div>
      <div class="v">Assay &amp; Purity</div>
      <div class="d">Measures exact drug concentration inside tablets, micelles &amp; plasma.</div>
    </div>
    <div class="sp">
      <div class="k">02 // KEY OUTPUT</div>
      <div class="v">Retention Time</div>
      <div class="d">Peak position identifies the compound; peak area tells you how much.</div>
    </div>
    <div class="sp">
      <div class="k">03 // STUDENT SKILL</div>
      <div class="v">Industry Must-Have</div>
      <div class="d">The #1 instrument requested on QC &amp; R&amp;D pharma job interviews.</div>
    </div>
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
</body></html>""",
}
