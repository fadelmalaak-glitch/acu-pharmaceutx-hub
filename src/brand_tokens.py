"""Master Brand Identity System, Local Agency Font Loader & 6-Pathway Specifications.

ACU PharmaceutX Hub — Department of Pharmaceutics & Pharmaceutical Technology,
Faculty of Pharmacy, Ahram Canadian University (ACU).
Official Facebook Page: https://www.facebook.com/acu.pharmaceutx.hub.2026/
"""

from __future__ import annotations

import base64
import io
from pathlib import Path
from typing import Any

from PIL import Image

from config import (
    BRAND_ACU_CREST_PATH,
    BRAND_ACU_UNI_FULL_PATH,
    BRAND_ACU_UNI_WHITE_PATH,
    BRAND_BANNER_PATH,
    BRAND_DIR,
    BRAND_FACULTY_SEAL_PATH,
    BRAND_LOGO_PATH,
    OUTPUT_DIR,
)

BRAND_SYSTEM_DIR = OUTPUT_DIR / "brand_identity_system"
PREVIEWS_DIR = BRAND_SYSTEM_DIR / "previews"
TEMPLATES_DIR = BRAND_SYSTEM_DIR / "templates"
FONTS_DIR = BRAND_DIR / "fonts"
PHOTOS_DIR = BRAND_DIR / "editorial_photos"
FACULTY_PHOTOS_DIR = BRAND_DIR / "faculty_photos"

MASTER_BRAND_DNA: dict[str, Any] = {
    "brand_name": "ACU PharmaceutX Hub",
    "positioning": "Departmental Scientific Magazine (non-commercial, student-first + scientifically credible)",
    "department": "Department of Pharmaceutics & Pharmaceutical Technology",
    "faculty": "Faculty of Pharmacy, Ahram Canadian University (ACU)",
    "facebook_url": "https://www.facebook.com/acu.pharmaceutx.hub.2026/",
    "facebook_handle": "fb.com/acu.pharmaceutx.hub.2026",
    "master_palette": {
        "acu_emerald": "#0B3D2E",
        "deep_pine": "#07261D",
        "warm_paper": "#F6F3EC",
        "chalk_white": "#FFFFFF",
        "ink_charcoal": "#111614",
        "muted_slate": "#4E5F59",
        "antique_gold": "#C59B43",
        "acid_lime_genz": "#C8F542",
        "cobalt_accent": "#2454FF",
        "coral_punch": "#E8563A",
        "maple_crimson": "#9E2A2B",
    },
    "typography_stack": {
        "expressive_display": "Bricolage Grotesque (Gen-Z editorial punch, quizzes, headlines)",
        "swiss_science": "Space Grotesk (precision tech, updates, instrument specs)",
        "editorial_serif": "Instrument Serif (high-contrast magazine authority, monographs, covers)",
        "avant_garde": "Syne (bold campaign mastheads & poster statements)",
        "humanist_body": "Plus Jakarta Sans (ultra-legible mobile body copy & UI labels)",
        "lab_monospace": "JetBrains Mono (index numbers, DOIs, quiz tags, instrument readouts)",
    },
}

