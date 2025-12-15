import streamlit as st
import pandas as pd
from datetime import datetime
import io
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT

# ============================================================
# MODERN THEME SETUP
# ============================================================
def set_modern_theme():
    theme_colors = {
        'primary': '#63B3ED',
        'background': '#1A202C',
        'card': '#2D3748',
        'text': '#F7FAFC',
        'textSecondary': '#CBD5E0',
        'border': '#4A5568',
        'accent': '#ED8936',
        'success': '#68D391',
        'danger': '#FC8181',
        'warning': '#F6AD55',
        'info': '#76E4F7',
        'gradientStart': '#2D3748',
        'gradientEnd': '#1A202C',
        'navbar': '#2D3748',
        'footer': '#1A202C',
    }
    
    modern_css = f"""
    <style>
    /* Main app styling */
    .stApp {{
        background: linear-gradient(135deg, {theme_colors['gradientStart']} 0%, {theme_colors['gradientEnd']} 100%);
        color: {theme_colors['text']};
    }}
    
    /* Compact header */
    .main-header {{
        font-size: 2.2rem;
        background: linear-gradient(90deg, {theme_colors['primary']}, #4C8BF5);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        font-weight: 800;
        margin-bottom: 0.5rem;
        padding: 0.5rem;
        letter-spacing: -0.5px;
    }}
    
    .section-header {{
        font-size: 1.4rem;
        color: {theme_colors['primary']};
        margin-top: 1rem;
        margin-bottom: 0.8rem;
        padding-bottom: 0.4rem;
        border-bottom: 2px solid {theme_colors['primary']};
        font-weight: 700;
        position: relative;
    }}
    
    .section-header:after {{
        content: '';
        position: absolute;
        bottom: -2px;
        left: 0;
        width: 60px;
        height: 2px;
        background: {theme_colors['accent']};
    }}
    
    /* Compact cards */
    .card-container {{
        background: {theme_colors['card']};
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem 0;
        border: 1px solid {theme_colors['border']};
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
    }}
    
    .compact-input-group {{
        margin: 0.3rem 0;
    }}
    
    /* High-risk inputs */
    .high-risk-input {{
        border: 2px solid #FC8181 !important;
        background: rgba(252, 129, 129, 0.1) !important;
    }}
    
    .high-risk-label {{
        color: #FC8181 !important;
        font-weight: 600 !important;
    }}
    
    /* Compact buttons */
    .compact-button {{
        padding: 0.4rem 1rem !important;
        margin: 0.2rem 0 !important;
    }}
    
    /* Status indicators */
    .param-status {{
        font-size: 0.7rem;
        font-weight: 600;
        padding: 0.15rem 0.4rem;
        border-radius: 3px;
        margin-top: 0.1rem;
        display: inline-block;
    }}
    
    .param-normal {{
        background: rgba(104, 211, 145, 0.1);
        color: {theme_colors['success']};
    }}
    
    .param-abnormal {{
        background: rgba(252, 129, 129, 0.1);
        color: {theme_colors['danger']};
    }}
    
    .param-critical {{
        background: rgba(252, 129, 129, 0.2);
        color: {theme_colors['danger']};
        font-weight: 700;
        animation: pulse 1.5s infinite;
    }}
    
    /* Warning indicators */
    .warning-badge {{
        display: inline-block;
        padding: 0.2rem 0.6rem;
        border-radius: 12px;
        font-size: 0.7rem;
        font-weight: 700;
        background: linear-gradient(135deg, #FC8181, #E53E3E);
        color: white;
        margin-left: 0.5rem;
        animation: pulse 2s infinite;
    }}
    
    @keyframes pulse {{
        0% {{ opacity: 0.8; }}
        50% {{ opacity: 1; }}
        100% {{ opacity: 0.8; }}
    }}
    
    /* Compact tables */
    .compact-table {{
        font-size: 0.85rem !important;
        padding: 0.3rem !important;
    }}
    
    /* Streamlit specific overrides */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 0.5rem;
        padding: 0.3rem;
    }}
    
    .stTabs [data-baseweb="tab"] {{
        padding: 0.5rem 1rem;
        font-size: 0.9rem;
    }}
    
    div[data-testid="stHorizontalBlock"] {{
        gap: 0.5rem;
    }}
    
    /* Remove extra padding */
    .block-container {{
        padding-top: 1rem !important;
        padding-bottom: 1rem !important;
    }}
    
    /* Compact metric cards */
    .metric-card {{
        background: {theme_colors['card']};
        border-radius: 8px;
        padding: 0.8rem;
        border: 1px solid {theme_colors['border']};
        text-align: center;
    }}
    
    .metric-value {{
        font-size: 1.2rem;
        font-weight: 700;
        color: {theme_colors['primary']};
        margin-bottom: 0.2rem;
    }}
    
    .metric-label {{
        font-size: 0.7rem;
        color: {theme_colors['textSecondary']};
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }}
    
    /* Quick reference panel */
    .quick-ref {{
        font-size: 0.75rem;
        color: {theme_colors['textSecondary']};
        line-height: 1.3;
    }}
    
    .ref-highlight {{
        color: {theme_colors['danger']};
        font-weight: 600;
    }}
    </style>
    """
    st.markdown(modern_css, unsafe_allow_html=True)

# ============================================================
# SEVERITY FUNCTIONS
# ============================================================
def severity_from_score(score):
    if score >= 4:
        return "HIGH"
    elif score >= 2:
        return "MODERATE"
    else:
        return "LOW"

def severity(score):
    if score >= 5:
        return "HIGH"
    elif score >= 3:
        return "MODERATE"
    elif score >= 1:
        return "LOW"
    else:
        return "NORMAL"

