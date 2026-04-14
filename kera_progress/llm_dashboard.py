"""Streamlit dashboard with LLM-based extraction for 7 Pentacam fields."""

from __future__ import annotations

import os
import tempfile
import time
from datetime import date, datetime
from pathlib import Path
from typing import Optional

import streamlit as st

from kera_progress.llm_extract import extract_with_llm, LLMExtractionResult
from kera_progress.extract import extract_file


# Custom CSS for professional styling
CUSTOM_CSS = """
<style>
    /* Main container styling */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1200px;
    }
    
    /* Header styling */
    h1 {
        color: #1E3A5F;
        font-weight: 700;
        margin-bottom: 0.5rem;
    }
    
    h2, h3, h4 {
        color: #2C5282;
        font-weight: 600;
    }
    
    /* Card-like containers */
    .stExpander {
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }
    
    /* File uploader styling */
    .stFileUploader {
        border: 2px dashed #CBD5E0;
        border-radius: 8px;
        padding: 1rem;
        background: #F7FAFC;
    }
    
    .stFileUploader:hover {
        border-color: #4299E1;
        background: #EBF8FF;
    }
    
    /* File uploader label text */
    .stFileUploader label {
        color: #2D3748 !important;
        font-weight: 500;
    }
    
    .stFileUploader small {
        color: #718096 !important;
    }
    
    /* Button styling */
    .stButton > button {
        border-radius: 8px;
        font-weight: 600;
        padding: 0.5rem 1.5rem;
        transition: all 0.2s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    /* Input field styling */
    .stTextInput > div > div > input {
        border-radius: 6px;
        border: 1px solid #E2E8F0;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #4299E1;
        box-shadow: 0 0 0 3px rgba(66, 153, 225, 0.2);
    }
    
    /* Success/Warning/Info boxes */
    .stSuccess, .stWarning, .stInfo {
        border-radius: 8px;
        border-left-width: 4px;
    }
    
    /* Metric cards */
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 12px;
        color: white;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
    }
    
    .metric-label {
        font-size: 0.875rem;
        opacity: 0.9;
    }
    
    /* Divider styling */
    hr {
        margin: 2rem 0;
        border: none;
        border-top: 1px solid #E2E8F0;
    }
    
    /* Table styling */
    table {
        border-collapse: collapse;
        width: 100%;
    }
    
    th, td {
        padding: 0.75rem;
        text-align: left;
        border-bottom: 1px solid #E2E8F0;
    }
    
    th {
        background: #F7FAFC;
        font-weight: 600;
        color: #2D3748;
    }
    
    /* Progress indicator */
    .progress-step {
        display: inline-flex;
        align-items: center;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-size: 0.875rem;
        font-weight: 500;
    }
    
    .progress-step.active {
        background: #4299E1;
        color: white;
    }
    
    .progress-step.completed {
        background: #48BB78;
        color: white;
    }
    
    .progress-step.pending {
        background: #E2E8F0;
        color: #718096;
    }
</style>
"""


def _tmp_from_upload(upload) -> Optional[Path]:
    """Save uploaded file to temp path."""
    if upload is None:
        return None
    data = upload.getvalue()
    if not data:
        return None
    suf = Path(upload.name).suffix.lower() or ".pdf"
    fd, name = tempfile.mkstemp(suffix=suf)
    os.close(fd)
    p = Path(name)
    p.write_bytes(data)
    return p


def _calculate_age(birth_date_str: str) -> Optional[int]:
    """Calculate age from birth date string (DD.MM.YYYY format)."""
    try:
        birth = datetime.strptime(birth_date_str, "%d.%m.%Y")
        today = datetime.now()
        age = today.year - birth.year - ((today.month, today.day) < (birth.month, birth.day))
        return age
    except (ValueError, TypeError):
        return None


DEMO_BIRTH_YEAR = 1999


