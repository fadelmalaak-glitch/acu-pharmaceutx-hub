"""Agency-grade 1080x1080 HTML/CSS/SVG templates for Pathways 4, 5, and 6 (9 concepts)."""

from __future__ import annotations

from brand_templates_p1_p3 import BASE_RESET

TEMPLATES_P4_P6: dict[str, str] = {
    # =========================================================================
    # PATHWAY 4 — STUDENT CORNER & INTERACTIVE CHALLENGES
    # =========================================================================
    "P4_T1": """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
""" + BASE_RESET + """
  .canvas {
    background: #0B3D2E;
    color: #FFFFFF;
    font-family: 'Plus Jakarta Sans', sans-serif;
    padding: 30px 34px 24px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .top {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .q-tag {
    background: #C8F542;
    color: #0B3D2E;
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
    color: rgba(255, 255, 255, 0.72);
    font-weight: 700;
  }
  .prompt {
    margin-top: 18px;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 64px;
    font-weight: 800;
    line-height: 1.03;
    letter-spacing: -0.03em;
    color: #FFFFFF;
  }
  .prompt span { color: #C8F542; }
  .context {
    margin-top: 12px;
    font-size: 22px;
    color: rgba(255, 255, 255, 0.86);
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
    border: 2px solid transparent;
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
    font-size: 33px;
    font-weight: 800;
    color: #0B3D2E;
    line-height: 1.12;
  }
  .opt-sub {
    margin-top: 6px;
    font-size: 19px;
    color: #32443E;
    font-weight: 600;
    line-height: 1.38;
  }
  .cta-bar {
    margin-top: 24px;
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
    font-size: 21px;
    font-weight: 700;
    color: #C8F542;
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
  <div class="top">
    <span class="q-tag" style="background:#E8563A;color:#FFFFFF;">PATHWAY 04 &middot; STUDENT CORNER // QUIZ #12</span>
    <span class="counter" style="color:#C8F542;">FORMULATION CHALLENGE &bull; ACU</span>
  </div>

  <div>
    <h1 class="prompt">Your BCS Class II drug <span>won't dissolve</span> in water. What's your move?</h1>
    <div class="context">Pick the strategy that does NOT actually help boost dissolution rate:</div>
  </div>

  <div class="options">
    <div class="opt">
      <div class="opt-letter">A</div>
      <div>
        <div class="opt-title">Solid Dispersion</div>
        <div class="opt-sub">Amorphous polymer matrix to improve wettability.</div>
      </div>
    </div>
    <div class="opt">
      <div class="opt-letter">B</div>
      <div>
        <div class="opt-title">Nanosizing / Milling</div>
        <div class="opt-sub">Shrink particle size to skyrocket surface area.</div>
      </div>
    </div>
    <div class="opt">
      <div class="opt-letter">C</div>
      <div>
        <div class="opt-title">Add Heavy Hydrophobic Lubricant</div>
        <div class="opt-sub">Increase magnesium stearate &amp; blending time.</div>
      </div>
    </div>
    <div class="opt">
      <div class="opt-letter">D</div>
      <div>
        <div class="opt-title">SNEDDS / Lipid Carrier</div>
        <div class="opt-sub">Keep drug pre-solubilized in fine droplets.</div>
      </div>
    </div>
  </div>

  <div class="cta-bar">
    <span class="cta-txt">Drop A, B, C, or D in the comments &mdash; answer revealed at 8 PM!</span>
    <span style="font-family:'JetBrains Mono',monospace;font-size:12px;color:#FFFFFF;">#PHARMQUIZ</span>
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
</body></html>""",

    "P4_T2": """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
""" + BASE_RESET + """
  .canvas {
    background: #FAF6ED;
    color: #141917;
    font-family: 'Plus Jakarta Sans', sans-serif;
    padding: 44px 48px 36px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .top {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .sticker {
    background: #E8563A;
    color: #FFFFFF;
    font-family: 'JetBrains Mono', monospace;
    font-size: 13.5px;
    font-weight: 700;
    padding: 8px 16px;
    transform: rotate(-2deg);
    box-shadow: 4px 4px 0 #141917;
    letter-spacing: 0.1em;
  }
  .mega {
    margin-top: 26px;
    font-family: 'Syne', sans-serif;
    font-size: 74px;
    font-weight: 800;
    line-height: 0.96;
    letter-spacing: -0.04em;
    color: #0B3D2E;
  }
  .mega span.blue { color: #2454FF; }
  .q-card {
    margin-top: 26px;
    background: #FFFFFF;
    border: 2.5px solid #141917;
    box-shadow: 8px 8px 0 #2454FF;
    border-radius: 12px;
    padding: 30px 32px;
  }
  .q-card .lbl {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    font-weight: 700;
    color: #2454FF;
    letter-spacing: 0.12em;
    text-transform: uppercase;
  }
  .q-card p {
    margin-top: 12px;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 30px;
    font-weight: 700;
    line-height: 1.26;
    color: #141917;
  }
  .choices {
    margin-top: 28px;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 20px;
  }
  .choice {
    padding: 24px 26px;
    border-radius: 12px;
    border: 2.5px solid #141917;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .choice.c1 { background: #0B3D2E; color: #FFFFFF; box-shadow: 6px 6px 0 #141917; }
  .choice.c2 { background: #2454FF; color: #FFFFFF; box-shadow: 6px 6px 0 #141917; }
  .choice .word { font-family: 'Syne', sans-serif; font-size: 32px; font-weight: 800; }
  .choice .tag { font-family: 'JetBrains Mono', monospace; font-size: 13px; background: rgba(255,255,255,0.18); padding: 5px 10px; border-radius: 4px; }
  .foot {
    margin-top: 22px;
    padding-top: 16px;
    border-top: 2px solid #141917;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
</style></head>
<body>
<div class="canvas grain">
  <div class="top">
    <span class="sticker">PHARM QUIZ // #16</span>
    <span style="font-family:'JetBrains Mono',monospace;font-size:13px;font-weight:700;color:#0B3D2E;">ACU STUDENT CORNER</span>
  </div>

  <h1 class="mega">LIPOSOME <span class="blue">OR</span> NIOSOME?</h1>

  <div class="q-card">
    <div class="lbl">10-SECOND LAB CHECK</div>
    <p>&ldquo;I self-assemble from non-ionic surfactants like Span 60 instead of natural phospholipids, cost less to manufacture, and resist oxidative degradation longer. Who am I?&rdquo;</p>
  </div>

  <div class="choices">
    <div class="choice c1">
      <span class="word">LIPOSOME</span>
      <span class="tag">VOTE 1</span>
    </div>
    <div class="choice c2">
      <span class="word">NIOSOME</span>
      <span class="tag">VOTE 2</span>
    </div>
  </div>

  <div class="foot">
    <div class="brand-mini">
      <img class="emb" src="{{ media.logo_emblem }}" alt="">
      <div>
        <div style="font-weight:800;font-size:15px;color:#0B3D2E;">ACU PharmaceutX Hub &bull; Tag a Study Partner</div>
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

    "P4_T3": """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
""" + BASE_RESET + """
  .canvas {
    background: #FFFFFF;
    color: #141A18;
    font-family: 'Plus Jakarta Sans', sans-serif;
    padding: 40px 46px 34px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .stepper {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 18px;
  }
  .bar-track {
    flex: 1;
    height: 10px;
    background: #E6F0EB;
    border-radius: 999px;
    overflow: hidden;
  }
  .bar-fill {
    width: 40%;
    height: 100%;
    background: #0B3D2E;
    border-radius: 999px;
  }
  .step-lbl {
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    font-weight: 700;
    color: #0B3D2E;
  }
  .q-head {
    margin-top: 24px;
    text-align: left;
  }
  .badge-mint {
    display: inline-block;
    background: #E6F5EE;
    color: #0B3D2E;
    font-family: 'JetBrains Mono', monospace;
    font-size: 12.5px;
    font-weight: 700;
    padding: 6px 14px;
    border-radius: 999px;
  }
  .q-head h1 {
    margin-top: 14px;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 46px;
    font-weight: 800;
    line-height: 1.08;
    letter-spacing: -0.03em;
    color: #141A18;
  }
  .beaker-grid {
    margin-top: 26px;
    flex: 1;
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 18px;
  }
  .b-card {
    background: #F6F9F7;
    border: 2px solid #D5E2DC;
    border-radius: 18px;
    padding: 22px 18px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: space-between;
    text-align: center;
  }
  .b-num {
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    font-weight: 700;
    color: #0B3D2E;
    background: #FFFFFF;
    border: 1.5px solid #0B3D2E;
    padding: 4px 12px;
    border-radius: 999px;
  }
  .b-clue {
    font-size: 18px;
    font-weight: 800;
    color: #0B3D2E;
    line-height: 1.3;
  }
  .b-hint {
    margin-top: 4px;
    font-size: 14.5px;
    color: #4E5F59;
    font-weight: 500;
  }
  .bottom-cta {
    margin-top: 22px;
    background: #E6F5EE;
    border-radius: 14px;
    padding: 18px 24px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .bottom-cta .txt {
    font-size: 18px;
    font-weight: 800;
    color: #0B3D2E;
  }
  .foot {
    margin-top: 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
</style></head>
<body>
<div class="canvas">
  <div class="stepper">
    <span class="step-lbl">PHARM QUIZ 04 / 10</span>
    <div class="bar-track"><div class="bar-fill"></div></div>
    <span class="step-lbl" style="color:#4E5F59;">ACU STUDENT CORNER</span>
  </div>

  <div class="q-head">
    <span class="badge-mint">GUESS THE DOSAGE FORM</span>
    <h1>Can you label 1, 2, and 3 without checking your notes?</h1>
  </div>

  <div class="beaker-grid">
    <div class="b-card">
      <span class="b-num">SYSTEM 01</span>
      <svg width="215" height="235" viewBox="0 0 180 200">
        <path d="M 32 22 L 32 162 Q 32 180 50 180 L 130 180 Q 148 180 148 162 L 148 22" fill="#FFFFFF" stroke="#0B3D2E" stroke-width="5" stroke-linecap="round"/>
        <line x1="22" y1="22" x2="158" y2="22" stroke="#0B3D2E" stroke-width="5" stroke-linecap="round"/>
        <rect x="37" y="76" width="106" height="99" rx="10" fill="#CDEFE0"/>
        <line x1="37" y1="76" x2="143" y2="76" stroke="#0B3D2E" stroke-width="2.5"/>
        <text x="90" y="132" text-anchor="middle" font-family="JetBrains Mono" font-size="12" font-weight="700" fill="#0B3D2E">CLEAR 1-PHASE</text>
      </svg>
      <div>
        <div class="b-clue">Molecularly dissolved</div>
        <div class="b-hint">Zero settling over time</div>
      </div>
    </div>

    <div class="b-card">
      <span class="b-num">SYSTEM 02</span>
      <svg width="215" height="235" viewBox="0 0 180 200">
        <path d="M 32 22 L 32 162 Q 32 180 50 180 L 130 180 Q 148 180 148 162 L 148 22" fill="#FFFFFF" stroke="#0B3D2E" stroke-width="5" stroke-linecap="round"/>
        <line x1="22" y1="22" x2="158" y2="22" stroke="#0B3D2E" stroke-width="5" stroke-linecap="round"/>
        <rect x="37" y="76" width="106" height="99" rx="10" fill="#EBF1EE"/>
        <line x1="37" y1="76" x2="143" y2="76" stroke="#0B3D2E" stroke-width="2.5"/>
        <circle cx="64" cy="108" r="6" fill="#0B3D2E"/><circle cx="102" cy="98" r="5.5" fill="#0B3D2E"/>
        <circle cx="122" cy="126" r="6.5" fill="#0B3D2E"/><circle cx="72" cy="144" r="6" fill="#0B3D2E"/>
        <circle cx="96" cy="156" r="6.5" fill="#0B3D2E"/><circle cx="120" cy="160" r="5.5" fill="#0B3D2E"/>
        <circle cx="56" cy="160" r="6" fill="#0B3D2E"/>
      </svg>
      <div>
        <div class="b-clue">Insoluble solid in liquid</div>
        <div class="b-hint">&ldquo;Shake well before use&rdquo;</div>
      </div>
    </div>

    <div class="b-card">
      <span class="b-num">SYSTEM 03</span>
      <svg width="215" height="235" viewBox="0 0 180 200">
        <path d="M 32 22 L 32 162 Q 32 180 50 180 L 130 180 Q 148 180 148 162 L 148 22" fill="#FFFFFF" stroke="#0B3D2E" stroke-width="5" stroke-linecap="round"/>
        <line x1="22" y1="22" x2="158" y2="22" stroke="#0B3D2E" stroke-width="5" stroke-linecap="round"/>
        <rect x="37" y="76" width="106" height="99" rx="10" fill="#F8EED3"/>
        <line x1="37" y1="76" x2="143" y2="76" stroke="#0B3D2E" stroke-width="2.5"/>
        <circle cx="68" cy="108" r="13" fill="#FFFFFF" stroke="#C59B43" stroke-width="3.5"/>
        <circle cx="114" cy="116" r="16" fill="#FFFFFF" stroke="#C59B43" stroke-width="3.5"/>
        <circle cx="78" cy="148" r="14" fill="#FFFFFF" stroke="#C59B43" stroke-width="3.5"/>
        <circle cx="118" cy="154" r="10" fill="#FFFFFF" stroke="#C59B43" stroke-width="3.5"/>
      </svg>
      <div>
        <div class="b-clue">2 immiscible liquids</div>
        <div class="b-hint">Stabilized by emulsifier</div>
      </div>
    </div>
  </div>

  <div class="bottom-cta">
    <span class="txt">Comment your order: Solution, Suspension, or Emulsion?</span>
    <span style="font-family:'JetBrains Mono',monospace;font-size:12px;font-weight:700;color:#0B3D2E;">1 = ? &middot; 2 = ? &middot; 3 = ?</span>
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

    # =========================================================================
    # PATHWAY 5 — CAREER & RESEARCH SKILLS
    # =========================================================================
    "P5_T1": """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
""" + BASE_RESET + """
  .canvas {
    background: #FFFFFF;
    color: #111614;
    font-family: 'Plus Jakarta Sans', sans-serif;
    padding: 30px 36px 24px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .top {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .tag {
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    font-weight: 700;
    color: #0B3D2E;
    background: #E7F3EC;
    padding: 7px 14px;
    border-radius: 6px;
    letter-spacing: 0.08em;
  }
  .headline {
    margin-top: 16px;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 64px;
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
  .foot {
    margin-top: 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
</style></head>
<body>
<div class="canvas">
  <div class="top">
    <span class="tag" style="background:#C59B43;color:#07261D;">PATHWAY 05 &middot; CAREER &amp; SKILLS // PLAYBOOK 06</span>
    <span style="font-family:'JetBrains Mono',monospace;font-size:12.5px;font-weight:700;color:#0B3D2E;">SAVE THIS GUIDE</span>
  </div>

  <h1 class="headline">Read any scientific paper in <span>10 minutes flat.</span></h1>

  <div class="timeline">
    <div class="step">
      <div class="step-num">01</div>
      <div>
        <div class="step-t">Read Title, Abstract &amp; Figures First (2 min)</div>
        <div class="step-d">Skip the intro wall of text—figures reveal the actual evidence immediately.</div>
      </div>
    </div>
    <div class="step">
      <div class="step-num">02</div>
      <div>
        <div class="step-t">Spot the Formulation Question (2 min)</div>
        <div class="step-d">Jump to the last paragraph of the Introduction to see what gap they solved.</div>
      </div>
    </div>
    <div class="step">
      <div class="step-num">03</div>
      <div>
        <div class="step-t">Audit Methods &amp; Controls (3 min)</div>
        <div class="step-d">Check sample size, in vitro vs. in vivo model, and whether a proper control existed.</div>
      </div>
    </div>
    <div class="step">
      <div class="step-num">04</div>
      <div>
        <div class="step-t">Read Limitations &amp; Conclusion Last (3 min)</div>
        <div class="step-d">Separate real statistical wins from cautious future-work speculation.</div>
      </div>
    </div>
  </div>

  <div class="pro-tip">
    <span class="k">PRO TIP //</span>
    <span class="v">Never read a research paper from page 1 to page 12 like a novel.</span>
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

    "P5_T2": """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
""" + BASE_RESET + """
  .canvas {
    background: #0B3D2E;
    color: #F6F3EC;
    font-family: 'Plus Jakarta Sans', sans-serif;
    display: flex;
    flex-direction: column;
  }
  .photo-top {
    height: 485px;
    position: relative;
    overflow: hidden;
  }
  .photo-top > img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center 48%;
    display: block;
  }
  .photo-top .bar {
    position: absolute;
    top: 28px;
    left: 36px;
    right: 36px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .free-pill {
    background: #C8F542;
    color: #0B3D2E;
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    font-weight: 700;
    padding: 8px 16px;
    border-radius: 999px;
    box-shadow: 0 8px 20px rgba(0, 0, 0, 0.25);
  }
  .lower {
    flex: 1;
    padding: 28px 36px 24px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    border-top: 4px solid #C8F542;
  }
  .kicker {
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    color: #C8F542;
    letter-spacing: 0.14em;
    font-weight: 700;
  }
  .serif-title {
    margin-top: 10px;
    font-family: 'Instrument Serif', serif;
    font-size: 74px;
    line-height: 0.96;
    font-weight: 400;
    color: #FFFFFF;
  }
  .serif-title em { color: #C8F542; font-style: italic; }
  .lead {
    margin-top: 14px;
    font-size: 20.5px;
    color: rgba(246, 243, 236, 0.9);
    line-height: 1.42;
    font-weight: 500;
  }
  .event-strip {
    margin-top: 18px;
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
  }
  .ev {
    background: rgba(255, 255, 255, 0.09);
    border: 1.5px solid rgba(246, 243, 236, 0.24);
    border-radius: 10px;
    padding: 15px 18px;
  }
  .ev .k { font-family: 'JetBrains Mono', monospace; font-size: 11.5px; color: #C8F542; letter-spacing: 0.1em; }
  .ev .v { font-size: 19px; font-weight: 800; color: #FFFFFF; margin-top: 4px; }
  .foot {
    margin-top: 18px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
</style></head>
<body>
<div class="canvas grain">
  <div class="photo-top">
    <img src="{{ media.desk }}" alt="Pharmacy Student Study Desk">
    <div class="bar">
      <span class="free-pill" style="background:#C59B43;color:#07261D;">PATHWAY 05 &middot; CAREER &amp; SKILLS</span>
      <span class="free-pill">FREE STUDENT MINI-COURSE</span>
    </div>
  </div>

  <div class="lower">
    <div>
      <div class="kicker">COURSES &amp; WORKSHOPS // ACU PHARMACEUTICS</div>
      <h1 class="serif-title">Design of Experiments <em>(DoE)</em> in Drug Formulation</h1>
      <p class="lead">Stop guessing excipient ratios one-by-one. Learn Box-Behnken optimization &amp; live case studies with our department faculty.</p>
    </div>

    <div class="event-strip">
      <div class="ev"><div class="k">FORMAT</div><div class="v">Live on Google Meet</div></div>
      <div class="ev"><div class="k">OPEN TO</div><div class="v">Undergrads &amp; MSc</div></div>
      <div class="ev"><div class="k">REGISTRATION</div><div class="v">Link in Caption</div></div>
    </div>

    <div class="foot">
      <div class="brand-mini brand-mini-dark">
        <img class="emb" src="{{ media.logo_emblem }}" alt="">
        <div>
          <div style="font-weight:800;font-size:15px;color:#FFFFFF;">ACU PharmaceutX Hub</div>
          <div style="font-family:'JetBrains Mono',monospace;font-size:11px;color:rgba(246,243,236,0.72);">fb.com/acu.pharmaceutx.hub.2026</div>
        </div>
      </div>
      <div class="inst-lockup dark">
        <img class="uni-logo" src="{{ media.acu_uni_white }}" alt="Ahram Canadian University">
        <span class="inst-div"></span>
        <img class="fac-seal" src="{{ media.faculty_seal }}" alt="Faculty of Pharmacy ACU">
      </div>
    </div>
  </div>
</div>
</body></html>""",

    "P5_T3": """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
""" + BASE_RESET + """
  .canvas {
    background-color: #F2F5F4;
    background-image:
      linear-gradient(to right, rgba(11, 61, 46, 0.07) 1px, transparent 1px),
      linear-gradient(to bottom, rgba(11, 61, 46, 0.07) 1px, transparent 1px);
    background-size: 36px 36px;
    color: #111614;
    font-family: 'Plus Jakarta Sans', sans-serif;
    padding: 42px 46px 34px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .banner {
    background: #0B3D2E;
    color: #FFFFFF;
    border-radius: 14px;
    padding: 28px 32px;
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    gap: 20px;
  }
  .banner .k {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    color: #C8F542;
    letter-spacing: 0.14em;
    font-weight: 700;
  }
  .banner h1 {
    margin-top: 8px;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 48px;
    font-weight: 700;
    line-height: 1.05;
    letter-spacing: -0.03em;
  }
  .grid4 {
    margin-top: 24px;
    flex: 1;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 18px;
  }
  .path-card {
    background: #FFFFFF;
    border: 1.5px solid #0B3D2E;
    border-radius: 14px;
    padding: 24px 24px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .path-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .idx {
    font-family: 'JetBrains Mono', monospace;
    font-size: 14px;
    font-weight: 700;
    background: #2454FF;
    color: #FFFFFF;
    padding: 4px 10px;
    border-radius: 5px;
  }
  .path-card h2 {
    margin-top: 14px;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 25px;
    font-weight: 700;
    color: #0B3D2E;
  }
  .path-card p {
    margin-top: 8px;
    font-size: 15px;
    line-height: 1.45;
    color: #465752;
    font-weight: 500;
  }
  .skill-chip {
    margin-top: 14px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 11.5px;
    font-weight: 700;
    color: #0B3D2E;
    background: #E7F3EC;
    padding: 6px 10px;
    border-radius: 5px;
    display: inline-block;
    align-self: flex-start;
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
  <div class="banner">
    <div>
      <div class="k">CAREER BLUEPRINT // PHARMACEUTICS</div>
      <h1>4 Real Career Tracks Beyond Retail Pharmacy</h1>
    </div>
  </div>

  <div class="grid4">
    <div class="path-card">
      <div>
        <div class="path-top"><span class="idx">01</span><span style="font-family:'JetBrains Mono',monospace;font-size:11px;color:#4E5F59;">INDUSTRY</span></div>
        <h2>Formulation R&amp;D Scientist</h2>
        <p>Design tablets, injectables, biosimilars &amp; nanocarriers from lab bench to pilot scale.</p>
      </div>
      <span class="skill-chip">KEY SKILL: DoE &amp; Excipients</span>
    </div>

    <div class="path-card">
      <div>
        <div class="path-top"><span class="idx" style="background:#0B3D2E;">02</span><span style="font-family:'JetBrains Mono',monospace;font-size:11px;color:#4E5F59;">COMPLIANCE</span></div>
        <h2>Regulatory &amp; CMC Affairs</h2>
        <p>Prepare CTD dossiers, bioequivalence files &amp; stability data for EDA, EMA &amp; FDA approvals.</p>
      </div>
      <span class="skill-chip">KEY SKILL: ICH Guidelines</span>
    </div>

    <div class="path-card">
      <div>
        <div class="path-top"><span class="idx" style="background:#C59B43;color:#111614;">03</span><span style="font-family:'JetBrains Mono',monospace;font-size:11px;color:#4E5F59;">QUALITY</span></div>
        <h2>QC / Analytical &amp; Validation</h2>
        <p>Master HPLC, dissolution testing, and process validation inside GMP pharma plants.</p>
      </div>
      <span class="skill-chip">KEY SKILL: HPLC &amp; GMP</span>
    </div>

    <div class="path-card">
      <div>
        <div class="path-top"><span class="idx" style="background:#E8563A;">04</span><span style="font-family:'JetBrains Mono',monospace;font-size:11px;color:#4E5F59;">RESEARCH</span></div>
        <h2>MSc / PhD &amp; Academic Labs</h2>
        <p>Lead funded drug-delivery studies, publish in Q1 journals &amp; teach next-gen pharmacists.</p>
      </div>
      <span class="skill-chip">KEY SKILL: Scientific Writing</span>
    </div>
  </div>

  <div class="foot">
    <div class="brand-mini">
      <img class="emb" src="{{ media.logo_emblem }}" alt="">
      <div>
        <div style="font-weight:800;font-size:15px;color:#0B3D2E;">ACU PharmaceutX Hub &bull; Career Series</div>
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

    # =========================================================================
    # PATHWAY 6 — FROM OUR DEPARTMENT & QUARTERLY MAGAZINE
    # =========================================================================
    "P6_T1": """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
""" + BASE_RESET + """
  .canvas {
    background: #F6F3EC;
    color: #111614;
    font-family: 'Plus Jakarta Sans', sans-serif;
    display: flex;
    flex-direction: column;
  }
  .masthead {
    background: #F6F3EC;
    padding: 20px 40px 16px;
    border-bottom: 3px solid #0B3D2E;
  }
  .mast-meta {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-family: 'JetBrains Mono', monospace;
    font-size: 11.5px;
    font-weight: 700;
    color: #4E5F59;
    letter-spacing: 0.1em;
    margin-bottom: 8px;
  }
  .mast-title {
    font-family: 'Instrument Serif', serif;
    font-size: 86px;
    line-height: 0.88;
    letter-spacing: -0.02em;
    color: #0B3D2E;
    text-align: center;
    font-weight: 400;
  }
  .mast-sub {
    margin-top: 10px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-family: 'JetBrains Mono', monospace;
    font-size: 11.5px;
    font-weight: 700;
    color: #9E2A2B;
    letter-spacing: 0.14em;
    text-transform: uppercase;
  }
  .cover-stage {
    flex: 1;
    position: relative;
    overflow: hidden;
  }
  .cover-stage img.hero {
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center 22%;
    display: block;
  }
  .cover-scrim {
    position: absolute;
    inset: 0;
    background: linear-gradient(180deg, rgba(11,61,46,0.04) 40%, rgba(7,38,29,0.92) 100%);
  }
  .issue-seal {
    position: absolute;
    top: 22px;
    right: 28px;
    background: #9E2A2B;
    color: #FFFFFF;
    padding: 12px 18px;
    border-radius: 6px;
    text-align: center;
    box-shadow: 0 10px 24px rgba(0, 0, 0, 0.25);
  }
  .issue-seal .v1 { font-family: 'JetBrains Mono', monospace; font-size: 11px; letter-spacing: 0.14em; opacity: 0.9; }
  .issue-seal .v2 { font-family: 'Bricolage Grotesque', sans-serif; font-size: 26px; font-weight: 800; line-height: 1.05; margin-top: 2px; }
  .cover-dock {
    position: absolute;
    bottom: 28px;
    left: 36px;
    right: 36px;
    display: grid;
    grid-template-columns: 1.2fr 0.8fr;
    gap: 24px;
    align-items: flex-end;
    color: #FFFFFF;
  }
  .cover-main-story .k {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    color: #C8F542;
    font-weight: 700;
    letter-spacing: 0.12em;
  }
  .cover-main-story h2 {
    margin-top: 6px;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 46px;
    font-weight: 800;
    line-height: 1.03;
    letter-spacing: -0.025em;
  }
  .cover-teasers {
    border-left: 2.5px solid #C59B43;
    padding-left: 18px;
    display: flex;
    flex-direction: column;
    gap: 11px;
  }
  .teaser { font-size: 16.5px; line-height: 1.28; font-weight: 700; color: rgba(255, 255, 255, 0.96); }
  .teaser span { color: #DFC077; font-family: 'JetBrains Mono', monospace; font-size: 11.5px; display: block; }
  .bottom-strip {
    background: #07261D;
    color: #DFC077;
    padding: 12px 42px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    font-weight: 700;
  }
</style></head>
<body>
<div class="canvas grain">
  <header class="masthead">
    <div class="mast-meta">
      <img style="height:38px;width:auto;object-fit:contain;display:block;" src="{{ media.acu_uni_full }}" alt="Ahram Canadian University">
      <span>VOL. 01 &bull; ISSUE 01 &bull; JANUARY 2027 &mdash; FREE DIGITAL EDITION</span>
      <img style="width:42px;height:42px;object-fit:contain;display:block;" src="{{ media.faculty_seal }}" alt="Faculty of Pharmacy ACU">
    </div>
    <div class="mast-title">ACU PharmaceutX Hub</div>
    <div class="mast-sub">
      <span>RESEARCH &middot; EDUCATION &middot; INNOVATION &middot; COMMUNITY</span>
      <span>FACULTY OF PHARMACY &mdash; AHRAM CANADIAN UNIVERSITY</span>
    </div>
  </header>

  <section class="cover-stage">
    <img class="hero" src="{{ media.students }}" alt="ACU Pharmacy Students in Lab">
    <div class="cover-scrim"></div>
    <div class="issue-seal">
      <div class="v1">PATHWAY 06 &middot; MAGAZINE</div>
      <div class="v2">ISSUE 01</div>
    </div>

    <div class="cover-dock">
      <div class="cover-main-story">
        <div class="k">COVER FEATURE // FROM OUR LABS</div>
        <h2>Next-Gen Drug Delivery: Inside ACU's 2026 Research Wave</h2>
      </div>
      <div class="cover-teasers">
        <div class="teaser"><span>01 // FEATURE</span>AI-Guided Green Nanocarriers &amp; Pulmonary Chitosomes</div>
        <div class="teaser"><span>02 // STUDENT CORNER</span>Top Graduation Projects &amp; Formulation Challenges</div>
        <div class="teaser"><span>03 // WORKSHOPS</span>Free Google Meet Mini-Course Calendar</div>
      </div>
    </div>
  </section>

  <footer class="bottom-strip">
    <span>DEPARTMENT OF PHARMACEUTICS &amp; PHARMACEUTICAL TECHNOLOGY</span>
    <span>DOWNLOAD FULL PDF IN CAPTION &bull; fb.com/acu.pharmaceutx.hub.2026</span>
  </footer>
</div>
</body></html>""",

    "P6_T2": """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
""" + BASE_RESET + """
  .canvas {
    background: #F3EFE6;
    color: #161D1A;
    font-family: 'Plus Jakarta Sans', sans-serif;
    padding: 28px 34px 24px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .top-stripe {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-bottom: 12px;
    border-bottom: 2px solid #0B3D2E;
  }
  .dept-pill {
    display: inline-flex;
    align-items: center;
    gap: 10px;
  }
  .red-bar { width: 10px; height: 28px; background: #9E2A2B; border-radius: 3px; }
  .dept-txt { font-family: 'JetBrains Mono', monospace; font-size: 13.5px; font-weight: 700; color: #0B3D2E; letter-spacing: 0.1em; }
  .photo-card {
    margin-top: 18px;
    flex: 1;
    min-height: 0;
    border-radius: 16px;
    overflow: hidden;
    position: relative;
    box-shadow: 0 18px 42px rgba(22, 29, 26, 0.14);
  }
  .photo-card img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center 20%;
    display: block;
  }
  .loc-stamp {
    position: absolute;
    bottom: 16px;
    left: 16px;
    background: rgba(243, 239, 230, 0.95);
    color: #0B3D2E;
    font-family: 'JetBrains Mono', monospace;
    font-size: 12.5px;
    font-weight: 700;
    padding: 8px 14px;
    border-radius: 6px;
  }
  .story-block {
    margin-top: 20px;
  }
  .story-block h1 {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 54px;
    font-weight: 800;
    line-height: 1.04;
    letter-spacing: -0.025em;
    color: #0B3D2E;
  }
  .story-block p {
    margin-top: 10px;
    font-size: 20.5px;
    line-height: 1.44;
    color: #25342F;
    font-weight: 600;
  }
  .foot {
    margin-top: 16px;
    padding-top: 12px;
    border-top: 1.5px solid rgba(11, 61, 46, 0.2);
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
</style></head>
<body>
<div class="canvas grain">
  <div class="top-stripe">
    <div class="dept-pill">
      <span style="background:#9E2A2B;color:#FFFFFF;font-family:'JetBrains Mono',monospace;font-size:13px;font-weight:700;padding:7px 14px;border-radius:6px;letter-spacing:0.08em;">PATHWAY 06 &middot; DEPARTMENT HIGHLIGHTS</span>
      <span class="dept-txt">STUDENT EDITORIAL TEAM</span>
    </div>
    <span style="font-family:'JetBrains Mono',monospace;font-size:12px;color:#9E2A2B;font-weight:700;">fb.com/acu.pharmaceutx.hub.2026</span>
  </div>

  <div class="photo-card">
    <img src="{{ media.students }}" alt="ACU Pharmacy Students">
    <div class="loc-stamp">PHARMACEUTICS LAB &bull; AHRAM CANADIAN UNIVERSITY</div>
  </div>

  <div class="story-block">
    <h1>Where textbook pharmaceutics turns into real lab craftsmanship.</h1>
    <p>Meet the student editorial team &amp; faculty mentors building ACU PharmaceutX Hub&mdash;open to high-performing undergraduates passionate about science communication.</p>
  </div>

  <div class="foot">
    <div class="brand-mini">
      <img class="emb" src="{{ media.logo_emblem }}" alt="">
      <div>
        <div style="font-weight:800;font-size:15px;color:#0B3D2E;">ACU PharmaceutX Hub</div>
        <div style="font-family:'JetBrains Mono',monospace;font-size:11px;color:#4E5F59;">Pharmaceutics Dept. &bull; Faculty of Pharmacy</div>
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

    "P6_T3": """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
""" + BASE_RESET + """
  .canvas {
    background: #0B3D2E;
    color: #F7F5EF;
    font-family: 'Plus Jakarta Sans', sans-serif;
    padding: 44px 48px 36px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .top-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-bottom: 20px;
    border-bottom: 1.5px solid rgba(197, 155, 67, 0.55);
  }
  .brand-top {
    font-family: 'Syne', sans-serif;
    font-size: 26px;
    font-weight: 800;
    letter-spacing: -0.02em;
    color: #FFFFFF;
  }
  .grid-main {
    margin-top: 26px;
    flex: 1;
    display: grid;
    grid-template-columns: 0.85fr 1.15fr;
    gap: 32px;
  }
  .left-col {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .giant-num {
    font-family: 'Syne', sans-serif;
    font-size: 164px;
    font-weight: 800;
    line-height: 0.85;
    color: #C59B43;
    letter-spacing: -0.05em;
  }
  .issue-meta {
    margin-top: 12px;
    font-family: 'Instrument Serif', serif;
    font-size: 40px;
    line-height: 1.05;
    color: #FFFFFF;
  }
  .archival-box {
    margin-top: 22px;
    height: 280px;
    border-radius: 10px;
    overflow: hidden;
    border: 1.5px solid rgba(197, 155, 67, 0.6);
  }
  .archival-box img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    filter: sepia(0.28) contrast(1.1) brightness(0.92);
  }
  .toc-col {
    background: #F7F5EF;
    color: #111614;
    border-radius: 14px;
    padding: 30px 32px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .toc-head {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12.5px;
    font-weight: 700;
    letter-spacing: 0.14em;
    color: #0B3D2E;
    padding-bottom: 14px;
    border-bottom: 2px solid #0B3D2E;
  }
  .toc-list {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    flex: 1;
    gap: 18px;
    margin: 26px 0 22px;
  }
  .toc-item {
    display: flex;
    gap: 16px;
    align-items: baseline;
    border-bottom: 1px solid rgba(11, 61, 46, 0.16);
    padding-bottom: 18px;
  }
  .toc-item:last-child { border-bottom: none; padding-bottom: 0; }
  .toc-n { font-family: 'JetBrains Mono', monospace; font-size: 14px; font-weight: 700; color: #9A7222; }
  .toc-t { font-size: 21px; font-weight: 800; color: #0B3D2E; }
  .toc-s { font-size: 14.5px; color: #4E5F59; margin-top: 4px; }
  .foot {
    margin-top: 20px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
</style></head>
<body>
<div class="canvas grain">
  <div class="top-row">
    <div class="brand-top">ACU PHARMACEUTX HUB</div>
    <div class="inst-lockup dark">
      <img class="uni-logo" src="{{ media.acu_uni_white }}" alt="Ahram Canadian University">
      <span class="inst-div"></span>
      <img class="fac-seal" src="{{ media.faculty_seal }}" alt="Faculty of Pharmacy ACU">
    </div>
  </div>

  <div class="grid-main">
    <div class="left-col">
      <div>
        <div class="giant-num">01</div>
        <div class="issue-meta">Quarterly Digital<br>Issue &mdash; Jan 2027</div>
      </div>
      <div class="archival-box">
        <img src="{{ media.wellcome }}" alt="Archival Pharmacy Laboratory">
      </div>
    </div>

    <div class="toc-col">
      <div class="toc-head">INSIDE THIS EDITION // DIRECTORY</div>
      <div class="toc-list">
        <div class="toc-item"><span class="toc-n">01</span><div><div class="toc-t">Editorial &amp; Department Vision</div><div class="toc-s">Research, education, innovation &amp; student voice</div></div></div>
        <div class="toc-item"><span class="toc-n">02</span><div><div class="toc-t">Featured ACU Publications</div><div class="toc-s">AI nanocarriers, pulmonary chitosomes &amp; colon targeting</div></div></div>
        <div class="toc-item"><span class="toc-n">03</span><div><div class="toc-t">Formulation 101 &amp; Lab Instruments</div><div class="toc-s">Visual cheat-sheets curated for pharmacy exams</div></div></div>
        <div class="toc-item"><span class="toc-n">04</span><div><div class="toc-t">Student Corner &amp; Defenses</div><div class="toc-s">Best graduation projects, quizzes &amp; MSc/PhD milestones</div></div></div>
        <div class="toc-item"><span class="toc-n">05</span><div><div class="toc-t">Free Courses &amp; Workshops</div><div class="toc-s">Google Meet mini-courses with Pharmaceutics faculty</div></div></div>
      </div>
      <div style="font-family:'JetBrains Mono',monospace;font-size:12px;font-weight:700;color:#0B3D2E;">PDF ARCHIVE LINK IN FACEBOOK CAPTION &rarr;</div>
    </div>
  </div>

  <div class="foot">
    <span style="font-family:'JetBrains Mono',monospace;font-size:12px;color:rgba(247,245,239,0.75);">PHARMACEUTICS DEPT. &bull; FACULTY OF PHARMACY &bull; AHRAM CANADIAN UNIVERSITY</span>
    <span style="font-family:'JetBrains Mono',monospace;font-size:12px;color:#DFC077;font-weight:700;">fb.com/acu.pharmaceutx.hub.2026</span>
  </div>
</div>
</body></html>""",
}