PATHWAYS: list[dict[str, Any]] = [
    {
        "id": "P1",
        "folder": "P1_Future_Frontiers",
        "name": "Pharmaceutics Updates & Future Frontiers",
        "series_tags": ["PHARMACEUTICS UPDATE", "DRUG DELIVERY FRONTIERS", "PHARM FUTURE"],
        "source_evidence": "Pharmaceutics Review Editorial Magazine.docx (Core Pillar #1 & 50-Post Plan: 3D-printed tablets, Long-acting injectables, AI in formulation, Microneedles, Personalized medicine).",
        "audience_goal": "Spark Gen-Z curiosity about where pharmacy is heading in the next 5 years—make pharmaceutics feel like cutting-edge biotech, not dusty textbooks.",
        "recommended_theme": "P1_T1",
        "recommendation_rationale": "Swiss Editorial Grid (P1-T1) hits the sweet spot between Wired/MIT Tech Review visual excitement and crystal-clear mobile readability—instantly modernizing future-tech topics while anchoring them firmly in ACU emerald & crisp clinical photography.",
        "themes": [
            {
                "code": "P1_T1",
                "slug": "swiss_editorial_grid",
                "title": "Swiss Tech Editorial (Wired / MIT Tech Review)",
                "concept": "Crisp asymmetric Swiss grid on warm chalk paper, oversized Space Grotesk headline, real clinical tablet photography in a sharp framed window, electric lime micro-accent pill, and a single punchy stat.",
                "palette": ["#F7F6F2", "#0B3D2E", "#111614", "#C8F542"],
                "typography": "Space Grotesk 700 + Plus Jakarta Sans + JetBrains Mono",
                "photo_treatment": "Clean high-key clinical daylight crop (`photo_clinical_tablets.jpg`), crisp hairline 1px border, zero artificial gradients.",
                "post_types": "3D-Printed Tablets, AI in Formulation, Microneedles, Personalized Delivery",
            },
            {
                "code": "P1_T2",
                "slug": "zine_cutout_poster",
                "title": "Archival-Meets-Future Zine (Wellcome / Nautilus)",
                "concept": "Tactile warm newsprint texture with an intentional editorial cutout photo frame, expressive Instrument Serif italic contrast, bold emerald index stamp, and a Gen-Z 'Wait—Really?' margin note.",
                "palette": ["#EFECE3", "#0B3D2E", "#E8563A", "#151917"],
                "typography": "Instrument Serif Regular/Italic + Bricolage Grotesque + JetBrains Mono",
                "photo_treatment": "Subtle warm editorial grain + clean slight-angle pinned print frame (`photo_hplc_instrument.jpg`) with archival duotone poise.",
                "post_types": "Long-Acting Injectables, Smart Nanofibers, Future Trends Breakdowns",
            },
            {
                "code": "P1_T3",
                "slug": "dark_signal_minimal",
                "title": "Dark Signal Editorial (Carbon-Emerald Minimal)",
                "concept": "Matte dark carbon-emerald canvas (zero neon glow!), massive tight-tracked Bricolage Grotesque headline, razor-sharp 1px hairlines, acid-lime data callout, and crisp framed clinical photo.",
                "palette": ["#0B1814", "#F6F3EC", "#C8F542", "#1B3B31"],
                "typography": "Bricolage Grotesque 800 + Plus Jakarta Sans + JetBrains Mono",
                "photo_treatment": "High-contrast desaturated clinical inset (`photo_clinical_tablets.jpg`) with crisp emerald-charcoal tonal harmony.",
                "post_types": "AI in Drug Discovery, Bioresponsive Nanocarriers, Breakthrough Tech Alerts",
            },
        ],
    },
    {
        "id": "P2",
        "folder": "P2_Research_Spotlight",
        "name": "Research & Paper Spotlight",
        "series_tags": ["PAPER SPOTLIGHT", "FROM OUR LABS", "MEET THE RESEARCHER"],
        "source_evidence": "acu_pharmaceutics_queue.csv (68 departmental peer-reviewed papers) + data/faculty_directory.json (15 ACU faculty) + Core Pillar #2.",
        "audience_goal": "Turn dense Q1/Q2 faculty papers (`PHX-001`, `PHX-002`, `PHX-018`, `PHX-031`) into 2-second scroll-stoppers that make ACU students proud of their professors and curious to read the caption/DOI.",
        "recommended_theme": "P2_T1",
        "recommendation_rationale": "Vox Science Hook (P2-T1) solves the #1 problem with professor-centric posts: it leads with a bold, plain-English Gen-Z question ('Why swallow a pill when you can breathe it in?'), uses real documentary lab photography, and cleanly credits the ACU faculty author + Q1 badge without stuffing a 30-word journal title onto the graphic.",
        "themes": [
            {
                "code": "P2_T1",
                "slug": "vox_science_hook",
                "title": "Vox Science Explainer Hook (Student-First Research)",
                "concept": "Bold curiosity-first plain-English hook in Bricolage Grotesque, authentic NCI documentary researcher photography in a clean upper-right crop, crisp 'What Our Lab Solved' 1-liner, and compact ACU author & Q1 badge.",
                "palette": ["#F7F5EF", "#0B3D2E", "#C8F542", "#111614"],
                "typography": "Bricolage Grotesque 800 + Plus Jakarta Sans + JetBrains Mono",
                "photo_treatment": "Real documentary laboratory photograph (`photo_nci_researcher.jpg`) with subtle natural film contrast and crisp corner radius.",
                "post_types": "Single-Author Paper Spotlight (`PHX-002`), Joint Paper Spotlight (`PHX-001`, `PHX-018`), From Our Labs",
            },
            {
                "code": "P2_T2",
                "slug": "monocle_monograph",
                "title": "Monocle / Kinfolk Editorial Feature",
                "concept": "Warm architectural linen paper, high-contrast Instrument Serif editorial headline paired with clean sans-serif researcher profile strip, authentic photography window, and refined antique-gold spine accent.",
                "palette": ["#F4F0E8", "#0B3D2E", "#C59B43", "#1A221F"],
                "typography": "Instrument Serif + Plus Jakarta Sans + JetBrains Mono",
                "photo_treatment": "Warm natural documentary grade (`photo_egyptian_students_lab.jpg`) framed inside an asymmetric editorial column.",
                "post_types": "Joint Departmental Collaborations (`PHX-001`, `PHX-031`), Meet the Researcher",
            },
            {
                "code": "P2_T3",
                "slug": "clinical_swiss_spec",
                "title": "The Ordinary / Clinical Spec Sheet",
                "concept": "Stark gallery-white pharmaceutical packaging aesthetic: bold deep-emerald title band, tabular 4-cell scientific spec grid (Target, Carrier, Venue, ACU Authors), zero decorative clutter—pure modern pharma luxury.",
                "palette": ["#FFFFFF", "#0B3D2E", "#111614", "#E6EBE8"],
                "typography": "Space Grotesk 700 + JetBrains Mono + Plus Jakarta Sans",
                "photo_treatment": "Typography-led Swiss packaging grid paired with a crisp horizontal strip of `photo_clinical_tablets.jpg`.",
                "post_types": "High-IF Q1 Publications, Joint Research Announcements, Preclinical Breakthroughs",
            },
        ],
    },
    {
        "id": "P3",
        "folder": "P3_Learning_101_Instruments",
        "name": "Pharmaceutics Learning Series (Formulation 101 & Instruments)",
        "series_tags": ["FORMULATION 101", "PHARM INSIGHT", "PHARM EXPLAINED", "INSTRUMENT OF THE MONTH"],
        "source_evidence": "Concept Plan Section 4 & 11 (24 of the 50 starter posts: Particle Size, PDI, Zeta Potential, Liposomes vs Niosomes, Higuchi/Korsmeyer-Peppas, Zetasizer, HPLC, DSC, XRD, FTIR).",
        "audience_goal": "Become the #1 most-SAVED exam-prep resource for ACU pharmacy students—clear visual mental models they bookmark before midterms and finals.",
        "recommended_theme": "P3_T1",
        "recommendation_rationale": "The Study Cheat-Sheet Notebook (P3-T1) directly taps into Gen-Z Studygram/Notion exam-prep culture: dot-grid lab paper, crisp custom SVG bilayer diagrams (Liposome vs. Niosome), highlighter-yellow exam takeaway bar, and zero visual bloat—guaranteed highest saves and WhatsApp shares.",
        "themes": [
            {
                "code": "P3_T1",
                "slug": "study_cheatsheet_notebook",
                "title": "The Study Cheat-Sheet (Dot-Grid Lab Notebook)",
                "concept": "Warm cream dot-grid study notebook surface, punchy Bricolage Grotesque vs-comparison header, hand-crafted scientifically accurate SVG Liposome vs. Niosome cross-section diagram, and highlighter-yellow exam rule strip.",
                "palette": ["#FBF9F3", "#0B3D2E", "#F5D547", "#141A18"],
                "typography": "Bricolage Grotesque 800 + Plus Jakarta Sans + JetBrains Mono",
                "photo_treatment": "100% crisp hand-crafted precision SVG scientific diagram (zero AI artifacts!) with tactile dot-grid texture.",
                "post_types": "Liposome vs Niosome, Zero-Order vs Higuchi, Entrapment vs Loading, DSC vs XRD",
            },
            {
                "code": "P3_T2",
                "slug": "bento_data_explainer",
                "title": "Vox / Information-Is-Beautiful Bento Grid",
                "concept": "Modular 4-tile Swiss Bento layout on crisp clinical off-white explaining PDI & Particle Size with a hand-drawn SVG distribution curve, color-coded numerical thresholds (<0.2 Uniform → >0.5 Broad), and instant mobile legibility.",
                "palette": ["#F3F6F4", "#0B3D2E", "#2454FF", "#FFFFFF"],
                "typography": "Space Grotesk 700 + Plus Jakarta Sans + JetBrains Mono",
                "photo_treatment": "Precision vector data visualization (clean SVG particle size bell curves + range meter).",
                "post_types": "Understanding PDI, What Is Zeta Potential?, Dissolution Curves, Sink Conditions",
            },
            {
                "code": "P3_T3",
                "slug": "braun_instrument_spec",
                "title": "Braun / Dieter Rams Instrument Card",
                "concept": "Industrial-design inspired technical spec sheet on warm light aluminum gray (`#ECEEEB`) with deep emerald & international orange (`#E8563A`) indicators, macro HPLC autosampler photo, and crisp 3-row instrument readout.",
                "palette": ["#ECEEEB", "#0B3D2E", "#E8563A", "#151917"],
                "typography": "Space Grotesk 700 + JetBrains Mono + Plus Jakarta Sans",
                "photo_treatment": "Crisp cropped macro photography (`photo_hplc_instrument.jpg`) treated like a Leica/Braun engineering manual.",
                "post_types": "Instrument of the Month: HPLC, Zetasizer, DSC, XRD, FTIR",
            },
        ],
    },
    {
        "id": "P4",
        "folder": "P4_Student_Corner_Quizzes",
        "name": "Student Corner & Interactive Challenges",
        "series_tags": ["PHARM QUIZ", "FORMULATION CHALLENGE", "STUDENT SPOTLIGHT"],
        "source_evidence": "Concept Plan Section 4 & 11 + Core Pillar #5 (Solution vs Suspension vs Emulsion, Liposome or Niosome?, Poorly Soluble Drug challenge, Guess the Dosage Form, Best Graduation Project).",
        "audience_goal": "Drive active Facebook comments, debates, and friendly student rivalry—turning passive scrollers into an engaged campus community.",
        "recommended_theme": "P4_T1",
        "recommendation_rationale": "Bold Bento Quiz Show (P4-T1) creates immediate thumb-stop energy on Facebook with deep ACU emerald + electric lime A/B/C/D tiles that look literally tap-worthy and invite comments ('Drop A, B, C, or D below') while staying sharp and on-brand.",
        "themes": [
            {
                "code": "P4_T1",
                "slug": "bold_bento_poll",
                "title": "High-Energy Bento Quiz Show (Comment Magnet)",
                "concept": "Deep ACU emerald backdrop with crisp high-contrast chalk white & electric lime `#C8F542` interactive A/B/C/D answer cards, witty student-relatable formulation scenario, and clean comment CTA pill.",
                "palette": ["#0B3D2E", "#FFFFFF", "#C8F542", "#07261D"],
                "typography": "Bricolage Grotesque 800 + Plus Jakarta Sans + JetBrains Mono",
                "photo_treatment": "Typography + modular tactile UI cards (zero photographic clutter so options read in 1 second on phones).",
                "post_types": "Pharm Quiz, Formulation Challenge, Identify the Release Mechanism, Guess the Dosage Form",
            },
            {
                "code": "P4_T2",
                "slug": "campus_risograph_zine",
                "title": "Campus Risograph Zine (Indie Club Poster)",
                "concept": "Tactile cream poster stock with energetic risograph-inspired coral `#E8563A` & cobalt `#2454FF` geometric blocks, tilted index stamp (`QUIZ #04`), and bold Syne/Bricolage campus poster attitude.",
                "palette": ["#FAF6ED", "#E8563A", "#2454FF", "#0B3D2E"],
                "typography": "Syne 800 + Bricolage Grotesque + JetBrains Mono",
                "photo_treatment": "Subtle risograph paper grain + crisp geometric color blocks and clean custom vector icons.",
                "post_types": "Weekly Student Quizzes, Graduation Project Callouts, Campus Contests",
            },
            {
                "code": "P4_T3",
                "slug": "edtech_swipe_challenge",
                "title": "Modern EdTech Challenge Card (Brilliant / Duolingo Clean)",
                "concept": "Crisp white mobile-app learning card with top progress stepper (`QUIZ 04 / 10`), clean custom SVG dosage-form icons, soft emerald-mint highlight pills, and friendly student UX clarity.",
                "palette": ["#FFFFFF", "#E6F5EE", "#0B3D2E", "#141A18"],
                "typography": "Plus Jakarta Sans 800 + Space Grotesk + JetBrains Mono",
                "photo_treatment": "Clean flat modern vector micro-illustrations (Solution / Suspension / Emulsion beaker cross-sections).",
                "post_types": "Solution vs Suspension vs Emulsion, Rapid-Fire Exam Drills, Student Spotlights",
            },
        ],
    },
    {
        "id": "P5",
        "folder": "P5_Career_Research_Skills",
        "name": "Career & Research Skills",
        "series_tags": ["RESEARCH SKILLS", "CAREER", "COURSES & WORKSHOPS"],
        "source_evidence": "Concept Plan Section 9 & 11 + Core Pillar #6 (How to Read a Scientific Paper, PubMed in 5 Steps, DoE in Formulation, Understanding R² & IF/Quartiles, MSc/PhD Prep, Free Google Meet Mini-Courses).",
        "audience_goal": "Give ambitious pharmacy undergraduates and interns practical, no-fluff playbooks and workshop invites they immediately save and share with friends.",
        "recommended_theme": "P5_T1",
        "recommendation_rationale": "Saveable Playbook Checklist (P5-T1) delivers genuine standalone utility right inside a single square image (e.g. 'Read Any Paper in 10 Mins' 4-step workflow)—it looks like an elite Notion/Substack guide and becomes an evergreen bookmark magnet.",
        "themes": [
            {
                "code": "P5_T1",
                "slug": "saveable_playbook_checklist",
                "title": "Saveable Editorial Playbook (Notion-Meets-Print)",
                "concept": "Crisp white editorial canvas with an emerald vertical step-spine (`01 → 02 → 03 → 04`), sharp bold Plus Jakarta Sans headline, warm gold pro-tip callout, and 'SAVE THIS PLAYBOOK' footer badge.",
                "palette": ["#FFFFFF", "#0B3D2E", "#F6EFE0", "#C59B43"],
                "typography": "Bricolage Grotesque 800 + Plus Jakarta Sans + JetBrains Mono",
                "photo_treatment": "Clean structured typographic checklist with subtle geometric step markers—built for 100% readability when saved on phones.",
                "post_types": "How to Read a Paper, PubMed in 5 Steps, Writing an Abstract, MSc/PhD Starter Guide",
            },
            {
                "code": "P5_T2",
                "slug": "campus_masterclass_poster",
                "title": "University Masterclass / Lecture Poster",
                "concept": "Authentic documentary photography of Egyptian pharmacy students (`photo_egyptian_students_lab.jpg`) paired with an oversized Instrument Serif + Space Grotesk announcement panel and crisp Google Meet event pill strip.",
                "palette": ["#0B3D2E", "#F6F3EC", "#C8F542", "#141A18"],
                "typography": "Instrument Serif + Space Grotesk + JetBrains Mono",
                "photo_treatment": "Warm editorial crop of `photo_egyptian_students_lab.jpg` with clean solid lower architectural band—zero muddy text over faces.",
                "post_types": "Free Google Meet Webinars, Mini-Courses (DoE, Scientific Writing, Particle Size), Career Panels",
            },
            {
                "code": "P5_T3",
                "slug": "swiss_blueprint_guide",
                "title": "Swiss Career Blueprint (Architectural Grid)",
                "concept": "Subtle architectural graph-paper canvas on cool studio tint (`#F2F5F4`), bold deep-emerald header block, 2×2 numbered career pathway cards (R&D, Regulatory, QA/QC, Academia), crisp modern mentor aesthetic.",
                "palette": ["#F2F5F4", "#0B3D2E", "#2454FF", "#FFFFFF"],
                "typography": "Space Grotesk 700 + Plus Jakarta Sans + JetBrains Mono",
                "photo_treatment": "Precision architectural grid with crisp monospace pathway index numbers (`01–04`).",
                "post_types": "Career Paths in Pharmaceutics, Understanding IF & Quartiles, R² vs Adjusted R²",
            },
        ],
    },
    {
        "id": "P6",
        "folder": "P6_Department_Magazine",
        "name": "From Our Department & Quarterly Magazine",
        "series_tags": ["FROM OUR DEPARTMENT", "DEPARTMENT HIGHLIGHTS", "QUARTERLY ISSUE", "LAUNCH"],
        "source_evidence": "Concept Plan Sections 8, 10 & Core Pillar #3 (Quarterly PDF Magazine Vol. 1 Issue 1, MSc/PhD Defenses, Conferences, Awards, Lab Activities, Student Editorial Team).",
        "audience_goal": "Give the department an unmistakable flagship identity that feels like a real modern university publication—proud, human, and worthy of framing.",
        "recommended_theme": "P6_T1",
        "recommendation_rationale": "Iconic Newsstand Magazine Cover (P6-T1) transforms ACU PharmaceutX Hub from 'another university Facebook page' into a genuine cultural institution on campus—pairing authentic student photography with real newsstand typography (`ACU PHARMACEUTX HUB · VOL 01 / ISSUE 01`) and subtle ACU maple-red & emerald accents.",
        "themes": [
            {
                "code": "P6_T1",
                "slug": "iconic_magazine_cover",
                "title": "Iconic Newsstand Magazine Cover (Kinfolk / Wired)",
                "concept": "Full-width magazine masthead across the top, crisp editorial documentary photograph of Egyptian pharmacy students (`photo_egyptian_students_lab.jpg`), clean cover-line teasers along a solid bottom/side editorial dock, and authentic issue/date barcode block.",
                "palette": ["#F6F3EC", "#0B3D2E", "#9E2A2B", "#C59B43"],
                "typography": "Instrument Serif + Bricolage Grotesque + JetBrains Mono",
                "photo_treatment": "Clean full-bleed warm 35mm documentary shot (`photo_egyptian_students_lab.jpg`) with refined top masthead scrim & solid crisp footer dock.",
                "post_types": "Quarterly Digital PDF Issue Releases (Vol. 1 Issue 1), Official Launch, Annual Highlights",
            },
            {
                "code": "P6_T2",
                "slug": "human_campus_journal",
                "title": "Warm Campus Photo-Journal (Community First)",
                "concept": "Warm newsprint frame (`#F3EFE6`) with a refined ACU crest maple-red (`#9E2A2B`) & emerald editorial stripe, candid rounded documentary photo (`photo_egyptian_students_lab.jpg`), human story headline, and warm community stamp.",
                "palette": ["#F3EFE6", "#0B3D2E", "#9E2A2B", "#161D1A"],
                "typography": "Bricolage Grotesque 800 + Plus Jakarta Sans + JetBrains Mono",
                "photo_treatment": "Warm natural candid photography framed cleanly with generous editorial margins—feels like a modern university yearbook/zine.",
                "post_types": "MSc/PhD Defenses, Student Awards, Conference Participation, Lab Open Days",
            },
            {
                "code": "P6_T3",
                "slug": "institutional_archival_grid",
                "title": "ETH Zurich / Harvard Archival Editorial Grid",
                "concept": "Deep ACU emerald & crisp alabaster modular Swiss grid featuring an oversized archival issue numeral (`01`), Wellcome/archival pharmacy lab thumbnail strip (`photo_wellcome_archival.jpg`), and structured table-of-contents directory.",
                "palette": ["#0B3D2E", "#F7F5EF", "#C59B43", "#07261D"],
                "typography": "Syne 800 + Instrument Serif + JetBrains Mono",
                "photo_treatment": "High-contrast monochrome archival pharmacy photograph (`photo_wellcome_archival.jpg`) tinted subtly into warm emerald-sepia.",
                "post_types": "Quarterly Table of Contents, Official Department Announcements, Editorial Board Introductions",
            },
        ],
    },
]