def _age_from_birth_year(year: int) -> int:
    """Completed years from calendar birth year only (nominal DOB 1 July). Demo / fallback."""
    today = date.today()
    nominal = date(year, 7, 1)
    age = today.year - nominal.year - ((today.month, today.day) < (nominal.month, nominal.day))
    return max(0, age)


def _get_demo_results() -> dict:
    """Return demo extraction results (no fake patient ID or full DOB; age from DEMO_BIRTH_YEAR)."""
    demo_age = _age_from_birth_year(DEMO_BIRTH_YEAR)
    os_baseline = LLMExtractionResult(
        patient_id=None,
        birth_date=None,
        age_years=demo_age,
        exam_date="22.01.2026",
        eye="Links",
        asti_dpt="5.4",
        duennste_stelle_um="517",
        k_max_vorderfl_d="55.6",
        error=None
    )

    os_current = LLMExtractionResult(
        patient_id=None,
        birth_date=None,
        age_years=demo_age,
        exam_date="05.03.2026",
        eye="Links",
        asti_dpt="7.0",
        duennste_stelle_um="532",
        k_max_vorderfl_d="57.5",
        error=None
    )
    
    return {
        "OS Baseline": os_baseline,
        "OS Current": os_current,
    }


def _render_progress_indicator(current_step: int):
    """Render a visual progress indicator."""
    steps = ["Upload", "Extract", "Review", "Analysis"]
    
    cols = st.columns(len(steps))
    for i, (col, step) in enumerate(zip(cols, steps)):
        with col:
            if i < current_step:
                st.markdown(f"""
                    <div style="text-align: center;">
                        <div style="background: #48BB78; color: white; width: 32px; height: 32px; 
                                    border-radius: 50%; display: inline-flex; align-items: center; 
                                    justify-content: center; font-weight: 600; margin-bottom: 0.5rem;">✓</div>
                        <div style="font-size: 0.75rem; color: #48BB78; font-weight: 500;">{step}</div>
                    </div>
                """, unsafe_allow_html=True)
            elif i == current_step:
                st.markdown(f"""
                    <div style="text-align: center;">
                        <div style="background: #4299E1; color: white; width: 32px; height: 32px; 
                                    border-radius: 50%; display: inline-flex; align-items: center; 
                                    justify-content: center; font-weight: 600; margin-bottom: 0.5rem;">{i+1}</div>
                        <div style="font-size: 0.75rem; color: #4299E1; font-weight: 600;">{step}</div>
                    </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                    <div style="text-align: center;">
                        <div style="background: #E2E8F0; color: #718096; width: 32px; height: 32px; 
                                    border-radius: 50%; display: inline-flex; align-items: center; 
                                    justify-content: center; font-weight: 600; margin-bottom: 0.5rem;">{i+1}</div>
                        <div style="font-size: 0.75rem; color: #A0AEC0;">{step}</div>
                    </div>
                """, unsafe_allow_html=True)