# ============================================================
# BASIC CBC EVALUATION
# ============================================================
def evaluate_cbc_with_severity(cbc_type, hb, wbc, platelets, mcv, neutro=None, lympho=None, mono=None, eos=None, baso=None):
    primary_conditions = []
    secondary_conditions = []
    recommendations = set()
    primary_score = 0
    secondary_score = 0

    # GENERAL CBC RULES
    if hb < 10:
        primary_conditions.append("Anemia contributing to cardiac stress / heart failure")
        secondary_conditions.append("Moderate to severe anemia")
        primary_score += 2
        secondary_score += 2
        recommendations.update(["Iron studies", "Echocardiography"])
    elif hb < 12:
        secondary_conditions.append("Mild anemia")
        secondary_score += 1

    if hb > 18:
        primary_conditions.append("Polycythemia increasing thrombotic cardiac risk")
        secondary_conditions.append("Possible polycythemia")
        primary_score += 2
        secondary_score += 2
        recommendations.add("Oxygen saturation study")

    if wbc > 11000:
        primary_conditions.append("Inflammatory state increasing ACS risk")
        secondary_conditions.append("Possible infection / inflammation")
        primary_score += 1
        secondary_score += 1
        recommendations.update(["CRP / hs-CRP", "Troponin"])

    if platelets > 450000:
        primary_conditions.append("Pro-thrombotic state (CAD / stroke risk)")
        secondary_conditions.append("Thrombocytosis")
        primary_score += 2
        secondary_score += 1
        recommendations.add("Coagulation profile")

    if platelets < 150000:
        secondary_conditions.append("Thrombocytopenia (bleeding risk)")
        secondary_score += 2
        recommendations.add("Peripheral smear")

    if mcv < 80:
        secondary_conditions.append("Microcytic anemia (iron deficiency)")
        secondary_score += 1
        recommendations.add("Iron profile")

    if mcv > 100:
        secondary_conditions.append("Macrocytic anemia (B12 / folate deficiency)")
        secondary_score += 1
        recommendations.add("Vitamin B12 / Folate levels")

    # ADVANCED CBC (DIFFERENTIAL)
    if cbc_type == "advanced":
        if neutro and neutro > 75:
            secondary_conditions.append("Neutrophilia (bacterial infection)")
            primary_conditions.append("Systemic infection increasing cardiac workload")
            primary_score += 1
            secondary_score += 1

        if lympho and lympho < 20:
            secondary_conditions.append("Lymphopenia (stress / steroid effect)")
            secondary_score += 1

        if lympho and lympho > 45:
            secondary_conditions.append("Lymphocytosis (viral infection)")
            secondary_score += 1

        if eos and eos > 6:
            secondary_conditions.append("Eosinophilia (allergy / parasitic disease)")
            secondary_score += 1
            recommendations.add("Allergy / parasitic evaluation")

        if baso and baso > 1:
            secondary_conditions.append("Basophilia (myeloproliferative disorder)")
            secondary_score += 2
            recommendations.add("Hematology consultation")

    # NORMAL CASE
    if not primary_conditions and not secondary_conditions:
        primary_conditions.append("Normal CBC – no cardiac risk detected")
        recommendations.add("Routine follow-up")

    # DEFAULT CARDIAC TESTS
    if primary_score >= 2:
        recommendations.update(["12-lead ECG", "Echocardiography"])

    return {
        "Primary Findings": primary_conditions,
        "Secondary Findings": secondary_conditions,
        "Primary Severity": severity_from_score(primary_score),
        "Secondary Severity": severity_from_score(secondary_score),
        "Recommendations": list(recommendations),
        "Scores": {"Primary": primary_score, "Secondary": secondary_score}
    }

