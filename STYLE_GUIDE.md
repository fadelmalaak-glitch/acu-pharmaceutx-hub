# ACU PharmaceutX Hub — Editorial Style Guide (Facebook-Only)

**Publication:** ACU PharmaceutX Hub — Scientific Magazine  
**Department:** Department of Pharmaceutics and Pharmaceutical Technology, Faculty of Pharmacy, Ahram Canadian University (ACU)  
**Official Facebook Page:** https://www.facebook.com/acu.pharmaceutx.hub.2026/  
**Pillars:** Research · Education · Innovation · Community  
**Positioning:** Non-commercial departmental **Scientific Magazine** (never refer to the platform as a "Journal", "International Journal", or "Peer-Reviewed Journal").

---

## 1. Brand Identity & Visual Palette

Derived directly from the official ACU PharmaceutX Hub identity (`brand/logo_pharmaceutx_hub.png`, `brand/banner_pharmaceutx_hub.png`):

| Role | Color Name | Hex | Usage |
|---|---|---|---|
| Primary | Deep ACU Emerald | `#0A3B2D` | Masthead, primary headers, institutional authority bars |
| Secondary | Botanical Emerald | `#145944` | Accents, subtle gradients, badges |
| Accent | Antique Gold | `#C59B43` | Rules, series tags, quartile/IF highlights, dividers |
| Light Accent | Soft Gold Tint | `#F5EFE0` | Callout panels, subtle metadata pills |
| Canvas | Editorial Ivory | `#FAF9F5` | Card backgrounds, magazine-page warmth |
| Body Ink | Deep Slate Charcoal | `#182420` | Primary body copy and headlines on light cards |
| Muted Ink | Academic Gray-Green | `#4E615B` | Journal citations, DOIs, secondary captions |

---

## 2. Core Editorial Voice

Write as a knowledgeable, warm, collegial university faculty communications editor—never as a marketing agency or a generic AI assistant.

1. **Scientifically grounded only:** Every claim, mechanism, dosage form, route of administration, or experimental result MUST come directly from the paper's verified title, abstract, and bibliographic metadata (`data/enriched_papers.json` + `acu_pharmaceutics_queue.csv`).
2. **Never extrapolate clinical claims:** Preclinical (`in vitro`, `ex vivo`, `in vivo` animal) findings must be described accurately as experimental/preclinical research—never as proven human treatments or medical advice.
3. **Credit every ACU author with verified titles:** Always pull academic titles from `data/faculty_directory.json` (`Prof.`, `Assoc. Prof.`, `Dr.`) and credit **every** ACU department author on joint papers (`Joint_Paper == Yes`).
4. **Show, don't hype:** Let the formulation challenge, design strategy, and journal venue speak for themselves.
5. **No robotic formatting:** Never use emoji-bullet templates (`🔹`, `✅`, `🚀`, `📌`), never open with `"🚀 Exciting news!"` or `"We are thrilled to announce!"`.

---

## 3. Hard-Banned AI Clichés

Any draft containing the following words or phrases in its editorial prose **must be rejected and rewritten** by the automated voice linter before entering `PENDING_APPROVAL`:

- `delve` / `delving`
- `tapestry`
- `testament`
- `game-changer` / `game changer`
- `groundbreaking`
- `ever-evolving landscape`
- `unlocking the potential` / `unlock the potential`
- `paving the way`
- `revolutionizing` / `revolutionize`
- `harnessing the power` / `harness the power`
- `at the forefront`
- `dive into` / `diving into`
- `let's explore` / `let us explore`
- `exciting news`
- `thrilled to announce` / `delighted to announce`
- `paradigm shift`
- `transformative`
- `cutting-edge` (except inside a verbatim quoted paper title)

---

## 4. Facebook Editorial Standard (Primary & Sole Platform)

**Target Page:** https://www.facebook.com/acu.pharmaceutx.hub.2026/  
**Audience:** ACU undergraduate and postgraduate pharmacy students, faculty colleagues, alumni, pharmaceutical scientists, and the university community.

- **Structure (2–3 readable paragraphs, 90–165 words):**
  1. **Warm, clear opening (1–2 sentences):** Introduce the departmental author(s) with their verified academic titles (`Prof.`, `Assoc. Prof.`, `Dr.`), naming the journal and year naturally without bragging.
  2. **Accessible scientific takeaway (2–3 sentences):** Explain the formulation challenge and what the study explores or achieves strictly from the verified abstract, connecting classroom pharmaceutics concepts (nanocarriers, solubility, bioavailability, targeted delivery) to real pharmaceutical research.
  3. **Read more & community invitation (1 sentence):** Include the official DOI link and a warm, natural invitation for students, alumni, and colleagues to read the paper.
- **Emojis:** 0–1 tasteful, restrained icon at most (never emoji-bullet lists or rocket/sparkle spam).
- **Hashtags:** 3–4 focused academic/ACU hashtags at the end (e.g., `#ACUPharmaceutXHub #ACUPharmacy #Pharmaceutics #DrugDelivery`).

---

## 5. Facebook Visual Card Templates (`1080×1080` Square PNG)

Every Facebook post is paired with one of four clean, magazine-grade HTML/CSS editorial card templates rendered locally to crisp `1080×1080` PNG:

1. `research_spotlight` — Flagship **Paper Spotlight / From Our Labs** card.
2. `clinical_impact_card` — **Translational & Therapeutic Focus** card with deep emerald authority rail and subtle lab glassware header.
3. `joint_collaboration_feature` — **Joint Departmental Research** card (automatically selected whenever `Joint_Paper == Yes`), giving balanced multi-author prominence with verified titles from `data/faculty_directory.json`.
4. `visual_abstract_accent` — Structured 3-part Editorial Visual Abstract (*Challenge → Approach → Takeaway*).

---

## 6. Governance, Scheduling & Comment Safety

- **Human Approval Gate:** Every generated draft defaults to `PENDING_APPROVAL`. Automated publishing ONLY processes rows explicitly marked `APPROVED` in `acu_pharmaceutics_queue.csv` / `acu_pharmaceutics_queue.xlsx`.
- **Publishing Cadence:** Strictly 2 days/week (Monday & Thursday, `Africa/Cairo`), with a randomized **7–38 minute jitter** before posting.
- **Hard Rate Caps:** Max **1 Facebook post per run**, max **2 Facebook posts per rolling 7-day week**.
- **Comment Moderation:**
  - `SAFE_AUTO_REPLY` (delayed 15–45 minutes, varied warm phrasing): congratulations, thank-you notes, DOI/link requests, basic department/magazine info questions.
  - `NEEDS_FACULTY_REVIEW` (never auto-replied; logged to `output/faculty_review_queue.md` + optional SMTP email alert): all scientific methodology critiques, clinical/medical questions, patient dosing or treatment inquiries, adverse-effect questions, collaboration inquiries, or sensitive/negative comments.
