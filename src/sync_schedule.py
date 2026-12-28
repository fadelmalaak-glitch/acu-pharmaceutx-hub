"""Sync department co-authors, verified faculty titles, and export styled Excel workbook.

Updates acu_pharmaceutics_queue.csv (Facebook-only schema) and generates
acu_pharmaceutics_queue.xlsx with two professionally styled sheets:
  1. Publishing_Schedule (all 68 publications, Facebook captions, status colors, DOIs)
  2. Faculty_Directory   (all 15 verified ACU Pharmaceutics members & paper counts)
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from config import (
    FACEBOOK_PAGE_URL,
    FACULTY_DIRECTORY_PATH,
    QUEUE_CSV_PATH,
    QUEUE_XLSX_PATH,
    WEEKLY_QUEUE_CSV_PATH,
    ensure_dirs,
    get_logger,
    load_faculty_directory,
    load_queue,
    load_weekly_queue,
    parse_researchers_and_degrees,
    save_queue,
    sort_papers_newest_first,
)

logger = get_logger("sync_schedule")

# Explicit co-author & title corrections verified from OpenAlex/Crossref/PubMed & department confirmation
# Active ACU Pharmaceutics roster only (departed faculty excluded per department confirmation)
JOINT_UPDATES: dict[str, dict[str, str]] = {
    # --- 3-AUTHOR ACU PHARMACEUTICS DEPARTMENT PAPERS ---
    "PHX-008": {
        "Researchers": "Ghada Abdelsabour Moubarak; Alaa Hamed Salama; Shahinaze Amry Aly Fouad",
        "Department_Authors_Count": "3",
        "Joint_Paper": "Yes",
    },
    "PHX-009": {
        "Researchers": "Alaa Hamed Salama; Shahinaze Amry Aly Fouad; Ghada Abdelsabour Moubarak",
        "Department_Authors_Count": "3",
        "Joint_Paper": "Yes",
    },
    "PHX-017": {
        "Researchers": "Shaymaa Mohamed ElHady; Samar Mamdouh Kamal Abouelatta; Amal Saber Mohamed Abu El-Enin",
        "Department_Authors_Count": "3",
        "Joint_Paper": "Yes",
    },
    "PHX-023": {
        "Researchers": "Hala Nehad Elshagea; Rana Refaat Makar; Alaa Hamed Salama",
        "Department_Authors_Count": "3",
        "Joint_Paper": "Yes",
    },
    "PHX-030": {
        "Researchers": "Hala Nehad Elshagea; Rana Refaat Makar; Alaa Hamed Salama",
        "Department_Authors_Count": "3",
        "Joint_Paper": "Yes",
    },
    "PHX-035": {
        "Researchers": "Reem Ragaey Ibrahim; Samar Mamdouh Kamal Abouelatta; Aya Mohamed Adel Elfouly",
        "Department_Authors_Count": "3",
        "Joint_Paper": "Yes",
    },
    # --- REVERTED TO ACTIVE ACU AUTHORS ONLY (DEPARTED FACULTY REMOVED) ---
    "PHX-002": {
        "Researchers": "Moustafa Said Ibrahim Ali",
        "Department_Authors_Count": "1",
        "Joint_Paper": "No",
    },
    "PHX-013": {
        "Researchers": "Kholoud Mohy Eldeen Ali",
        "Department_Authors_Count": "1",
        "Joint_Paper": "No",
    },
    "PHX-015": {
        "Researchers": "Reem Ragaey Ibrahim; Samar Mamdouh Kamal Abouelatta",
        "Department_Authors_Count": "2",
        "Joint_Paper": "Yes",
    },
    "PHX-036": {
        "Researchers": "Moustafa Said Ibrahim Ali",
        "Department_Authors_Count": "1",
        "Joint_Paper": "No",
    },
    "PHX-037": {
        "Researchers": "Reem Ragaey Ibrahim",
        "Department_Authors_Count": "1",
        "Joint_Paper": "No",
    },
    "PHX-041": {
        "Researchers": "Samar Mamdouh Kamal Abouelatta",
        "Department_Authors_Count": "1",
        "Joint_Paper": "No",
    },
    # --- 2-AUTHOR ACU PHARMACEUTICS DEPARTMENT PAPERS (VERIFIED / CORRECTED) ---
    "PHX-018": {
        "Researchers": "Amal Saber Mohamed Abu El-Enin; Shaimaa Hassan AbdElaziz",
        "Department_Authors_Count": "2",
        "Joint_Paper": "Yes",
        "Title": "Enhancing the bioavailability and targeting of etoposide as a potential small cell Lung Cancer treatment",
    },
    "PHX-031": {
        "Researchers": "Shery Adel; Reem Ragaey Ibrahim",
        "Department_Authors_Count": "2",
        "Joint_Paper": "Yes",
        "Title": "Fabrication and optimization of itraconazole-loaded zein-based nanoparticles in coated capsules as a promising colon-targeting approach pursuing opportunistic fungal infections",
    },
    "PHX-034": {
        "Researchers": "Shery Adel; Reem Ragaey Ibrahim",
        "Department_Authors_Count": "2",
        "Joint_Paper": "Yes",
        "Title": "Exploiting itraconazole-loaded nanomixed micelles in coated capsules as efficient colon-targeted delivery system for improved antifungal and potential anticancer efficacy",
    },
    "PHX-039": {
        "Researchers": "Ghada Abdelsabour Moubarak; Alaa Hamed Salama",
        "Department_Authors_Count": "2",
        "Joint_Paper": "Yes",
    },
    "PHX-048": {
        "Researchers": "Shahinaze Amry Aly Fouad; Fady Adel Malaak",
        "Department_Authors_Count": "2",
        "Joint_Paper": "Yes",
    },
    "PHX-054": {
        "Researchers": "Shahinaze Amry Aly Fouad; Fady Adel Malaak",
        "Department_Authors_Count": "2",
        "Joint_Paper": "Yes",
    },
    "PHX-060": {
        "Researchers": "Fady Adel Malaak; Shahinaze Amry Aly Fouad",
        "Department_Authors_Count": "2",
        "Joint_Paper": "Yes",
    },
}


def sync_csv_with_faculty_and_updates() -> int:
    """Apply co-author updates, clean Facebook-only image paths, and sync verified titles."""
    df = load_queue(QUEUE_CSV_PATH)
    updated_rows = 0

    for idx, row in df.iterrows():
        post_id = str(row["Post_ID"]).strip()
        changed = False

        if post_id in JOINT_UPDATES:
            for col, val in JOINT_UPDATES[post_id].items():
                if str(df.at[idx, col]).strip() != val:
                    df.at[idx, col] = val
                    changed = True

        # Sync canonical names & verified academic titles from faculty_directory.json
        entries = parse_researchers_and_degrees(
            df.at[idx, "Researchers"], df.at[idx, "Degrees"]
        )
        canonical_researchers = "; ".join(e["name"] for e in entries)
        synced_degrees = "; ".join(e["degree"] for e in entries)
        author_count = str(len(entries))
        joint_flag = "Yes" if len(entries) >= 2 else "No"

        for col, new_val in (
            ("Researchers", canonical_researchers),
            ("Degrees", synced_degrees),
            ("Department_Authors_Count", author_count),
            ("Joint_Paper", joint_flag),
        ):
            if str(df.at[idx, col]).strip() != new_val:
                df.at[idx, col] = new_val
                changed = True

        # Keep Image_Path Facebook-only
        img_raw = str(df.at[idx, "Image_Path"]).strip()
        if ";" in img_raw:
            fb_parts = [p.strip() for p in img_raw.split(";") if "facebook" in p.lower()]
            fb_only = fb_parts[0] if fb_parts else ""
            if img_raw != fb_only:
                df.at[idx, "Image_Path"] = fb_only
                changed = True

        if changed:
            updated_rows += 1

    df = sort_papers_newest_first(df)
    save_queue(df, QUEUE_CSV_PATH)
    logger.info("Synced & sorted %s newest-to-oldest (%d rows updated, %d total rows, Facebook-only schema).", QUEUE_CSV_PATH.name, updated_rows, len(df))
    return updated_rows


def export_excel_workbook(xlsx_path: Path = QUEUE_XLSX_PATH) -> Path:
    """Export styled multi-tab Excel workbook (Publishing_Schedule + Faculty_Directory)."""
    ensure_dirs()
    df = load_queue(QUEUE_CSV_PATH)
    raw_dir = json.loads(FACULTY_DIRECTORY_PATH.read_text(encoding="utf-8"))
    members: list[dict[str, Any]] = raw_dir.get("members", [])

    # Count papers per canonical member
    paper_counts: Counter[str] = Counter()
    joint_counts: Counter[str] = Counter()
    for _, r in df.iterrows():
        is_joint = str(r.get("Joint_Paper", "")).strip().lower() == "yes"
        for name in [n.strip() for n in str(r.get("Researchers", "")).split(";") if n.strip()]:
            paper_counts[name] += 1
            if is_joint:
                joint_counts[name] += 1

    wb = Workbook()
    ws = wb.active
    ws.title = "Publishing_Schedule"

    # Palette matching ACU PharmaceutX Hub
    emerald_fill = PatternFill("solid", fgColor="0A3B2D")
    gold_fill = PatternFill("solid", fgColor="F6F0E1")
    zebra_fill = PatternFill("solid", fgColor="FAFBF9")
    status_fills = {
        "PENDING_APPROVAL": PatternFill("solid", fgColor="FFF4DC"),
        "APPROVED": PatternFill("solid", fgColor="E3F6EC"),
        "PUBLISHED": PatternFill("solid", fgColor="E4EFFB"),
        "PENDING_DRAFT": PatternFill("solid", fgColor="F1F3F2"),
    }
    joint_fill = PatternFill("solid", fgColor="EFE6CE")

    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    title_font = Font(name="Georgia", size=14, bold=True, color="0A3B2D")
    subtitle_font = Font(name="Calibri", size=10, italic=True, color="4C605A")
    body_font = Font(name="Calibri", size=10, color="182420")
    bold_font = Font(name="Calibri", size=10, bold=True, color="0A3B2D")
    thin_border = Border(
        left=Side(style="thin", color="DCE2DF"),
        right=Side(style="thin", color="DCE2DF"),
        top=Side(style="thin", color="DCE2DF"),
        bottom=Side(style="thin", color="DCE2DF"),
    )

    # Top title banner rows
    ws.merge_cells("A1:R1")
    ws["A1"] = "ACU PharmaceutX Hub — Facebook Publishing Schedule (Department of Pharmaceutics & Pharmaceutical Technology)"
    ws["A1"].font = title_font
    ws["A1"].fill = gold_fill
    ws["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 28

    ws.merge_cells("A2:R2")
    ws["A2"] = f"Official Platform: Facebook ONLY ({FACEBOOK_PAGE_URL})  |  Cadence: Mon & Thu (Africa/Cairo, 7–38 min jitter)  |  Change Approval_Status to APPROVED to authorize publishing."
    ws["A2"].font = subtitle_font
    ws["A2"].fill = gold_fill
    ws["A2"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[2].height = 20

    headers = list(df.columns)
    ws.row_dimensions[3].height = 26
    for col_idx, col_name in enumerate(headers, start=1):
        cell = ws.cell(row=3, column=col_idx, value=col_name)
        cell.font = header_font
        cell.fill = emerald_fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = thin_border

    for r_offset, (_, row) in enumerate(df.iterrows(), start=4):
        ws.row_dimensions[r_offset].height = 38 if str(row.get("Facebook_Caption", "")).strip() else 28
        for col_idx, col_name in enumerate(headers, start=1):
            val = str(row.get(col_name, ""))
            cell = ws.cell(row=r_offset, column=col_idx, value=val)
            cell.font = bold_font if col_name == "Post_ID" else body_font
            cell.border = thin_border
            cell.alignment = Alignment(
                horizontal="center" if col_name in ("Post_ID", "Department_Authors_Count", "Joint_Paper", "IF", "Quartile", "Year", "Planned_Publish_Date", "Approval_Status") else "left",
                vertical="center",
                wrap_text=True,
            )
            if col_name == "Approval_Status" and val.upper() in status_fills:
                cell.fill = status_fills[val.upper()]
                cell.font = Font(name="Calibri", size=10, bold=True, color="182420")
            elif col_name == "Joint_Paper" and val.lower() == "yes":
                cell.fill = joint_fill
                cell.font = bold_font
            elif r_offset % 2 == 1:
                cell.fill = zebra_fill

    col_widths = {
        "Post_ID": 11,
        "Researchers": 34,
        "Department_Authors_Count": 12,
        "Joint_Paper": 11,
        "Degrees": 34,
        "Title": 52,
        "IF": 8,
        "Quartile": 10,
        "Journal": 32,
        "Pub_Date": 14,
        "Year": 8,
        "DOI": 34,
        "Link": 34,
        "Planned_Publish_Date": 16,
        "Approval_Status": 20,
        "Facebook_Caption": 56,
        "Image_Path": 32,
        "FB_Post_ID": 22,
    }
    for col_idx, col_name in enumerate(headers, start=1):
        ws.column_dimensions[get_column_letter(col_idx)].width = col_widths.get(col_name, 18)

    ws.freeze_panes = "C4"
    ws.auto_filter.ref = f"A3:{get_column_letter(len(headers))}{len(df) + 3}"

    # ------------------------------------------------------------------
    # Sheet 2: Verified Faculty & Teaching Staff Directory
    # ------------------------------------------------------------------
    teaching_assistants: list[dict[str, Any]] = raw_dir.get("teaching_assistants", [])
    ws_fac = wb.create_sheet(title="Faculty_Directory")
    ws_fac.merge_cells("A1:J1")
    ws_fac["A1"] = "ACU Pharmaceutics Department — Verified Academic & Teaching Staff Directory"
    ws_fac["A1"].font = title_font
    ws_fac["A1"].fill = gold_fill
    ws_fac["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws_fac.row_dimensions[1].height = 28

    fac_headers = [
        "Canonical Name",
        "Post Prefix",
        "Verified Academic Title",
        "Administrative Role",
        "Degree Label",
        "Papers in Queue",
        "Joint Papers",
        "ORCID / Email",
        "Research Focus",
        "Verification / Action Note",
    ]
    ws_fac.row_dimensions[2].height = 25
    for idx, h in enumerate(fac_headers, start=1):
        c = ws_fac.cell(row=2, column=idx, value=h)
        c.font = header_font
        c.fill = emerald_fill
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = thin_border

    all_staff = list(members) + [
        {
            "canonical_name": ta["canonical_name"],
            "prefix": ta.get("prefix", "TA"),
            "academic_title": ta.get("academic_title", "Teaching Assistant"),
            "administrative_role": "",
            "degree_label": "B.Pharm./Teaching Assistant",
            "orcid": "",
            "email": "",
            "research_focus": "",
            "verification_source": ta.get("verification_source", ""),
            "needs_rank_confirmation": False,
        }
        for ta in teaching_assistants
    ]

    for row_i, m in enumerate(all_staff, start=3):
        name = m["canonical_name"]
        contact = " | ".join(p for p in (m.get("orcid", ""), m.get("email", "")) if p)
        note = m.get("confirmation_note") or m.get("verification_source", "")
        vals = [
            name,
            m.get("prefix", "Dr."),
            m.get("academic_title", ""),
            m.get("administrative_role", ""),
            m.get("degree_label", ""),
            paper_counts.get(name, 0),
            joint_counts.get(name, 0),
            contact,
            m.get("research_focus", ""),
            note,
        ]
        ws_fac.row_dimensions[row_i].height = 30
        needs_confirm = bool(m.get("needs_rank_confirmation"))
        for col_i, val in enumerate(vals, start=1):
            c = ws_fac.cell(row=row_i, column=col_i, value=val)
            c.font = bold_font if col_i in (1, 2, 4) and val else body_font
            c.border = thin_border
            c.alignment = Alignment(
                horizontal="center" if col_i in (2, 6, 7) else "left",
                vertical="center",
                wrap_text=True,
            )
            if needs_confirm:
                c.fill = status_fills["PENDING_APPROVAL"]
            elif row_i % 2 == 1:
                c.fill = zebra_fill

    fac_widths = [32, 13, 30, 34, 24, 14, 13, 28, 44, 48]
    for idx, w in enumerate(fac_widths, start=1):
        ws_fac.column_dimensions[get_column_letter(idx)].width = w
    ws_fac.freeze_panes = "B3"

    # Sheet 3 (placed first): Weekly 6-Pathway Cloud Calendar
    if WEEKLY_QUEUE_CSV_PATH.exists():
        wdf = load_weekly_queue()
        ws_wk = wb.create_sheet("Weekly_6Pathway_Calendar", 0)
        ws_wk.views.sheetView[0].showGridLines = True
        wk_cols = [
            "Schedule_ID",
            "Week",
            "Day",
            "Planned_Publish_Date",
            "Pathway_Code",
            "Pathway_Name",
            "Template_Code",
            "Source_Post_ID",
            "Topic",
            "Approval_Status",
            "Facebook_Caption",
            "Image_Path",
            "FB_Post_ID",
            "Permalink_URL",
        ]
        ws_wk.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(wk_cols))
        t_cell = ws_wk.cell(
            row=1,
            column=1,
            value=f"ACU PharmaceutX Hub — Cloud 6-Pathway Weekly Calendar (Mon & Thu · 7:00–8:30 PM Cairo) | {FACEBOOK_PAGE_URL}",
        )
        t_cell.font = Font(name="Calibri", size=13, bold=True, color="FFFFFF")
        t_cell.fill = PatternFill("solid", fgColor="0B3D2E")
        t_cell.alignment = Alignment(horizontal="left", vertical="center")
        ws_wk.row_dimensions[1].height = 30

        ws_wk.row_dimensions[2].height = 24
        for ci, col_name in enumerate(wk_cols, start=1):
            hc = ws_wk.cell(row=2, column=ci, value=col_name.replace("_", " "))
            hc.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
            hc.fill = PatternFill("solid", fgColor="145A44")
            hc.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            hc.border = thin_border

        for ri, wrow in enumerate(wdf.to_dict(orient="records"), start=3):
            ws_wk.row_dimensions[ri].height = 46
            st = str(wrow.get("Approval_Status", "")).strip().upper()
            for ci, col_name in enumerate(wk_cols, start=1):
                val = str(wrow.get(col_name, ""))
                c = ws_wk.cell(row=ri, column=ci, value=val)
                c.font = bold_font if col_name in ("Schedule_ID", "Pathway_Code", "Approval_Status") else body_font
                c.border = thin_border
                c.alignment = Alignment(
                    horizontal="center" if col_name in ("Schedule_ID", "Week", "Day", "Planned_Publish_Date", "Pathway_Code", "Template_Code", "Source_Post_ID", "Approval_Status") else "left",
                    vertical="center",
                    wrap_text=True,
                )
                if col_name == "Approval_Status" and st in status_fills:
                    c.fill = status_fills[st]
                elif ri % 2 == 1:
                    c.fill = zebra_fill

        wk_widths = [13, 10, 7, 15, 11, 26, 12, 12, 38, 18, 52, 30, 22, 32]
        for idx, w in enumerate(wk_widths, start=1):
            ws_wk.column_dimensions[get_column_letter(idx)].width = w
        ws_wk.freeze_panes = "B3"

    try:
        wb.save(xlsx_path)
        logger.info("Exported formatted Excel workbook -> %s", xlsx_path)
        return xlsx_path
    except PermissionError:
        alt_xlsx = xlsx_path.with_name(xlsx_path.stem + "_updated.xlsx")
        wb.save(alt_xlsx)
        logger.warning(
            "Could not overwrite %s (locked by Excel). Saved updated workbook to %s.",
            xlsx_path.name,
            alt_xlsx.name,
        )
        return alt_xlsx


def main() -> None:
    sync_csv_with_faculty_and_updates()
    export_excel_workbook()


if __name__ == "__main__":
    main()