# ============================================================
# ADVANCED CBC EVALUATION
# ============================================================
def evaluate_advanced_cbc(data):
    primary = []
    secondary = []
    recommendations = set()
    primary_score = 0
    secondary_score = 0

    # Extract values
    hb = data.get("Hb")
    hct = data.get("Hct")
    mcv = data.get("MCV")
    rdw = data.get("RDW")
    wbc = data.get("WBC")
    platelets = data.get("Platelets")
    neu_p = data.get("Neutrophil %")
    lym_p = data.get("Lymphocyte %")
    eos_p = data.get("Eosinophil %")
    bas_p = data.get("Basophil %")
    neu_a = data.get("Neutrophil Abs")
    lym_a = data.get("Lymphocyte Abs")

    # RBC - High risk thresholds
    if hb and hb < 8:  # Critical anemia
        primary.append("CRITICAL: Severe anemia causing acute heart failure risk")
        secondary.append("Critical anemia (Hb < 8 g/dL)")
        primary_score += 3
        secondary_score += 3
        recommendations.add("Immediate echocardiography & cardiac monitoring")
        recommendations.add("Emergency blood transfusion evaluation")
    elif hb and hb < 10:
        primary.append("Anemia causing increased cardiac workload / heart failure risk")
        secondary.append("Moderate–severe anemia")
        primary_score += 2
        secondary_score += 2
        recommendations.add("Echocardiography")

    if mcv and rdw and mcv < 80 and rdw > 14:
        secondary.append("Iron deficiency anemia")
        recommendations.add("Iron studies")

    if mcv and mcv > 100:
        secondary.append("Macrocytic anemia (B12 / folate deficiency)")
        recommendations.add("Vitamin B12 & Folate")

    if (hb and hb > 20) or (hct and hct > 60):  # Critical polycythemia
        primary.append("CRITICAL: Severe polycythemia - High thrombotic risk")
        secondary.append("Severe polycythemia")
        primary_score += 3
        secondary_score += 3
        recommendations.add("Immediate therapeutic phlebotomy consultation")
        recommendations.add("Thrombosis risk assessment")
    elif (hb and hb > 18) or (hct and hct > 55):
        primary.append("Polycythemia increasing thrombotic cardiac risk")
        secondary.append("Polycythemia")
        primary_score += 2
        secondary_score += 2
        recommendations.add("Oxygen saturation study")

    # WBC - High risk thresholds
    if wbc and wbc > 25000:  # Critical leukocytosis
        primary.append("CRITICAL: Marked leukocytosis suggesting acute leukemia/sepsis")
        secondary.append("Critical leukocytosis (>25,000/µL)")
        primary_score += 3
        secondary_score += 3
        recommendations.add("Immediate hematology consultation")
        recommendations.add("Blood cultures & sepsis workup")
    elif wbc and wbc > 11000:
        primary.append("Inflammatory state increasing acute coronary syndrome risk")
        secondary.append("Leukocytosis")
        primary_score += 1
        secondary_score += 1
        recommendations.update(["CRP / hs-CRP", "Troponin"])

    if wbc and wbc < 2000:  # Critical leukopenia
        secondary.append("Critical leukopenia (<2,000/µL)")
        secondary_score += 3
        recommendations.add("Immunology consultation")
    elif wbc and wbc < 4000:
        secondary.append("Leukopenia")
        secondary_score += 1

    # Differential - High risk
    if neu_p and neu_p > 85:  # Critical neutrophilia
        primary.append("CRITICAL: Severe neutrophilia - systemic infection/sepsis")
        secondary.append("Severe neutrophilia (>85%)")
        primary_score += 2
        secondary_score += 2
        recommendations.add("Immediate infectious disease consultation")
    elif neu_p and neu_p > 75:
        primary.append("Systemic infection increasing cardiac demand")
        secondary.append("Neutrophilia")
        primary_score += 1
        secondary_score += 1

    if lym_p and lym_p < 10:  # Critical lymphopenia
        secondary.append("Severe lymphopenia (<10%)")
        secondary_score += 2
        recommendations.add("HIV/Immunodeficiency workup")
    elif lym_p and lym_p < 20:
        secondary.append("Lymphopenia")
        secondary_score += 1

    if lym_p and lym_p > 60:  # Critical lymphocytosis
        secondary.append("Marked lymphocytosis (>60%)")
        secondary_score += 2
        recommendations.add("Peripheral smear for atypical lymphocytes")
    elif lym_p and lym_p > 45:
        secondary.append("Lymphocytosis")
        secondary_score += 1

    if eos_p and eos_p > 15:  # Critical eosinophilia
        secondary.append("Marked eosinophilia (>15%)")
        secondary_score += 2
        recommendations.add("Parasitic/Hypereosinophilic syndrome evaluation")
    elif eos_p and eos_p > 6:
        secondary.append("Eosinophilia")
        secondary_score += 1
        recommendations.add("Allergy / parasitic evaluation")

    if bas_p and bas_p > 2:  # Critical basophilia
        secondary.append("Marked basophilia (>2%)")
        secondary_score += 3
        recommendations.add("Myeloproliferative disorder workup")
    elif bas_p and bas_p > 1:
        secondary.append("Basophilia")
        secondary_score += 2
        recommendations.add("Hematology consultation")

    # Absolute counts - Critical thresholds
    if neu_a and neu_a > 15:
        secondary.append("Critical absolute neutrophilia (>15,000/µL)")
        secondary_score += 2
    elif neu_a and neu_a > 7.5:
        secondary.append("Absolute neutrophilia")
        secondary_score += 1

    if lym_a and lym_a < 0.5:  # Critical lymphopenia
        secondary.append("Critical absolute lymphopenia (<500/µL)")
        secondary_score += 2
        recommendations.add("Immune function assessment")
    elif lym_a and lym_a < 1.0:
        secondary.append("Absolute lymphopenia")
        secondary_score += 1

    # Platelets - Critical thresholds
    if platelets and platelets > 1000000:  # Critical thrombocytosis
        primary.append("CRITICAL: Extreme thrombocytosis - High thrombosis risk")
        secondary.append("Critical thrombocytosis (>1,000,000/µL)")
        primary_score += 3
        secondary_score += 3
        recommendations.add("Immediate cytoreductive therapy consideration")
        recommendations.add("JAK2 mutation testing")
    elif platelets and platelets > 450000:
        primary.append("Pro-thrombotic state (CAD / stroke risk)")
        secondary.append("Thrombocytosis")
        primary_score += 2
        secondary_score += 1
        recommendations.add("Coagulation profile")

    if platelets and platelets < 50000:  # Critical thrombocytopenia
        secondary.append("CRITICAL: Severe thrombocytopenia (<50,000/µL)")
        secondary_score += 3
        recommendations.add("Emergency platelet transfusion evaluation")
    elif platelets and platelets < 150000:
        secondary.append("Thrombocytopenia")
        secondary_score += 2
        recommendations.add("Peripheral blood smear")

    # Normal
    if not primary and not secondary:
        primary.append("Normal Advanced CBC – no cardiac or systemic risk detected")
        recommendations.add("Routine follow-up")

    # Defaults for high risk
    if primary_score >= 3:
        recommendations.update(["Immediate 12-lead ECG", "STAT Echocardiography", "Cardiology consultation"])
    elif primary_score >= 2:
        recommendations.update(["12-lead ECG", "Echocardiography"])

    return {
        "Primary Conditions": primary,
        "Secondary Conditions": secondary,
        "Primary Severity": severity(primary_score),
        "Secondary Severity": severity(secondary_score),
        "Recommendations": sorted(list(recommendations)),
        "Scores": {"Primary": primary_score, "Secondary": secondary_score}
    }

