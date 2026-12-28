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
EMAILS_LIST = ["info@acu.edu.eg"]
PHONE_NUMBER = "+20 2 38333078"
PHONE_FALLBACK = "19228"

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
    ("emails", EMAILS_LIST),
    ("phone", PHONE_NUMBER),
    ("description", DESCRIPTION_TEXT),
    ("general_info", GENERAL_INFO_TEXT),
    ("mission", MISSION_TEXT),
    ("location", LOCATION_OBJ),
]

COMPOSIO_FALLBACK_FIELDS = {"about", "description", "general_info", "website", "emails", "phone"}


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


def _post_graph_field(url: str, field: str, value: Any, token: str) -> tuple[bool, int, Any]:
    serialized = json.dumps(value, ensure_ascii=False) if isinstance(value, (list, dict)) else str(value)
    resp = requests.post(
        url,
        data={field: serialized, "access_token": token},
        timeout=REQUEST_TIMEOUT,
    )
    body = resp.json() if resp.content else {}
    ok = bool(resp.ok and body.get("success", True))
    return ok, resp.status_code, body


def _description_with_leadership(base_desc: str) -> str:
    header = "Department Leadership & Academic Scope"
    if header in base_desc:
        return base_desc
    block = f"{header}\n{GENERAL_INFO_TEXT}\n\n"
    anchor = "Editorial Positioning & Disclaimer"
    if anchor in base_desc:
        return base_desc.replace(anchor, block + anchor, 1)
    return base_desc + "\n\n" + f"{header}\n{GENERAL_INFO_TEXT}"


def main() -> None:
    parser = argparse.ArgumentParser(description="Update ACU PharmaceutX Hub Facebook Page About fields via official Meta Graph API.")
    parser.add_argument("--dry-run", action="store_true", help="Print planned About fields and lengths without modifying Facebook.")
    args = parser.parse_args()

    print("=== PLANNED FACEBOOK ABOUT FIELDS ===")
    for key, val in PAGE_FIELDS:
        val_str = json.dumps(val, ensure_ascii=False) if isinstance(val, (list, dict)) else str(val)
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
            ok, status_code, body = _post_graph_field(url, field, value, token)
            if ok:
                print(f"  [OK]   {field:14s} -> HTTP {status_code} {body}")
                results[field] = {"ok": True, "method": "graph_api", "body": body}
                any_succeeded = True
                continue

            err_msg = body.get("error", {}).get("message") or str(body)
            print(f"  [FAIL] {field:14s} -> HTTP {status_code}: {err_msg}")
            results[field] = {"ok": False, "method": "graph_api", "status": status_code, "error": err_msg}
        except Exception as exc:
            err_msg = str(exc)
            print(f"  [ERR]  {field:14s} -> {err_msg}")
            results[field] = {"ok": False, "method": "graph_api", "error": err_msg}

        # Secondary phone fallback (ACU hotline 19228) before Composio fallback
        if field == "phone":
            try:
                ok_fb, status_fb, body_fb = _post_graph_field(url, field, PHONE_FALLBACK, token)
                if ok_fb:
                    print(f"  [OK]   {field:14s} (hotline {PHONE_FALLBACK}) -> HTTP {status_fb} {body_fb}")
                    results[field] = {"ok": True, "method": "graph_api_hotline_fallback", "body": body_fb}
                    any_succeeded = True
                    continue
                err_fb = body_fb.get("error", {}).get("message") or str(body_fb)
                print(f"  [FAIL] {field:14s} (hotline {PHONE_FALLBACK}) -> HTTP {status_fb}: {err_fb}")
            except Exception as exc_fb:
                print(f"  [ERR]  {field:14s} (hotline {PHONE_FALLBACK}) -> {exc_fb}")

        if field in COMPOSIO_FALLBACK_FIELDS:
            try:
                fb_val = PHONE_FALLBACK if field == "phone" else value
                fb_data = client.execute_tool(
                    "FACEBOOK_UPDATE_PAGE_SETTINGS",
                    {"page_id": pid, field: fb_val},
                    thought=f"Update {field} on ACU PharmaceutX Hub Facebook Page About tab.",
                )
                print(f"  [OK]   {field:14s} -> Composio FACEBOOK_UPDATE_PAGE_SETTINGS fallback succeeded: {fb_data}")
                results[field] = {"ok": True, "method": "composio_fallback", "body": fb_data}
                any_succeeded = True
            except Exception as fb_exc:
                print(f"  [FAIL] {field:14s} -> Composio fallback error: {fb_exc}")
                results[field]["composio_fallback_error"] = str(fb_exc)

    # Automatic fallback for Item 3: if Meta restricts general_info for this Page category,
    # include Department Leadership & Academic Scope cleanly inside Description so it is live immediately.
    if not results.get("general_info", {}).get("ok"):
        print("\n=== GENERAL_INFO RESTRICTED -> EMBEDDING LEADERSHIP & ACADEMIC SCOPE IN DESCRIPTION ===")
        enriched_desc = _description_with_leadership(DESCRIPTION_TEXT)
        ok_d, status_d, body_d = _post_graph_field(url, "description", enriched_desc, token)
        if ok_d:
            print(f"  [OK]   description (enriched with Leadership & Scope) -> HTTP {status_d} {body_d}")
            results["description_enriched"] = {"ok": True, "method": "graph_api", "body": body_d}
            any_succeeded = True
        else:
            err_d = body_d.get("error", {}).get("message") or str(body_d)
            print(f"  [FAIL] description (enriched) -> HTTP {status_d}: {err_d}")
            results["description_enriched"] = {"ok": False, "error": err_d}

    print("\n=== LIVE READ-BACK VERIFICATION ===")
    live = _verify_readback(pid, token, version)
    print(json.dumps(live, indent=2, ensure_ascii=False))

    if not any_succeeded:
        print("\nERROR: All About field updates failed.")
        sys.exit(2)


if __name__ == "__main__":
    main()