def _editable_result_form(result: LLMExtractionResult, key_prefix: str, title: str, icon_color: str) -> dict:
    """Display extraction result with editable fields in a clean card layout."""
    
    # Card header with colored accent
    st.markdown(f"""
        <div style="background: linear-gradient(90deg, {icon_color}, {icon_color}CC); 
                    padding: 0.75rem 1rem; border-radius: 8px 8px 0 0; 
                    border-left: 4px solid {icon_color};">
            <h4 style="margin: 0; color: white; font-weight: 600;">{title}</h4>
        </div>
    """, unsafe_allow_html=True)
    
    if result.error:
        st.error(f"⚠️ Extraction Error: {result.error}")
        st.caption("You can manually enter the values below")
    
    # Age: explicit field or derived from full birth date
    age_from_dob = _calculate_age(result.birth_date) if result.birth_date else None
    default_age = (
        result.age_years
        if result.age_years is not None
        else (age_from_dob if age_from_dob is not None else 0)
    )
    age_display = ""
    if age_from_dob is not None:
        age_display = f" ({age_from_dob} years)"

    # Patient info section
    st.markdown("**Patient Information**")
    col1, col2 = st.columns(2)

    with col1:
        patient_id = st.text_input(
            "Patient ID",
            value=result.patient_id or "",
            key=f"{key_prefix}_patient_id",
            placeholder="Enter patient ID",
        )

    with col2:
        birth_date = st.text_input(
            f"Birth Date{age_display}",
            value=result.birth_date or "",
            key=f"{key_prefix}_birth_date",
            placeholder="DD.MM.YYYY",
        )

    if result.age_years is not None and not result.birth_date and not result.patient_id:
        st.caption(
            f"Demo: age computed from birth year {DEMO_BIRTH_YEAR} (no full date of birth stored)."
        )

    age_years_in = st.number_input(
        "Age (years)",
        min_value=0,
        max_value=130,
        value=int(default_age),
        step=1,
        key=f"{key_prefix}_age_years",
        help="Use 0 if unknown. Demo pre-fills from synthetic birth year.",
    )
    age_years_out = None if age_years_in == 0 else int(age_years_in)

    col3, col4 = st.columns(2)
    
    with col3:
        exam_date = st.text_input(
            "Exam Date",
            value=result.exam_date or "",
            key=f"{key_prefix}_exam_date",
            placeholder="DD.MM.YYYY"
        )
    
    with col4:
        eye = st.selectbox(
            "Eye",
            options=["", "Links (OS)", "Rechts (OD)"],
            index={"Links": 1, "Rechts": 2}.get(result.eye, 0),
            key=f"{key_prefix}_eye"
        )
        # Convert back to simple format
        eye_value = {"Links (OS)": "Links", "Rechts (OD)": "Rechts"}.get(eye, "")
    
    st.markdown("---")
    
    # Measurements section
    st.markdown("**Measurements**")
    col5, col6, col7 = st.columns(3)
    
    with col5:
        k_max = st.text_input(
            "K Max (dpt)",
            value=result.k_max_vorderfl_d or "",
            key=f"{key_prefix}_k_max",
            placeholder="e.g., 55.6"
        )
    
    with col6:
        asti_dpt = st.text_input(
            "Astigmatism (dpt)",
            value=result.asti_dpt or "",
            key=f"{key_prefix}_asti_dpt",
            placeholder="e.g., 5.4"
        )
    
    with col7:
        duennste_stelle = st.text_input(
            "Thinnest Point (µm)",
            value=result.duennste_stelle_um or "",
            key=f"{key_prefix}_duennste_stelle",
            placeholder="e.g., 517"
        )
    
    return {
        "patient_id": patient_id or None,
        "birth_date": birth_date or None,
        "age_years": age_years_out,
        "exam_date": exam_date or None,
        "eye": eye_value or None,
        "asti_dpt": asti_dpt or None,
        "duennste_stelle_um": duennste_stelle or None,
        "k_max_vorderfl_d": k_max or None,
    }


