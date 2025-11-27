#!/usr/bin/env python
# ==============================================================================
# RUN FILE - Main Execution Entry Point
# ==============================================================================
# This is the main entry point that executes the Streamlit application.
# All modules are imported through app_streamlit_ui.py which orchestrates
# the complete flow of the application.
# 
# Usage:
#   streamlit run run.py
# ==============================================================================

# Execute the Streamlit UI module code
if __name__ == "__main__":
    exec(open("app_streamlit_ui.py", encoding="utf-8").read())
else:
    exec(open("app_streamlit_ui.py", encoding="utf-8").read())
