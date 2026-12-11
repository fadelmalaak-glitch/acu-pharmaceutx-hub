"""Generate full-bleed agency-grade Facebook 1080x1080 PNG cards with official ACU faculty portraits.

Platform: Facebook ONLY (https://www.facebook.com/acu.pharmaceutx.hub.2026/)
Approved Master Brand System (Agency Picks Locked):
  - Pathway 1 (Future Frontiers):          P1_T1 Swiss Tech Editorial
  - Pathway 2 (Research & Paper Queue):    P2_T1 Vox Science Explainer Hook (Default for all 105 ACU papers)
  - Pathway 3 (Learning 101 & Hardware):   P3_T1 Study Cheat-Sheet + P3_T3 Braun Instrument Spec
  - Pathway 4 (Student Corner & Quizzes):  P4_T1 Bold Bento Quiz Show
  - Pathway 5 (Career & Workshops):        P5_T1 Saveable Playbook + P5_T2 Campus Masterclass Poster
  - Pathway 6 (Department & Magazine):     P6_T1 Iconic Newsstand Cover + P6_T2 Warm Campus Photo-Journal

Design Upgrades:
  - Full-width enlarged display typography & full-height editorial photography (zero dead whitespace).
  - Real official transparent-cutout ACU faculty portraits from brand/faculty_photos/ automatically
    paired with each paper's ACU authors (supports 1-, 2-, and 3-author layouts cleanly).
  - Official transparent Ahram Canadian University logo + Faculty of Pharmacy circular seal +
    ACU PharmaceutX Hub emblem on every card.

COMPLIANCE NOTE:
  Playwright Chromium is used STRICTLY offline/locally via page.set_content()
  to render local HTML/CSS templates into 1080x1080 PNGs. It NEVER visits external
  websites, social platforms, or login pages.
"""

from __future__ import annotations

import argparse
import html
import json
import re
from typing import Any

from jinja2 import Environment
from playwright.sync_api import sync_playwright

from brand_tokens import load_all_media_uris, load_faculty_photo_uri, load_font_face_css
from config import (
    ENRICHED_PAPERS_PATH,
    IMAGES_DIR,
    ROOT_DIR,
    ensure_dirs,
    get_logger,
    load_queue,
    parse_researchers_and_degrees,
    save_queue,
)

logger = get_logger("generate_visuals")

FB_WIDTH = 1080
FB_HEIGHT = 1080

