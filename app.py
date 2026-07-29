import streamlit as st
import os
import sqlite3
import pandas as pd
import docx
from datetime import datetime
import matplotlib.pyplot as plt
import networkx as nx

# Import database and analyzer tools
import database
import analyzer
from mock_data import GOLDEN_REPORT_TEXT

# Page config
st.set_page_config(
    page_title="AI-Assisted CAPA Investigation Review",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom premium styling
st.markdown("""
<style>
    .report-card {
        background-color: #0E1117;
        border: 1px solid #30363D;
        border-radius: 8px;
        padding: 16px;
        margin-bottom: 12px;
    }
    .badge-critical {
        background-color: #FF4B4B;
        color: white;
        padding: 2px 8px;
        border-radius: 4px;
        font-weight: bold;
        font-size: 12px;
    }
    .badge-major {
        background-color: #FFA500;
        color: white;
        padding: 2px 8px;
        border-radius: 4px;
        font-weight: bold;
        font-size: 12px;
    }
    .badge-minor {
        background-color: #1F77B4;
        color: white;
        padding: 2px 8px;
        border-radius: 4px;
        font-weight: bold;
        font-size: 12px;
    }
    .card-accepted {
        border-left: 5px solid #28A745 !important;
    }
    .card-modified {
        border-left: 5px solid #FFC107 !important;
    }
    .card-rejected {
        border-left: 5px solid #DC3545 !important;
    }
</style>
""", unsafe_allow_html=True)

# Initialize Session State
if "report_text" not in st.session_state:
    st.session_state.report_text = ""
if "findings" not in st.session_state:
    st.session_state.findings = None
if "dispositions" not in st.session_state:
    st.session_state.dispositions = {}
if "justifications" not in st.session_state:
    st.session_state.justifications = {}
if "selected_role" not in st.session_state:
    st.session_state.selected_role = "Associate Investigator"

# Sidebar controls
with st.sidebar:
    st.title("🧬 QMS Control Panel")
    
    # Role Selection
    st.subheader("User Session Role")
    st.session_state.selected_role = st.selectbox(
        "Current Persona:",
        ["Associate Investigator", "Senior Investigator", "QA Reviewer"]
    )
    
    # API Mode Select
    st.subheader("Model Configuration")
    api_key_input = st.text_input("Groq API Key (Optional Override):", type="password")
    if api_key_input:
        os.environ["GROQ_API_KEY"] = api_key_input
        # Re-init analyzer client if changed
        try:
            from groq import Groq
            analyzer.client = Groq(api_key=api_key_input)
            st.success("API Key updated!")
        except Exception as e:
            st.error(f"Error initializing client: {e}")
            
    api_mode = st.radio(
        "Analysis Engine:",
        ["Mock Review Engine (Local Sandbox)", "Live Groq API Engine"]
    )
    
    st.divider()
    st.subheader("Enterprise Data Simulation")
    
    # DB view/seed buttons
    if st.button("🔄 Reset & Seed Mock QMS Database"):
        database.seed_db()
        st.success("SQLite database seeded successfully!")
        
    st.caption("Inspect Mock Database Tables (Simulated Azure DW/TrackWise/LIMS/SAP/MES)")
    
    conn = database.get_connection()
    with st.expander("TrackWise (capa_records)"):
        st.dataframe(pd.read_sql("SELECT * FROM capa_records", conn), use_container_width=True)
    with st.expander("LIMS (lab_results)"):
        st.dataframe(pd.read_sql("SELECT * FROM lab_results", conn), use_container_width=True)
    with st.expander("SAP (batch_master)"):
        st.dataframe(pd.read_sql("SELECT * FROM batch_master", conn), use_container_width=True)
    with st.expander("MES Process parameters"):
        st.dataframe(pd.read_sql("SELECT * FROM process_params", conn), use_container_width=True)
    conn.close()

# Main Page Header
st.title("🧬 AI-Assisted CAPA Investigation Review Portal")
st.caption("GxP-Compliant Advisory Review Layer • 21 CFR Part 11 Audit Trail Enabled")

# Report Input Selector
col_left, col_right = st.columns([2, 1])

with col_left:
    st.subheader("1. Ingest Draft CAPA Report")
    uploaded_file = st.file_uploader("Upload draft Word Document (.docx):", type=["docx"])
    
    # Load sample button
    if st.button("📝 Load Sample GxP Deviation Report (Seeded Gaps)"):
        st.session_state.report_text = GOLDEN_REPORT_TEXT.strip()
        st.info("Loaded sample draft report for Batch VAC-2026-079.")

with col_right:
    st.subheader("Simulation Context")
    st.markdown("""
    **Current Scenario:**
    * **Batch under review:** `VAC-2026-079`
    * **Standard Deviation:** pH Excursion (Target Spec: 7.0–7.8, LIMS Result: 8.2)
    * **MES Trend:** Temp spiked to 38.5°C during pH step due to low coolant flow.
    * **SOP Active:** QMS-SOP-12 v4.0 (effective June 2026)
    """)

# If docx uploaded, parse it
if uploaded_file is not None:
    doc = docx.Document(uploaded_file)
    fullText = []
    for para in doc.paragraphs:
        fullText.append(para.text)
    st.session_state.report_text = "\n".join(fullText)
    st.success("File parsed successfully!")

# Report Editor Display
if st.session_state.report_text:
    with st.expander("📄 View/Edit Draft CAPA Report Content", expanded=True):
        st.session_state.report_text = st.text_area(
            "Draft Content Editor:",
            value=st.session_state.report_text,
            height=250
        )
        
    # Run analysis
    if st.button("⚡ Run AI Review Analysis", type="primary"):
        with st.spinner("Executing completeness, consistency, evidence and compliance checks..."):
            mock_mode = (api_mode == "Mock Review Engine (Local Sandbox)")
            findings = analyzer.analyze_capa_report(st.session_state.report_text, mock_mode=mock_mode)
            st.session_state.findings = findings
            st.session_state.dispositions = {}
            st.session_state.justifications = {}
            st.success("Analysis complete!")

# Render Findings
if st.session_state.findings:
    st.header("2. AI Review Findings Dashboard")
    st.info("💡 As the investigator, you must review each flag and select Accept, Modify, or Reject with reasons.")
    
    pillars = [
        "Completeness Review",
        "Consistency Review",
        "Evidence Linkage",
        "Root Cause Analysis (RCA) Support",
        "CAPA Recommendation Support",
        "Report Quality",
        "GxP Compliance"
    ]
    
    tabs = st.tabs(pillars)
    
    for idx, pillar in enumerate(pillars):
        with tabs[idx]:
            pillar_findings = st.session_state.findings.get(pillar, [])
            if not pillar_findings:
                st.success(f"✓ No issues found in {pillar}!")
                continue
                
            for finding in pillar_findings:
                fid = finding["flag_id"]
                sev = finding["severity"]
                text = finding["flag_text"]
                ev = finding["evidence_reference"]
                sug = finding["suggested_action"]
                tgt = finding.get("target_text", "")
                
                # Determine disposition state for styling
                disp = st.session_state.dispositions.get(fid, "Pending")
                border_class = ""
                if disp == "Accept":
                    border_class = "card-accepted"
                elif disp == "Modify":
                    border_class = "card-modified"
                elif disp == "Reject":
                    border_class = "card-rejected"
                
                # Card UI HTML
                badge_class = f"badge-{sev.lower()}"
                st.markdown(f"""
                <div style="background-color: #161B22; border: 1px solid #30363D; border-radius: 8px; padding: 16px; margin-bottom: 12px; border-left: 6px solid {'#DC3545' if sev == 'Critical' else '#FFA500' if sev == 'Major' else '#1F77B4'};">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <span style="font-weight: bold; font-size: 16px;">{fid}: {text}</span>
                        <span class="{badge_class}">{sev.upper()}</span>
                    </div>
                    <div style="margin-top: 8px; font-size: 14px;">
                        <strong>Target Text from Report:</strong> <span style="background-color: #3b2314; padding: 2px 4px; border-radius: 4px;">"{tgt}"</span>
                    </div>
                    <div style="margin-top: 8px; font-size: 14px;">
                        <strong>Cited Reference / Evidence Source:</strong> <code style="color: #58A6FF;">{ev}</code>
                    </div>
                    <div style="margin-top: 8px; background-color: #21262D; padding: 8px; border-radius: 4px; font-size: 14px;">
                        <strong>Suggested Action:</strong> {sug}
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # Input controls for disposition
                c1, c2, c3, c4 = st.columns([1, 1, 1, 3])
                with c1:
                    if st.button("✅ Accept", key=f"btn_acc_{fid}"):
                        st.session_state.dispositions[fid] = "Accept"
                        # Audit log write
                        database.log_audit_disposition(
                            fid, "CAPA-2026-0810", pillar, text, sev, ev, "Accept", "", 
                            st.session_state.selected_role, "Llama-3.3-70B"
                        )
                with c2:
                    if st.button("✏️ Modify", key=f"btn_mod_{fid}"):
                        st.session_state.dispositions[fid] = "Modify"
                with c3:
                    if st.button("❌ Reject", key=f"btn_rej_{fid}"):
                        st.session_state.dispositions[fid] = "Reject"
                
                with c4:
                    # Show justification box for Reject/Modify
                    if disp in ["Modify", "Reject"]:
                        just = st.text_input(
                            f"Mandatory Justification for {disp}:",
                            key=f"just_{fid}",
                            placeholder="Provide rationalization for audit trail..."
                        )
                        st.session_state.justifications[fid] = just
                        # Write audit trail on text update
                        if just:
                            database.log_audit_disposition(
                                fid, "CAPA-2026-0810", pillar, text, sev, ev, disp, just, 
                                st.session_state.selected_role, "Llama-3.3-70B"
                            )
                st.caption(f"Status: **{disp}**")
                st.divider()

    # Knowledge Graph viz block
    st.header("3. Investigation Knowledge Graph View")
    st.caption("Graph showing relationships between historical equipment failures, products, and effective CAPA templates.")
    
    similar_cases = analyzer.find_similar_past_investigations("VESS-402", "Covax-9 Formulation")
    
    # Simple table for KG results
    if similar_cases:
        st.dataframe(pd.DataFrame(similar_cases), use_container_width=True)
    
    # 4. Finalize & Compliance Memo Generation
    st.header("4. Finalize & Reviewer's Compliance Memo")
    
    # Check if all flags dispositioned
    total_flags = sum(len(st.session_state.findings[p]) for p in pillars if p in st.session_state.findings)
    resolved_flags = len(st.session_state.dispositions)
    
    st.progress(resolved_flags / total_flags if total_flags > 0 else 1.0)
    st.write(f"**Disposition Status:** {resolved_flags} of {total_flags} flags resolved.")
    
    # Check if any Reject/Modify lack justification
    missing_justifications = False
    for fid, disp in st.session_state.dispositions.items():
        if disp in ["Modify", "Reject"] and not st.session_state.justifications.get(fid):
            missing_justifications = True
            
    if missing_justifications:
        st.warning("⚠️ Action blocked: All Rejected/Modified flags require a written justification.")
        
    if resolved_flags < total_flags:
        st.info("⚠️ Complete review of all flags to unlock final memo export.")
        
    if st.button("💾 Generate Reviewer's Compliance Memo", disabled=(resolved_flags < total_flags or missing_justifications)):
        st.balloons()
        
        # Compile Compliance Memo
        memo = f"""# REVIEWER'S COMPLIANCE MEMO
Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Auditor/Reviewer Role: {st.session_state.selected_role}
Reference Target Record: CAPA-2026-0810 / DEV-2026-114
Target Batch: VAC-2026-079
Solution Environment: Antigravity Local Prototype (Groq-Advisory)

---

## AI Flags & Human Dispositions Summary
"""
        records = []
        for p in pillars:
            for f in st.session_state.findings.get(p, []):
                fid = f["flag_id"]
                disp = st.session_state.dispositions.get(fid, "Pending")
                just = st.session_state.justifications.get(fid, "N/A")
                records.append({
                    "Flag ID": fid,
                    "Module/Pillar": p,
                    "Finding": f["flag_text"],
                    "Severity": f["severity"],
                    "Disposition": disp,
                    "Justification": just
                })
        df_memo = pd.DataFrame(records)
        st.dataframe(df_memo, use_container_width=True)
        
        memo_text = memo + df_memo.to_markdown(index=False)
        st.download_button(
            "Download Signed Compliance Memo (.txt)",
            data=memo_text,
            file_name="compliance_memo_CAPA-2026-0810.txt",
            mime="text/plain"
        )
        
    # Display running Audit Log Table
    st.subheader("Append-Only QMS Audit Trail (SQLite)")
    st.dataframe(database.get_audit_trail(), use_container_width=True)
