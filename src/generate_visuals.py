"""Generate magazine-grade Facebook 1080x1080 PNG cards from local HTML/CSS templates.

Platform: Facebook ONLY (https://www.facebook.com/acu.pharmaceutx.hub.2026/)
COMPLIANCE NOTE:
  Playwright Chromium is used STRICTLY offline/locally via page.set_content()
  to render our own HTML/CSS templates into crisp 1080x1080 PNG images. It NEVER
  visits external websites, social platforms, or login pages.

Templates implemented:
  1. research_spotlight           - Flagship Paper Spotlight editorial card
  2. clinical_impact_card         - Translational & therapeutic focus card
  3. joint_collaboration_feature  - Dual/multi-author ACU collaboration feature
  4. visual_abstract_accent       - 3-part Challenge -> Approach -> Takeaway card
"""

from __future__ import annotations

import argparse
import base64
import io
import json
import re
from typing import Any

from jinja2 import Environment
from PIL import Image
from playwright.sync_api import sync_playwright

from config import (
    BRAND_BANNER_PATH,
    BRAND_LOGO_PATH,
    ENRICHED_PAPERS_PATH,
    IMAGES_DIR,
    ROOT_DIR,
    canonical_paper_url,
    ensure_dirs,
    get_logger,
    load_queue,
    parse_researchers_and_degrees,
    save_queue,
)

logger = get_logger("generate_visuals")

FB_WIDTH = 1080
FB_HEIGHT = 1080

TEMPLATE_NAMES = (
    "research_spotlight",
    "clinical_impact_card",
    "joint_collaboration_feature",
    "visual_abstract_accent",
)


def _img_to_data_uri(img: Image.Image) -> str:
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def load_brand_assets() -> dict[str, str]:
    """Prepare cropped/clean data URIs from the real brand images in brand/."""
    assets: dict[str, str] = {"logo_uri": "", "logo_mark_uri": "", "banner_uri": "", "acu_crest_uri": ""}

    if BRAND_LOGO_PATH.exists():
        logo = Image.open(BRAND_LOGO_PATH).convert("RGBA")
        w, h = logo.size
        assets["logo_uri"] = _img_to_data_uri(logo.resize((420, 420), Image.Resampling.LANCZOS))
        emblem = logo.crop((int(w * 0.14), int(h * 0.11), int(w * 0.86), int(h * 0.60)))
        emblem.thumbnail((320, 220), Image.Resampling.LANCZOS)
        assets["logo_mark_uri"] = _img_to_data_uri(emblem)

    if BRAND_BANNER_PATH.exists():
        banner = Image.open(BRAND_BANNER_PATH).convert("RGBA")
        bw, bh = banner.size
        # Right-hand lab glassware photography slice (clean background, zero overlapping text)
        lab_slice = banner.crop((int(bw * 0.64), 0, bw, int(bh * 0.85)))
        lab_slice.thumbnail((1100, 420), Image.Resampling.LANCZOS)
        assets["banner_uri"] = _img_to_data_uri(lab_slice)
        crest = banner.crop((int(bw * 0.012), int(bh * 0.03), int(bw * 0.068), int(bh * 0.23)))
        crest.thumbnail((140, 160), Image.Resampling.LANCZOS)
        assets["acu_crest_uri"] = _img_to_data_uri(crest)

    return assets


def choose_template(row: dict[str, Any], enriched: dict[str, Any], forced: str = "auto") -> str:
    if forced in TEMPLATE_NAMES:
        return forced
    is_joint = str(row.get("Joint_Paper", "")).strip().lower() == "yes" or int(
        row.get("Department_Authors_Count") or 1
    ) >= 2
    if is_joint:
        return "joint_collaboration_feature"

    title_lower = str(row.get("Title", "")).lower()
    if any(
        k in title_lower
        for k in (
            "hypertension",
            "alzheimer",
            "cancer",
            "parkinson",
            "pulmonary",
            "lung",
            "conjunctivitis",
            "injury",
            "sepsis",
            "diabetes",
        )
    ):
        return "clinical_impact_card"

    if any(k in title_lower for k in ("optimization", "box-behnken", "meta-analysis", "platform", "repurposing")):
        return "visual_abstract_accent"

    return "research_spotlight"


def _extract_focus_tag(title: str, keywords: list[str]) -> str:
    t = title.lower()
    mapping = [
        (("artificial intelligence", "ai-guided", "circular", "green"), "AI & Green Nanotechnology"),
        (("pulmonary", "inhal", "breath", "chitosomes"), "Pulmonary Nanomedicine"),
        (("colon", "itraconazole", "coated capsules"), "Colon-Targeted Nanodelivery"),
        (("etoposide", "small cell lung", "lung cancer", "anticancer", "cancer", "tumor"), "Targeted Oncology Delivery"),
        (("alzheimer", "neuro", "brain", "parkinson", "intranasal"), "Neuropharmacology & CNS Delivery"),
        (("ocular", "corneal", "keratitis", "conjunctivitis"), "Ocular Drug Delivery"),
        (("transdermal", "topical", "skin"), "Transdermal & Topical Delivery"),
        (("gastro", "oral", "tablets"), "Oral & GI Controlled Release"),
    ]
    for cues, label in mapping:
        if any(c in t for c in cues):
            return label
    if keywords:
        return keywords[0][:34]
    return "Pharmaceutical Technology"


