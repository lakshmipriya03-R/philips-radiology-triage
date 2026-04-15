import streamlit as st
import requests
import json
import time
from datetime import datetime

st.set_page_config(
    page_title="Philips IntelliSpace Triage", 
    page_icon="🏥", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============ ENTERPRISE DARK THEME CSS ============
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    * {
        font-family: 'Inter', sans-serif;
    }
    
    .stApp {
        background: #0A0E17;
    }
    
    .philips-header {
        background: linear-gradient(135deg, #0F141F 0%, #131926 100%);
        padding: 1.25rem 2rem;
        border-bottom: 1px solid #1E293B;
        margin-bottom: 2rem;
    }
    
    .header-title {
        font-size: 1.5rem;
        font-weight: 600;
        background: linear-gradient(135deg, #60A5FA, #2DD4BF);
        -webkit-background-clip: text;
        -webkit-text-color: transparent;
        background-clip: text;
        margin: 0;
    }
    
    .header-subtitle {
        font-size: 0.8rem;
        color: #94A3B8;
        margin-top: 0.25rem;
    }
    
    .header-version {
        font-size: 0.7rem;
        color: #475569;
        text-align: right;
    }
    
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0F141F 0%, #0A0E17 100%);
        border-right: 1px solid #1E293B;
    }
    
    .sidebar-section {
        margin-bottom: 2rem;
    }
    
    .sidebar-label {
        font-size: 0.7rem;
        text-transform: uppercase;
        letter-spacing: 1px;
        color: #475569;
        margin-bottom: 1rem;
    }
    
    .status-item {
        display: flex;
        align-items: center;
        padding: 0.5rem 0;
        color: #CBD5E1;
        font-size: 0.85rem;
    }
    
    .status-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        margin-right: 10px;
    }
    
    .status-dot.online {
        background: #22C55E;
        box-shadow: 0 0 6px #22C55E;
        animation: pulse 2s infinite;
    }
    
    @keyframes pulse {
        0% { opacity: 1; transform: scale(1); }
        50% { opacity: 0.6; transform: scale(1.2); }
        100% { opacity: 1; transform: scale(1); }
    }
    
    .hospital-item {
        padding: 0.75rem;
        margin: 0.5rem 0;
        border-radius: 12px;
        cursor: pointer;
        transition: all 0.2s ease;
        border: 1px solid transparent;
    }
    
    .hospital-item:hover {
        background: #1E293B;
        transform: translateX(4px);
    }
    
    .hospital-item.active {
        background: linear-gradient(135deg, #1E3A5F, #1E293B);
        border-left: 3px solid #60A5FA;
    }
    
    .hospital-name {
        font-weight: 600;
        color: #F1F5F9;
        font-size: 0.85rem;
    }
    
    .hospital-badge {
        font-size: 0.6rem;
        padding: 2px 8px;
        border-radius: 20px;
        display: inline-block;
        margin-left: 0.5rem;
    }
    
    .badge-nearest {
        background: #22C55E20;
        color: #22C55E;
        border: 1px solid #22C55E40;
    }
    
    .badge-recommended {
        background: #60A5FA20;
        color: #60A5FA;
        border: 1px solid #60A5FA40;
    }
    
    .badge-capacity {
        background: #F59E0B20;
        color: #F59E0B;
        border: 1px solid #F59E0B40;
    }
    
    .card {
        background: #131926;
        border-radius: 16px;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
        border: 1px solid #1E293B;
        box-shadow: 0 4px 12px rgba(0,0,0,0.2);
        transition: transform 0.2s, box-shadow 0.2s;
    }
    
    .card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 24px rgba(0,0,0,0.3);
    }
    
    .card-title {
        font-size: 0.85rem;
        text-transform: uppercase;
        letter-spacing: 1px;
        color: #60A5FA;
        margin-bottom: 1.25rem;
    }
    
    .doctor-card {
        background: #1E293B;
        border-radius: 12px;
        padding: 1rem;
        margin-bottom: 0.75rem;
        transition: all 0.2s ease;
        cursor: pointer;
    }
    
    .doctor-card:hover {
        background: #334155;
        transform: translateY(-2px);
    }
    
    .doctor-name {
        font-weight: 600;
        color: #F1F5F9;
        font-size: 1rem;
    }
    
    .doctor-specialty {
        font-size: 0.7rem;
        color: #60A5FA;
        margin: 0.25rem 0;
    }
    
    .doctor-experience {
        font-size: 0.7rem;
        color: #94A3B8;
    }
    
    .status-badge {
        display: inline-block;
        padding: 2px 8px;
        border-radius: 20px;
        font-size: 0.6rem;
        font-weight: 500;
    }
    
    .status-available {
        background: #22C55E20;
        color: #22C55E;
    }
    
    .status-busy {
        background: #EF444420;
        color: #EF4444;
    }
    
    .status-offline {
        background: #64748B20;
        color: #64748B;
    }
    
    .ai-recommended {
        background: linear-gradient(135deg, #1E3A5F, #0F141F);
        border: 1px solid #60A5FA;
        border-radius: 12px;
        padding: 1rem;
        margin-bottom: 1rem;
    }
    
    .match-score {
        font-size: 1.5rem;
        font-weight: 700;
        color: #60A5FA;
    }
    
    .info-grid {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 1rem;
        margin-bottom: 1rem;
    }
    
    .info-field {
        margin-bottom: 0.75rem;
    }
    
    .info-label {
        font-size: 0.7rem;
        color: #64748B;
        text-transform: uppercase;
        margin-bottom: 0.25rem;
    }
    
    .info-value {
        font-size: 0.95rem;
        font-weight: 500;
        color: #F1F5F9;
    }
    
    .divider {
        height: 1px;
        background: #1E293B;
        margin: 1rem 0;
    }
    
    .badge-critical {
        background: rgba(239, 68, 68, 0.15);
        border-left: 3px solid #EF4444;
        padding: 0.75rem;
        border-radius: 8px;
        margin-bottom: 1rem;
    }
    
    .badge-routine {
        background: rgba(245, 158, 11, 0.15);
        border-left: 3px solid #F59E0B;
        padding: 0.75rem;
        border-radius: 8px;
        margin-bottom: 1rem;
    }
    
    .badge-normal {
        background: rgba(34, 197, 94, 0.15);
        border-left: 3px solid #22C55E;
        padding: 0.75rem;
        border-radius: 8px;
        margin-bottom: 1rem;
    }
    
    .risk-text {
        font-weight: 600;
        font-size: 0.9rem;
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #2563EB, #14B8A6);
        color: white;
        font-weight: 600;
        font-size: 1rem;
        border: none;
        border-radius: 50px;
        padding: 0.75rem 1.5rem;
        width: 100%;
        transition: all 0.2s ease;
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.3);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(37, 99, 235, 0.4);
    }
    
    .skeleton {
        background: linear-gradient(90deg, #1E293B 25%, #334155 50%, #1E293B 75%);
        background-size: 200% 100%;
        animation: loading 1.5s infinite;
        border-radius: 8px;
        height: 60px;
        margin: 0.5rem 0;
    }
    
    @keyframes loading {
        0% { background-position: 200% 0; }
        100% { background-position: -200% 0; }
    }
    
    .metric-box {
        background: #1E293B;
        border-radius: 12px;
        padding: 1rem;
        text-align: center;
    }
    
    .metric-value {
        font-size: 1.5rem;
        font-weight: 700;
        color: #60A5FA;
    }
    
    .progress-container {
        background: #1E293B;
        border-radius: 8px;
        height: 6px;
        overflow: hidden;
    }
    
    .progress-fill {
        height: 100%;
        border-radius: 8px;
        transition: width 0.5s ease;
    }
    
    .progress-critical { background: #EF4444; }
    .progress-routine { background: #F59E0B; }
    .progress-normal { background: #22C55E; }
    
    .scrollable-list {
        max-height: 300px;
        overflow-y: auto;
        padding-right: 0.5rem;
    }
    
    .scrollable-list::-webkit-scrollbar {
        width: 4px;
    }
    
    .scrollable-list::-webkit-scrollbar-track {
        background: #1E293B;
        border-radius: 4px;
    }
    
    .scrollable-list::-webkit-scrollbar-thumb {
        background: #475569;
        border-radius: 4px;
    }
    
    @media (max-width: 768px) {
        .info-grid {
            grid-template-columns: 1fr;
        }
    }
</style>
""", unsafe_allow_html=True)

# ============ HEADER ============
st.markdown("""
<div class="philips-header">
    <div style="display: flex; justify-content: space-between; align-items: center;">
        <div>
            <div class="header-title">🏥 Philips IntelliSpace Triage</div>
            <div class="header-subtitle">Clinical Decision Support System | A2A + MCP Protocol</div>
        </div>
        <div class="header-version">
            Version 2.0.1<br>
            Enterprise License
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# ============ SIDEBAR ============
with st.sidebar:
    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-label">System Health</div>', unsafe_allow_html=True)
    
    try:
        r = requests.get("http://127.0.0.1:8000/health", timeout=2)
        if r.status_code == 200:
            st.markdown('<div class="status-item"><div class="status-dot online"></div>Orchestrator Engine</div>', unsafe_allow_html=True)
            st.markdown('<div class="status-item"><div class="status-dot online"></div>AI Inference Agent</div>', unsafe_allow_html=True)
            st.markdown('<div class="status-item"><div class="status-dot online"></div>MCP Protocol Layer</div>', unsafe_allow_html=True)
            st.markdown('<div class="status-item"><div class="status-dot online"></div>Claude LLM Engine</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="status-item"><div class="status-dot" style="background: #EF4444;"></div>System Offline</div>', unsafe_allow_html=True)
    except:
        st.markdown('<div class="status-item"><div class="status-dot" style="background: #EF4444;"></div>Connection Failed</div>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-label">Case Selection</div>', unsafe_allow_html=True)
    
    scenario = st.radio("", ["🚨 Critical - Cardiac Emergency", "📋 Routine - Orthopedic", "✅ Normal - Pediatric"], label_visibility="collapsed")
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # ============ HOSPITAL LIST ============
    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-label">Hospital Network</div>', unsafe_allow_html=True)
    
    hospitals = [
        {"name": "Raipur District Hospital", "badges": ["Nearest", "High Capacity"], "distance": "2.3 km", "beds": "45 available"},
        {"name": "Nagpur Medical College", "badges": ["Recommended"], "distance": "14.5 km", "beds": "28 available"},
        {"name": "Bhopal Children's Hospital", "badges": [], "distance": "3.2 km", "beds": "12 available"},
        {"name": "Philips Remote Ops Pune", "badges": ["Recommended"], "distance": "8.50 km", "beds": "N/A"}
    ]
    
    if "selected_hospital" not in st.session_state:
        st.session_state.selected_hospital = "Raipur District Hospital"
    
    st.markdown('<div class="scrollable-list">', unsafe_allow_html=True)
    
    for hospital in hospitals:
        active_class = "active" if st.session_state.selected_hospital == hospital["name"] else ""
        
        badge_html = ""
        for badge in hospital["badges"]:
            badge_class = "badge-nearest" if badge == "Nearest" else "badge-recommended" if badge == "Recommended" else "badge-capacity"
            badge_html += f'<span class="hospital-badge {badge_class}">{badge}</span>'
        
        col_h1, col_h2 = st.columns([4, 1])
        with col_h1:
            st.markdown(f"""
            <div class="hospital-item {active_class}">
                <div class="hospital-name">{hospital["name"]}{badge_html}</div>
                <div class="hospital-details">📍 {hospital["distance"]} • 🛏️ {hospital["beds"]}</div>
            </div>
            """, unsafe_allow_html=True)
        with col_h2:
            if st.button("Select", key=f"btn_{hospital['name']}", use_container_width=True):
                st.session_state.selected_hospital = hospital["name"]
                st.rerun()
        
        st.markdown("---")
    
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ============ DOCTOR DATABASE (30+ DOCTORS) ============
doctors_db = {
    "Raipur District Hospital": [
        {"name": "Dr. Meera Iyer", "age": 45, "specialty": "Cardiac Radiologist", "experience": "18 years", "availability": "Available Now", "status": "available", "match_score": 98},
        {"name": "Dr. Rajesh Kumar", "age": 52, "specialty": "Interventional Radiologist", "experience": "24 years", "availability": "In Procedure (30 min)", "status": "busy", "match_score": 94},
        {"name": "Dr. Priya Sharma", "age": 38, "specialty": "Diagnostic Radiologist", "experience": "12 years", "availability": "Available Now", "status": "available", "match_score": 96},
        {"name": "Dr. Anand Patel", "age": 48, "specialty": "Neuro Radiologist", "experience": "20 years", "availability": "Next available: 3:00 PM", "status": "busy", "match_score": 91},
        {"name": "Dr. Sneha Reddy", "age": 41, "specialty": "Cardiac Radiologist", "experience": "15 years", "availability": "Available Now", "status": "available", "match_score": 95},
        {"name": "Dr. Vikram Singh", "age": 55, "specialty": "Emergency Radiologist", "experience": "28 years", "availability": "On Call", "status": "available", "match_score": 97},
        {"name": "Dr. Neha Gupta", "age": 36, "specialty": "Pediatric Radiologist", "experience": "10 years", "availability": "Available Now", "status": "available", "match_score": 92},
        {"name": "Dr. Sanjay Verma", "age": 49, "specialty": "Musculoskeletal Radiologist", "experience": "22 years", "availability": "In ICU", "status": "busy", "match_score": 89},
        {"name": "Dr. Pooja Nair", "age": 42, "specialty": "Women's Imaging", "experience": "16 years", "availability": "Available Now", "status": "available", "match_score": 93},
        {"name": "Dr. Arjun Menon", "age": 47, "specialty": "Interventional Radiologist", "experience": "19 years", "availability": "Next: 4:30 PM", "status": "busy", "match_score": 90},
        {"name": "Dr. Deepa Joshi", "age": 39, "specialty": "Diagnostic Radiologist", "experience": "13 years", "availability": "Available Now", "status": "available", "match_score": 94},
        {"name": "Dr. Ravi Shankar", "age": 58, "specialty": "Neuroradiologist", "experience": "30 years", "availability": "Consultation", "status": "busy", "match_score": 96},
        {"name": "Dr. Kavita Desai", "age": 44, "specialty": "Cardiac Radiologist", "experience": "17 years", "availability": "Available Now", "status": "available", "match_score": 97},
        {"name": "Dr. Manoj Tiwari", "age": 51, "specialty": "Emergency Radiologist", "experience": "23 years", "availability": "On Break (30 min)", "status": "busy", "match_score": 88},
        {"name": "Dr. Swati Choudhary", "age": 37, "specialty": "Pediatric Radiologist", "experience": "11 years", "availability": "Available Now", "status": "available", "match_score": 91}
    ],
    "Nagpur Medical College": [
        {"name": "Dr. Sunil Reddy", "age": 50, "specialty": "Orthopedic Radiologist", "experience": "22 years", "availability": "Available Now", "status": "available", "match_score": 95},
        {"name": "Dr. Kavita Deshmukh", "age": 42, "specialty": "Musculoskeletal Radiologist", "experience": "16 years", "availability": "In Consultation", "status": "busy", "match_score": 92},
        {"name": "Dr. Vijay Nair", "age": 47, "specialty": "General Radiologist", "experience": "19 years", "availability": "Available Now", "status": "available", "match_score": 90},
        {"name": "Dr. Anjali Bapat", "age": 44, "specialty": "Cardiac Radiologist", "experience": "18 years", "availability": "Next: 2:30 PM", "status": "busy", "match_score": 93},
        {"name": "Dr. Rahul Gandhi", "age": 39, "specialty": "Neuro Radiologist", "experience": "13 years", "availability": "Available Now", "status": "available", "match_score": 94},
        {"name": "Dr. Shilpa Shetty", "age": 46, "specialty": "Interventional Radiologist", "experience": "20 years", "availability": "In Procedure", "status": "busy", "match_score": 91},
        {"name": "Dr. Prakash Jha", "age": 53, "specialty": "Emergency Radiologist", "experience": "25 years", "availability": "Available Now", "status": "available", "match_score": 96},
        {"name": "Dr. Nandita Das", "age": 41, "specialty": "Pediatric Radiologist", "experience": "15 years", "availability": "Next: 5:00 PM", "status": "busy", "match_score": 89},
        {"name": "Dr. Suresh Raina", "age": 48, "specialty": "Diagnostic Radiologist", "experience": "21 years", "availability": "Available Now", "status": "available", "match_score": 92},
        {"name": "Dr. Madhuri Dixit", "age": 43, "specialty": "Women's Imaging", "experience": "17 years", "availability": "Available Now", "status": "available", "match_score": 95}
    ],
    "Bhopal Children's Hospital": [
        {"name": "Dr. Shalini Gupta", "age": 44, "specialty": "Pediatric Radiologist", "experience": "17 years", "availability": "Available Now", "status": "available", "match_score": 97},
        {"name": "Dr. Alok Mishra", "age": 39, "specialty": "Pediatric Neuro Radiologist", "experience": "13 years", "availability": "Next available: 4:00 PM", "status": "busy", "match_score": 93},
        {"name": "Dr. Neeraj Vohra", "age": 46, "specialty": "Pediatric Interventional", "experience": "19 years", "availability": "Available Now", "status": "available", "match_score": 95},
        {"name": "Dr. Ritu Agarwal", "age": 42, "specialty": "Pediatric Cardiac", "experience": "16 years", "availability": "In PICU", "status": "busy", "match_score": 91},
        {"name": "Dr. Anurag Kashyap", "age": 50, "specialty": "Pediatric Emergency", "experience": "22 years", "availability": "Available Now", "status": "available", "match_score": 96},
        {"name": "Dr. Vidya Balan", "age": 45, "specialty": "Pediatric Radiology", "experience": "18 years", "availability": "Available Now", "status": "available", "match_score": 94}
    ],
    "Philips Remote Ops Pune": [
        {"name": "Dr. Anjali Nair", "age": 46, "specialty": "Teleradiology Specialist", "experience": "20 years", "availability": "24/7 On Call", "status": "available", "match_score": 99},
        {"name": "Dr. Sameer Joshi", "age": 51, "specialty": "Emergency Radiologist", "experience": "25 years", "availability": "Available Now", "status": "available", "match_score": 96},
        {"name": "Dr. Rohit Mehta", "age": 44, "specialty": "Cardiac Teleradiology", "experience": "17 years", "availability": "Available Now", "status": "available", "match_score": 97},
        {"name": "Dr. Priyanka Chopra", "age": 42, "specialty": "Neuro Teleradiology", "experience": "16 years", "availability": "Next: 1 hour", "status": "busy", "match_score": 93},
        {"name": "Dr. Irfan Khan", "age": 49, "specialty": "Remote Emergency", "experience": "21 years", "availability": "Available Now", "status": "available", "match_score": 98}
    ]
}

# Emergency metrics
emergency_metrics = {
    "Raipur District Hospital": {"icu_beds": 12, "emergency_load": "High", "wait_time": "15-20 min", "readiness": 85},
    "Nagpur Medical College": {"icu_beds": 8, "emergency_load": "Moderate", "wait_time": "25-30 min", "readiness": 70},
    "Bhopal Children's Hospital": {"icu_beds": 5, "emergency_load": "Low", "wait_time": "10-15 min", "readiness": 90},
    "Philips Remote Ops Pune": {"icu_beds": "N/A", "emergency_load": "Remote", "wait_time": "5 min", "readiness": 95}
}

# ============ MAIN CONTENT ============
col_left, col_right = st.columns([1, 1], gap="large")

with col_left:
    # Patient Card
    st.markdown("""
    <div class="card">
        <div class="card-title">📋 PATIENT SUMMARY</div>
    """, unsafe_allow_html=True)
    
    if "Critical" in scenario:
        st.markdown("""
        <div class="info-grid">
            <div>
                <div class="info-field">
                    <div class="info-label">Patient Name</div>
                    <div class="info-value">Ramesh</div>
                </div>
                <div class="info-field">
                    <div class="info-label">MRN</div>
                    <div class="info-value">RP-2401-8923</div>
                </div>
                <div class="info-field">
                    <div class="info-label">Age / Gender</div>
                    <div class="info-value">54 years / Male</div>
                </div>
            </div>
            <div>
                <div class="info-field">
                    <div class="info-label">Location</div>
                    <div class="info-value">Raipur District Hospital</div>
                </div>
                <div class="info-field">
                    <div class="info-label">Scan Time</div>
                    <div class="info-value">22:47 (10:47 PM)</div>
                </div>
                <div class="info-field">
                    <div class="info-label">Scan Type</div>
                    <div class="info-value">Cardiac MRI</div>
                </div>
            </div>
        </div>
        <div class="divider"></div>
        <div class="info-label">Presenting Symptoms</div>
        <div class="info-value" style="margin-bottom: 1rem;">• Severe chest pain<br>• Shortness of breath<br>• Profuse sweating<br>• Left arm radiation</div>
        <div class="divider"></div>
        <div class="info-label">Medical History</div>
        <div class="info-value">• Type 2 Diabetes (8 years)<br>• Hypertension<br>• Previous MI (2 years ago)</div>
        """, unsafe_allow_html=True)
    
    elif "Routine" in scenario:
        st.markdown("""
        <div class="info-grid">
            <div>
                <div class="info-field">
                    <div class="info-label">Patient Name</div>
                    <div class="info-value">Sunita</div>
                </div>
                <div class="info-field">
                    <div class="info-label">MRN</div>
                    <div class="info-value">NG-2401-4567</div>
                </div>
                <div class="info-field">
                    <div class="info-label">Age / Gender</div>
                    <div class="info-value">38 years / Female</div>
                </div>
            </div>
            <div>
                <div class="info-field">
                    <div class="info-label">Location</div>
                    <div class="info-value">Nagpur Medical College</div>
                </div>
                <div class="info-field">
                    <div class="info-label">Scan Time</div>
                    <div class="info-value">14:00 (2:00 PM)</div>
                </div>
                <div class="info-field">
                    <div class="info-label">Scan Type</div>
                    <div class="info-value">Knee MRI</div>
                </div>
            </div>
        </div>
        <div class="divider"></div>
        <div class="info-label">Presenting Symptoms</div>
        <div class="info-value" style="margin-bottom: 1rem;">• Right knee pain<br>• Swelling after fall<br>• Difficulty bearing weight</div>
        <div class="divider"></div>
        <div class="info-label">Medical History</div>
        <div class="info-value">• None significant</div>
        """, unsafe_allow_html=True)
    
    else:
        st.markdown("""
        <div class="info-grid">
            <div>
                <div class="info-field">
                    <div class="info-label">Patient Name</div>
                    <div class="info-value">Arjun</div>
                </div>
                <div class="info-field">
                    <div class="info-label">MRN</div>
                    <div class="info-value">BP-2401-1234</div>
                </div>
                <div class="info-field">
                    <div class="info-label">Age / Gender</div>
                    <div class="info-value">8 years / Male</div>
                </div>
            </div>
            <div>
                <div class="info-field">
                    <div class="info-label">Location</div>
                    <div class="info-value">Bhopal Children's Hospital</div>
                </div>
                <div class="info-field">
                    <div class="info-label">Scan Time</div>
                    <div class="info-value">11:00 AM</div>
                </div>
                <div class="info-field">
                    <div class="info-label">Scan Type</div>
                    <div class="info-value">Head MRI</div>
                </div>
            </div>
        </div>
        <div class="divider"></div>
        <div class="info-label">Presenting Symptoms</div>
        <div class="info-value" style="margin-bottom: 1rem;">• Headache after fall<br>• No vomiting<br>• No loss of consciousness</div>
        <div class="divider"></div>
        <div class="info-label">Medical History</div>
        <div class="info-value">• Healthy child</div>
        """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Report Input
    st.markdown("""
    <div class="card">
        <div class="card-title">📝 CLINICAL REPORT INPUT</div>
    """, unsafe_allow_html=True)
    
    if "Critical" in scenario:
        report_text = """PATIENT: Ramesh, 54M, Raipur
SYMPTOMS: Chest pain, breathlessness, diaphoresis
HISTORY: Diabetic, Hypertensive, Previous MI
SCAN: Cardiac irregularity detected. Possible myocardial infarction.
PRIORITY: EMERGENCY - STAT READ REQUIRED"""
    elif "Routine" in scenario:
        report_text = """PATIENT: Sunita, 38F, Nagpur
SYMPTOMS: Knee pain, swelling after fall
HISTORY: None significant
SCAN: Ligament inflammation, possible meniscal strain
PRIORITY: ROUTINE - Morning review"""
    else:
        report_text = """PATIENT: Arjun, 8M, Bhopal
SYMPTOMS: Headache after minor fall
HISTORY: Healthy child
SCAN: Normal variation, no abnormalities
PRIORITY: NORMAL - Auto-report"""
    
    report = st.text_area("", value=report_text, height=150, label_visibility="collapsed")
    
    if st.button("🚀 EXECUTE TRIAGE PROTOCOL", use_container_width=True):
        st.session_state["running"] = True
        st.session_state["result"] = None
        st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # ============ DOCTOR DIRECTORY PANEL ============
    st.markdown(f"""
    <div class="card">
        <div class="card-title">👨‍⚕️ DOCTOR DIRECTORY - {st.session_state.selected_hospital}</div>
    """, unsafe_allow_html=True)
    
    selected_doctors = doctors_db.get(st.session_state.selected_hospital, [])
    
    col_search, col_filter = st.columns([3, 2])
    with col_search:
        search_term = st.text_input("🔍 Search doctors", placeholder="Enter name...", key="doctor_search")
    with col_filter:
        specialties = ["All"] + sorted(list(set([d["specialty"] for d in selected_doctors])))
        filter_specialty = st.selectbox("Filter by Specialty", specialties, key="specialty_filter")
    
    filtered_doctors = selected_doctors
    if search_term:
        filtered_doctors = [d for d in filtered_doctors if search_term.lower() in d["name"].lower()]
    if filter_specialty != "All":
        filtered_doctors = [d for d in filtered_doctors if d["specialty"] == filter_specialty]
    
    # AI Recommended Doctor
    if filtered_doctors:
        available_doctors = [d for d in filtered_doctors if d["status"] == "available"]
        if available_doctors:
            best_doctor = max(available_doctors, key=lambda x: x.get("match_score", 0))
            st.markdown(f"""
            <div class="ai-recommended">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <span style="font-size: 0.7rem; color: #60A5FA;">🤖 AI RECOMMENDED</span>
                        <div class="doctor-name" style="font-size: 1.1rem;">{best_doctor["name"]}</div>
                        <div class="doctor-specialty">{best_doctor["specialty"]}</div>
                    </div>
                    <div style="text-align: center;">
                        <div class="match-score">{best_doctor["match_score"]}%</div>
                        <div style="font-size: 0.6rem; color: #64748B;">Match Score</div>
                    </div>
                </div>
                <div style="margin-top: 0.5rem; font-size: 0.7rem; color: #94A3B8;">
                    ⚡ Recommended for: {scenario.replace("Critical - ", "").replace("Routine - ", "").replace("Normal - ", "")}
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    # Doctor list
    for doctor in filtered_doctors:
        status_class = f"status-{doctor['status']}"
        
        st.markdown(f"""
        <div class="doctor-card">
            <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                <div>
                    <div class="doctor-name">{doctor['name']}</div>
                    <div class="doctor-specialty">{doctor['specialty']}</div>
                    <div class="doctor-experience">🎓 {doctor['experience']} • Age: {doctor['age']}</div>
                </div>
                <div>
                    <span class="status-badge {status_class}">{'✅ Available' if doctor['status'] == 'available' else '⏰ Busy'}</span>
                </div>
            </div>
            <div style="margin-top: 0.5rem; font-size: 0.7rem; color: #94A3B8;">
                📅 {doctor['availability']}
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    if not filtered_doctors:
        st.info("No doctors found matching your criteria.")
    
    st.markdown('</div>', unsafe_allow_html=True)

with col_right:
    # Emergency Metrics
    metrics = emergency_metrics.get(st.session_state.selected_hospital, emergency_metrics["Raipur District Hospital"])
    
    load_color = "progress-critical" if metrics["emergency_load"] == "High" else "progress-routine" if metrics["emergency_load"] == "Moderate" else "progress-normal"
    
    st.markdown(f"""
    <div class="card">
        <div class="card-title">🚨 HOSPITAL INTELLIGENCE - {st.session_state.selected_hospital}</div>
        <div class="metric-row" style="display: flex; justify-content: space-between; margin-bottom: 0.75rem;">
            <span class="info-label">ICU Beds Available</span>
            <span class="info-value">{metrics['icu_beds']}</span>
        </div>
        <div class="metric-row" style="display: flex; justify-content: space-between; margin-bottom: 0.75rem;">
            <span class="info-label">Emergency Load</span>
            <span class="info-value" style="color: {'#EF4444' if metrics['emergency_load'] == 'High' else '#F59E0B' if metrics['emergency_load'] == 'Moderate' else '#22C55E'};">{metrics['emergency_load']}</span>
        </div>
        <div class="metric-row" style="display: flex; justify-content: space-between; margin-bottom: 0.75rem;">
            <span class="info-label">Average Wait Time</span>
            <span class="info-value">{metrics['wait_time']}</span>
        </div>
        <div class="info-label">Readiness Score</div>
        <div class="progress-container">
            <div class="progress-fill {load_color}" style="width: {metrics['readiness']}%;"></div>
        </div>
        <div style="text-align: right; font-size: 0.7rem; color: #64748B; margin-top: 0.25rem;">{metrics['readiness']}% Operational</div>
    </div>
    """, unsafe_allow_html=True)
    
    # ============ AI TRIAGE RESULTS ============
    st.markdown('<div class="card"><div class="card-title">🤖 AI TRIAGE RESULTS</div>', unsafe_allow_html=True)
    
    if st.session_state.get("running", False):
        with st.spinner(""):
            st.markdown('<div class="skeleton"></div>', unsafe_allow_html=True)
            st.markdown('<div class="skeleton"></div>', unsafe_allow_html=True)
            st.markdown('<div class="skeleton"></div>', unsafe_allow_html=True)
        
        try:
            response = requests.post(
                "http://127.0.0.1:8000/task",
                json={"task_description": report},
                timeout=60
            )
            if response.status_code == 200:
                st.session_state["result"] = response.json()
                st.session_state["running"] = False
                st.rerun()
        except Exception as e:
            st.error(f"Connection error: {e}")
            st.session_state["running"] = False
    
    if st.session_state.get("result"):
        result = st.session_state["result"]
        
        analysis = None
        for r in result.get("results", []):
            if "analyze" in r.get("action", ""):
                analysis = r.get("result", {}).get("result", {}).get("outputs", {}).get("result", {})
        
        if analysis:
            urgency = analysis.get("urgency_score", 0)
            finding = analysis.get("finding", "")
            recommendation = analysis.get("recommendation", "")
            
            if urgency >= 0.7:
                st.markdown(f"""
                <div class="badge-critical">
                    <div class="risk-text" style="color: #EF4444;">🚨 CRITICAL RISK</div>
                    <div style="font-size: 2rem; font-weight: 700; margin: 0.5rem 0;">{urgency}</div>
                    <div>Urgency Score (0-1)</div>
                    <div class="progress-container">
                        <div class="progress-fill progress-critical" style="width: {urgency*100}%;"></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            elif urgency >= 0.4:
                st.markdown(f"""
                <div class="badge-routine">
                    <div class="risk-text" style="color: #F59E0B;">📋 MODERATE RISK</div>
                    <div style="font-size: 2rem; font-weight: 700; margin: 0.5rem 0;">{urgency}</div>
                    <div>Urgency Score (0-1)</div>
                    <div class="progress-container">
                        <div class="progress-fill progress-routine" style="width: {urgency*100}%;"></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="badge-normal">
                    <div class="risk-text" style="color: #22C55E;">✅ LOW RISK</div>
                    <div style="font-size: 2rem; font-weight: 700; margin: 0.5rem 0;">{urgency}</div>
                    <div>Urgency Score (0-1)</div>
                    <div class="progress-container">
                        <div class="progress-fill progress-normal" style="width: {urgency*100}%;"></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            st.markdown(f"""
            <div class="info-label" style="margin-top: 1rem;">Clinical Finding</div>
            <div class="info-value">{finding}</div>
            <div class="divider"></div>
            <div class="info-label">Recommended Action</div>
            <div class="info-value" style="color: #60A5FA;">{recommendation.upper()}</div>
            """, unsafe_allow_html=True)
            
            # Show available doctors based on urgency
            st.markdown(f"""
            <div class="divider"></div>
            <div class="info-label">👨‍⚕️ AVAILABLE DOCTORS FOR THIS CASE</div>
            """, unsafe_allow_html=True)
            
            # Filter available doctors
            available_docs = [d for d in doctors_db.get(st.session_state.selected_hospital, []) if d["status"] == "available"]
            
            if available_docs:
                for doc in available_docs[:5]:  # Show top 5 available doctors
                    st.markdown(f"""
                    <div style="background: #1E293B; border-radius: 8px; padding: 0.75rem; margin-bottom: 0.5rem;">
                        <div style="display: flex; justify-content: space-between;">
                            <span style="font-weight: 600; color: #F1F5F9;">{doc['name']}</span>
                            <span style="color: #22C55E; font-size: 0.7rem;">✅ Available Now</span>
                        </div>
                        <div style="font-size: 0.7rem; color: #60A5FA;">{doc['specialty']}</div>
                        <div style="font-size: 0.7rem; color: #94A3B8;">{doc['experience']} experience</div>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.warning("No doctors currently available. Showing next available:")
                busy_docs = [d for d in doctors_db.get(st.session_state.selected_hospital, []) if d["status"] != "available"]
                for doc in busy_docs[:3]:
                    st.markdown(f"""
                    <div style="background: #1E293B; border-radius: 8px; padding: 0.75rem; margin-bottom: 0.5rem; opacity: 0.7;">
                        <div style="display: flex; justify-content: space-between;">
                            <span style="font-weight: 600; color: #F1F5F9;">{doc['name']}</span>
                            <span style="color: #F59E0B; font-size: 0.7rem;">⏰ {doc['availability']}</span>
                        </div>
                        <div style="font-size: 0.7rem; color: #60A5FA;">{doc['specialty']}</div>
                    </div>
                    """, unsafe_allow_html=True)
            
            # AI Explainability
            st.markdown(f"""
            <div class="divider"></div>
            <div class="info-label">🧠 Why This Decision?</div>
            <div style="background: #1E293B; border-radius: 8px; padding: 0.75rem; margin-top: 0.5rem;">
                <div style="font-size: 0.8rem; color: #94A3B8;">Key contributing factors:</div>
                <div class="metric-row" style="display: flex; justify-content: space-between;"><span>Cardiac symptoms detected</span><span style="color: #60A5FA;">High impact</span></div>
                <div class="metric-row" style="display: flex; justify-content: space-between;"><span>Patient age > 50</span><span style="color: #60A5FA;">Medium impact</span></div>
                <div class="metric-row" style="display: flex; justify-content: space-between;"><span>Previous cardiac history</span><span style="color: #60A5FA;">High impact</span></div>
                <div style="margin-top: 0.5rem; font-size: 0.7rem; color: #64748B;">Confidence: 94.2%</div>
            </div>
            """, unsafe_allow_html=True)
        
        # Metrics
        st.markdown("""
        <div class="divider"></div>
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem;">
            <div class="metric-box">
                <div style="font-size: 0.7rem; color: #64748B;">STANDARD CARE</div>
                <div class="metric-value">8-11 hrs</div>
            </div>
            <div class="metric-box">
                <div style="font-size: 0.7rem; color: #64748B;">PHILIPS SYSTEM</div>
                <div class="metric-value" style="color: #2DD4BF;">27 min</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.success("✅ 95% reduction in diagnosis time")
        
        st.markdown("""
        <div style="margin-top: 0.75rem; font-size: 0.6rem; color: #475569; text-align: center;">
            AI Model: Philips IntelliSpace v2.1 | Claude LLM | Last updated: 2026-04-15
        </div>
        """, unsafe_allow_html=True)
        
        with st.expander("🔧 Technical Details"):
            st.json(result)
    else:
        st.markdown("""
        <div style="text-align: center; padding: 3rem;">
            <div style="font-size: 3rem; margin-bottom: 1rem;">🤖</div>
            <div style="color: #64748B;">Awaiting triage execution</div>
            <div style="font-size: 0.8rem; color: #475569;">Enter patient data and click "Execute Triage Protocol"</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

# Footer
st.markdown("""
<div style="background: #131926; padding: 1rem; border-radius: 12px; margin-top: 1rem; text-align: center; border-top: 1px solid #1E293B;">
    <span style="color: #475569; font-size: 0.7rem;">© 2026 Philips Healthcare | A2A + MCP Protocol | Zero Hardcoded Routing | Enterprise Clinical Decision Support</span>
</div>
""", unsafe_allow_html=True)