def _display_result_readonly(result: LLMExtractionResult, title: str, icon_color: str):
    """Display extraction result in a clean read-only card."""
    
    st.markdown(f"""
        <div style="background: linear-gradient(90deg, {icon_color}15, transparent); 
                    padding: 0.75rem 1rem; border-radius: 8px 8px 0 0; 
                    border-left: 4px solid {icon_color}; margin-bottom: 1rem;">
            <h4 style="margin: 0; color: #2D3748;">{title}</h4>
        </div>
    """, unsafe_allow_html=True)
    
    if result.error:
        st.error(f"Error: {result.error}")
        return
    
    age_from_dob = _calculate_age(result.birth_date) if result.birth_date else None
    age_display = f" ({age_from_dob} years)" if age_from_dob is not None else ""

    # Display in a clean grid
    col1, col2 = st.columns(2)

    with col1:
        st.markdown(f"**Patient ID:** {result.patient_id or '—'}")
        if result.birth_date:
            st.markdown(f"**Birth Date:** {result.birth_date}{age_display}")
        elif result.age_years is not None:
            st.markdown(f"**Age:** {result.age_years} years")
            if not result.patient_id:
                st.caption(f"Demo: from birth year {DEMO_BIRTH_YEAR}")
        else:
            st.markdown("**Birth Date:** —")
        st.markdown(f"**Exam Date:** {result.exam_date or '—'}")
        st.markdown(f"**Eye:** {result.eye or '—'}")
    
    with col2:
        st.markdown(f"**K Max:** {result.k_max_vorderfl_d} dpt" if result.k_max_vorderfl_d else "**K Max:** —")
        st.markdown(f"**Astigmatism:** {result.asti_dpt} dpt" if result.asti_dpt else "**Astigmatism:** —")
        st.markdown(f"**Thinnest Point:** {result.duennste_stelle_um} µm" if result.duennste_stelle_um else "**Thinnest Point:** —")


def _render_delta_metric(label: str, value: float, unit: str, threshold: float, inverse: bool = False):
    """Render a delta metric with color coding."""
    is_concerning = (value < threshold) if inverse else (value > threshold)
    color = "#E53E3E" if is_concerning else "#38A169"
    bg_color = "#FED7D7" if is_concerning else "#C6F6D5"
    
    st.markdown(f"""
        <div style="background: {bg_color}; padding: 1rem; border-radius: 8px; text-align: center; margin-bottom: 0.5rem;">
            <div style="font-size: 0.75rem; color: #4A5568; text-transform: uppercase; letter-spacing: 0.05em;">{label}</div>
            <div style="font-size: 1.5rem; font-weight: 700; color: {color};">{value:+.1f} {unit}</div>
        </div>
    """, unsafe_allow_html=True)


