# ==============================================================================
# PDF EXTRACTION MODULE
# ==============================================================================
# Source: Final_App_Stablility.py (Lines 456-554)
# This module handles PDF data extraction using VLM client.
# ==============================================================================

import os
import base64
import json
import logging
import tempfile
from typing import Dict, Any
from pdf2image import convert_from_path
from app_config import POPPLER_PATH, TMP_IMG, DEPLOYMENT
from app_client import client
from app_prompts import BATCH_PROMPT, RESULT_PROMPT

def extract_pdf_data(pdf_bytes: bytes, filename: str, progress_callback=None) -> Dict[str, Any]:
    """Extract stability data from PDF bytes."""
    if not client:
        logging.error("VLM client not initialized.")
        return {"Batch Number": "N/A", "Lot Number": "N/A", "Raw Page Data": [], "filename": filename}

    logging.info(f"Starting PDF processing for {filename}")
    
    # Save bytes to temporary file for pdf2image
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_pdf:
        tmp_pdf.write(pdf_bytes)
        tmp_pdf_path = tmp_pdf.name

    try:
        pages = convert_from_path(tmp_pdf_path, poppler_path=POPPLER_PATH)
    except Exception as e:
        logging.error(f"PDF conversion error: {e}")
        os.unlink(tmp_pdf_path)
        return {"Batch Number": "N/A", "Lot Number": "N/A", "Raw Page Data": [], "filename": filename}

    batch_number = "N/A"
    lot_number = "N/A"
    raw_tables_extracted = []

    for idx, img in enumerate(pages):
        if progress_callback:
            progress_callback(idx + 1, len(pages), filename)
        
        logging.info(f"Processing page {idx} of {filename}...")
        img.save(TMP_IMG, "JPEG")
        b64 = base64.b64encode(open(TMP_IMG, "rb").read()).decode()
        data_url = f"data:image/jpeg;base64,{b64}"

        if idx == 0:
            try:
                messages = [
                    {"role": "user", "content": [
                        {"type": "text", "text": BATCH_PROMPT},
                        {"type": "image_url", "image_url": {"url": data_url}}
                    ]}
                ]
                resp = client.chat.completions.create(
                    model=DEPLOYMENT,
                    messages=messages,
                    max_tokens=300,
                    temperature=0.1
                )
                txt = resp.choices[0].message.content.strip()
                txt = txt.replace("```json", "").replace("```", "").strip()
                meta = json.loads(txt)
                batch_number = meta.get("Batch", "N/A")
                lot_number = meta.get("Lot", "N/A")
                logging.info(f"Extracted metadata: Batch={batch_number}, Lot={lot_number}")
            except Exception as e:
                logging.warning(f"Metadata extraction error: {e}")

        try:
            messages = [
                {"role": "user", "content": [
                    {"type": "text", "text": RESULT_PROMPT},
                    {"type": "image_url", "image_url": {"url": data_url}}
                ]}
            ]
            resp = client.chat.completions.create(
                model=DEPLOYMENT,
                messages=messages,
                max_tokens=2000,
                temperature=0.1
            )
            txt = resp.choices[0].message.content.strip()
            txt = txt.replace("```json", "").replace("```", "").strip()
            result = json.loads(txt)
            if result.get("skip"):
                logging.info(f"Page {idx} skipped.")
            else:
                result["page"] = idx
                raw_tables_extracted.append(result)
                logging.info(f"Page {idx} extracted successfully.")
        except Exception as e:
            logging.warning(f"Page {idx} extraction error: {e}")

    os.unlink(tmp_pdf_path)
    try:
        os.unlink(TMP_IMG)
    except:
        pass

    return {
        "Batch Number": batch_number,
        "Lot Number": lot_number,
        "Raw Page Data": raw_tables_extracted,
        "filename": filename
    }
