# ==============================================================================
# ZIP FILE HANDLER MODULE
# ==============================================================================
# Source: Final_App_Stablility.py (Lines 874-885)
# This module handles ZIP file extraction.
# ==============================================================================

import zipfile
from io import BytesIO

def process_zip_file(zip_file):
    """Extract PDF files from ZIP."""
    extracted_files = []
    with zipfile.ZipFile(zip_file) as z:
        for filename in z.namelist():
            if filename.lower().endswith('.pdf'):
                with z.open(filename) as f:
                    file_bytes = BytesIO(f.read())
                    file_bytes.name = filename
                    file_bytes.type = "application/pdf"
                    extracted_files.append(file_bytes)
    return extracted_files
