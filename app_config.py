# ==============================================================================
# CONFIGURATION MODULE
# ==============================================================================
# Source: Final_App_Stablility.py (Lines 38-53)
# This module contains environment loading, configuration variables, and logging setup.
# ==============================================================================

import os
import logging
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API Configuration
API_KEY      = os.getenv("AZURE_KEY", "6cf1605be3eb48d9b10992cdf642d9bd")
DEPLOYMENT   = "gemini-2.0-flash"
BASE_URL     = f"https://api.geneai.thermofisher.com/dev/gemini/deployments/{DEPLOYMENT}"
POPPLER_PATH = r"C:\Stability\poppler-24.08.0\poppler-24.08.0\Library\bin"
TMP_IMG      = "tmp_page.jpg"
HEADERS      = {"api-key": API_KEY}

# Mapping files
BLANK_JSON   = r"C:\Stability\TFS\Stability_report\word_blank_data.json"
MAP_JSON     = r"C:\Stability\TFS\Stability_report\PDF_WORD_MAP_E07518.JSON"

# Logging configuration
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