def _extract_card_summary(title: str, abstract: str, max_chars: int = 380) -> str:
    if abstract:
        sents = re.split(r"(?<=[.!?])\s+(?=[A-Z])", abstract.strip())
        chosen = ""
        for s in sents:
            s_clean = s.strip()
            if len(s_clean) < 28:
                continue
            if not chosen:
                chosen = s_clean
            elif len(chosen) + 1 + len(s_clean) <= max_chars:
                chosen = f"{chosen} {s_clean}"
            else:
                break
        if chosen:
            if len(chosen) > max_chars:
                chosen = chosen[: max_chars - 1].rsplit(" ", 1)[0].rstrip(",;:") + "…"
            return chosen
    return (
        "Peer-reviewed research from the Department of Pharmaceutics and Pharmaceutical "
        "Technology advancing targeted formulation design and drug delivery science."
    )


def _extract_three_steps(title: str, abstract: str) -> tuple[str, str, str]:
    if abstract:
        sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z])", abstract.strip()) if len(s.strip()) >= 28]
        if len(sents) >= 3:
            def trim(txt: str, lim: int = 130) -> str:
                return txt if len(txt) <= lim else txt[: lim - 1].rsplit(" ", 1)[0].rstrip(",;:") + "…"
            return trim(sents[0]), trim(sents[len(sents) // 2]), trim(sents[-1])
        if len(sents) == 2:
            return sents[0][:130], sents[1][:130], "Published in a peer-reviewed international pharmaceutics venue."

    parts = [p.strip() for p in re.split(r"[:;]", title) if p.strip()]
    challenge = (
        f"Addressing delivery and formulation challenges highlighted in {parts[0]}."
        if parts
        else "Addressing formulation performance and targeted drug delivery barriers."
    )
    approach = (
        f"Formulation strategy: {parts[1][:115]}."
        if len(parts) > 1
        else "Rational excipient selection, nanocarrier engineering, and physicochemical characterization."
    )
    takeaway = "Contributes verified departmental evidence to pharmaceutical technology and student education."
    return challenge[:132], approach[:132], takeaway


def _title_font_size(title: str, template: str) -> int:
    length = len(title)
    if template == "visual_abstract_accent":
        if length > 140:
            return 28
        if length > 95:
            return 31
        return 36
    if length > 150:
        return 30
    if length > 110:
        return 34
    if length > 75:
        return 38
    return 43


BASE_CSS = """
  * { box-sizing: border-box; margin: 0; padding: 0; }
  :root {
    --emerald: #0A3B2D;
    --emerald-deep: #06281E;
    --emerald-mid: #145944;
    --gold: #C59B43;
    --gold-light: #DFC077;
    --gold-tint: #F6F0E1;
    --ivory: #FAF9F5;
    --paper: #FFFFFF;
    --ink: #17231F;
    --muted: #4C605A;
    --rule: rgba(10, 59, 45, 0.14);
    --gold-rule: rgba(197, 155, 67, 0.48);
  }
  html, body {
    width: 1080px;
    height: 1080px;
    overflow: hidden;
    background: var(--ivory);
    color: var(--ink);
    font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;
    -webkit-font-smoothing: antialiased;
  }
  .serif { font-family: Georgia, "Times New Roman", Cambria, serif; }
  .mono { font-family: Consolas, "Cascadia Mono", "Courier New", monospace; }
  .canvas {
    width: 1080px;
    height: 1080px;
    position: relative;
    display: flex;
    flex-direction: column;
    overflow: hidden;
    background: var(--ivory);
  }
  .gold-hairline {
    height: 3px;
    background: linear-gradient(90deg, var(--gold) 0%, var(--gold-light) 55%, rgba(197,155,67,0.2) 100%);
  }
  .badge-gold {
    display: inline-flex;
    align-items: center;
    padding: 7px 16px;
    border-radius: 999px;
    background: var(--gold-tint);
    border: 1px solid var(--gold-rule);
    color: var(--emerald);
    font-size: 13.5px;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
  }
  .badge-emerald {
    display: inline-flex;
    align-items: center;
    padding: 7px 15px;
    border-radius: 6px;
    background: var(--emerald);
    color: #FFFFFF;
    font-size: 13.5px;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
  }
  .metric-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 6px 14px;
    border-radius: 6px;
    border: 1px solid var(--rule);
    background: #FFFFFF;
    font-size: 14.5px;
    font-weight: 600;
    color: var(--emerald);
  }
  .metric-pill strong { color: #9A7222; font-weight: 800; }
  .crest-frame {
    width: 50px;
    height: 58px;
    border-radius: 8px;
    overflow: hidden;
    background: rgba(255,255,255,0.92);
    padding: 3px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.18);
    flex-shrink: 0;
  }
  .crest-frame img { width: 100%; height: 100%; object-fit: contain; }
  .emblem-badge {
    width: 62px;
    height: 62px;
    border-radius: 14px;
    background: #FAF9F5;
    border: 1.5px solid var(--gold);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 5px;
    flex-shrink: 0;
    box-shadow: 0 4px 12px rgba(0,0,0,0.16);
  }
  .emblem-badge img { width: 100%; height: 100%; object-fit: contain; }
  .kw-row { display: flex; flex-wrap: wrap; gap: 9px; margin-top: 16px; }
  .kw-chip {
    padding: 5px 13px;
    border-radius: 6px;
    background: rgba(10, 59, 45, 0.06);
    border: 1px solid rgba(10, 59, 45, 0.14);
    color: var(--emerald);
    font-size: 13.5px;
    font-weight: 600;
  }
  .doi-text { font-size: 13.5px; color: var(--muted); word-break: break-all; }
"""

TEMPLATES: dict[str, str] = {
    "research_spotlight": """<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><style>
{{ base_css }}
  .masthead {
    background: linear-gradient(135deg, var(--emerald-deep) 0%, var(--emerald) 65%, var(--emerald-mid) 100%);
    color: #FFFFFF;
    padding: 26px 46px 24px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .masthead-left { display: flex; align-items: center; gap: 16px; }
  .brand-title { font-size: 26px; font-weight: 700; color: #FFFFFF; line-height: 1.1; }
  .brand-sub { font-size: 12.5px; letter-spacing: 0.2em; text-transform: uppercase; color: var(--gold-light); margin-top: 4px; font-weight: 600; }
  .issue-tag { text-align: right; }
  .issue-tag .series { font-size: 13.5px; font-weight: 700; letter-spacing: 0.16em; text-transform: uppercase; color: var(--gold-light); }
  .issue-tag .post-code { font-size: 13.5px; color: rgba(255,255,255,0.78); margin-top: 4px; }
  .body-wrap {
    flex: 1;
    padding: 32px 46px 26px;
    display: flex;
    flex-direction: column;
    gap: 20px;
  }
  .top-meta { display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap; }
  .metrics-row { display: flex; align-items: center; gap: 9px; }
  .headline { font-size: {{ title_size }}px; line-height: 1.22; color: var(--ink); font-weight: 700; }
  .journal-line { margin-top: 12px; display: flex; align-items: center; gap: 10px; font-size: 18px; color: var(--emerald); font-weight: 600; }
  .journal-dot { width: 7px; height: 7px; border-radius: 50%; background: var(--gold); }
  .summary-card {
    flex: 1;
    background: #FFFFFF;
    border: 1px solid var(--rule);
    border-left: 5px solid var(--gold);
    border-radius: 10px;
    padding: 22px 26px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    box-shadow: 0 8px 24px rgba(10, 59, 45, 0.05);
  }
  .summary-label { font-size: 12.5px; font-weight: 800; letter-spacing: 0.16em; text-transform: uppercase; color: #9A7222; margin-bottom: 10px; }
  .summary-text { font-size: 20.5px; line-height: 1.56; color: #253631; }
  .author-strip {
    padding-top: 16px;
    border-top: 1px solid var(--rule);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
  }
  .author-eyebrow { font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.15em; color: var(--muted); margin-bottom: 4px; }
  .author-names { font-size: 21px; font-weight: 700; color: var(--emerald); }
  .author-dept { font-size: 14.5px; color: var(--muted); margin-top: 2px; }
  .footer {
    background: #F1EFE7;
    border-top: 1px solid var(--rule);
    padding: 15px 46px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .footer-inst { font-size: 13.5px; font-weight: 700; color: var(--emerald); }
</style></head>
<body>
<div class="canvas">
  <div class="masthead">
    <div class="masthead-left">
      {% if assets.logo_mark_uri %}
      <div class="emblem-badge"><img src="{{ assets.logo_mark_uri }}" alt="ACU PharmaceutX Hub"></div>
      {% endif %}
      <div>
        <div class="brand-title serif">ACU PharmaceutX Hub</div>
        <div class="brand-sub">Scientific Magazine &bull; Faculty of Pharmacy</div>
      </div>
    </div>
    <div style="display:flex;align-items:center;gap:16px;">
      <div class="issue-tag">
        <div class="series">Paper Spotlight</div>
        <div class="post-code mono">{{ post_id }} &bull; {{ year }}</div>
      </div>
      {% if assets.acu_crest_uri %}
      <div class="crest-frame"><img src="{{ assets.acu_crest_uri }}" alt="ACU"></div>
      {% endif %}
    </div>
  </div>
  <div class="gold-hairline"></div>

  <div class="body-wrap">
    <div class="top-meta">
      <span class="badge-gold">{{ focus_tag }}</span>
      <div class="metrics-row">
        {% if quartile and quartile != 'Unranked' %}
        <span class="metric-pill">Rank <strong>{{ quartile }}</strong></span>
        {% endif %}
        {% if impact_factor %}
        <span class="metric-pill">IF <strong>{{ impact_factor }}</strong></span>
        {% endif %}
        <span class="metric-pill">{{ article_category }}</span>
      </div>
    </div>

    <div>
      <h1 class="headline serif">{{ title }}</h1>
      <div class="journal-line">
        <span>{{ journal }}</span>
        <span class="journal-dot"></span>
        <span>{{ year }}</span>
      </div>
    </div>

    <div class="summary-card">
      <div class="summary-label">Verified Research Highlight</div>
      <p class="summary-text">{{ summary }}</p>
      {% if card_keywords %}
      <div class="kw-row">
        {% for kw in card_keywords %}<span class="kw-chip">{{ kw }}</span>{% endfor %}
      </div>
      {% endif %}
    </div>

    <div class="author-strip">
      <div>
        <div class="author-eyebrow">ACU Department Researcher{{ 's' if acu_authors|length > 1 else '' }}</div>
        <div class="author-names">{{ authors_formatted }}</div>
        <div class="author-dept">{{ author_roles_summary }} &bull; Dept. of Pharmaceutics, ACU</div>
      </div>
      <div class="badge-emerald">From Our Labs</div>
    </div>
  </div>

  <div class="footer">
    <div class="footer-inst">fb.com/acu.pharmaceutx.hub.2026 &bull; Research &middot; Education &middot; Innovation</div>
    <div class="doi-text mono">{{ display_doi }}</div>
  </div>
</div>
</body></html>""",

    "clinical_impact_card": """<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><style>
{{ base_css }}
  .layout { flex: 1; display: flex; height: 100%; }
  .rail {
    width: 248px;
    background: linear-gradient(180deg, var(--emerald-deep) 0%, var(--emerald) 60%, #0F4736 100%);
    color: #FFFFFF;
    padding: 30px 22px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    border-right: 4px solid var(--gold);
  }
  .rail-brand { display: flex; flex-direction: column; align-items: flex-start; gap: 12px; }
  .rail-title { font-size: 24px; font-weight: 700; line-height: 1.15; }
  .rail-sub { font-size: 11px; letter-spacing: 0.2em; text-transform: uppercase; color: var(--gold-light); font-weight: 700; }
  .rail-stats { display: flex; flex-direction: column; gap: 15px; margin: 20px 0; }
  .stat-box { background: rgba(255,255,255,0.07); border: 1px solid rgba(197,155,67,0.38); border-radius: 10px; padding: 14px 16px; }
  .stat-label { font-size: 11px; text-transform: uppercase; letter-spacing: 0.16em; color: var(--gold-light); font-weight: 700; }
  .stat-val { font-size: 27px; font-weight: 700; color: #FFFFFF; margin-top: 4px; line-height: 1.1; }
  .stat-sub { font-size: 13px; color: rgba(255,255,255,0.78); margin-top: 4px; }
  .rail-foot { display: flex; align-items: center; gap: 12px; padding-top: 16px; border-top: 1px solid rgba(255,255,255,0.16); }
  .rail-foot-text { font-size: 12.5px; line-height: 1.35; color: rgba(255,255,255,0.86); }
  .main { flex: 1; display: flex; flex-direction: column; justify-content: space-between; background: var(--ivory); }
  .hero-strip {
    height: 108px;
    position: relative;
    overflow: hidden;
    background: var(--emerald);
    display: flex;
    align-items: flex-end;
    padding: 18px 36px;
  }
  .hero-strip img.bg { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; opacity: 0.34; }
  .hero-strip .scrim { position: absolute; inset: 0; background: linear-gradient(90deg, rgba(6,40,30,0.92) 0%, rgba(10,59,45,0.72) 60%, rgba(10,59,45,0.45) 100%); }
  .hero-content { position: relative; z-index: 2; }
  .hero-eyebrow { font-size: 12.5px; font-weight: 800; letter-spacing: 0.18em; text-transform: uppercase; color: var(--gold-light); }
  .hero-focus { font-size: 22px; font-weight: 700; color: #FFFFFF; margin-top: 4px; }
  .main-body {
    flex: 1;
    padding: 30px 36px 24px;
    display: flex;
    flex-direction: column;
    gap: 18px;
  }
  .headline { font-size: {{ title_size - 1 }}px; line-height: 1.22; font-weight: 700; color: var(--ink); }
  .journal-tag { margin-top: 10px; font-size: 17.5px; font-weight: 600; color: var(--emerald); }
  .impact-box {
    flex: 1;
    background: #FFFFFF;
    border: 1px solid var(--rule);
    border-top: 4px solid var(--emerald);
    border-radius: 10px;
    padding: 22px 24px;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }
  .impact-kicker { font-size: 12.5px; font-weight: 800; letter-spacing: 0.15em; text-transform: uppercase; color: #9A7222; margin-bottom: 10px; }
  .impact-copy { font-size: 20px; line-height: 1.56; color: #263832; }
  .author-block {
    padding: 16px 20px;
    background: var(--gold-tint);
    border: 1px solid var(--gold-rule);
    border-radius: 10px;
  }
  .author-block .lbl { font-size: 12px; letter-spacing: 0.14em; text-transform: uppercase; font-weight: 700; color: #8A651D; }
  .author-block .nm { font-size: 21px; font-weight: 700; color: var(--emerald); margin-top: 4px; }
  .author-block .rl { font-size: 14px; color: var(--muted); margin-top: 3px; }
  .main-foot { padding: 14px 36px; border-top: 1px solid var(--rule); background: #F1EFE7; display: flex; justify-content: space-between; align-items: center; }
</style></head>
<body>
<div class="canvas">
  <div class="layout">
    <aside class="rail">
      <div class="rail-brand">
        {% if assets.logo_mark_uri %}
        <div class="emblem-badge" style="width:72px;height:72px;"><img src="{{ assets.logo_mark_uri }}" alt="Logo"></div>
        {% endif %}
        <div>
          <div class="rail-title serif">ACU<br>PharmaceutX<br>Hub</div>
          <div class="rail-sub" style="margin-top:8px;">Scientific Magazine</div>
        </div>
      </div>

      <div class="rail-stats">
        {% if quartile and quartile != 'Unranked' %}
        <div class="stat-box">
          <div class="stat-label">Journal Quartile</div>
          <div class="stat-val serif">{{ quartile }}</div>
          <div class="stat-sub">Peer-Reviewed Venue</div>
        </div>
        {% endif %}
        {% if impact_factor %}
        <div class="stat-box">
          <div class="stat-label">Impact Factor</div>
          <div class="stat-val serif">{{ impact_factor }}</div>
          <div class="stat-sub">Published {{ year }}</div>
        </div>
        {% endif %}
        <div class="stat-box">
          <div class="stat-label">Study Format</div>
          <div class="stat-val" style="font-size:19px;">{{ article_category }}</div>
          <div class="stat-sub mono">{{ post_id }}</div>
        </div>
      </div>

      <div class="rail-foot">
        {% if assets.acu_crest_uri %}
        <div class="crest-frame" style="width:44px;height:52px;"><img src="{{ assets.acu_crest_uri }}" alt="ACU"></div>
        {% endif %}
        <div class="rail-foot-text">Pharmaceutics Dept.<br>Faculty of Pharmacy<br>Ahram Canadian Univ.</div>
      </div>
    </aside>

    <main class="main">
      <div class="hero-strip">
        {% if assets.banner_uri %}<img class="bg" src="{{ assets.banner_uri }}" alt="">{% endif %}
        <div class="scrim"></div>
        <div class="hero-content">
          <div class="hero-eyebrow">Translational &amp; Therapeutic Focus</div>
          <div class="hero-focus">{{ focus_tag }}</div>
        </div>
      </div>

      <div class="main-body">
        <div>
          <h1 class="headline serif">{{ title }}</h1>
          <div class="journal-tag">{{ journal }} &bull; {{ year }}</div>
        </div>

        <div class="impact-box">
          <div class="impact-kicker">Formulation &amp; Clinical Relevance</div>
          <p class="impact-copy">{{ summary }}</p>
          {% if card_keywords %}
          <div class="kw-row">
            {% for kw in card_keywords %}<span class="kw-chip">{{ kw }}</span>{% endfor %}
          </div>
          {% endif %}
        </div>

        <div class="author-block">
          <div class="lbl">ACU Faculty Author{{ 's' if acu_authors|length > 1 else '' }}</div>
          <div class="nm">{{ authors_formatted }}</div>
          <div class="rl">{{ author_roles_summary }} &bull; Dept. of Pharmaceutics &amp; Pharmaceutical Technology</div>
        </div>
      </div>

      <div class="main-foot">
        <span style="font-size:13px;font-weight:700;color:var(--emerald);">fb.com/acu.pharmaceutx.hub.2026</span>
        <span class="doi-text mono">{{ display_doi }}</span>
      </div>
    </main>
  </div>
</div>
</body></html>""",

    "joint_collaboration_feature": """<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><style>
{{ base_css }}
  .top-band {
    background: var(--emerald-deep);
    color: #FFFFFF;
    padding: 24px 44px 22px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .top-left { display: flex; align-items: center; gap: 15px; }
  .mag-name { font-size: 25px; font-weight: 700; }
  .mag-tag { font-size: 12px; letter-spacing: 0.18em; text-transform: uppercase; color: var(--gold-light); margin-top: 4px; font-weight: 700; }
  .collab-pill {
    padding: 8px 16px;
    border-radius: 999px;
    border: 1.5px solid var(--gold);
    background: rgba(197,155,67,0.16);
    color: var(--gold-light);
    font-size: 13px;
    font-weight: 800;
    letter-spacing: 0.13em;
    text-transform: uppercase;
  }
  .content {
    flex: 1;
    padding: 28px 44px 24px;
    display: flex;
    flex-direction: column;
    gap: 18px;
  }
  .meta-bar { display: flex; align-items: center; justify-content: space-between; gap: 10px; }
  .headline { font-size: {{ title_size }}px; line-height: 1.22; font-weight: 700; color: var(--ink); }
  .journal-strip { margin-top: 10px; font-size: 17.5px; color: var(--emerald); font-weight: 600; }
  .authors-grid {
    display: grid;
    grid-template-columns: repeat({{ 2 if acu_authors|length >= 2 else 1 }}, 1fr);
    gap: 16px;
  }
  .author-card {
    background: #FFFFFF;
    border: 1px solid var(--rule);
    border-top: 4px solid var(--gold);
    border-radius: 10px;
    padding: 16px 18px;
    box-shadow: 0 6px 18px rgba(10,59,45,0.05);
  }
  .author-role { font-size: 11.5px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.12em; color: #9A7222; }
  .author-full { font-size: 19.5px; font-weight: 700; color: var(--emerald); margin-top: 5px; line-height: 1.2; }
  .author-affil { font-size: 13.5px; color: var(--muted); margin-top: 4px; }
  .takeaway-panel {
    flex: 1;
    background: linear-gradient(135deg, #F5EFE0 0%, #FAF7EE 100%);
    border: 1px solid var(--gold-rule);
    border-radius: 10px;
    padding: 20px 24px;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }
  .takeaway-kicker { font-size: 12.5px; font-weight: 800; letter-spacing: 0.16em; text-transform: uppercase; color: var(--emerald); margin-bottom: 8px; }
  .takeaway-text { font-size: 20px; line-height: 1.54; color: #20312B; }
  .footer {
    background: #ECEAE1;
    border-top: 1px solid var(--rule);
    padding: 14px 44px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
</style></head>
<body>
<div class="canvas">
  <div class="top-band">
    <div class="top-left">
      {% if assets.logo_mark_uri %}
      <div class="emblem-badge" style="width:58px;height:58px;"><img src="{{ assets.logo_mark_uri }}" alt="Logo"></div>
      {% endif %}
      <div>
        <div class="mag-name serif">ACU PharmaceutX Hub</div>
        <div class="mag-tag">Pharmaceutics Department &bull; Faculty of Pharmacy</div>
      </div>
    </div>
    <div style="display:flex;align-items:center;gap:14px;">
      <div class="collab-pill">Joint Departmental Research</div>
      {% if assets.acu_crest_uri %}
      <div class="crest-frame" style="width:46px;height:54px;"><img src="{{ assets.acu_crest_uri }}" alt="ACU"></div>
      {% endif %}
    </div>
  </div>
  <div class="gold-hairline"></div>

  <div class="content">
    <div class="meta-bar">
      <span class="badge-gold">{{ focus_tag }}</span>
      <div style="display:flex;gap:9px;">
        {% if quartile and quartile != 'Unranked' %}
        <span class="metric-pill">Rank <strong>{{ quartile }}</strong></span>
        {% endif %}
        {% if impact_factor %}
        <span class="metric-pill">IF <strong>{{ impact_factor }}</strong></span>
        {% endif %}
        <span class="metric-pill mono">{{ post_id }}</span>
      </div>
    </div>

    <div>
      <h1 class="headline serif">{{ title }}</h1>
      <div class="journal-strip">{{ journal }} &bull; {{ year }} &bull; {{ article_category }}</div>
    </div>

    <div class="authors-grid">
      {% for au in acu_authors %}
      <div class="author-card">
        <div class="author-role">{{ au.role }}</div>
        <div class="author-full">{{ au.titled_name }}</div>
        <div class="author-affil">Dept. of Pharmaceutics &amp; Pharmaceutical Technology, ACU</div>
      </div>
      {% endfor %}
    </div>

    <div class="takeaway-panel">
      <div class="takeaway-kicker">Verified Study Overview</div>
      <p class="takeaway-text">{{ summary }}</p>
      {% if card_keywords %}
      <div class="kw-row" style="margin-top:14px;">
        {% for kw in card_keywords %}
        <span class="kw-chip" style="background:#FFFFFF;">{{ kw }}</span>
        {% endfor %}
      </div>
      {% endif %}
    </div>
  </div>

  <div class="footer">
    <span style="font-size:13.5px;font-weight:700;color:var(--emerald);">fb.com/acu.pharmaceutx.hub.2026 &bull; Scientific Magazine</span>
    <span class="doi-text mono">{{ display_doi }}</span>
  </div>
</div>
</body></html>""",

    "visual_abstract_accent": """<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><style>
{{ base_css }}
  .bg-hex { position: absolute; top: 80px; right: -20px; width: 340px; height: 340px; opacity: 0.07; pointer-events: none; }
  .header {
    padding: 22px 44px 16px;
    border-bottom: 2px solid var(--gold);
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: #FFFFFF;
  }
  .header-left { display: flex; align-items: center; gap: 14px; }
  .header-logo { height: 58px; width: auto; mix-blend-mode: multiply; }
  .header-title { font-size: 24px; font-weight: 700; color: var(--emerald); }
  .header-sub { font-size: 12px; letter-spacing: 0.2em; text-transform: uppercase; color: #9A7222; font-weight: 700; margin-top: 3px; }
  .body {
    flex: 1;
    padding: 24px 44px 20px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    position: relative;
    z-index: 2;
  }
  .headline { margin-top: 12px; font-size: {{ title_size }}px; line-height: 1.2; font-weight: 700; color: var(--ink); }
  .sub-meta { margin-top: 10px; font-size: 17px; font-weight: 600; color: var(--emerald); }
  .steps { margin-top: 16px; display: flex; flex-direction: column; gap: 13px; }
  .step-card {
    display: flex;
    align-items: flex-start;
    gap: 16px;
    background: #FFFFFF;
    border: 1px solid var(--rule);
    border-radius: 10px;
    padding: 15px 18px;
    box-shadow: 0 4px 14px rgba(10,59,45,0.04);
  }
  .step-num {
    width: 38px; height: 38px; border-radius: 8px; background: var(--emerald); color: var(--gold-light);
    font-size: 17px; font-weight: 800; display: flex; align-items: center; justify-content: center; flex-shrink: 0;
  }
  .step-label { font-size: 12px; font-weight: 800; letter-spacing: 0.16em; text-transform: uppercase; color: #9A7222; margin-bottom: 4px; }
  .step-text { font-size: 16.5px; line-height: 1.44; color: #21322C; }
  .bottom-bar {
    background: var(--emerald);
    color: #FFFFFF;
    padding: 16px 44px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
  }
  .bottom-authors { font-size: 17px; font-weight: 700; }
  .bottom-doi { font-size: 13.5px; color: var(--gold-light); }
</style></head>
<body>
<div class="canvas">
  <svg class="bg-hex" viewBox="0 0 200 200" fill="none" stroke="#0A3B2D" stroke-width="2">
    <polygon points="100,15 170,55 170,135 100,175 30,135 30,55"/>
    <circle cx="100" cy="15" r="7" fill="#C59B43"/><circle cx="170" cy="55" r="7" fill="#0A3B2D"/>
    <circle cx="170" cy="135" r="7" fill="#C59B43"/><circle cx="100" cy="175" r="7" fill="#0A3B2D"/>
    <circle cx="30" cy="135" r="7" fill="#C59B43"/><circle cx="30" cy="55" r="7" fill="#0A3B2D"/>
  </svg>
  <div class="header">
    <div class="header-left">
      {% if assets.logo_mark_uri %}<img class="header-logo" src="{{ assets.logo_mark_uri }}" alt="Logo">{% endif %}
      <div>
        <div class="header-title serif">ACU PharmaceutX Hub</div>
        <div class="header-sub">Visual Abstract &bull; Scientific Magazine</div>
      </div>
    </div>
    <div style="display:flex;align-items:center;gap:12px;">
      {% if quartile and quartile != 'Unranked' %}
      <span class="metric-pill"><strong>{{ quartile }}</strong>{% if impact_factor %} &middot; IF {{ impact_factor }}{% endif %}</span>
      {% endif %}
      {% if assets.acu_crest_uri %}<div class="crest-frame" style="width:44px;height:52px;"><img src="{{ assets.acu_crest_uri }}" alt="ACU"></div>{% endif %}
    </div>
  </div>
  <div class="body">
    <div>
      <span class="badge-gold">{{ focus_tag }} &bull; {{ post_id }}</span>
      <h1 class="headline serif">{{ title }}</h1>
      <div class="sub-meta">{{ journal }} ({{ year }})</div>
    </div>
    <div class="steps">
      <div class="step-card"><div class="step-num">01</div><div><div class="step-label">Scientific Challenge</div><div class="step-text">{{ step_challenge }}</div></div></div>
      <div class="step-card"><div class="step-num">02</div><div><div class="step-label">Formulation &amp; Analytical Approach</div><div class="step-text">{{ step_approach }}</div></div></div>
      <div class="step-card"><div class="step-num">03</div><div><div class="step-label">Key Takeaway</div><div class="step-text">{{ step_takeaway }}</div></div></div>
    </div>
  </div>
  <div class="bottom-bar">
    <div>
      <div class="bottom-authors">{{ authors_formatted }}</div>
      <div style="font-size:13px;color:rgba(255,255,255,0.78);margin-top:2px;">Pharmaceutics Dept., Faculty of Pharmacy, Ahram Canadian University</div>
    </div>
    <div class="bottom-doi mono">{{ display_doi }}</div>
  </div>
</div>
</body></html>""",
}


def render_facebook_card(
    row: dict[str, Any],
    enriched: dict[str, Any],
    assets: dict[str, str],
    template_override: str = "auto",
    browser_context=None,
) -> dict[str, str]:
    """Render a crisp 1080x1080 Facebook PNG card for one post."""
    post_id = str(row["Post_ID"]).strip()
    title = str(row.get("Title", "")).strip()
    journal = str(row.get("Journal", "")).strip()
    year = str(row.get("Year", "")).strip()
    quartile = str(row.get("Quartile", "")).strip()
    impact_factor = str(row.get("IF", "")).strip()
    acu_authors = parse_researchers_and_degrees(row.get("Researchers", ""), row.get("Degrees", ""))
    authors_formatted = (
        " & ".join(a["titled_name"] for a in acu_authors)
        if len(acu_authors) <= 2
        else ", ".join(a["titled_name"] for a in acu_authors)
    )
    author_roles_summary = " / ".join(dict.fromkeys(a["role"] for a in acu_authors))
    abstract = enriched.get("verified_abstract", "")
    keywords = enriched.get("keywords", [])
    canonical_url = enriched.get("canonical_url") or canonical_paper_url(
        row.get("DOI", ""), row.get("Link", "")
    )
    display_doi = (
        f"doi.org/{enriched['doi']}"
        if enriched.get("doi")
        else (canonical_url.replace("https://", "")[:48] if canonical_url else "ACU Faculty of Pharmacy")
    )

    template_name = choose_template(row, enriched, template_override)
    focus_tag = _extract_focus_tag(title, keywords)
    summary = _extract_card_summary(title, abstract, max_chars=560)
    card_keywords = [k for k in keywords if 3 <= len(k) <= 32][:4]
    step_challenge, step_approach, step_takeaway = _extract_three_steps(title, abstract)

    env = Environment(autoescape=True)
    html_doc = env.from_string(TEMPLATES[template_name]).render(
        base_css=BASE_CSS,
        post_id=post_id,
        title=title,
        title_size=_title_font_size(title, template_name),
        journal=journal,
        year=year,
        quartile=quartile,
        impact_factor=impact_factor,
        article_category=enriched.get("article_category", "Original Research"),
        acu_authors=acu_authors,
        authors_formatted=authors_formatted,
        author_roles_summary=author_roles_summary,
        focus_tag=focus_tag,
        summary=summary,
        card_keywords=card_keywords,
        step_challenge=step_challenge,
        step_approach=step_approach,
        step_takeaway=step_takeaway,
        display_doi=display_doi,
        assets=assets,
    )

    out_path = IMAGES_DIR / f"{post_id}_facebook.png"
    page = browser_context.new_page()
    page.set_viewport_size({"width": FB_WIDTH, "height": FB_HEIGHT})
    try:
        page.set_content(html_doc, wait_until="load")
        page.screenshot(path=str(out_path), type="png")
    finally:
        page.close()

    rel_path = out_path.relative_to(ROOT_DIR).as_posix()
    logger.info("Rendered %s [%s] (%dx%d) -> %s", post_id, template_name, FB_WIDTH, FB_HEIGHT, rel_path)
    return {"template": template_name, "facebook": rel_path}


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Render Facebook 1080x1080 editorial PNG cards via local Playwright."
    )
    parser.add_argument("--ids", nargs="*", help="Specific Post_IDs to render (e.g. PHX-001 PHX-018).")
    parser.add_argument("--limit", type=int, default=None, help="Limit number of rows processed.")
    parser.add_argument(
        "--template",
        choices=("auto",) + TEMPLATE_NAMES,
        default="auto",
        help="Override editorial card template (default: auto).",
    )
    args = parser.parse_args()

    ensure_dirs()
    df = load_queue()
    enriched_map: dict[str, Any] = {}
    if ENRICHED_PAPERS_PATH.exists():
        enriched_map = json.loads(ENRICHED_PAPERS_PATH.read_text(encoding="utf-8"))

    assets = load_brand_assets()

    target_indices = list(df.index)
    if args.ids:
        wanted = {i.strip().upper() for i in args.ids}
        target_indices = [idx for idx in df.index if str(df.at[idx, "Post_ID"]).strip().upper() in wanted]
    elif args.limit is not None:
        target_indices = target_indices[: args.limit]

    if not target_indices:
        logger.warning("No matching Post_IDs found.")
        return

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        try:
            for idx in target_indices:
                row = df.loc[idx].to_dict()
                post_id = str(row["Post_ID"]).strip()
                enriched = enriched_map.get(post_id, {})
                paths = render_facebook_card(
                    row=row,
                    enriched=enriched,
                    assets=assets,
                    template_override=args.template,
                    browser_context=context,
                )
                df.at[idx, "Image_Path"] = paths["facebook"]
        finally:
            context.close()
            browser.close()

    save_queue(df)
    try:
        from sync_schedule import export_excel_workbook
        export_excel_workbook()
    except Exception as exc:
        logger.warning("Could not refresh Excel workbook: %s", exc)

    logger.info("Facebook visual generation complete for %d post(s).", len(target_indices))


if __name__ == "__main__":
    main()