# Curated plain-English Gen-Z curiosity hooks & spec chips for active/featured queue papers
# (Every scientific claim strictly verified from OpenAlex/Crossref/PubMed abstracts.)
CURATED_PAPER_CARDS: dict[str, dict[str, Any]] = {
    "PHX-001": {
        "hook_html": "Can AI help design <mark>plastic-free,</mark> circular nanomedicines?",
        "chips": ["APPROACH // AI + GREEN NANOTECH", "CARRIER // BIODEGRADABLE", "FOCUS // SUSTAINABLE PHARMA"],
        "breakthrough": (
            "Conventional nanocarriers rely on synthetic polymers and heavy solvents. "
            "Our faculty review maps how AI formulation tools and circular, biodegradable "
            "materials cut lab waste while boosting targeted delivery."
        ),
        "photo": "green_ai",
    },
    "PHX-002": {
        "hook_html": "Why swallow a pill when you can <mark>breathe it</mark> straight to the lungs?",
        "chips": ["ROUTE // DRY POWDER INHALER", "CARRIER // CHITOSOMES", "TARGET // PULMONARY HYPERTENSION"],
        "breakthrough": (
            "Oral ambrisentan causes whole-body side effects in pulmonary hypertension. "
            "Our lab engineered <strong>breath-activated chitosomes</strong>—inhalable "
            "lipid-chitosan nanocarriers aimed right at lung tissue."
        ),
        "photo": "pulmonary",
    },
    "PHX-003": {
        "hook_html": "What if a <mark>corn-protein</mark> nanocarrier crossed straight into skin?",
        "chips": ["ROUTE // TRANSDERMAL DELIVERY", "CARRIER // ZEIN-HYBRID INVASOMES", "FOCUS // BIOAVAILABILITY"],
        "breakthrough": (
            "Combining natural corn zein protein with elastic invasomes creates "
            "stable hybrid nanovesicles that slip past the skin barrier—delivering "
            "poorly soluble drugs steadily without oral GI irritation."
        ),
        "photo": "transdermal",
    },
    "PHX-004": {
        "hook_html": "Beyond plaques: where is <mark>Alzheimer's</mark> therapy headed next?",
        "chips": ["TYPE // CLINICAL REVIEW", "FOCUS // ANTI-AMYLOID & NON-AMYLOID", "TARGET // NEUROPROTECTION"],
        "breakthrough": (
            "This joint ACU review compares emerging anti-amyloid antibodies against "
            "non-amyloid disease-modifying pathways—weighing real cognitive gains "
            "against safety risks for next-gen CNS drug delivery."
        ),
        "photo": "nci",
    },
    "PHX-008": {
        "hook_html": "Can a <mark>blood-pressure</mark> drug reach the brain for Alzheimer's?",
        "chips": ["ROUTE // INTRANASAL DELIVERY", "CARRIER // CHITOSAN BILOSOMES", "TARGET // ALZHEIMER'S MODEL"],
        "breakthrough": (
            "Three ACU pharmaceutics researchers engineered mucoadhesive chitosan-coated "
            "bilosomes to ferry olmesartan directly from the nasal cavity to brain tissue—"
            "bypassing the blood-brain barrier preclinically."
        ),
        "photo": "intranasal",
    },
    "PHX-017": {
        "hook_html": "A blood thinner that melts in <mark>seconds</mark> via nanomixed micelles.",
        "chips": ["DOSAGE // FREEZE-DRIED ODT", "CARRIER // NANOMIXED MICELLES", "DRUG // RIVAROXABAN"],
        "breakthrough": (
            "Rivaroxaban suffers from poor water solubility. Three ACU faculty members "
            "loaded it into nanomixed micelles inside orally disintegrating freeze-dried "
            "tablets—boosting dissolution speed and convenience."
        ),
        "photo": "tablets",
    },
    "PHX-018": {
        "hook_html": "Can nebulized <mark>proniosomes</mark> target etoposide to lung tumors?",
        "chips": ["ROUTE // NEBULIZED INHALATION", "CARRIER // PRONIOSOMES", "TARGET // SMALL CELL LUNG CANCER"],
        "breakthrough": (
            "Oral etoposide has erratic absorption and systemic toxicity. Using "
            "Box-Behnken optimization, our ACU team built nebulized proniosomes that "
            "boosted bioavailability and A-549 lung-cancer cell targeting preclinically."
        ),
        "photo": "nebulizer",
    },
    "PHX-031": {
        "hook_html": "How do you guide an antifungal <mark>safely to the colon</mark> intact?",
        "chips": ["ROUTE // COATED COLON CAPSULES", "CARRIER // ZEIN NANOPARTICLES", "DRUG // ITRACONAZOLE"],
        "breakthrough": (
            "Itraconazole struggles with solubility and premature stomach release. "
            "Our ACU team encapsulated itraconazole-loaded zein nanoparticles inside "
            "pH-responsive coated capsules for targeted colonic delivery."
        ),
        "photo": "colon_capsules",
    },
    "PHX-034": {
        "hook_html": "Nanomixed micelles in <mark>coated capsules</mark> for colon targeting.",
        "chips": ["ROUTE // COLON-TARGETED CAPSULES", "CARRIER // NANOMIXED MICELLES", "FOCUS // ANTIFUNGAL & ANTICANCER"],
        "breakthrough": (
            "By packing itraconazole-loaded nanomixed micelles into enteric-coated "
            "capsules, our researchers dramatically improved drug solubility and "
            "localized release in the colon for antifungal and anticancer study."
        ),
        "photo": "hplc",
    },
    "PHX-069": {
        "hook_html": "Can <mark>hyaluosomes</mark> deliver pirfenidone deeper into skin?",
        "chips": ["ROUTE // TOPICAL NANOCARRIER", "CARRIER // HYALUOSOMES", "TARGET // SCLERODERMA CARE"],
        "breakthrough": (
            "Scleroderma thickens and hardens skin, blocking conventional topical drugs. "
            "Our ACU faculty formulated hyaluronic-acid-enriched hyaluosomes to boost "
            "localized pirfenidone penetration and skin delivery."
        ),
        "photo": "topical_gel",
    },
}