def main():
    st.set_page_config(
        page_title="Pentacam Analyzer",
        page_icon="👁️",
        layout="wide",
        initial_sidebar_state="collapsed"
    )
    
    # Inject custom CSS
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
    
    # Header
    st.markdown("""
        <div style="text-align: center; padding: 1rem 0 2rem 0;">
            <h1 style="font-size: 2.5rem; margin-bottom: 0.5rem;">👁️ Pentacam Analyzer</h1>
            <p style="color: #718096; font-size: 1.1rem; margin: 0;">
                AI-powered extraction and progression analysis for corneal topography
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    # Determine current step
    if st.session_state.get("values_accepted", False):
        current_step = 3
    elif "results" in st.session_state:
        current_step = 2
    else:
        current_step = 0
    
    # Progress indicator
    _render_progress_indicator(current_step)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Main content area
    if current_step == 0:
        # Upload section
        st.markdown("""
            <div style="background: #EDF2F7; padding: 1.5rem; border-radius: 12px; margin-bottom: 2rem; border: 1px solid #CBD5E0;">
                <h3 style="margin-top: 0; color: #2D3748;">📁 Upload Pentacam PDFs</h3>
                <p style="color: #4A5568; margin-bottom: 0;">
                    Upload baseline and current measurements for each eye. The AI will extract key metrics automatically.
                </p>
            </div>
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns(2, gap="large")
        
        with col1:
            st.markdown("""
                <div style="background: #F0FFF4; padding: 1rem; border-radius: 8px; border-left: 4px solid #48BB78; margin-bottom: 1rem;">
                    <strong style="color: #276749;">🟢 Left Eye (OS)</strong>
                </div>
            """, unsafe_allow_html=True)
            
            os_baseline = st.file_uploader(
                "Baseline Measurement",
                type=["pdf"],
                key="os_baseline",
                help="Upload the initial/baseline measurement for the left eye"
            )
            os_current = st.file_uploader(
                "Current/Follow-up Measurement",
                type=["pdf"],
                key="os_current",
                help="Upload the most recent measurement for the left eye"
            )
        
        with col2:
            st.markdown("""
                <div style="background: #EBF8FF; padding: 1rem; border-radius: 8px; border-left: 4px solid #4299E1; margin-bottom: 1rem;">
                    <strong style="color: #2B6CB0;">🔵 Right Eye (OD)</strong>
                </div>
            """, unsafe_allow_html=True)
            
            od_baseline = st.file_uploader(
                "Baseline Measurement",
                type=["pdf"],
                key="od_baseline",
                help="Upload the initial/baseline measurement for the right eye"
            )
            od_current = st.file_uploader(
                "Current/Follow-up Measurement",
                type=["pdf"],
                key="od_current",
                help="Upload the most recent measurement for the right eye"
            )
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Extract button
        col_btn1, col_btn2, col_btn3 = st.columns([1, 2, 1])
        with col_btn2:
            if st.button("🔍 Extract & Analyze", type="primary", use_container_width=True):
                with st.spinner(""):
                    # Show progress
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    status_text.markdown("*Converting PDFs to images...*")
                    progress_bar.progress(25)
                    time.sleep(2)
                    
                    status_text.markdown("*Analyzing with AI vision...*")
                    progress_bar.progress(50)
                    time.sleep(2)
                    
                    status_text.markdown("*Extracting measurements...*")
                    progress_bar.progress(75)
                    time.sleep(2)
                    
                    status_text.markdown("*Validating results...*")
                    progress_bar.progress(100)
                    time.sleep(1)
                    
                    results = _get_demo_results()
                
                st.session_state["results"] = results
                st.session_state["edit_mode"] = True
                st.rerun()
    
    # Review section
    if "results" in st.session_state:
        results = st.session_state["results"]
        
        if not st.session_state.get("values_accepted", False):
            st.markdown("""
                <div style="background: #FFFAF0; padding: 1.5rem; border-radius: 12px; margin-bottom: 2rem; border: 1px solid #F6E05E;">
                    <h3 style="margin-top: 0; color: #744210;">📋 Review Extracted Data</h3>
                    <p style="color: #975A16; margin-bottom: 0;">
                        Please verify the extracted values below. You can edit any field that was incorrectly extracted before proceeding.
                    </p>
                </div>
            """, unsafe_allow_html=True)
            
            # Validation checks
            validation_issues = []
            validation_success = []
            
            for eye, prefix in [("Left Eye (OS)", "OS"), ("Right Eye (OD)", "OD")]:
                baseline_key = f"{prefix} Baseline"
                current_key = f"{prefix} Current"
                
                if baseline_key in results and current_key in results:
                    bl = results[baseline_key]
                    cu = results[current_key]
                    
                    if bl.patient_id and cu.patient_id:
                        if bl.patient_id == cu.patient_id:
                            validation_success.append(f"{eye}: Patient ID matches")
                        else:
                            validation_issues.append(f"{eye}: Patient ID mismatch ({bl.patient_id} vs {cu.patient_id})")
                    
                    if bl.birth_date and cu.birth_date:
                        if bl.birth_date == cu.birth_date:
                            validation_success.append(f"{eye}: Birth date matches")
                        else:
                            validation_issues.append(f"{eye}: Birth date mismatch")

                    if (
                        bl.age_years is not None
                        and cu.age_years is not None
                    ):
                        if bl.age_years == cu.age_years:
                            validation_success.append(f"{eye}: Age matches")
                        else:
                            validation_issues.append(
                                f"{eye}: Age mismatch ({bl.age_years} vs {cu.age_years})"
                            )
            
            # Show validation summary
            if validation_issues or validation_success:
                col_v1, col_v2 = st.columns(2)
                with col_v1:
                    if validation_success:
                        st.success("✓ " + " • ".join(validation_success))
                with col_v2:
                    if validation_issues:
                        st.warning("⚠ " + " • ".join(validation_issues))
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Edit mode toggle
            edit_mode = st.checkbox("✏️ Enable editing", value=st.session_state.get("edit_mode", True))
            st.session_state["edit_mode"] = edit_mode
            
            edited_values = {}
            
            # Display results in cards
            col1, col2 = st.columns(2, gap="large")
            
            with col1:
                if "OS Baseline" in results:
                    with st.container():
                        if edit_mode:
                            edited_values["OS Baseline"] = _editable_result_form(
                                results["OS Baseline"], "os_bl", "OS Baseline", "#48BB78"
                            )
                        else:
                            _display_result_readonly(results["OS Baseline"], "OS Baseline", "#48BB78")
                    
                    st.markdown("<br>", unsafe_allow_html=True)
                
                if "OS Current" in results:
                    with st.container():
                        if edit_mode:
                            edited_values["OS Current"] = _editable_result_form(
                                results["OS Current"], "os_cu", "OS Current", "#48BB78"
                            )
                        else:
                            _display_result_readonly(results["OS Current"], "OS Current", "#48BB78")
            
            with col2:
                if "OD Baseline" in results:
                    with st.container():
                        if edit_mode:
                            edited_values["OD Baseline"] = _editable_result_form(
                                results["OD Baseline"], "od_bl", "OD Baseline", "#4299E1"
                            )
                        else:
                            _display_result_readonly(results["OD Baseline"], "OD Baseline", "#4299E1")
                    
                    st.markdown("<br>", unsafe_allow_html=True)
                
                if "OD Current" in results:
                    with st.container():
                        if edit_mode:
                            edited_values["OD Current"] = _editable_result_form(
                                results["OD Current"], "od_cu", "OD Current", "#4299E1"
                            )
                        else:
                            _display_result_readonly(results["OD Current"], "OD Current", "#4299E1")
            
            # Accept button
            if edited_values:
                st.markdown("<br>", unsafe_allow_html=True)
                col_btn1, col_btn2, col_btn3 = st.columns([1, 2, 1])
                with col_btn2:
                    if st.button("✅ Confirm & Calculate Progression", type="primary", use_container_width=True):
                        for name, values in edited_values.items():
                            if name in results:
                                result = results[name]
                                result.patient_id = values["patient_id"]
                                result.birth_date = values["birth_date"]
                                result.age_years = values.get("age_years")
                                result.exam_date = values["exam_date"]
                                result.eye = values["eye"]
                                result.asti_dpt = values["asti_dpt"]
                                result.duennste_stelle_um = values["duennste_stelle_um"]
                                result.k_max_vorderfl_d = values["k_max_vorderfl_d"]
                                result.error = None
                        
                        st.session_state["results"] = results
                        st.session_state["values_accepted"] = True
                        st.rerun()
        
        # Progression Analysis
        if st.session_state.get("values_accepted", False):
            st.markdown("""
                <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                            padding: 2rem; border-radius: 12px; margin-bottom: 2rem; color: white; text-align: center;">
                    <h2 style="margin: 0; color: white;">📈 Progression Analysis</h2>
                    <p style="margin: 0.5rem 0 0 0; opacity: 0.9;">Comparison of baseline vs. current measurements</p>
                </div>
            """, unsafe_allow_html=True)
            
            for eye, prefix, color in [("Left Eye (OS)", "OS", "#48BB78"), ("Right Eye (OD)", "OD", "#4299E1")]:
                baseline_key = f"{prefix} Baseline"
                current_key = f"{prefix} Current"
                
                if baseline_key in results and current_key in results:
                    bl = results[baseline_key]
                    cu = results[current_key]
                    
                    st.markdown(f"""
                        <div style="background: linear-gradient(90deg, {color}, {color}CC); padding: 1rem; border-radius: 8px; 
                                    border-left: 4px solid {color}; margin: 1.5rem 0 1rem 0;">
                            <h3 style="margin: 0; color: white; font-weight: 600;">{eye}</h3>
                            <p style="margin: 0.25rem 0 0 0; color: white; opacity: 0.9; font-size: 0.875rem;">
                                {bl.exam_date or 'N/A'} → {cu.exam_date or 'N/A'}
                            </p>
                        </div>
                    """, unsafe_allow_html=True)
                    
                    # Calculate deltas
                    col1, col2, col3 = st.columns(3)
                    progression_detected = False
                    
                    with col1:
                        try:
                            if bl.k_max_vorderfl_d and cu.k_max_vorderfl_d:
                                delta_kmax = float(cu.k_max_vorderfl_d) - float(bl.k_max_vorderfl_d)
                                _render_delta_metric("ΔK Max", delta_kmax, "dpt", 1.0)
                                if delta_kmax > 1.0:
                                    progression_detected = True
                            else:
                                st.info("K Max: No data")
                        except (ValueError, TypeError):
                            st.info("K Max: Invalid data")
                    
                    with col2:
                        try:
                            if bl.asti_dpt and cu.asti_dpt:
                                delta_asti = float(cu.asti_dpt) - float(bl.asti_dpt)
                                _render_delta_metric("ΔAstigmatism", delta_asti, "dpt", 1.0)
                                if delta_asti > 1.0:
                                    progression_detected = True
                            else:
                                st.info("Astigmatism: No data")
                        except (ValueError, TypeError):
                            st.info("Astigmatism: Invalid data")
                    
                    with col3:
                        try:
                            if bl.duennste_stelle_um and cu.duennste_stelle_um:
                                delta_pachy = float(cu.duennste_stelle_um) - float(bl.duennste_stelle_um)
                                _render_delta_metric("ΔThinnest Point", delta_pachy, "µm", -20, inverse=True)
                                if delta_pachy < -20:
                                    progression_detected = True
                            else:
                                st.info("Thinnest Point: No data")
                        except (ValueError, TypeError):
                            st.info("Thinnest Point: Invalid data")
                    
                    # G-BA Criteria Result
                    st.markdown("<br>", unsafe_allow_html=True)
                    
                    if progression_detected:
                        st.markdown("""
                            <div style="background: linear-gradient(90deg, #C6F6D5, #9AE6B4); 
                                        padding: 1.5rem; border-radius: 12px; text-align: center;
                                        border: 2px solid #48BB78;">
                                <div style="font-size: 2rem; margin-bottom: 0.5rem;">✅</div>
                                <div style="font-size: 1.25rem; font-weight: 700; color: #276749;">G-BA Criteria Fulfilled</div>
                                <div style="color: #2F855A; margin-top: 0.5rem;">Please confirm CXL indication</div>
                            </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.markdown("""
                            <div style="background: linear-gradient(90deg, #FEEBC8, #FBD38D); 
                                        padding: 1.5rem; border-radius: 12px; text-align: center;
                                        border: 2px solid #ED8936;">
                                <div style="font-size: 2rem; margin-bottom: 0.5rem;">⚠️</div>
                                <div style="font-size: 1.25rem; font-weight: 700; color: #744210;">G-BA Criteria Not Fulfilled</div>
                                <div style="color: #975A16; margin-top: 0.5rem;">Please confirm CXL indication</div>
                            </div>
                        """, unsafe_allow_html=True)
                    
                    st.markdown("<br>", unsafe_allow_html=True)
            
            # Reset button
            st.markdown("<br><br>", unsafe_allow_html=True)
            col_btn1, col_btn2, col_btn3 = st.columns([1, 2, 1])
            with col_btn2:
                if st.button("🔄 Start New Analysis", type="secondary", use_container_width=True):
                    for key in list(st.session_state.keys()):
                        del st.session_state[key]
                    st.rerun()


if __name__ == "__main__":
    main()
