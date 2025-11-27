# ==============================================================================
# IMPORTS MODULE
# ==============================================================================
# Source: Final_App_Stablility.py (Lines 11-33)
# This module contains all the required imports for the application.
# ==============================================================================

import os
import re
import json
import base64
import logging
import zipfile
import tempfile
from io import BytesIO
from datetime import datetime
from collections import defaultdict
from typing import Any, Dict, List, Optional

import streamlit as st
from pdf2image import convert_from_path
from openai import OpenAI
from dotenv import load_dotenv
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import lxml.etree as ET