def _select_photo_key(title: str, is_joint: bool, author_count: int) -> str:
    t = title.lower()
    if any(k in t for k in ("nebuliz", "proniosome", "small cell lung", "a549")):
        return "nebulizer"
    if any(k in t for k in ("dry powder", "inhal", "pulmonary", "lung", "chitosome")):
        return "pulmonary"
    if any(k in t for k in ("intranasal", "nose-to-brain", "nasal", "bilosome")):
        return "intranasal"
    if any(k in t for k in ("colon", "colonic", "capsule", "enteric", "coated")):
        return "colon_capsules"
    if any(k in t for k in ("hyaluosome", "scleroderma", "ointment", "cream", "topical gel")):
        return "topical_gel"
    if any(k in t for k in ("transdermal", "topical", "skin", "invasome", "zein", "dermal", "ultrasound")):
        return "transdermal"
    if any(k in t for k in ("artificial intelligence", "green", "circular", "sustainable", "eco")):
        return "green_ai"
    if any(k in t for k in ("3d print", "additive manufacturing")):
        return "pharma_3d"
    if any(k in t for k in ("hplc", "uplc", "lc-ms", "chromatograph", "micelle", "assay")):
        return "hplc"
    if any(k in t for k in ("alzheimer", "brain", "neuro", "parkinson", "ocular", "eye", "cell", "cancer")):
        return "nci"
    if any(k in t for k in ("tablet", "oral", "solid dispersion", "raft", "pellet", "orodispersible")):
        return "tablets"
    return "green_ai" if is_joint else "nci"


def _infer_spec_chips(title: str, abstract: str) -> list[str]:
    text = f"{title} {abstract}".lower()

    route = "TARGETED DELIVERY"
    for cues, label in (
        (("intranasal", "nose-to-brain", "nasal"), "INTRANASAL / NOSE-TO-BRAIN"),
        (("inhal", "nebuliz", "pulmonary", "dry powder"), "PULMONARY INHALATION"),
        (("colon", "colonic", "enteric"), "COLON-TARGETED ORAL"),
        (("ocular", "corneal", "ophthalmic", "conjunctivitis"), "OCULAR DELIVERY"),
        (("transdermal", "topical", "skin", "gel"), "TRANSDERMAL / TOPICAL"),
        (("orally disintegrating", "fast melt", "odt", "orodispersible"), "ORODISPERSIBLE TABLET"),
        (("floating", "gastroretentive", "raft"), "GASTRORETENTIVE ORAL"),
        (("vaginal", "intra-vaginal"), "LOCALIZED VAGINAL"),
        (("oral", "tablet", "capsule"), "ORAL FORMULATION"),
    ):
        if any(c in text for c in cues):
            route = label
            break

    carrier = "NANOCARRIER SYSTEM"
    for cues, label in (
        (("hyaluosome",), "HYALUOSOMES"),
        (("chitosome",), "CHITOSOMES"),
        (("bilosome",), "BILOSOMES"),
        (("proniosome",), "PRONIOSOMES"),
        (("niosome",), "NIOSOMES"),
        (("spanlastic",), "SPANLASTICS"),
        (("invasome",), "INVASOMES"),
        (("novasome",), "NOVASOMES"),
        (("leciplex",), "LECIPLEX"),
        (("cubosome",), "CUBOSOMES"),
        (("liposome", "nanoliposome"), "NANOLIPOSOMES"),
        (("micelle",), "NANOMIXED MICELLES"),
        (("zein",), "ZEIN NANOPARTICLES"),
        (("solid dispersion",), "SOLID DISPERSION"),
        (("nanocrystal",), "NANOCRYSTALS"),
        (("nanofiber",), "SMART NANOFIBERS"),
        (("nanodiamond",), "NANODIAMONDS"),
        (("nanoparticle",), "NANOPARTICLES"),
    ):
        if any(c in text for c in cues):
            carrier = label
            break

    target = "BIOAVAILABILITY"
    for cues, label in (
        (("pulmonary arterial hypertension", "pulmonary hypertension"), "PULMONARY HYPERTENSION"),
        (("small cell lung cancer", "lung cancer", "a549", "a-549"), "LUNG CANCER MODEL"),
        (("scleroderma",), "SCLERODERMA CARE"),
        (("alzheimer",), "ALZHEIMER'S MODEL"),
        (("parkinson",), "PARKINSON'S MODEL"),
        (("schizophren",), "NEUROPROTECTION"),
        (("fungal", "antifungal", "candida", "keratitis"), "ANTIFUNGAL THERAPY"),
        (("cancer", "tumor", "anticancer", "oncology", "carcinoma"), "ONCOLOGY DELIVERY"),
        (("conjunctivitis", "glaucoma", "ocular"), "OCULAR THERAPY"),
        (("diabetes", "glimepiride", "metformin"), "METABOLIC CARE"),
        (("lung injury", "asthma"), "RESPIRATORY CARE"),
    ):
        if any(c in text for c in cues):
            target = label
            break

    return [f"ROUTE // {route}", f"CARRIER // {carrier}", f"TARGET // {target}"]