def load_font_face_css() -> str:
    """Embed all locally bundled agency WOFF2 fonts as base64 data URIs for 100% deterministic rendering."""
    specs = [
        ("Bricolage Grotesque", 600, "normal", "bricolage-600.woff2"),
        ("Bricolage Grotesque", 700, "normal", "bricolage-700.woff2"),
        ("Bricolage Grotesque", 800, "normal", "bricolage-800.woff2"),
        ("Space Grotesk", 500, "normal", "space-grotesk-500.woff2"),
        ("Space Grotesk", 700, "normal", "space-grotesk-700.woff2"),
        ("Plus Jakarta Sans", 400, "normal", "jakarta-400.woff2"),
        ("Plus Jakarta Sans", 500, "normal", "jakarta-500.woff2"),
        ("Plus Jakarta Sans", 600, "normal", "jakarta-600.woff2"),
        ("Plus Jakarta Sans", 700, "normal", "jakarta-700.woff2"),
        ("Plus Jakarta Sans", 800, "normal", "jakarta-800.woff2"),
        ("Instrument Serif", 400, "normal", "instrument-serif-400.woff2"),
        ("Instrument Serif", 400, "italic", "instrument-serif-400-italic.woff2"),
        ("JetBrains Mono", 500, "normal", "jetbrains-mono-500.woff2"),
        ("JetBrains Mono", 700, "normal", "jetbrains-mono-700.woff2"),
        ("Syne", 700, "normal", "syne-700.woff2"),
        ("Syne", 800, "normal", "syne-800.woff2"),
    ]
    rules: list[str] = []
    for family, weight, style, fname in specs:
        fp = FONTS_DIR / fname
        if fp.exists():
            b64 = base64.b64encode(fp.read_bytes()).decode("ascii")
            rules.append(
                f"@font-face {{ font-family: '{family}'; font-weight: {weight}; font-style: {style}; "
                f"src: url('data:font/woff2;base64,{b64}') format('woff2'); font-display: block; }}"
            )
    return "\n".join(rules)