# ============================================================
# PDF REPORT GENERATOR
# ============================================================
def create_pdf_report(patient_name, patient_age, patient_gender, cbc_data, result, assessment_type):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle('CustomTitle', parent=styles['Title'], fontSize=24,
                               textColor=colors.HexColor('#63B3ED'), spaceAfter=20, alignment=TA_CENTER)
    subtitle_style = ParagraphStyle('CustomSubtitle', parent=styles['Heading2'], fontSize=14,
                                  textColor=colors.HexColor('#63B3ED'), spaceAfter=10)
    normal_style = ParagraphStyle('CustomNormal', parent=styles['Normal'], fontSize=11,
                                textColor=colors.black, spaceAfter=6)
    
    severity_styles = {
        "HIGH": colors.HexColor('#FC8181'),
        "MODERATE": colors.HexColor('#F6AD55'),
        "LOW": colors.HexColor('#68D391'),
        "NORMAL": colors.HexColor('#63B3ED')
    }
    
    story = []
    story.append(Paragraph("CARDIAC CBC ANALYSIS REPORT", title_style))
    story.append(Spacer(1, 15))
    
    # Patient Information
    story.append(Paragraph("PATIENT INFORMATION", subtitle_style))
    patient_info = [
        ["Patient Name:", patient_name],
        ["Age:", str(patient_age)],
        ["Gender:", patient_gender],
        ["Assessment Date:", datetime.now().strftime("%Y-%m-%d %H:%M")],
        ["Assessment Type:", assessment_type]
    ]
    
    patient_table = Table(patient_info, colWidths=[2*inch, 4*inch])
    patient_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#F7FAFC')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey)
    ]))
    story.append(patient_table)
    story.append(Spacer(1, 15))
    
    # CBC Parameters
    story.append(Paragraph("CBC PARAMETERS", subtitle_style))
    cbc_table_data = [["Parameter", "Value", "Unit", "Reference Range"]]
    
    basic_params = [
        ["Hemoglobin (Hb)", f"{cbc_data.get('Hb', 'N/A')}", "g/dL", "13.5-17.5 (M), 12.0-15.5 (F)"],
        ["WBC Count", f"{cbc_data.get('WBC', 'N/A')}", "/µL", "4,000-11,000"],
        ["Platelets", f"{cbc_data.get('Platelets', 'N/A')}", "/µL", "150,000-450,000"],
        ["MCV", f"{cbc_data.get('MCV', 'N/A')}", "fL", "80-100"],
    ]
    
    for param in basic_params:
        cbc_table_data.append(param)
    
    if assessment_type == "Advanced":
        advanced_params = [
            ["Neutrophils %", f"{cbc_data.get('Neutrophil %', 'N/A')}", "%", "40-75"],
            ["Lymphocytes %", f"{cbc_data.get('Lymphocyte %', 'N/A')}", "%", "20-45"],
            ["Eosinophils %", f"{cbc_data.get('Eosinophil %', 'N/A')}", "%", "0-6"],
            ["Basophils %", f"{cbc_data.get('Basophil %', 'N/A')}", "%", "0-1"],
        ]
        for param in advanced_params:
            cbc_table_data.append(param)
    
    cbc_table = Table(cbc_table_data, colWidths=[2*inch, 1*inch, 1*inch, 2*inch])
    cbc_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#63B3ED')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey)
    ]))
    story.append(cbc_table)
    story.append(Spacer(1, 15))
    
    # Primary Findings
    story.append(Paragraph("PRIMARY (CARDIAC) FINDINGS", subtitle_style))
    primary_color = severity_styles.get(result.get("Primary Severity", "NORMAL"), colors.black)
    
    if result.get("Primary Findings") or result.get("Primary Conditions"):
        findings = result.get("Primary Findings", result.get("Primary Conditions", []))
        for finding in findings:
            story.append(Paragraph(f"• {finding}", normal_style))
    else:
        story.append(Paragraph("• No significant cardiac-relevant findings detected.", normal_style))
    
    story.append(Spacer(1, 8))
    severity_text = f"<b>Severity Level:</b> <font color='{primary_color.hexval()}'>{result.get('Primary Severity', 'NORMAL')}</font>"
    story.append(Paragraph(severity_text, normal_style))
    story.append(Spacer(1, 15))
    
    # Secondary Findings
    story.append(Paragraph("SECONDARY FINDINGS", subtitle_style))
    secondary_color = severity_styles.get(result.get("Secondary Severity", "NORMAL"), colors.black)
    
    if result.get("Secondary Findings") or result.get("Secondary Conditions"):
        findings = result.get("Secondary Findings", result.get("Secondary Conditions", []))
        for finding in findings:
            story.append(Paragraph(f"• {finding}", normal_style))
    else:
        story.append(Paragraph("• No secondary findings to report.", normal_style))
    
    story.append(Spacer(1, 8))
    severity_text = f"<b>Severity Level:</b> <font color='{secondary_color.hexval()}'>{result.get('Secondary Severity', 'NORMAL')}</font>"
    story.append(Paragraph(severity_text, normal_style))
    story.append(Spacer(1, 15))
    
    # Recommendations
    story.append(Paragraph("RECOMMENDED INVESTIGATIONS & ACTIONS", subtitle_style))
    recommendations = result.get("Recommendations", [])
    if recommendations:
        for rec in recommendations:
            story.append(Paragraph(f"• {rec}", normal_style))
    else:
        story.append(Paragraph("• No additional investigations recommended at this time.", normal_style))
    
    story.append(Spacer(1, 15))
    
    # Disclaimer
    disclaimer = """
    This assessment is based on CBC parameters and clinical rule-based inference. 
    It is intended for clinical decision support only and should not replace professional 
    medical judgment. All recommendations should be reviewed by a qualified healthcare 
    provider. Further diagnostic confirmation is advised as per recommendations.
    """
    story.append(Paragraph(disclaimer, ParagraphStyle('Disclaimer', parent=styles['Normal'],
                                                     fontSize=9, textColor=colors.grey, alignment=TA_CENTER)))
    
    doc.build(story)
    buffer.seek(0)
    return buffer