def _build_dynamic_hook_html(title: str) -> str:
    clean = re.sub(r"\s+", " ", title).strip().rstrip(".")
    primary = re.split(r"[:;]", clean)[0].strip()
    if len(primary) < 28:
        primary = clean
    words = primary.split()
    if len(words) > 12:
        primary = " ".join(words[:11]).rstrip(",;:-") + "…"

    escaped = html.escape(primary)
    highlight_terms = [
        "hyaluosomes",
        "chitosomes",
        "bilosomes",
        "proniosomes",
        "nanoliposomes",
        "nanomixed micelles",
        "nanoparticles",
        "spanlastics",
        "invasomes",
        "leciplex",
        "cubosomes",
        "nanocrystals",
        "solid dispersion",
        "colon-targeted",
        "colon-targeting",
        "intranasal",
        "transdermal",
        "inhalable",
        "Alzheimer",
        "Parkinson",
        "Lung Cancer",
        "bioavailability",
    ]
    for term in highlight_terms:
        pat = re.compile(rf"(\b{re.escape(term)}\b)", re.IGNORECASE)
        if pat.search(escaped):
            return pat.sub(r"<mark>\1</mark>", escaped, count=1)
    return escaped


def _extract_breakthrough_summary(title: str, abstract: str, max_chars: int = 215) -> str:
    if abstract:
        sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z])", abstract.strip()) if len(s.strip()) >= 30]
        chosen = ""
        for s in sents:
            if any(k in s.lower() for k in ("demonstrated", "achieved", "enhanced", "improved", "showed", "developed", "engineered", "formulated", "revealed")):
                chosen = s
                break
        if not chosen and sents:
            chosen = sents[0]
        if chosen:
            if len(chosen) > max_chars:
                chosen = chosen[: max_chars - 1].rsplit(" ", 1)[0].rstrip(",;:") + "…"
            return html.escape(chosen)
    return html.escape(
        "Verified peer-reviewed research from the Department of Pharmaceutics & Pharmaceutical "
        "Technology advancing targeted drug delivery and formulation engineering."
    )


def _headline_font_size(plain_hook: str) -> int:
    n = len(plain_hook)
    if n > 78:
        return 52
    if n > 64:
        return 58
    if n > 50:
        return 64
    return 70


