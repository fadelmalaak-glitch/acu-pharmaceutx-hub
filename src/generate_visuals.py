"""Generate agency-grade Facebook 1080x1080 PNG cards using the approved ACU PharmaceutX Hub brand system.

Platform: Facebook ONLY (https://www.facebook.com/acu.pharmaceutx.hub.2026/)
Approved Master Brand System (Agency Picks Locked):
  - Pathway 1 (Future Frontiers):          P1_T1 Swiss Tech Editorial
  - Pathway 2 (Research & Paper Queue):    P2_T1 Vox Science Explainer Hook (Default for all 68 ACU papers)
  - Pathway 3 (Learning 101 & Hardware):   P3_T1 Study Cheat-Sheet + P3_T3 Braun Instrument Spec
  - Pathway 4 (Student Corner & Quizzes):  P4_T1 Bold Bento Quiz Show
  - Pathway 5 (Career & Workshops):        P5_T1 Saveable Playbook + P5_T2 Campus Masterclass Poster
  - Pathway 6 (Department & Magazine):     P6_T1 Iconic Newsstand Cover + P6_T2 Warm Campus Photo-Journal

Institutional Co-Branding:
  Every card integrates the official transparent Ahram Canadian University logo,
  Faculty of Pharmacy circular seal, and ACU PharmaceutX Hub emblem.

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

from brand_tokens import load_all_media_uris, load_font_face_css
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
# (Every claim strictly verified from each paper's OpenAlex/Crossref/PubMed abstract.)
CURATED_PAPER_CARDS: dict[str, dict[str, Any]] = {
    "PHX-001": {
        "hook_html": "Can AI help design <mark>plastic-free,</mark> circular nanomedicines?",
        "chips": ["APPROACH // AI + GREEN NANOTECH", "CARRIER // BIODEGRADABLE", "FOCUS // SUSTAINABLE PHARMA"],
        "breakthrough": (
            "Conventional nanocarriers rely on synthetic polymers and heavy solvents. "
            "Our faculty review maps how AI formulation tools and circular, biodegradable "
            "materials can cut lab waste while boosting drug targeting."
        ),
        "photo": "students",
    },
    "PHX-002": {
        "hook_html": "Why swallow a pill when you can <mark>breathe it</mark> straight to the lungs?",
        "chips": ["ROUTE // DRY POWDER INHALER", "CARRIER // CHITOSOMES", "TARGET // PULMONARY HYPERTENSION"],
        "breakthrough": (
            "Oral ambrisentan causes whole-body side effects in pulmonary hypertension. "
            "Our lab engineered <strong>breath-activated chitosomes</strong>—inhalable "
            "lipid-chitosan nanocarriers aimed right at lung tissue."
        ),
        "photo": "nci",
    },
    "PHX-003": {
        "hook_html": "What if a <mark>corn-protein</mark> nanocarrier could cross straight into the skin?",
        "chips": ["ROUTE // TRANSDERMAL DELIVERY", "CARRIER // ZEIN-HYBRID INVASOMES", "FOCUS // BIOAVAILABILITY"],
        "breakthrough": (
            "Combining natural corn zein protein with elastic invasomes creates "
            "stable hybrid nanovesicles that slip past the skin barrier—delivering "
            "poorly soluble drugs steadily without oral GI irritation."
        ),
        "photo": "tablets",
    },
    "PHX-004": {
        "hook_html": "Beyond plaques: where is <mark>Alzheimer's</mark> neuropharmacology headed next?",
        "chips": ["TYPE // CLINICAL & MECHANISTIC REVIEW", "FOCUS // ANTI-AMYLOID & NON-AMYLOID", "TARGET // NEUROPROTECTION"],
        "breakthrough": (
            "This joint ACU review compares emerging anti-amyloid antibodies against "
            "non-amyloid disease-modifying pathways—weighing real cognitive gains "
            "against safety risks to guide next-generation CNS drug delivery."
        ),
        "photo": "nci",
    },
    "PHX-008": {
        "hook_html": "Can a <mark>blood-pressure</mark> drug be repurposed nose-to-brain for Alzheimer's?",
        "chips": ["ROUTE // INTRANASAL DELIVERY", "CARRIER // CHITOSAN BILOSOMES", "TARGET // ALZHEIMER'S MODEL"],
        "breakthrough": (
            "Three ACU pharmaceutics researchers engineered mucoadhesive chitosan-coated "
            "bilosomes to ferry olmesartan directly from the nasal cavity to brain tissue—"
            "bypassing the blood-brain barrier in preclinical Alzheimer's models."
        ),
        "photo": "students",
    },
    "PHX-017": {
        "hook_html": "A blood thinner that <mark>melts in seconds</mark>—powered by nanomixed micelles.",
        "chips": ["DOSAGE // FREEZE-DRIED ODT", "CARRIER // NANOMIXED MICELLES", "DRUG // RIVAROXABAN"],
        "breakthrough": (
            "Rivaroxaban suffers from poor water solubility. Three ACU faculty members "
            "loaded it into nanomixed micelles inside orally disintegrating freeze-dried "
            "tablets—boosting dissolution speed and patient convenience."
        ),
        "photo": "tablets",
    },
    "PHX-018": {
        "hook_html": "Can nebulized <mark>proniosomes</mark> deliver etoposide straight to lung tumors?",
        "chips": ["ROUTE // NEBULIZED INHALATION", "CARRIER // PRONIOSOMES", "TARGET // SMALL CELL LUNG CANCER"],
        "breakthrough": (
            "Oral etoposide has erratic absorption and harsh systemic toxicity. Using "
            "Box-Behnken optimization, our ACU team built nebulized proniosomes that "
            "boosted bioavailability and A-549 lung-cancer cell targeting preclinically."
        ),
        "photo": "tablets",
    },
    "PHX-031": {
        "hook_html": "How do you guide an antifungal drug <mark>safely to the colon</mark> intact?",
        "chips": ["ROUTE // COATED COLON CAPSULES", "CARRIER // ZEIN NANOPARTICLES", "DRUG // ITRACONAZOLE"],
        "breakthrough": (
            "Itraconazole struggles with solubility and premature stomach release. "
            "Our ACU team encapsulated itraconazole-loaded zein nanoparticles inside "
            "pH-responsive coated capsules for targeted colonic antifungal delivery."
        ),
        "photo": "tablets",
    },
    "PHX-034": {
        "hook_html": "Nanomixed micelles in <mark>coated capsules</mark> for dual colon-targeted therapy.",
        "chips": ["ROUTE // COLON-TARGETED CAPSULES", "CARRIER // NANOMIXED MICELLES", "FOCUS // ANTIFUNGAL & ANTICANCER"],
        "breakthrough": (
            "By packing itraconazole-loaded nanomixed micelles into enteric-coated "
            "capsules, our researchers dramatically improved drug solubility and "
            "localized release in the colon for antifungal and potential anticancer action."
        ),
        "photo": "hplc",
    },
    "PHX-069": {
        "hook_html": "Can <mark>hyaluosomes</mark> deliver pirfenidone deeper into fibrotic skin?",
        "chips": ["ROUTE // TOPICAL NANOCARRIER", "CARRIER // HYALUOSOMES", "TARGET // SCLERODERMA CARE"],
        "breakthrough": (
            "Scleroderma thickens and hardens skin, blocking conventional topical drugs. "
            "Our ACU faculty formulated hyaluronic-acid-enriched hyaluosomes to boost "
            "localized pirfenidone penetration and skin delivery."
        ),
        "photo": "students",
    },
}


def _select_photo_key(title: str, is_joint: bool, author_count: int) -> str:
    t = title.lower()
    if any(k in t for k in ("hplc", "uplc", "lc-ms", "chromatograph", "micelle", "assay")):
        return "hplc"
    if author_count >= 3 or any(k in t for k in ("artificial intelligence", "green", "circular", "team", "students")):
        return "students"
    if any(k in t for k in ("inhal", "pulmonary", "alzheimer", "brain", "neuro", "parkinson", "ocular", "eye", "cell")):
        return "nci"
    if any(k in t for k in ("tablet", "capsule", "oral", "proniosome", "solid dispersion", "colon", "raft", "pellet")):
        return "tablets"
    return "students" if is_joint else "nci"


def _infer_spec_chips(title: str, abstract: str) -> list[str]:
    text = f"{title} {abstract}".lower()

    # 1. Route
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

    # 2. Carrier
    carrier = "NANOCARRIER SYSTEM"
    for cues, label in (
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

    # 3. Target
    target = "BIOAVAILABILITY"
    for cues, label in (
        (("pulmonary arterial hypertension", "pulmonary hypertension"), "PULMONARY HYPERTENSION"),
        (("small cell lung cancer", "lung cancer", "a549", "a-549"), "LUNG CANCER MODEL"),
        (("alzheimer",), "ALZHEIMER'S MODEL"),
        (("parkinson",), "PARKINSON'S MODEL"),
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
    """Turn a dense academic paper title into a crisp, readable Gen-Z editorial headline."""
    clean = re.sub(r"\s+", " ", title).strip().rstrip(".")
    # Take the core concept before colon/semicolon if reasonably long
    primary = re.split(r"[:;]", clean)[0].strip()
    if len(primary) < 28:
        primary = clean
    words = primary.split()
    if len(words) > 13:
        primary = " ".join(words[:12]).rstrip(",;:-") + "…"

    escaped = html.escape(primary)
    # Highlight one high-impact pharmaceutical keyword in acid lime
    highlight_terms = [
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
        # Prefer conclusion/result sentences if present, else first crisp sentence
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
    if n > 82:
        return 42
    if n > 66:
        return 48
    if n > 52:
        return 54
    return 60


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
    background: #F7F5EF;
    color: #111614;
    font-family: 'Plus Jakarta Sans', sans-serif;
    padding: 40px 44px 30px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .grain::after {
    content: "";
    position: absolute;
    inset: 0;
    pointer-events: none;
    opacity: 0.03;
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
    font-size: 12.5px;
    font-weight: 700;
    padding: 8px 15px;
    border-radius: 999px;
    letter-spacing: 0.07em;
  }
  .series-tag .dot { width: 8px; height: 8px; border-radius: 50%; background: #C8F542; flex-shrink: 0; }
  .q-pill {
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    font-weight: 700;
    color: #0B3D2E;
    background: #C8F542;
    padding: 7px 14px;
    border-radius: 999px;
    white-space: nowrap;
  }
  .hero-split {
    margin-top: 24px;
    display: grid;
    grid-template-columns: 1.12fr 0.88fr;
    gap: 28px;
    align-items: stretch;
    flex: 1;
    min-height: 0;
  }
  .copy-col {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 18px;
    min-height: 0;
  }
  .big-q {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: {{ hook_size }}px;
    font-weight: 800;
    line-height: 1.03;
    letter-spacing: -0.032em;
    color: #111614;
  }
  .big-q mark {
    background: #C8F542;
    color: #0B3D2E;
    padding: 1px 8px;
    border-radius: 6px;
    -webkit-box-decoration-break: clone;
    box-decoration-break: clone;
  }
  .micro-specs {
    display: flex;
    gap: 9px;
    flex-wrap: wrap;
    margin-top: 22px;
  }
  .micro-chip {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11.5px;
    font-weight: 700;
    color: #0B3D2E;
    background: #E5F2EB;
    border: 1px solid rgba(11, 61, 46, 0.25);
    padding: 6px 11px;
    border-radius: 6px;
  }
  .what-solved {
    background: #FFFFFF;
    border-left: 5px solid #0B3D2E;
    border-radius: 0 12px 12px 0;
    padding: 19px 21px;
    box-shadow: 0 6px 20px rgba(11, 61, 46, 0.06);
  }
  .what-solved .k {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11.5px;
    font-weight: 700;
    color: #0B3D2E;
    letter-spacing: 0.1em;
    text-transform: uppercase;
  }
  .what-solved p {
    margin-top: 7px;
    font-size: 16.5px;
    line-height: 1.46;
    color: #21302B;
    font-weight: 500;
  }
  .photo-col {
    display: flex;
    flex-direction: column;
    gap: 14px;
    min-height: 0;
  }
  .doc-photo {
    flex: 1;
    min-height: 0;
    border-radius: 16px;
    overflow: hidden;
    border: 1.5px solid rgba(11, 61, 46, 0.2);
    background: #E6E3DC;
  }
  .doc-photo img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center 22%;
    display: block;
  }
  .author-badge {
    background: #0B3D2E;
    color: #FFFFFF;
    border-radius: 14px;
    padding: 17px 19px;
    flex-shrink: 0;
  }
  .author-badge .ey {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    color: #C8F542;
    letter-spacing: 0.1em;
    text-transform: uppercase;
  }
  .author-badge .nm-list {
    margin-top: 6px;
    display: flex;
    flex-direction: column;
    gap: 3px;
  }
  .author-badge .nm {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: {{ author_font_size }}px;
    font-weight: 700;
    line-height: 1.22;
    color: #FFFFFF;
  }
  .author-badge .jn {
    margin-top: 7px;
    padding-top: 7px;
    border-top: 1px solid rgba(255, 255, 255, 0.18);
    font-size: 13px;
    color: rgba(255, 255, 255, 0.84);
    line-height: 1.3;
  }
  .foot {
    margin-top: 20px;
    padding-top: 14px;
    border-top: 1px solid rgba(17, 22, 20, 0.16);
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
    width: 34px;
    height: 34px;
    object-fit: contain;
    mix-blend-mode: multiply;
  }
  .brand-name {
    font-weight: 800;
    font-size: 15px;
    color: #0B3D2E;
    line-height: 1.15;
  }
  .cta-note {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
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
</style></head>
<body>
<div class="canvas grain">
  <div class="top-bar">
    <span class="series-tag"><span class="dot"></span>{{ series_label }}</span>
    <span class="q-pill">{{ metrics_pill }}</span>
  </div>

  <div class="hero-split">
    <div class="copy-col">
      <div>
        <h1 class="big-q">{{ hook_html | safe }}</h1>
        <div class="micro-specs">
          {% for chip in chips %}
          <span class="micro-chip">{{ chip }}</span>
          {% endfor %}
        </div>
      </div>
      <div class="what-solved">
        <div class="k">THE ACU BREAKTHROUGH</div>
        <p>{{ breakthrough_html | safe }}</p>
      </div>
    </div>

    <div class="photo-col">
      <div class="doc-photo"><img src="{{ photo_uri }}" alt="ACU Pharmaceutics Research"></div>
      <div class="author-badge">
        <div class="ey">{{ author_eyebrow }}</div>
        <div class="nm-list">
          {% for au in acu_authors %}
          <div class="nm">{{ au.titled_name }}</div>
          {% endfor %}
        </div>
        <div class="jn">{{ journal_short }} ({{ year }})</div>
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
    if len(j) <= 44:
        return j
    j = j.replace("International Journal of ", "Int. J. ")
    j = j.replace("Journal of ", "J. ")
    j = j.replace("Pharmaceutical ", "Pharm. ")
    if len(j) > 46:
        j = j[:44].rsplit(" ", 1)[0] + "…"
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
    author_count = len(acu_authors)
    is_joint = author_count >= 2 or str(row.get("Joint_Paper", "")).strip().lower() == "yes"

    # Series pill
    if author_count >= 3:
        series_label = f"JOINT ACU RESEARCH ({author_count} AUTHORS) • {post_id}"
        author_eyebrow = f"ACU DEPARTMENT TEAM ({author_count} AUTHORS)"
        author_font_size = 16
    elif author_count == 2:
        series_label = f"JOINT ACU RESEARCH • {post_id}"
        author_eyebrow = "ACU RESEARCHERS (JOINT STUDY)"
        author_font_size = 18
    else:
        series_label = f"FROM OUR LABS • {post_id}"
        author_eyebrow = "ACU RESEARCHER"
        author_font_size = 20

    # Metrics pill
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
        "photo_uri": photo_uri,
        "author_eyebrow": author_eyebrow,
        "acu_authors": acu_authors,
        "author_font_size": author_font_size,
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

    rendered = 0
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(device_scale_factor=1)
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

                page = context.new_page()
                page.set_viewport_size({"width": FB_WIDTH, "height": FB_HEIGHT})
                try:
                    page.set_content(rendered_html, wait_until="load")
                    page.evaluate("() => document.fonts.ready")
                    page.screenshot(path=str(out_path), type="png")
                finally:
                    page.close()

                rel = out_path.relative_to(ROOT_DIR).as_posix()
                df.at[idx, "Image_Path"] = rel
                rendered += 1
                logger.info(
                    "Rendered %s (P2_T1 Approved Agency Theme | %d ACU author(s)) -> %s",
                    post_id,
                    len(ctx["acu_authors"]),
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
        description="Render 1080x1080 Facebook cards using the approved ACU PharmaceutX Hub agency design system."
    )
    parser.add_argument("--ids", nargs="*", help="Specific Post_IDs to render (e.g. PHX-001 PHX-008).")
    parser.add_argument("--limit", type=int, default=None, help="Limit number of rows from top of queue.")
    parser.add_argument("--force", action="store_true", help="Re-render even if PNG already exists.")
    args = parser.parse_args()
    render_cards(ids=args.ids, limit=args.limit, force=args.force)


if __name__ == "__main__":
    main()