def _img_to_uri(img: Image.Image, fmt: str = "PNG") -> str:
    buf = io.BytesIO()
    if fmt.upper() == "JPEG":
        img.convert("RGB").save(buf, format="JPEG", quality=92)
        mime = "image/jpeg"
    else:
        img.save(buf, format="PNG", optimize=True)
        mime = "image/png"
    return f"data:{mime};base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def load_all_media_uris() -> dict[str, str]:
    """Load official university, faculty, and magazine logos + verified editorial photos as data URIs."""
    media: dict[str, str] = {}

    edition_c_seal = BRAND_DIR / "logo_edition_c_seal_transparent.png"
    if edition_c_seal.exists():
        emblem = Image.open(edition_c_seal).convert("RGBA")
        emblem.thumbnail((240, 240), Image.Resampling.LANCZOS)
        media["logo_emblem"] = _img_to_uri(emblem, "PNG")
    elif BRAND_LOGO_PATH.exists():
        logo = Image.open(BRAND_LOGO_PATH).convert("RGBA")
        w, h = logo.size
        emblem = logo.crop((int(w * 0.14), int(h * 0.11), int(w * 0.86), int(h * 0.60)))
        emblem.thumbnail((260, 180), Image.Resampling.LANCZOS)
        media["logo_emblem"] = _img_to_uri(emblem, "PNG")

    # Official transparent University & Faculty logos supplied by the department
    if BRAND_ACU_UNI_FULL_PATH.exists():
        im = Image.open(BRAND_ACU_UNI_FULL_PATH).convert("RGBA")
        im.thumbnail((520, 220), Image.Resampling.LANCZOS)
        media["acu_uni_full"] = _img_to_uri(im, "PNG")

    if BRAND_ACU_UNI_WHITE_PATH.exists():
        im = Image.open(BRAND_ACU_UNI_WHITE_PATH).convert("RGBA")
        im.thumbnail((520, 220), Image.Resampling.LANCZOS)
        media["acu_uni_white"] = _img_to_uri(im, "PNG")

    if BRAND_ACU_CREST_PATH.exists():
        im = Image.open(BRAND_ACU_CREST_PATH).convert("RGBA")
        im.thumbnail((180, 240), Image.Resampling.LANCZOS)
        media["acu_crest"] = _img_to_uri(im, "PNG")
    elif BRAND_BANNER_PATH.exists():
        banner = Image.open(BRAND_BANNER_PATH).convert("RGBA")
        bw, bh = banner.size
        crest = banner.crop((int(bw * 0.012), int(bh * 0.03), int(bw * 0.068), int(bh * 0.23)))
        crest.thumbnail((140, 160), Image.Resampling.LANCZOS)
        media["acu_crest"] = _img_to_uri(crest, "PNG")

    if BRAND_FACULTY_SEAL_PATH.exists():
        im = Image.open(BRAND_FACULTY_SEAL_PATH).convert("RGBA")
        im.thumbnail((240, 240), Image.Resampling.LANCZOS)
        media["faculty_seal"] = _img_to_uri(im, "PNG")

    photo_map = {
        "students": "photo_egyptian_students_lab.jpg",
        "tablets": "photo_clinical_tablets.jpg",
        "desk": "photo_student_desk.jpg",
        "nci": "photo_nci_researcher.jpg",
        "hplc": "photo_hplc_instrument.jpg",
        "wellcome": "photo_wellcome_archival.jpg",
        "archival_lab": "photo_modern_lab_real.jpg",
        "green_ai": "photo_green_ai_nanotech.jpg",
        "pulmonary": "photo_pulmonary_inhaler.jpg",
        "transdermal": "photo_transdermal_dermal.jpg",
        "intranasal": "photo_intranasal_cns.jpg",
        "colon_capsules": "photo_coated_capsules_colon.jpg",
        "pharma_3d": "photo_3d_printed_pharma.jpg",
        "nebulizer": "photo_nebulizer_oncology.jpg",
        "topical_gel": "photo_scleroderma_topical_gel.jpg",
    }
    for key, fname in photo_map.items():
        p = PHOTOS_DIR / fname
        if p.exists():
            b64 = base64.b64encode(p.read_bytes()).decode("ascii")
            media[key] = f"data:image/jpeg;base64,{b64}"

    # Load all transparent official ACU faculty cutout portraits as data URIs (keyed by stem e.g. 'fac_fady_adel')
    if FACULTY_PHOTOS_DIR.exists():
        for fp in FACULTY_PHOTOS_DIR.glob("*.png"):
            b64 = base64.b64encode(fp.read_bytes()).decode("ascii")
            media[f"fac_{fp.stem}"] = f"data:image/png;base64,{b64}"

    return media


def load_faculty_photo_uri(rel_photo_path: str) -> str:
    """Return a base64 PNG data URI for a faculty member's official transparent portrait, or empty string."""
    if not rel_photo_path:
        return ""
    p = BRAND_DIR.parent / rel_photo_path
    if not p.exists():
        return ""
    b64 = base64.b64encode(p.read_bytes()).decode("ascii")
    mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
    return f"data:{mime};base64,{b64}"
