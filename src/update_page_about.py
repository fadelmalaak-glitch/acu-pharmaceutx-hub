"""Populate the ACU PharmaceutX Hub Facebook Page About tab via official Meta Graph API.

Platform: Facebook ONLY (https://www.facebook.com/acu.pharmaceutx.hub.2026/)
Compliance:
  - Uses ONLY official Composio OAuth ephemeral Page token in RAM + Meta Graph API v21.0.
  - NEVER uses browser automation on Facebook.
  - NEVER calls ACU PharmaceutX Hub a 'Journal' (always 'Scientific Magazine').
  - Sends each field individually so a category-restricted field never blocks supported fields.
  - Never prints or persists any API keys or access tokens.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Any

import requests

from composio_client import ComposioClient
from config import get_logger

logger = get_logger("update_page_about")

REQUEST_TIMEOUT = 30

ABOUT_TEXT = (
    "Official Scientific Magazine of the Dept. of Pharmaceutics & Pharmaceutical Technology, "
    "Faculty of Pharmacy, Ahram Canadian University (ACU). Research • Education • Innovation • Community."
)

DESCRIPTION_TEXT = (
    "ACU PharmaceutX Hub is the official, non-commercial Scientific Magazine and academic communication "
    "platform of the Department of Pharmaceutics and Pharmaceutical Technology, Faculty of Pharmacy, "
    "Ahram Canadian University (ACU), 6th of October City, Egypt.\n\n"
    "Mission\n"
    "To communicate verified advances in pharmaceutics, pharmaceutical technology, and targeted drug delivery; "
    "highlight peer-reviewed departmental research and faculty mentorship; support undergraduate and postgraduate "
    "learning; and connect pharmacy education with scientific innovation.\n\n"
    "What We Publish Across Six Editorial Pathways\n"
    "• Pathway 01 — Future Frontiers: 3D-printed medicines, AI-guided formulation design, microneedles, and long-acting injectables.\n"
    "• Pathway 02 — Research Spotlight: Peer-reviewed Q1 & Q2 publications from ACU Pharmaceutics faculty and collaborative teams "
    "across nanomedicine, pulmonary, intranasal, transdermal, and colon-targeted drug delivery.\n"
    "• Pathway 03 — Learning 101 & Lab Instruments: Saveable study guides on particle size, PDI, zeta potential, release kinetics, "
    "liposomes, niosomes, HPLC, Zetasizer, DSC, XRD, and FTIR.\n"
    "• Pathway 04 — Student Corner & Quizzes: Interactive formulation challenges, dosage-form quizzes, and standout graduation project spotlights.\n"
    "• Pathway 05 — Career & Research Skills: Practical playbooks on reading scientific papers, PubMed search, Design of Experiments (DoE), "
    "scientific writing, and pharmaceutics career paths.\n"
    "• Pathway 06 — Department & Magazine: Lab highlights, workshops, academic activities, and curated quarterly digital Scientific Magazine issues.\n\n"
    "Editorial Positioning & Disclaimer\n"
    "ACU PharmaceutX Hub is an educational and scientific communication magazine—not a peer-reviewed journal and not a medical "
    "advisory service. All posts are grounded in verified literature and departmental activities for academic and educational purposes only, "
    "never personal medical or dosing advice."
)

GENERAL_INFO_TEXT = (
    "Department of Pharmaceutics and Pharmaceutical Technology — Faculty of Pharmacy, Ahram Canadian University (ACU). "
    "Head of Department: Prof. Shahinaze Amry Aly Fouad. Supported by 25 active professors, associate professors, assistant professors, "
    "assistant lecturers, and teaching assistants with 105+ peer-reviewed publications in drug delivery, nanomedicine, "
    "biopharmaceutics, and pharmaceutical technology."
)

MISSION_TEXT = (
    "To communicate advances in pharmaceutics, pharmaceutical technology, and drug delivery; showcase ACU departmental "
    "research and academic activities; support student scientific development; and connect pharmaceutical education with "
    "research and innovation."
)

WEBSITE_URL = "https://pharm.acu.edu.eg/en/?option=com_sppagebuilder&view=page&id=298"

LOCATION_OBJ = {
    "street": "4th Industrial Zone, Banks Complex",
    "city": "6th of October City",
    "country": "Egypt",
    "zip": "12451",
}

PAGE_FIELDS: list[tuple[str, Any]] = [
    ("about", ABOUT_TEXT),
    ("bio", ABOUT_TEXT),
    ("website", WEBSITE_URL),
    ("description", DESCRIPTION_TEXT),
    ("general_info", GENERAL_INFO_TEXT),
    ("mission", MISSION_TEXT),
    ("location", json.dumps(LOCATION_OBJ, ensure_ascii=False)),
]

COMPOSIO_FALLBACK_FIELDS = {"about", "description", "general_info", "website"}


def _verify_readback(pid: str, token: str, version: str) -> dict[str, Any]:
    fields = (
        "id,name,username,category,about,bio,description,general_info,mission,"
        "website,emails,phone,single_line_address,location"
    )
    resp = requests.get(
        f"https://graph.facebook.com/{version}/{pid}",
        params={"fields": fields, "access_token": token},
        timeout=REQUEST_TIMEOUT,
    )
    resp.raise_for_status()
    return resp.json()


def main() -> None:
    parser = argparse.ArgumentParser(description="Update ACU PharmaceutX Hub Facebook Page About fields via official Meta Graph API.")
    parser.add_argument("--dry-run", action="store_true", help="Print planned About fields and lengths without modifying Facebook.")
    args = parser.parse_args()

    print("=== PLANNED FACEBOOK ABOUT FIELDS ===")
    for key, val in PAGE_FIELDS:
        val_str = str(val)
        print(f"  - {key:14s} ({len(val_str):4d} chars): {val_str[:120].replace(chr(10), ' ')}{'...' if len(val_str) > 120 else ''}")

    if args.dry_run:
        print("\n[DRY-RUN] No API writes performed.")
        return

    client = ComposioClient()
    pid = client.resolve_page_id()
    token = client._get_ephemeral_page_token(pid)
    if not token:
        raise RuntimeError("Failed to obtain ephemeral Page OAuth token from Composio.")

    version = os.getenv("META_GRAPH_API_VERSION", "v21.0").strip()
    url = f"https://graph.facebook.com/{version}/{pid}"

    print(f"\n=== APPLYING FIELDS INDIVIDUALLY TO PAGE {pid} ({version}) ===")
    results: dict[str, dict[str, Any]] = {}
    any_succeeded = False

    for field, value in PAGE_FIELDS:
        try:
            resp = requests.post(
                url,
                data={field: value, "access_token": token},
                timeout=REQUEST_TIMEOUT,
            )
            body = resp.json() if resp.content else {}
            if resp.ok and body.get("success", True):
                print(f"  [OK]   {field:14s} -> HTTP {resp.status_code} {body}")
                results[field] = {"ok": True, "method": "graph_api", "body": body}
                any_succeeded = True
                continue

            err_msg = body.get("error", {}).get("message") or str(body)
            print(f"  [FAIL] {field:14s} -> HTTP {resp.status_code}: {err_msg}")
            results[field] = {"ok": False, "method": "graph_api", "status": resp.status_code, "error": err_msg}
        except Exception as exc:
            err_msg = str(exc)
            print(f"  [ERR]  {field:14s} -> {err_msg}")
            results[field] = {"ok": False, "method": "graph_api", "error": err_msg}

        if field in COMPOSIO_FALLBACK_FIELDS:
            try:
                fb_data = client.execute_tool(
                    "FACEBOOK_UPDATE_PAGE_SETTINGS",
                    {"page_id": pid, field: value},
                    thought=f"Update {field} on ACU PharmaceutX Hub Facebook Page About tab.",
                )
                print(f"  [OK]   {field:14s} -> Composio FACEBOOK_UPDATE_PAGE_SETTINGS fallback succeeded: {fb_data}")
                results[field] = {"ok": True, "method": "composio_fallback", "body": fb_data}
                any_succeeded = True
            except Exception as fb_exc:
                print(f"  [FAIL] {field:14s} -> Composio fallback error: {fb_exc}")
                results[field]["composio_fallback_error"] = str(fb_exc)

    print("\n=== LIVE READ-BACK VERIFICATION ===")
    live = _verify_readback(pid, token, version)
    print(json.dumps(live, indent=2, ensure_ascii=False))

    if not any_succeeded:
        print("\nERROR: All About field updates failed.")
        sys.exit(2)


if __name__ == "__main__":
    main()
