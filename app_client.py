# ==============================================================================
# CLIENT INITIALIZATION MODULE
# ==============================================================================
# Source: Final_App_Stablility.py (Lines 56-61)
# This module initializes the Azure OpenAI client.
# ==============================================================================

import logging
from openai import OpenAI
from app_config import BASE_URL, HEADERS

# OpenAI Client initialization
try:
    client = OpenAI(base_url=BASE_URL, api_key="", default_headers=HEADERS)
except Exception as e:
    logging.error(f"Failed to initialize OpenAI client: {e}")
    client = None
