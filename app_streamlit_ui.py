# ==============================================================================
# STREAMLIT UI MODULE
# ==============================================================================
# Source: Final_App_Stablility.py (Lines 890-1059)
# This module contains the Streamlit web interface with enhanced features:
# - Generate Document button in sidebar
# - Homepage image on initial load
# - Session state management
# ==============================================================================

import os
import streamlit as st
from app_zip_handler import process_zip_file
from app_pdf_extraction import extract_pdf_data
from app_word_generation import generate_word_document
from app_data_processing import run_transformation

# -------------------------------------------------------------------------
# Sidebar with ThermoFisher logo
# -------------------------------------------------------------------------
st.sidebar.markdown(
    """
    <style>
    /* Remove padding around sidebar logo */
    [data-testid="stSidebar"] {
        padding-top: 1rem;
    }
    [data-testid="stSidebar"] [data-testid="stImage"] {
        margin-top: 0rem;
        margin-bottom: 0rem;
    }
    .sidebar .sidebar-content img {
        width: 100%;
        height: auto;
    }
    </style>
    """,
    unsafe_allow_html=True,
)
st.sidebar.image("thermofisher_logo.png")
st.sidebar.markdown("---")

# Initialize session state for showing the UI
if 'show_ui' not in st.session_state:
    st.session_state.show_ui = False

# Generate Document button in sidebar
if st.sidebar.button("Generate Document"):
    st.session_state.show_ui = True

# Show homepage image or main UI based on session state
if not st.session_state.show_ui:
    # Display homepage image with proper sidebar preservation
    st.markdown("""
        <style>
        /* Keep sidebar visible and intact */
        [data-testid="stSidebar"] {
            background-color: #f0f2f6 !important;
            height: 100vh !important;
        }
        /* Minimal padding adjustments for homepage */
        .block-container {
            padding-top: 3rem;
        }
        /* Image styling for proper fit */
        [data-testid="stImage"] img {
            width: 100%;
            height: auto;
            max-height: 80vh;
            object-fit: contain;
        }
        </style>
    """, unsafe_allow_html=True)
    
    if os.path.exists("Stability_Report_Generator_Homepage.png"):
        st.image("Stability_Report_Generator_Homepage.png",width= 700)
    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        with st.expander("📄 How to Use Stability Report Generator"):
            st.markdown("""
                1. Click **Generate Document** in the sidebar  
                2. Upload your stability report **PDF(s)** or a **ZIP** file  
                3. Click **Generate Stability Report**  
                4. Wait for the blue progress bar to finish  
                5. Download your formatted **Word document**
                """)

    with col2:
        with st.expander("✨ Key Features"):
            st.markdown("""
                - Fully automated table extraction from stability PDFs
                - Supports single PDF, multiple PDFs, and ZIP uploads
                - Real-time animated progress feedback
                - Generates clean, submission-ready Word (.docx) reports
                - Auto-combines multiple lots with Table of Contents
                - Smart filename using Lot Number (e.g., stability_report_AB12345.docx)
                - Fast, secure, and runs entirely in your browser
                """)
    st.stop()

# Main content (shown after Generate Document is clicked)
st.title("Stability Report Generator")
st.write("Upload a PDF, multiple PDFs, or a ZIP file of stability reports.")

uploaded_files = st.file_uploader(
    "Upload input Documents or ZIP file", 
    type=["pdf", "zip"], 
    accept_multiple_files=True
)

pdf_files = []
if uploaded_files:
    for file in uploaded_files:
        if file.type == "application/zip":
            st.info(f"Processing ZIP file: {file.name}")
            extracted = process_zip_file(file)
            pdf_files.extend(extracted)
            st.success(f"Extracted {len(extracted)} PDF(s) from {file.name}")
        else:
            pdf_files.append(file)

if pdf_files:
    st.write(f"**Total PDF documents ready for processing: {len(pdf_files)}**")
    for file in pdf_files:
        st.write(f"- {file.name}")

# Custom CSS for animated blue progress bar
st.markdown("""
<style>
    /* Animated progress bar container - darker blue shimmer */
    .stProgress > div > div > div > div {
        background: linear-gradient(
            90deg,
            rgba(30, 144, 255, 0.2) 0%,
            rgba(30, 144, 255, 0.4) 50%,
            rgba(30, 144, 255, 0.2) 100%
        );
        background-size: 200% 100%;
        animation: shimmer 2s infinite linear;
    }
    
    /* Progress bar fill - same blue as percentage text */
    .stProgress > div > div > div > div > div {
        background-color: #1E90FF !important;
        background: #1E90FF !important;
    }
    
    @keyframes shimmer {
        0% {
            background-position: 200% 0;
        }
        100% {
            background-position: -200% 0;
        }
    }
    
    /* Status text styling */
    .progress-status {
        text-align: center;
        font-size: 14px;
        color: #0066CC;
        font-weight: 500;
        margin-top: 5px;
    }
    
    /* Percentage text styling */
    .progress-percentage {
        text-align: center;
        font-size: 18px;
        color: #1E90FF;
        font-weight: bold;
        margin-top: 8px;
    }
</style>
""", unsafe_allow_html=True)