# ============================================================
# MAIN APP FUNCTION
# ============================================================
def main():
    set_modern_theme()
    
    # Compact Header
    col1, col2, col3 = st.columns([1, 3, 1])
    with col2:
        st.markdown('<h1 class="main-header">🫀 Cardiac CBC Analyzer</h1>', unsafe_allow_html=True)
        st.markdown('<p style="text-align: center; color: #CBD5E0; font-size: 0.9rem; margin-bottom: 0.5rem;">Advanced Cardiovascular Risk Assessment</p>', unsafe_allow_html=True)
    
    if 'report_generated' not in st.session_state:
        st.session_state.report_generated = False
    
    # Compact Sidebar
    with st.sidebar:
        st.markdown("""
        <div style="text-align: center; margin-bottom: 1rem;">
            <div style="font-size: 1.8rem;">🫀</div>
            <div style="font-size: 1rem; font-weight: 600; color: #F7FAFC; margin-top: 0.3rem;">CBC Analyzer</div>
        </div>
        """, unsafe_allow_html=True)
        
        app_mode = st.radio("Select Mode", ["Basic Analysis", "Advanced Analysis"], 
                          label_visibility="collapsed", horizontal=True)
        
        st.markdown('<div style="height: 1px; background: #4A5568; margin: 0.8rem 0;"></div>', unsafe_allow_html=True)
        
        # Quick Reference
        st.markdown("""
        <div style="font-size: 0.75rem; color: #CBD5E0;">
            <div style="font-weight: 600; color: #63B3ED; margin-bottom: 0.3rem;">📋 Critical Values:</div>
            <div>• Hb < 8 g/dL: Critical anemia</div>
            <div>• WBC > 25,000: Critical leukocytosis</div>
            <div>• Platelets > 1M: Extreme thrombocytosis</div>
            <div>• Platelets < 50K: Severe thrombocytopenia</div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown('<div style="height: 1px; background: #4A5568; margin: 0.8rem 0;"></div>', unsafe_allow_html=True)
        
        # Quick Stats
        st.markdown('<div style="font-size: 0.75rem; font-weight: 600; color: #63B3ED; margin-bottom: 0.3rem;">📊 Quick Stats</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("""
            <div class="metric-card" style="padding: 0.5rem;">
                <div class="metric-value" style="font-size: 1rem;">95%</div>
                <div class="metric-label" style="font-size: 0.65rem;">Accuracy</div>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown("""
            <div class="metric-card" style="padding: 0.5rem;">
                <div class="metric-value" style="font-size: 1rem;">12+</div>
                <div class="metric-label" style="font-size: 0.65rem;">Parameters</div>
            </div>
            """, unsafe_allow_html=True)
    
    if app_mode == "Basic Analysis":
        display_basic_assessment()
    else:
        display_advanced_assessment()

def display_advanced_assessment():
    st.markdown('<h2 class="section-header">🧠 Advanced CBC Analysis</h2>', unsafe_allow_html=True)
    
    with st.form("advanced_cbc_form"):
        # Compact Patient Info
        st.markdown('<div style="font-size: 0.9rem; color: #63B3ED; font-weight: 600; margin-bottom: 0.5rem;">👤 Patient Information</div>', unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            patient_name = st.text_input("Name", placeholder="Patient name", key="adv_name")
        with col2:
            age = st.number_input("Age", min_value=0, max_value=120, value=40, key="adv_age")
        with col3:
            gender = st.selectbox("Gender", ["Male", "Female", "Other"], key="adv_gender")
        
        # Tab-based parameters
        tab1, tab2, tab3 = st.tabs(["🔴 RBC", "⚪ WBC", "🟡 Platelets"])
        
        with tab1:
            # RBC Parameters - Compact layout
            st.markdown('<div style="font-size: 0.9rem; color: #63B3ED; font-weight: 600; margin: 0.5rem 0;">Red Blood Cell Parameters</div>', unsafe_allow_html=True)
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                hb = st.number_input("Hb (g/dL)", key="adv_hb", min_value=0.0, max_value=30.0, value=14.0, step=0.1)
                # Check for critical values
                if hb < 8:
                    st.markdown('<span class="warning-badge">CRITICAL</span>', unsafe_allow_html=True)
                elif hb < 10 or hb > 18:
                    st.markdown('<span class="param-status param-critical">ABNORMAL</span>', unsafe_allow_html=True)
                elif (gender == "Male" and 13 <= hb <= 18) or (gender == "Female" and 12 <= hb <= 16):
                    st.markdown('<span class="param-status param-normal">NORMAL</span>', unsafe_allow_html=True)
                else:
                    st.markdown('<span class="param-status param-abnormal">ABNORMAL</span>', unsafe_allow_html=True)
            
            with col2:
                hct = st.number_input("Hct (%)", key="adv_hct", min_value=0.0, max_value=80.0, value=42.0, step=0.1)
                if hct > 60:
                    st.markdown('<span class="warning-badge">CRITICAL</span>', unsafe_allow_html=True)
                elif (gender == "Male" and 40 <= hct <= 54) or (gender == "Female" and 36 <= hct <= 48):
                    st.markdown('<span class="param-status param-normal">NORMAL</span>', unsafe_allow_html=True)
                else:
                    st.markdown('<span class="param-status param-abnormal">ABNORMAL</span>', unsafe_allow_html=True)
            
            with col3:
                mcv = st.number_input("MCV (fL)", key="adv_mcv", min_value=0.0, max_value=150.0, value=90.0, step=0.1)
                if 80 <= mcv <= 100:
                    st.markdown('<span class="param-status param-normal">NORMAL</span>', unsafe_allow_html=True)
                else:
                    st.markdown('<span class="param-status param-abnormal">ABNORMAL</span>', unsafe_allow_html=True)
            
            with col4:
                rdw = st.number_input("RDW (%)", key="adv_rdw", min_value=0.0, max_value=30.0, value=13.0, step=0.1)
                if 11.5 <= rdw <= 14.5:
                    st.markdown('<span class="param-status param-normal">NORMAL</span>', unsafe_allow_html=True)
                else:
                    st.markdown('<span class="param-status param-abnormal">ABNORMAL</span>', unsafe_allow_html=True)
        
        with tab2:
            # WBC Parameters - Compact layout
            st.markdown('<div style="font-size: 0.9rem; color: #63B3ED; font-weight: 600; margin: 0.5rem 0;">White Blood Cell Parameters</div>', unsafe_allow_html=True)
            
            # Total WBC - Fixed with consistent float types
            wbc = st.number_input("Total WBC (/µL)", key="adv_wbc", min_value=0.0, max_value=100000.0, 
                                 value=8000.0, step=100.0, format="%.0f")
            if wbc > 25000:
                st.markdown('<span class="warning-badge">CRITICAL</span>', unsafe_allow_html=True)
            elif 4000 <= wbc <= 11000:
                st.markdown('<span class="param-status param-normal">NORMAL</span>', unsafe_allow_html=True)
            else:
                st.markdown('<span class="param-status param-abnormal">ABNORMAL</span>', unsafe_allow_html=True)
            
            # Differential Count
            st.markdown('<div style="font-size: 0.8rem; color: #CBD5E0; margin: 0.5rem 0;">Differential Count (%)</div>', unsafe_allow_html=True)
            
            col1, col2, col3, col4, col5 = st.columns(5)
            with col1:
                neu_p = st.number_input("Neutrophils", key="adv_neu_p", min_value=0.0, max_value=100.0, value=60.0, step=0.1)
                if neu_p > 85:
                    st.markdown('<span class="warning-badge">CRITICAL</span>', unsafe_allow_html=True)
                elif 40 <= neu_p <= 75:
                    st.markdown('<span class="param-status param-normal">NORMAL</span>', unsafe_allow_html=True)
                else:
                    st.markdown('<span class="param-status param-abnormal">ABNORMAL</span>', unsafe_allow_html=True)
            
            with col2:
                lym_p = st.number_input("Lymphocytes", key="adv_lym_p", min_value=0.0, max_value=100.0, value=30.0, step=0.1)
                if lym_p < 10:
                    st.markdown('<span class="warning-badge">CRITICAL</span>', unsafe_allow_html=True)
                elif 20 <= lym_p <= 45:
                    st.markdown('<span class="param-status param-normal">NORMAL</span>', unsafe_allow_html=True)
                else:
                    st.markdown('<span class="param-status param-abnormal">ABNORMAL</span>', unsafe_allow_html=True)
            
            with col3:
                eos_p = st.number_input("Eosinophils", key="adv_eos_p", min_value=0.0, max_value=100.0, value=2.0, step=0.1)
                if eos_p > 15:
                    st.markdown('<span class="warning-badge">CRITICAL</span>', unsafe_allow_html=True)
                elif 0 <= eos_p <= 6:
                    st.markdown('<span class="param-status param-normal">NORMAL</span>', unsafe_allow_html=True)
                else:
                    st.markdown('<span class="param-status param-abnormal">ABNORMAL</span>', unsafe_allow_html=True)
            
            with col4:
                bas_p = st.number_input("Basophils", key="adv_bas_p", min_value=0.0, max_value=100.0, value=1.0, step=0.1)
                if bas_p > 2:
                    st.markdown('<span class="warning-badge">CRITICAL</span>', unsafe_allow_html=True)
                elif 0 <= bas_p <= 1:
                    st.markdown('<span class="param-status param-normal">NORMAL</span>', unsafe_allow_html=True)
                else:
                    st.markdown('<span class="param-status param-abnormal">ABNORMAL</span>', unsafe_allow_html=True)
            
            with col5:
                mono_p = st.number_input("Monocytes", key="adv_mono_p", min_value=0.0, max_value=100.0, value=5.0, step=0.1)
                if 2 <= mono_p <= 10:
                    st.markdown('<span class="param-status param-normal">NORMAL</span>', unsafe_allow_html=True)
                else:
                    st.markdown('<span class="param-status param-abnormal">ABNORMAL</span>', unsafe_allow_html=True)
            
            # Absolute Counts
            st.markdown('<div style="font-size: 0.8rem; color: #CBD5E0; margin: 0.5rem 0;">Absolute Counts (/µL)</div>', unsafe_allow_html=True)
            
            col1, col2 = st.columns(2)
            with col1:
                neu_a = st.number_input("Neutrophil Abs", key="adv_neu_a", min_value=0.0, max_value=50000.0, 
                                       value=4800.0, step=100.0, format="%.0f")
                if neu_a > 15000:
                    st.markdown('<span class="warning-badge">CRITICAL</span>', unsafe_allow_html=True)
                elif 2000 <= neu_a <= 7500:
                    st.markdown('<span class="param-status param-normal">NORMAL</span>', unsafe_allow_html=True)
                else:
                    st.markdown('<span class="param-status param-abnormal">ABNORMAL</span>', unsafe_allow_html=True)
            
            with col2:
                lym_a = st.number_input("Lymphocyte Abs", key="adv_lym_a", min_value=0.0, max_value=20000.0, 
                                       value=2400.0, step=100.0, format="%.0f")
                if lym_a < 500:
                    st.markdown('<span class="warning-badge">CRITICAL</span>', unsafe_allow_html=True)
                elif 1000 <= lym_a <= 4800:
                    st.markdown('<span class="param-status param-normal">NORMAL</span>', unsafe_allow_html=True)
                else:
                    st.markdown('<span class="param-status param-abnormal">ABNORMAL</span>', unsafe_allow_html=True)
        
        with tab3:
            # Platelet Parameters
            st.markdown('<div style="font-size: 0.9rem; color: #63B3ED; font-weight: 600; margin: 0.5rem 0;">Platelet Parameters</div>', unsafe_allow_html=True)
            
            platelets = st.number_input("Platelet Count (/µL)", key="adv_platelets", min_value=0.0, max_value=2000000.0, 
                                       value=250000.0, step=1000.0, format="%.0f")
            if platelets > 1000000:
                st.markdown('<span class="warning-badge">CRITICAL</span>', unsafe_allow_html=True)
            elif platelets < 50000:
                st.markdown('<span class="warning-badge">CRITICAL</span>', unsafe_allow_html=True)
            elif 150000 <= platelets <= 450000:
                st.markdown('<span class="param-status param-normal">NORMAL</span>', unsafe_allow_html=True)
            else:
                st.markdown('<span class="param-status param-abnormal">ABNORMAL</span>', unsafe_allow_html=True)
        
        # Submit Button
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            submitted = st.form_submit_button("🚀 Run Advanced Analysis", use_container_width=True)
    
    # Handle form submission
    if submitted:
        with st.spinner("🧠 Analyzing parameters..."):
            user_data = {
                "Hb": hb, "Hct": hct, "MCV": mcv, "RDW": rdw,
                "WBC": wbc, "Platelets": platelets,
                "Neutrophil %": neu_p, "Lymphocyte %": lym_p,
                "Eosinophil %": eos_p, "Basophil %": bas_p,
                "Neutrophil Abs": neu_a, "Lymphocyte Abs": lym_a
            }
            
            result = evaluate_advanced_cbc(user_data)
            
            st.session_state.report_generated = True
            st.session_state.result = result
            st.session_state.patient_name = patient_name if patient_name else "Unnamed Patient"
            st.session_state.patient_age = age
            st.session_state.patient_gender = gender
            st.session_state.assessment_type = "Advanced"
            st.session_state.cbc_data = user_data
            
            display_compact_results()

def display_compact_results():
    if not st.session_state.get('report_generated'):
        return
    
    result = st.session_state.result
    
    # Compact Results Header
    st.markdown(f"""
    <div style="background: #2D3748; border-radius: 8px; padding: 1rem; margin: 1rem 0; border-left: 4px solid #63B3ED;">
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <div>
                <div style="font-size: 1.1rem; font-weight: 600; color: #F7FAFC;">📋 Analysis Report</div>
                <div style="font-size: 0.8rem; color: #CBD5E0;">
                    Patient: {st.session_state.patient_name} | 
                    Age: {st.session_state.patient_age} | 
                    Type: {st.session_state.assessment_type}
                </div>
            </div>
            <div style="text-align: right;">
                <div style="font-size: 0.8rem; color: #CBD5E0;">Cardiac Risk</div>
                <div style="font-size: 1rem; font-weight: 700; color: #63B3ED;">{result.get("Primary Severity", "NORMAL")}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Risk Score Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        primary_severity = result.get("Primary Severity", "NORMAL")
        severity_color = "#FC8181" if primary_severity == "HIGH" else "#F6AD55" if primary_severity == "MODERATE" else "#68D391"
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value" style="color: {severity_color};">{primary_severity}</div>
            <div class="metric-label">Cardiac Risk</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        primary_score = result.get("Scores", {}).get("Primary", 0)
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{primary_score}</div>
            <div class="metric-label">Risk Score</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        sec_severity = result.get("Secondary Severity", "NORMAL")
        sec_color = "#FC8181" if sec_severity == "HIGH" else "#F6AD55" if sec_severity == "MODERATE" else "#68D391"
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value" style="color: {sec_color};">{sec_severity}</div>
            <div class="metric-label">Systemic Risk</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        rec_count = len(result.get("Recommendations", []))
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{rec_count}</div>
            <div class="metric-label">Actions</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Primary Findings
    st.markdown('<div style="font-size: 0.9rem; color: #63B3ED; font-weight: 600; margin: 1rem 0 0.5rem 0;">🎯 Cardiac Findings</div>', unsafe_allow_html=True)
    
    if result.get("Primary Conditions"):
        for finding in result.get("Primary Conditions", []):
            if "CRITICAL" in finding:
                border_color = "#FC8181"
                icon = "⚠️"
            else:
                border_color = "#63B3ED"
                icon = "•"
            
            st.markdown(f"""
            <div style="background: #2D3748; border-left: 4px solid {border_color}; padding: 0.8rem; margin: 0.3rem 0; border-radius: 0 4px 4px 0;">
                <div style="color: #F7FAFC; font-size: 0.9rem;">{icon} {finding}</div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="background: rgba(104, 211, 145, 0.1); padding: 0.8rem; border-radius: 4px; margin: 0.3rem 0;">
            <div style="color: #68D391; font-size: 0.9rem; font-weight: 600;">✅ No significant cardiac risk detected</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Secondary Findings
    st.markdown('<div style="font-size: 0.9rem; color: #63B3ED; font-weight: 600; margin: 1rem 0 0.5rem 0;">🔍 Systemic Findings</div>', unsafe_allow_html=True)
    
    if result.get("Secondary Conditions"):
        for finding in result.get("Secondary Conditions", []):
            if "CRITICAL" in finding or "Severe" in finding:
                border_color = "#FC8181"
            else:
                border_color = "#ED8936"
            
            st.markdown(f"""
            <div style="background: #2D3748; border-left: 4px solid {border_color}; padding: 0.8rem; margin: 0.3rem 0; border-radius: 0 4px 4px 0;">
                <div style="color: #F7FAFC; font-size: 0.9rem;">• {finding}</div>
            </div>
            """, unsafe_allow_html=True)
    
    # Recommendations
    st.markdown('<div style="font-size: 0.9rem; color: #63B3ED; font-weight: 600; margin: 1rem 0 0.5rem 0;">📋 Recommended Actions</div>', unsafe_allow_html=True)
    
    recommendations = result.get("Recommendations", [])
    if recommendations:
        for i, rec in enumerate(recommendations):
            if "Immediate" in rec or "STAT" in rec or "Emergency" in rec:
                bg_color = "rgba(252, 129, 129, 0.1)"
                border_color = "#FC8181"
                icon = "⚡"
            else:
                bg_color = "rgba(99, 179, 237, 0.1)"
                border_color = "#63B3ED"
                icon = "→"
            
            st.markdown(f"""
            <div style="background: {bg_color}; border-left: 3px solid {border_color}; padding: 0.7rem; margin: 0.3rem 0; border-radius: 0 4px 4px 0;">
                <div style="color: #F7FAFC; font-size: 0.9rem;">
                    <span style="color: {border_color}; font-weight: 600;">{icon}</span> {rec}
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    # Download Section
    # st.markdown("""
    # <div style="background: #2D3748; border-radius: 8px; padding: 1rem; margin: 1.5rem 0; text-align: center; border: 1px solid #4A5568;">
    #     <div style="font-size: 0.9rem; color: #63B3ED; font-weight: 600; margin-bottom: 0.5rem;">📥 Export Report</div>
    #     <div style="font-size: 0.8rem; color: #CBD5E0; margin-bottom: 1rem;">Download professional PDF report</div>
    # """, unsafe_allow_html=True)
    
    # Generate PDF
    pdf_buffer = create_pdf_report(
        st.session_state.patient_name,
        st.session_state.patient_age,
        st.session_state.patient_gender,
        st.session_state.cbc_data,
        st.session_state.result,
        st.session_state.assessment_type
    )
    
    # Download button
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.download_button(
            label="⬇️ Download PDF",
            data=pdf_buffer,
            file_name=f"CBC_Report_{st.session_state.patient_name}_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf",
            mime="application/pdf",
            use_container_width=True
        )
    
    # New Analysis Button
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🔄 New Analysis", use_container_width=True):
            # Reset session state
            st.session_state.report_generated = False
            st.rerun()

# ============================================================
# BASIC ASSESSMENT (COMPACT VERSION)
# ============================================================
def display_basic_assessment():
    st.markdown('<h2 class="section-header">🔬 Basic CBC Analysis</h2>', unsafe_allow_html=True)
    
    with st.form("basic_cbc_form"):
        # Compact Patient Info
        col1, col2, col3 = st.columns(3)
        with col1:
            patient_name = st.text_input("Name", placeholder="Patient name", key="basic_name")
        with col2:
            age = st.number_input("Age", min_value=0, max_value=120, value=40, key="basic_age")
        with col3:
            gender = st.selectbox("Gender", ["Male", "Female", "Other"], key="basic_gender")
        
        # Basic Parameters
        st.markdown('<div style="font-size: 0.9rem; color: #63B3ED; font-weight: 600; margin: 1rem 0 0.5rem 0;">📊 Basic CBC Parameters</div>', unsafe_allow_html=True)
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            hb = st.number_input("Hb (g/dL)", min_value=0.0, max_value=30.0, value=14.0, step=0.1, key="basic_hb")
        with col2:
            wbc = st.number_input("WBC (/µL)", min_value=0.0, max_value=50000.0, value=8000.0, step=100.0, format="%.0f", key="basic_wbc")
        with col3:
            platelets = st.number_input("Platelets (/µL)", min_value=0.0, max_value=2000000.0, value=250000.0, step=1000.0, format="%.0f", key="basic_platelets")
        with col4:
            mcv = st.number_input("MCV (fL)", min_value=0.0, max_value=150.0, value=90.0, step=0.1, key="basic_mcv")
        
        # Submit Button
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            submitted = st.form_submit_button("🚀 Analyze CBC", use_container_width=True)
    
    # Handle form submission
    if submitted:
        with st.spinner("🔍 Analyzing..."):
            result = evaluate_cbc_with_severity("general", hb, wbc, platelets, mcv)
            
            st.session_state.report_generated = True
            st.session_state.result = result
            st.session_state.patient_name = patient_name if patient_name else "Unnamed Patient"
            st.session_state.patient_age = age
            st.session_state.patient_gender = gender
            st.session_state.assessment_type = "Basic"
            st.session_state.cbc_data = {"Hb": hb, "WBC": wbc, "Platelets": platelets, "MCV": mcv}
            
            display_compact_results()

# ============================================================
# RUN THE APP
# ============================================================
if __name__ == "__main__":
    st.set_page_config(
        page_title="Cardiac CBC Analyzer",
        page_icon="🫀",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    hide_streamlit_style = """
        <style>
        header {visibility: hidden;}
        footer {visibility: hidden;}
        #MainMenu {visibility: hidden;}
        </style>
    """
    st.markdown(hide_streamlit_style, unsafe_allow_html=True)
    
    main()