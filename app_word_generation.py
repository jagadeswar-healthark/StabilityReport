# ==============================================================================
# WORD GENERATION MODULE
# ==============================================================================
# Source: Final_App_Stablility.py (Lines 559-869)
# This module handles Word document generation from extracted data.
# ==============================================================================

import re
import json
from collections import defaultdict
from io import BytesIO
from typing import List, Dict
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from app_config import MAP_JSON, BLANK_JSON
from app_data_processing import run_transformation

def set_cell_text(cell, text, bold=False, center=False):
    if text is None:
        text = ""
    elif not isinstance(text, str):
        text = str(text)
    text = text.encode("utf-8").decode("utf-8")
    cell.text = text
    for paragraph in cell.paragraphs:
        if center:
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in paragraph.runs:
            run.font.name = "Times New Roman"
            run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
            run.font.size = Pt(9.5)
            run.bold = bold

def parse_storage_from_title(title: str) -> str:
    m = re.search(r"Storage at\s+(.+)$", title or "")
    return m.group(1).strip() if m else (title or "").strip()

def _has_value(v) -> bool:
    if v is None:
        return False
    s = str(v).strip()
    return s not in ("", "N/A", "NA", "None", "TBD", "-")

def detect_present_months(tam_sections) -> list[int]:
    candidates = ["0", "1", "3", "6", "9", "12"]
    present = set()
    for section in tam_sections or []:
        for test in section.get("Tests", []) or []:
            months_map = test.get("Storage_Condition_Months", {}) or {}
            for mk in candidates:
                if _has_value(months_map.get(mk)):
                    present.add(int(mk))
    return sorted(present)

def add_header_rows(table, storage_label: str, months: list[int]):
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    total_cols = 2 + len(months)

    hdr = table.rows[0].cells
    set_cell_text(hdr[0], "Test / Analytical Method", bold=True)
    set_cell_text(hdr[1], "Preliminary Acceptance Criteria", bold=True)
    if months:
        set_cell_text(hdr[2], f"Storage at {storage_label}, # of Months:", bold=True)
        for c in range(3, total_cols):
            hdr[c].text = ""
    else:
        set_cell_text(hdr[2], f"Storage at {storage_label}", bold=True)

    hdr[0].merge(table.cell(1, 0))
    hdr[1].merge(table.cell(1, 1))
    if total_cols > 3:
        hdr[2].merge(hdr[total_cols - 1])

    months_row = table.rows[1].cells
    for i, m in enumerate(months):
        set_cell_text(months_row[2 + i], str(m), bold=True, center=True)

    for row in table.rows[:2]:
        for cell in row.cells:
            for p in cell.paragraphs:
                for r in p.runs:
                    r.bold = True

def set_column_widths(table, months_count: int):
    widths = [Inches(2.5), Inches(3.5)] + [Inches(0.9)] * months_count
    for row in table.rows:
        for idx, w in enumerate(widths):
            row.cells[idx].width = w

def add_hyperlink(paragraph, text, bookmark_name):
    """Add an internal hyperlink to a bookmark in the document."""
    hyperlink = OxmlElement('w:hyperlink')
    hyperlink.set(qn('w:anchor'), bookmark_name)
    
    new_run = OxmlElement('w:r')
    rPr = OxmlElement('w:rPr')
    
    # Set font
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:ascii'), 'Times New Roman')
    rFonts.set(qn('w:eastAsia'), 'Times New Roman')
    rFonts.set(qn('w:hAnsi'), 'Times New Roman')
    rPr.append(rFonts)
    
    # Set font size
    sz = OxmlElement('w:sz')
    sz.set(qn('w:val'), '19')  # 9.5pt = 19 half-points
    rPr.append(sz)
    
    # Set color to blue
    color = OxmlElement('w:color')
    color.set(qn('w:val'), '0000FF')
    rPr.append(color)
    
    # Add underline
    u = OxmlElement('w:u')
    u.set(qn('w:val'), 'single')
    rPr.append(u)
    
    new_run.append(rPr)
    
    # Add text with proper spacing
    text_elem = OxmlElement('w:t')
    text_elem.set(qn('xml:space'), 'preserve')
    text_elem.text = text
    new_run.append(text_elem)
    
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)
    return hyperlink

