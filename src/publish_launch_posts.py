"""Publish the two approved ACU PharmaceutX Hub introductory launch posts via official Meta Graph API + Composio OAuth.

NEVER uses browser automation. Uses only the verified Composio Connect OAuth Facebook Pages session.
Logs secret-free audit records to output/publish_audit.jsonl.
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

from composio_client import ComposioClient
from config import OUTPUT_DIR, PUBLISH_AUDIT_LOG_PATH, ensure_dirs, get_logger

logger = get_logger("publish_launch_posts")

LAUNCH_DIR = OUTPUT_DIR / "launch_posts"

LAUNCH_POSTS = {
    "1": {
        "audit_id": "LAUNCH-001",
        "title": "Post One — The Welcome Post (2 Slides)",
        "slides": [
            LAUNCH_DIR / "post1_slide01_welcome_cover.png",
            LAUNCH_DIR / "post1_slide02_six_pathways.png",
        ],
        "caption": (
            "A molecule on a lab bench is just chemistry. Turning it into a medicine that reaches "
            "the right site in the human body — safely, reliably, and effectively — is where pharmaceutics begins.\n\n"
            "Welcome to ACU PharmaceutX Hub, the official Facebook home and Scientific Magazine of the "
            "Department of Pharmaceutics and Pharmaceutical Technology, Faculty of Pharmacy, Ahram Canadian University (ACU). ✨\n\n"
            "We built this space to mirror the department itself: open, scientifically grounded, curious, and deeply human. "
            "Whether you are stepping into your first compounding lab or publishing your latest drug delivery study, you have a place here:\n\n"
            "• Undergraduate students — your space to ask sharp questions, connect lectures to real laboratory science, "
            "sharpen your formulation thinking, and see where pharmaceutics can take your career.\n"
            "• Postgraduate students and researchers — a showcase for your bench work, analytical rigor, "
            "and growing voice in pharmaceutical technology and drug delivery.\n"
            "• Professors and academic staff — a shared home honoring your mentorship, teaching craft, "
            "and peer-reviewed scholarship across nanomedicine, biopharmaceutics, and advanced formulation.\n"
            "• Alumni, colleagues, and the wider scientific and academic community — an open forum built on evidence, "
            "research collaboration, and shared academic excellence.\n\n"
            "Swipe to Slide 2 to explore all six pathways coming to this page — from Future Frontiers and Research Spotlights "
            "to Learning 101 & Lab Instruments, Student Corner Quizzes, Career & Research Skills, and our Quarterly Department Magazine.\n\n"
            "Before we begin, introduce yourself in the comments: how are you connected to ACU Pharmaceutics — "
            "undergraduate student, postgraduate researcher, graduate, faculty member, or fellow pharmacy colleague? "
            "We would love to welcome you. 👇\n\n"
            "#ACUPharmaceutXHub #ACUPharmacy #AhramCanadianUniversity #Pharmaceutics #PharmaceuticalSciences"
        ),
    },
    "2": {
        "audit_id": "LAUNCH-002",
        "title": "Post Two — Meet the Department (7 Slides · 25 Active Members)",
        "slides": [
            LAUNCH_DIR / "post2_slide01_cover.png",
            LAUNCH_DIR / "post2_slide02_leadership_professors.png",
            LAUNCH_DIR / "post2_slide03_associate_professors.png",
            LAUNCH_DIR / "post2_slide04_assistant_professors.png",
            LAUNCH_DIR / "post2_slide05_assistant_lecturers.png",
            LAUNCH_DIR / "post2_slide06_teaching_assistants.png",
            LAUNCH_DIR / "post2_slide07_closing.png",
        ],
        "caption": (
            "Behind every published study, every afternoon spent mastering a lab technique, and every graduate "
            "stepping confidently into pharmacy practice stands a team of dedicated scholars and mentors.\n\n"
            "Today, we are proud to introduce the academic and teaching team of the Department of Pharmaceutics "
            "and Pharmaceutical Technology, Faculty of Pharmacy, Ahram Canadian University (ACU). 🏛️\n\n"
            "From departmental leadership and internationally published professors to the assistant lecturers and "
            "teaching assistants guiding students bench-side every week, meet the people advancing pharmaceutical "
            "education, research, and innovation at ACU:\n\n"
            "Head of Department\n"
            "• Prof. Shahinaze Amry Aly Fouad — Professor of Pharmaceutics & Head of Department\n\n"
            "Professors\n"
            "• Prof. Amal Saber Mohamed Abu El-Enin\n"
            "• Prof. Alaa Hamed Salama — Vice-Dean for Community Service and Environmental Development Affairs\n\n"
            "Associate Professors\n"
            "• Assoc. Prof. Samar Mamdouh Kamal Abouelatta — Director of the Mandatory Training Unit\n"
            "• Assoc. Prof. Reem Ragaey Ibrahim\n"
            "• Assoc. Prof. Nabil A. Shoman\n\n"
            "Assistant Professors\n"
            "• Ass. Prof. Rana Refaat Makar\n"
            "• Ass. Prof. Aya Mohamed Adel Elfouly\n"
            "• Ass. Prof. Hala Nehad Elshagea\n"
            "• Ass. Prof. Fady Adel Malaak\n"
            "• Ass. Prof. Shaymaa Mohamed ElHady\n"
            "• Ass. Prof. Moustafa Said Ibrahim Ali\n"
            "• Ass. Prof. Kholoud Mohy Eldeen Ali\n"
            "• Ass. Prof. Ghada Abdelsabour Moubarak\n\n"
            "Assistant Lecturers\n"
            "• Ass. Lect. Shery Adel\n"
            "• Ass. Lect. Lina Khaled\n"
            "• Ass. Lect. Shaimaa Hassan AbdElaziz\n\n"
            "Teaching Assistants\n"
            "• Shereen Bakr Elwardany\n"
            "• Ahmed Ali\n"
            "• Asmaa Samir\n"
            "• Basma Nagy\n"
            "• Shrouk Gamal Elbaiomy\n"
            "• Rana Hazem\n"
            "• Marina Micheal\n"
            "• Nouran Mohamed\n\n"
            "Together, our team drives undergraduate instruction, postgraduate supervision, and peer-reviewed research "
            "in drug delivery, nanotechnology, and pharmaceutical technology — always with an open door for students "
            "and scientific collaborators.\n\n"
            "ACU students and alumni: who taught your favorite pharmaceutics lecture or lab? Give your mentor a "
            "shout-out in the comments and share this post to welcome our community. 💬\n\n"
            "#ACUPharmaceutXHub #ACUPharmacy #AhramCanadianUniversity #PharmaceuticsDepartment #AcademicExcellence #PharmacyEducation"
        ),
    },
}


def append_audit(record: dict) -> None:
    ensure_dirs()
    with PUBLISH_AUDIT_LOG_PATH.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def main() -> None:
    load_dotenv()
    parser = argparse.ArgumentParser(description="Publish Launch Post 1 or 2 via official Meta Graph API + Composio OAuth.")
    parser.add_argument("--post", choices=["1", "2"], required=True, help="Which launch post to publish (1 or 2).")
    parser.add_argument("--dry-run", action="store_true", help="Validate files and captions without publishing.")
    args = parser.parse_args()

    spec = LAUNCH_POSTS[args.post]
    slides: list[Path] = []
    for p in spec["slides"]:
        hd_jpg = LAUNCH_DIR / "fb_hd" / f"{p.stem}.jpg"
        slides.append(hd_jpg if hd_jpg.exists() else p)
    missing = [str(p) for p in slides if not p.exists()]
    if missing:
        raise FileNotFoundError(f"Missing slide(s): {missing}")

    if args.dry_run:
        logger.info("[DRY-RUN] %s | %d slides verified | caption=%d chars", spec["title"], len(slides), len(spec["caption"]))
        return

    client = ComposioClient()
    result = client.publish_multi_photo_post(caption=spec["caption"], image_paths=slides)
    record = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "post_id": spec["audit_id"],
        "title": spec["title"],
        "platform": "facebook",
        "backend": "composio_oauth_graph_api",
        "fb_post_id": result["post_id"],
        "permalink_url": result["permalink_url"],
        "slide_count": len(slides),
        "status": "PUBLISHED",
        "dry_run": False,
    }
    append_audit(record)
    print(json.dumps(record, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