# Progress bar placeholder
progress_placeholder = st.empty()
percentage_placeholder = st.empty()
status_placeholder = st.empty()

# Reference document uploader with download button
col1, col2 = st.columns([3, 1])
with col1:
    reference_file = st.file_uploader(
        "Upload reference Documents (optional)", 
        type=["pdf"],
        key="reference_uploader"
    )
with col2:
    st.markdown("<br>", unsafe_allow_html=True)  # Spacing to align with uploader
    st.markdown("""
        <a href="https://thermofisher-my.sharepoint.com/:w:/p/meghanshu_bhatia/EStr5sL3a4BFpX96OE_LQS4B2iRl2BqhEEAu1t96ZDt93g?e=xgTNXE">
            <button style="
                background-color: #f0f2f6;
                border: 1px solid #d0d0d0;
                border-radius: 0.25rem;
                padding: 0.4rem 0.8rem;
                cursor: pointer;
                font-size: 14px;
                width: 100%;
                text-align: center;
            ">
                📥 Download <br/>Reference File
            </button>
        </a>
    """, unsafe_allow_html=True)

# Show popup message if reference file is uploaded
if reference_file:
    st.warning("⚠️ **Additional functionality coming soon!**")
    st.info("The reference document upload feature is currently under development. Please check back in a future update.")
    # Clear the uploader by showing another message
    st.markdown("---")

if st.button("Generate Stability Report"):
    if not pdf_files:
        st.error("Please upload at least one PDF document.")
    else:
        try:
            all_extracted_data = []
            
            # Process each PDF
            total_files = len(pdf_files)
            for file_idx, pdf_file in enumerate(pdf_files, start=1):
                status_placeholder.info(f"📄 Processing file {file_idx}/{total_files}: **{pdf_file.name}**")
                
                pdf_bytes = pdf_file.read()
                
                # Create progress callback
                progress_bar = progress_placeholder.progress(0)
                
                def update_progress(page_num, total_pages, filename):
                    progress = (page_num / total_pages)
                    overall_progress = ((file_idx - 1) + progress) / total_files
                    progress_bar.progress(overall_progress)
                    
                    # Calculate percentage
                    percentage = int(overall_progress * 100)
                    percentage_placeholder.markdown(
                        f'<div class="progress-percentage">{percentage}% Complete</div>', 
                        unsafe_allow_html=True
                    )
                    
                    # Update status
                    status_placeholder.markdown(
                        f'<div class="progress-status">Processing {filename} - Page {page_num}/{total_pages}</div>', 
                        unsafe_allow_html=True
                    )
                
                # Extract data
                extracted = extract_pdf_data(pdf_bytes, pdf_file.name, update_progress)
                all_extracted_data.append(extracted)
            
            progress_placeholder.empty()
            percentage_placeholder.empty()
            
            # Show success message based on number of files
            if len(pdf_files) == 1:
                status_placeholder.success(f"✅ {pdf_files[0].name} processed successfully!")
            else:
                status_placeholder.success("✅ All PDFs processed successfully!")
            
            # Generate Word document
            st.info("Generating Word document...")
            with_index = len(pdf_files) > 1
            output_buffer = generate_word_document(all_extracted_data, with_index=with_index)
            
            # Determine filename
            if len(pdf_files) == 1:
                lot_num = all_extracted_data[0].get("Lot Number", "report")
                filename = f"stability_report_{lot_num}.docx"
            else:
                filename = "stability_report_combined.docx"
            
            st.success("Document generation completed!")
            st.download_button(
                label="📥 Download Stability Report",
                data=output_buffer,
                file_name=filename,
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )
            
            # Show summary
            st.write("### Summary")
            # Count actual tables generated (after transformation and merging)
            total_tables = 0
            for data in all_extracted_data:
                if data.get("Raw Page Data"):
                    transformed = run_transformation(data.get("Raw Page Data", []), data.get("Lot Number", "N/A"))
                    total_tables += len(transformed)
            st.write(f"- **Files processed:** {len(pdf_files)}")
            st.write(f"- **Total Tables extracted and stored in docx file:** {total_tables}")
            
            if total_tables > 1:
                st.write("- **List of Tables:** ✅ Generated on first page")
            
        except Exception as e:
            st.error(f"Error processing documents: {e}")
            st.exception(e)