def generate_word_document(all_extracted_data: List[Dict], with_index: bool = False) -> BytesIO:
    """Generate Word document from extracted data."""
    
    # Load mapping and blank template
    with open(MAP_JSON, "r", encoding="utf-8") as f:
        mapping = json.load(f)
    PDF_TO_WORD = {}
    for item in mapping:
        pdf_keys = item["pdf_key"]
        word_key = item["word_key"]
        if isinstance(pdf_keys, list):
            for k in pdf_keys:
                PDF_TO_WORD[k] = word_key
        else:
            PDF_TO_WORD[pdf_keys] = word_key

    with open(BLANK_JSON, "r", encoding="utf-8") as f:
        blank_template = json.load(f)

    TIME_TO_MONTH = {
        "T = 0": "0", "T = 0 Month": "0",
        "T = 1 Month": "1", "T = 3 Month": "3",
        "T = 6 Month": "6", "T = 9 Month": "9", "T = 12 Month": "12"
    }

    # Process all files and collect all entries
    all_filled_entries = []
    table_counter = 1
    
    for file_data in all_extracted_data:
        filename = file_data.get("filename", "Unknown")
        lot_number = file_data.get("Lot Number", "N/A")
        raw_data = file_data.get("Raw Page Data", [])
        
        if not raw_data:
            continue
            
        # Transform data
        dynamic_data = run_transformation(raw_data, lot_number)
        
        for entry in dynamic_data:
            title = entry["Title"]
            time_points = entry.get("Time Points (months)", [])

            filled_data = json.loads(json.dumps(blank_template))
            tam_sections = filled_data["Test_Analytical_Method"]

            results = defaultdict(dict)
            for tp in time_points:
                t = tp.get("time", "").strip()
                month = TIME_TO_MONTH.get(t)
                if not month:
                    continue
                for pdf_key, value in tp.items():
                    if pdf_key == "time":
                        continue
                    word_key = PDF_TO_WORD.get(pdf_key)
                    if word_key and _has_value(value):
                        results[word_key][month] = str(value).replace("\n", " ")

            for section in tam_sections:
                for test in section["Tests"]:
                    word_key = test["Name"]
                    months_map = test["Storage_Condition_Months"]
                    if word_key in results:
                        for m, v in results[word_key].items():
                            if m in months_map:
                                months_map[m] = v

            all_filled_entries.append({
                "title": title,
                "data": {"Test_Analytical_Method": tam_sections},
                "filename": filename,
                "bookmark": f"table_{table_counter}"
            })
            table_counter += 1

    # Generate Word document
    doc = Document()
    
    # Add List of Tables - always show if there are multiple tables (even from single PDF)
    if len(all_filled_entries) > 1:
        # Create centered, bold, blue title
        title_para = doc.add_paragraph()
        title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        title_run = title_para.add_run("List of Tables")
        title_run.bold = True
        title_run.font.size = Pt(16)
        title_run.font.name = "Times New Roman"
        title_run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        # Set color to blue (RGB: 0, 0, 255)
        title_run.font.color.rgb = None  # Reset first
        rPr = title_run._element.rPr
        color = OxmlElement('w:color')
        color.set(qn('w:val'), '0000FF')
        rPr.append(color)
        
        doc.add_paragraph()  # Add spacing
        
        for idx, entry in enumerate(all_filled_entries, start=1):
            title = entry.get("title", f"Table {idx}")
            filename = entry.get("filename", "")
            bookmark = entry.get("bookmark", "")
            
            p = doc.add_paragraph()
            p.add_run(f"Table {idx}: ").bold = True
            
            # Add hyperlink
            add_hyperlink(p, title, bookmark)
            
            if filename:
                p.add_run(f" (from {filename})")
        
        doc.add_page_break()

    # Generate tables
    for idx, entry in enumerate(all_filled_entries, start=1):
        title = entry.get("title", f"Entry {idx}")
        tam_sections = entry.get("data", {}).get("Test_Analytical_Method", [])
        bookmark = entry.get("bookmark", "")

        # Add page break before each table except the first one
        # When with_index=True, first table comes after List of Tables
        if idx > 1:
            doc.add_page_break()
        
        # Add bookmark
        heading = doc.add_heading(title, level=1)
        run = heading.runs[0]
        tag = run._r
        start = OxmlElement('w:bookmarkStart')
        start.set(qn('w:id'), str(idx))
        start.set(qn('w:name'), bookmark)
        tag.addprevious(start)
        end = OxmlElement('w:bookmarkEnd')
        end.set(qn('w:id'), str(idx))
        tag.addnext(end)

        storage_label = parse_storage_from_title(title)
        months = detect_present_months(tam_sections)
        month_keys = [str(m) for m in months]

        if not months:
            doc.add_paragraph("No stability data available.").italic = True
            continue

        table = doc.add_table(rows=2, cols=2 + len(months))
        add_header_rows(table, storage_label, months)

        for section in tam_sections:
            category = section.get("Category", "")
            tests = section.get("Tests", [])

            cat_cells = table.add_row().cells
            set_cell_text(cat_cells[0], category, bold=True)
            for c in range(1, 2 + len(months)):
                cat_cells[0].merge(cat_cells[c])

            for test in tests:
                row = table.add_row().cells
                set_cell_text(row[0], test.get("Name", ""))

                crit = test.get("Preliminary_Acceptance_Criteria", "")
                crit_text = "\n".join(f"- {line}" for line in crit) if isinstance(crit, list) else crit
                set_cell_text(row[1], crit_text)

                values_by_month = test.get("Storage_Condition_Months", {}) or {}
                for i, mk in enumerate(month_keys):
                    val = values_by_month.get(mk, "")
                    set_cell_text(row[2 + i], "" if not _has_value(val) else val)

        set_column_widths(table, len(months))

    # Save to BytesIO
    output_buffer = BytesIO()
    doc.save(output_buffer)
    output_buffer.seek(0)
    return output_buffer