APPROVED_P2_T1_TEMPLATE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>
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
    background: #F6F3EC;
    color: #111614;
    font-family: 'Plus Jakarta Sans', sans-serif;
    padding: 28px 32px 24px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .grain::after {
    content: "";
    position: absolute;
    inset: 0;
    pointer-events: none;
    opacity: 0.028;
    background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
    z-index: 50;
  }
  .top-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }
  .series-tag {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    background: #0B3D2E;
    color: #FFFFFF;
    font-family: 'JetBrains Mono', monospace;
    font-size: 13.5px;
    font-weight: 700;
    padding: 8px 16px;
    border-radius: 999px;
    letter-spacing: 0.07em;
  }
  .series-tag .dot { width: 9px; height: 9px; border-radius: 50%; background: #C8F542; flex-shrink: 0; }
  .q-pill {
    font-family: 'JetBrains Mono', monospace;
    font-size: 14px;
    font-weight: 700;
    color: #0B3D2E;
    background: #C8F542;
    padding: 8px 16px;
    border-radius: 999px;
    white-space: nowrap;
  }
  .hero-header {
    margin-top: 16px;
  }
  .big-q {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: {{ hook_size }}px;
    font-weight: 800;
    line-height: 1.01;
    letter-spacing: -0.032em;
    color: #111614;
  }
  .big-q mark {
    background: #C8F542;
    color: #0B3D2E;
    padding: 1px 10px;
    border-radius: 7px;
    -webkit-box-decoration-break: clone;
    box-decoration-break: clone;
  }
  .micro-specs {
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
    margin-top: 14px;
  }
  .micro-chip {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12.5px;
    font-weight: 700;
    color: #0B3D2E;
    background: #E2F1E9;
    border: 1.5px solid rgba(11, 61, 46, 0.28);
    padding: 7px 13px;
    border-radius: 7px;
    letter-spacing: 0.02em;
  }
  .main-stage {
    margin-top: 18px;
    flex: 1;
    min-height: 0;
    display: grid;
    grid-template-columns: 1.12fr 0.88fr;
    gap: 20px;
    align-items: stretch;
  }
  .left-stack {
    display: flex;
    flex-direction: column;
    gap: 16px;
    min-height: 0;
  }
  .what-solved {
    flex: 1;
    min-height: 0;
    background: #FFFFFF;
    border-left: 6px solid #0B3D2E;
    border-radius: 0 16px 16px 0;
    padding: {{ breakthrough_pad }};
    box-shadow: 0 8px 24px rgba(11, 61, 46, 0.07);
    display: flex;
    flex-direction: column;
    justify-content: center;
  }
  .what-solved .k {
    font-family: 'JetBrains Mono', monospace;
    font-size: 13.5px;
    font-weight: 700;
    color: #0B3D2E;
    letter-spacing: 0.11em;
    text-transform: uppercase;
  }
  .what-solved p {
    margin-top: 12px;
    font-size: {{ breakthrough_font }}px;
    line-height: 1.35;
    color: #15221E;
    font-weight: 700;
  }
  .author-card {
    background: #0B3D2E;
    color: #FFFFFF;
    border-radius: 16px;
    padding: {{ author_card_pad }};
    flex-shrink: 0;
    box-shadow: 0 10px 26px rgba(11, 61, 46, 0.16);
  }
  .author-card .ey {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11.5px;
    font-weight: 700;
    color: #C8F542;
    letter-spacing: 0.11em;
    text-transform: uppercase;
    margin-bottom: {{ author_ey_mb }}px;
  }
  .author-list {
    display: flex;
    flex-direction: column;
    gap: {{ author_gap }}px;
  }
  .author-row {
    display: flex;
    align-items: center;
    gap: 15px;
  }
  .avatar-box {
    width: {{ avatar_px }}px;
    height: {{ avatar_px }}px;
    border-radius: 14px;
    background: radial-gradient(circle at 50% 35%, #F2F8F4 0%, #C8DFD3 100%);
    border: 2.5px solid #C8F542;
    overflow: hidden;
    flex-shrink: 0;
    display: flex;
    align-items: flex-end;
    justify-content: center;
  }
  .avatar-box img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center 14%;
    display: block;
    mix-blend-mode: normal !important;
  }
  .avatar-box.monogram {
    background: linear-gradient(135deg, #155943 0%, #07261D 100%);
    border-color: #C59B43;
    align-items: center;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: {{ monogram_font }}px;
    font-weight: 800;
    color: #DFC077;
    letter-spacing: -0.02em;
  }
  .au-meta {
    min-width: 0;
  }
  .au-name {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: {{ author_font_size }}px;
    font-weight: 800;
    line-height: 1.15;
    color: #FFFFFF;
  }
  .au-role {
    margin-top: 3px;
    font-size: {{ role_font_size }}px;
    color: rgba(246, 243, 236, 0.78);
    font-weight: 500;
    line-height: 1.25;
  }
  .photo-stage {
    border-radius: 16px;
    overflow: hidden;
    border: 2px solid rgba(11, 61, 46, 0.22);
    background: #E2DFD7;
    position: relative;
    min-height: 0;
  }
  .photo-stage img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center 22%;
    display: block;
  }
  .journal-dock {
    position: absolute;
    left: 0;
    right: 0;
    bottom: 0;
    background: linear-gradient(180deg, rgba(7, 38, 29, 0.0) 0%, rgba(7, 38, 29, 0.86) 34%, rgba(7, 38, 29, 0.96) 100%);
    padding: 36px 20px 18px;
    color: #FFFFFF;
  }
  .journal-dock .jk {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    font-weight: 700;
    color: #C8F542;
    letter-spacing: 0.12em;
    text-transform: uppercase;
  }
  .journal-dock .jv {
    margin-top: 4px;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 17.5px;
    font-weight: 700;
    line-height: 1.25;
    color: #FFFFFF;
  }
  .foot {
    margin-top: 16px;
    padding-top: 12px;
    border-top: 1.5px solid rgba(17, 22, 20, 0.16);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
  }
  .brand-mini {
    display: inline-flex;
    align-items: center;
    gap: 10px;
  }
  .brand-mini img.emb {
    width: 44px;
    height: 44px;
    object-fit: contain;
    border-radius: 50%;
    mix-blend-mode: normal;
  }
  .brand-name {
    font-weight: 800;
    font-size: 16px;
    color: #0B3D2E;
    line-height: 1.15;
  }
  .cta-note {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11.5px;
    font-weight: 700;
    color: #4E5F59;
    margin-top: 2px;
  }
  .inst-lockup {
    display: inline-flex;
    align-items: center;
    gap: 12px;
    flex-shrink: 0;
  }
  .inst-lockup img.uni-logo {
    height: 38px;
    width: auto;
    object-fit: contain;
    display: block;
    mix-blend-mode: normal !important;
  }
  .inst-lockup img.fac-seal {
    width: 42px;
    height: 42px;
    object-fit: contain;
    display: block;
    mix-blend-mode: normal !important;
  }
  .inst-div {
    width: 1px;
    height: 30px;
    background: rgba(11, 61, 46, 0.25);
    flex-shrink: 0;
  }
</style></head>
<body>
<div class="canvas grain">
  <div class="top-bar">
    <span class="series-tag"><span class="dot"></span>{{ series_label }}</span>
    <span class="q-pill">{{ metrics_pill }}</span>
  </div>

  <div class="hero-header">
    <h1 class="big-q">{{ hook_html | safe }}</h1>
    <div class="micro-specs">
      {% for chip in chips %}
      <span class="micro-chip">{{ chip }}</span>
      {% endfor %}
    </div>
  </div>

  <div class="main-stage">
    <div class="left-stack">
      <div class="what-solved">
        <div class="k">THE ACU BREAKTHROUGH</div>
        <p>{{ breakthrough_html | safe }}</p>
      </div>

      <div class="author-card">
        <div class="ey">{{ author_eyebrow }}</div>
        <div class="author-list">
          {% for au in acu_authors %}
          <div class="author-row">
            {% if au.photo_uri %}
            <div class="avatar-box"><img src="{{ au.photo_uri }}" alt="{{ au.titled_name }}"></div>
            {% else %}
            <div class="avatar-box monogram">{{ au.initials }}</div>
            {% endif %}
            <div class="au-meta">
              <div class="au-name">{{ au.titled_name }}</div>
              {% if show_roles %}
              <div class="au-role">{{ au.role }}</div>
              {% endif %}
            </div>
          </div>
          {% endfor %}
        </div>
      </div>
    </div>

    <div class="photo-stage">
      <img src="{{ photo_uri }}" alt="ACU Pharmaceutics Research">
      <div class="journal-dock">
        <div class="jk">PUBLISHED IN // {{ year }}</div>
        <div class="jv">{{ journal_short }}</div>
      </div>
    </div>
  </div>

  <div class="foot">
    <div class="brand-mini">
      <img class="emb" src="{{ media.logo_emblem }}" alt="ACU PharmaceutX Hub">
      <div>
        <div class="brand-name">ACU PharmaceutX Hub</div>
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
</body></html>"""


def _shorten_journal(journal: str) -> str:
    j = journal.strip()
    if len(j) <= 46:
        return j
    j = j.replace("International Journal of ", "Int. J. ")
    j = j.replace("Journal of ", "J. ")
    j = j.replace("Pharmaceutical ", "Pharm. ")
    if len(j) > 48:
        j = j[:46].rsplit(" ", 1)[0] + "…"
    return j


def build_card_context(
    row: dict[str, Any],
    enriched: dict[str, Any],
    media: dict[str, str],
    font_css: str,
) -> dict[str, Any]:
    post_id = str(row["Post_ID"]).strip()
    title = str(row["Title"]).strip()
    abstract = str(enriched.get("abstract", "")).strip()
    journal = str(row.get("Journal") or enriched.get("journal") or "Peer-Reviewed Journal").strip()
    year = str(row.get("Year") or enriched.get("year") or "2026").strip()
    impact_factor = str(row.get("IF", "")).strip()
    quartile = str(row.get("Quartile", "")).strip()

    acu_authors = parse_researchers_and_degrees(row.get("Researchers", ""), row.get("Degrees", ""))
    for au in acu_authors:
        au["photo_uri"] = load_faculty_photo_uri(au.get("photo", ""))

    author_count = len(acu_authors)
    is_joint = author_count >= 2 or str(row.get("Joint_Paper", "")).strip().lower() == "yes"

    # Adaptive bold full-bleed typography & portrait sizing by author count (zero dead space!)
    if author_count >= 3:
        series_label = f"PATHWAY 02 · RESEARCH SPOTLIGHT • JOINT ({author_count}) • {post_id}"
        author_eyebrow = f"ACU DEPARTMENT TEAM ({author_count} AUTHORS)"
        avatar_px = 76
        monogram_font = 25
        author_font_size = 19.5
        role_font_size = 12
        show_roles = False
        author_card_pad = "16px 18px"
        author_ey_mb = 10
        author_gap = 10
        breakthrough_font = 22.5
        breakthrough_pad = "20px 24px"
    elif author_count == 2:
        series_label = f"PATHWAY 02 · RESEARCH SPOTLIGHT • JOINT • {post_id}"
        author_eyebrow = "ACU RESEARCHERS (JOINT STUDY)"
        avatar_px = 94
        monogram_font = 30
        author_font_size = 22.5
        role_font_size = 14
        show_roles = True
        author_card_pad = "18px 20px"
        author_ey_mb = 12
        author_gap = 12
        breakthrough_font = 24
        breakthrough_pad = "22px 26px"
    else:
        series_label = f"PATHWAY 02 · RESEARCH SPOTLIGHT • {post_id}"
        author_eyebrow = "ACU RESEARCHER"
        avatar_px = 132
        monogram_font = 40
        author_font_size = 27
        role_font_size = 15.5
        show_roles = True
        author_card_pad = "22px 24px"
        author_ey_mb = 12
        author_gap = 12
        breakthrough_font = 26
        breakthrough_pad = "26px 28px"

    metric_parts: list[str] = []
    if quartile and quartile.lower() != "unranked":
        metric_parts.append(quartile)
    if impact_factor:
        metric_parts.append(f"IF {impact_factor}")
    if year:
        metric_parts.append(year)
    metrics_pill = " • ".join(metric_parts) if metric_parts else "PEER-REVIEWED"

    curated = CURATED_PAPER_CARDS.get(post_id)
    if curated:
        hook_html = curated["hook_html"]
        chips = curated["chips"]
        breakthrough_html = curated["breakthrough"]
        photo_key = curated["photo"]
    else:
        hook_html = _build_dynamic_hook_html(title)
        chips = _infer_spec_chips(title, abstract)
        breakthrough_html = _extract_breakthrough_summary(title, abstract)
        photo_key = _select_photo_key(title, is_joint, author_count)

    plain_hook = re.sub(r"<[^>]+>", "", hook_html)
    hook_size = _headline_font_size(plain_hook)
    photo_uri = media.get(photo_key) or media.get("nci") or media.get("tablets") or ""

    return {
        "font_css": font_css,
        "media": media,
        "series_label": series_label,
        "metrics_pill": metrics_pill,
        "hook_html": hook_html,
        "hook_size": hook_size,
        "chips": chips,
        "breakthrough_html": breakthrough_html,
        "breakthrough_font": breakthrough_font,
        "breakthrough_pad": breakthrough_pad,
        "photo_uri": photo_uri,
        "author_eyebrow": author_eyebrow,
        "acu_authors": acu_authors,
        "avatar_px": avatar_px,
        "monogram_font": monogram_font,
        "author_font_size": author_font_size,
        "role_font_size": role_font_size,
        "show_roles": show_roles,
        "author_card_pad": author_card_pad,
        "author_ey_mb": author_ey_mb,
        "author_gap": author_gap,
        "journal_short": _shorten_journal(journal),
        "year": year,
    }


def render_cards(
    ids: list[str] | None = None,
    limit: int | None = None,
    force: bool = False,
) -> int:
    ensure_dirs()
    df = load_queue()
    enriched_cache: dict[str, Any] = {}
    if ENRICHED_PAPERS_PATH.exists():
        enriched_cache = json.loads(ENRICHED_PAPERS_PATH.read_text(encoding="utf-8"))

    font_css = load_font_face_css()
    media = load_all_media_uris()
    env = Environment(autoescape=True)
    tmpl = env.from_string(APPROVED_P2_T1_TEMPLATE)

    if ids:
        target_ids = {i.strip().upper() for i in ids}
        indices = [idx for idx, r in df.iterrows() if str(r["Post_ID"]).strip().upper() in target_ids]
    else:
        indices = list(df.index)
        if limit is not None:
            indices = indices[:limit]

    from PIL import Image, ImageCms, ImageFilter
    srgb_icc = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()

    rendered = 0
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(device_scale_factor=2)
        try:
            for idx in indices:
                row = df.loc[idx].to_dict()
                post_id = str(row["Post_ID"]).strip()
                out_path = IMAGES_DIR / f"{post_id}_facebook.png"
                if out_path.exists() and not force:
                    rel = out_path.relative_to(ROOT_DIR).as_posix()
                    df.at[idx, "Image_Path"] = rel
                    logger.info("Skipping %s (already exists; use --force to re-render).", post_id)
                    continue

                ctx = build_card_context(row, enriched_cache.get(post_id, {}), media, font_css)
                rendered_html = tmpl.render(**ctx)

                raw_2x = IMAGES_DIR / f"_tmp_2x_{post_id}.png"
                page = context.new_page()
                page.set_viewport_size({"width": FB_WIDTH, "height": FB_HEIGHT})
                try:
                    page.set_content(rendered_html, wait_until="load")
                    page.evaluate("() => document.fonts.ready")
                    page.screenshot(path=str(raw_2x), type="png")
                finally:
                    page.close()

                im = Image.open(raw_2x).convert("RGB").resize((2048, 2048), Image.Resampling.LANCZOS)
                im = im.filter(ImageFilter.UnsharpMask(radius=0.8, percent=35, threshold=2))
                im.save(out_path, format="PNG", optimize=True, icc_profile=srgb_icc)
                out_jpg = IMAGES_DIR / f"{post_id}_facebook_hd.jpg"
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

                rel = out_path.relative_to(ROOT_DIR).as_posix()
                df.at[idx, "Image_Path"] = rel
                rendered += 1
                portraits_n = sum(1 for a in ctx["acu_authors"] if a.get("photo_uri"))
                logger.info(
                    "Rendered %s (Full-Bleed P2_T1 | %d ACU author(s), %d portrait(s)) -> %s",
                    post_id,
                    len(ctx["acu_authors"]),
                    portraits_n,
                    rel,
                )
        finally:
            context.close()
            browser.close()

    save_queue(df)
    logger.info("Visual generation complete. Rendered %d card(s) to %s.", rendered, IMAGES_DIR)
    return rendered


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Render full-bleed 1080x1080 Facebook cards with official ACU faculty portraits."
    )
    parser.add_argument("--ids", nargs="*", help="Specific Post_IDs to render (e.g. PHX-001 PHX-008).")
    parser.add_argument("--limit", type=int, default=None, help="Limit number of rows from top of queue.")
    parser.add_argument("--force", action="store_true", help="Re-render even if PNG already exists.")
    args = parser.parse_args()
    render_cards(ids=args.ids, limit=args.limit, force=args.force)


if __name__ == "__main__":
    main()
