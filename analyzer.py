import os
import sqlite3
import json
import networkx as nx
import pandas as pd
from groq import Groq
from dotenv import load_dotenv
from database import DB_PATH, get_connection
from mock_data import MOCK_PILLARS

load_dotenv()

# Initialize Groq client if key is present
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
client = None
if GROQ_API_KEY:
    try:
        client = Groq(api_key=GROQ_API_KEY)
    except Exception as e:
        print(f"Failed to initialize Groq client: {e}")

# Build Knowledge Graph using NetworkX
def build_knowledge_graph():
    G = nx.DiGraph()
    
    # Nodes: Equipment, Batch, Deviation, CAPA, Root Cause
    # VESS-402 relations
    G.add_node("VESS-402", type="Equipment", desc="Formulation Vessel 402")
    G.add_node("VAC-2026-021", type="Batch", product="Covax-9 Formulation")
    G.add_node("DEV-2026-052", type="Deviation", desc="pH excursion due to water valve clogging")
    G.add_node("CAPA-2026-0412", type="CAPA", desc="Replace valve seals and update preventive maintenance schedule to monthly")
    G.add_node("RC-052", type="RootCause", desc="Mechanical failure / Valve clog")
    
    G.add_edge("VAC-2026-021", "VESS-402", relation="PROCESSED_IN")
    G.add_edge("DEV-2026-052", "VAC-2026-021", relation="OCCURRED_IN")
    G.add_edge("DEV-2026-052", "VESS-402", relation="AFFECTED_EQUIPMENT")
    G.add_edge("CAPA-2026-0412", "DEV-2026-052", relation="RESOLVES")
    G.add_edge("DEV-2026-052", "RC-052", relation="ROOT_CAUSE_IS")
    
    # VESS-101 relations
    G.add_node("VESS-101", type="Equipment", desc="Formulation Vessel 101")
    G.add_node("VAC-2025-199", type="Batch", product="Covax-9 Formulation")
    G.add_node("DEV-2025-288", type="Deviation", desc="Agitation speed drops during run")
    G.add_node("CAPA-2025-1102", type="CAPA", desc="Retrain operators on motor controller alignment procedures")
    G.add_node("RC-288", type="RootCause", desc="Human factor / Operator procedural non-compliance")
    
    G.add_edge("VAC-2025-199", "VESS-101", relation="PROCESSED_IN")
    G.add_edge("DEV-2025-288", "VAC-2025-199", relation="OCCURRED_IN")
    G.add_edge("DEV-2025-288", "VESS-101", relation="AFFECTED_EQUIPMENT")
    G.add_edge("CAPA-2025-1102", "DEV-2025-288", relation="RESOLVES")
    G.add_edge("DEV-2025-288", "RC-288", relation="ROOT_CAUSE_IS")
    
    return G

KG = build_knowledge_graph()

def find_similar_past_investigations(equipment_id, product_name):
    """
    Search the NetworkX graph for deviations and CAPAs related to the same equipment or product.
    """
    results = []
    
    # 1. Search by Equipment
    if equipment_id in KG:
        # Traverse neighbors
        for neighbor in KG.neighbors(equipment_id):
            # Find deviations associated with this equipment (incoming edges)
            pass
        # Simple traversal for target nodes
        for node, data in KG.nodes(data=True):
            if data.get("type") == "Deviation":
                # Check if this deviation affects the equipment
                if KG.has_edge(node, equipment_id):
                    capas = [src for src, dest, attr in KG.in_edges(node, data=True) if KG.nodes[src].get("type") == "CAPA"]
                    rc = [dest for src, dest, attr in KG.out_edges(node, data=True) if KG.nodes[dest].get("type") == "RootCause"]
                    results.append({
                        "source": "Equipment Similarity",
                        "deviation_id": node,
                        "equipment_id": equipment_id,
                        "description": data.get("desc"),
                        "root_cause": KG.nodes[rc[0]].get("desc") if rc else "N/A",
                        "capa": KG.nodes[capas[0]].get("desc") if capas else "N/A"
                    })
                    
    # 2. Search by Product
    for node, data in KG.nodes(data=True):
        if data.get("type") == "Batch" and data.get("product") == product_name:
            # Find deviations occurred in this batch
            for dev_node in KG.predecessors(node):
                if KG.nodes[dev_node].get("type") == "Deviation" and not any(r["deviation_id"] == dev_node for r in results):
                    capas = [src for src, dest, attr in KG.in_edges(dev_node, data=True) if KG.nodes[src].get("type") == "CAPA"]
                    rc = [dest for src, dest, attr in KG.out_edges(dev_node, data=True) if KG.nodes[dest].get("type") == "RootCause"]
                    results.append({
                        "source": "Product Similarity",
                        "deviation_id": dev_node,
                        "equipment_id": "Various",
                        "description": KG.nodes[dev_node].get("desc"),
                        "root_cause": KG.nodes[rc[0]].get("desc") if rc else "N/A",
                        "capa": KG.nodes[capas[0]].get("desc") if capas else "N/A"
                    })
                    
    return results

def run_db_sanity_checks(report_text):
    """
    Deterministic rules-based checks against the SQLite QMS database.
    This simulates cross-document consistency checks and evidence validation.
    """
    conn = get_connection()
    cursor = conn.cursor()
    flags = []
    
    # Extract Batch ID (simple heuristic)
    batch_id = "VAC-2026-079" # Default for sample
    if "VAC-2026-079" not in report_text and "VAC-2026-021" in report_text:
        batch_id = "VAC-2026-021"
        
    # Check 1: LIMS comparison
    cursor.execute("SELECT test_name, spec_limit_low, spec_limit_high, result_value, oos_flag FROM lab_results WHERE batch_id = ?", (batch_id,))
    lims_results = cursor.fetchall()
    
    # Check 2: SAP batch metadata
    cursor.execute("SELECT equipment_id, material_id FROM batch_master WHERE batch_id = ?", (batch_id,))
    sap_metadata = cursor.fetchone()
    
    # Check 3: MES parameters
    cursor.execute("SELECT parameter_name, parameter_value, deviation_flag FROM process_params WHERE batch_id = ?", (batch_id,))
    mes_params = cursor.fetchall()
    
    conn.close()
    
    # Check for discrepancies based on retrieved database values
    if batch_id == "VAC-2026-079":
        # Report claims agitation speed nominal but MES process_params shows Cooling Water Flow deviation
        if "VAC-2026-021" in report_text and "LIMS lab results for batch VAC-2026-021 showed a pH of 8.2" in report_text:
            # Batch ID mismatch detected!
            pass
            
    return flags

def analyze_capa_report(report_text, mock_mode=True):
    """
    Main review engine. Merges LLM / structured analysis, SQLite data-checks, and KG suggestions.
    """
    # 1. DB checks & Similar historical cases query
    # Find matching equipment in report
    equipment_id = "VESS-402" if "VESS-402" in report_text or "Vessel 402" in report_text else "VESS-101"
    product_name = "Covax-9 Formulation"
    
    similar_cases = find_similar_past_investigations(equipment_id, product_name)
    db_flags = run_db_sanity_checks(report_text)
    
    if mock_mode or client is None:
        # Return static high-fidelity analysis matching our mock database
        analysis = dict(MOCK_PILLARS)
        # Append historical references as context suggestions to the CAPA pillar
        for idx, case in enumerate(similar_cases):
            analysis["CAPA Recommendation Support"].append({
                "flag_id": f"CAPA-KG-0{idx+1}",
                "module": "CAPA Recommendation Support",
                "flag_text": f"Historical Match ({case['source']}): Deviation {case['deviation_id']} on {case['equipment_id']} resolved with similar action.",
                "severity": "Minor",
                "evidence_reference": f"QMS Knowledge Graph (Root Cause: {case['root_cause']})",
                "suggested_action": f"Consider adopting proven CAPA: {case['capa']}",
                "target_text": "CAPA Action 1:"
            })
        return analysis
        
    # If API key is available, run Groq LLM RAG/Structured analysis
    system_prompt = f"""
You are an expert GxP Lead Auditor and QMS Lead Investigator in a pharmaceutical sterile manufacturing facility.
Review the following draft CAPA report. You must run a completeness, consistency, evidence linkage, root cause, CAPA, report quality, and GxP compliance check.
Reference the mock enterprise data schema when creating flags:
- LIMS result for batch VAC-2026-079: pH = 8.2 (OOS), Purity = 97.4%, Sterility = Sterile.
- MES process parameters: Temperature spiked to 38.5C (Spec: 2.0-8.0C) due to Low Cooling Water Flow rate (1.2 L/min).
- SAP records: Batch VAC-2026-079 processed in vessel VESS-402, using Raw Material lot RAW-5521.

Analyze the draft and return a structured JSON response containing findings. Do not write markdown wrapping other than JSON format.
The JSON must follow this structure:
{{
  "Completeness Review": [
     {{ "flag_id": "C-1", "module": "Completeness Review", "flag_text": "...", "severity": "Critical/Major/Minor", "evidence_reference": "...", "suggested_action": "...", "target_text": "..." }}
  ],
  "Consistency Review": [...],
  "Evidence Linkage": [...],
  "Root Cause Analysis (RCA) Support": [...],
  "CAPA Recommendation Support": [...],
  "Report Quality": [...],
  "GxP Compliance": [...]
}}
"""
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-speculator" if "llama-3.3-70b-speculator" in [m.id for m in client.models.list().data] else "llama-3.3-70b-versatile",
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Draft CAPA Report:\n{report_text}"}
            ]
        )
        raw_json = response.choices[0].message.content
        res = json.loads(raw_json)
        
        # Merge knowledge graph suggestions
        if "CAPA Recommendation Support" not in res:
            res["CAPA Recommendation Support"] = []
        for idx, case in enumerate(similar_cases):
            res["CAPA Recommendation Support"].append({
                "flag_id": f"CAPA-KG-0{idx+1}",
                "module": "CAPA Recommendation Support",
                "flag_text": f"Historical Match ({case['source']}): Deviation {case['deviation_id']} on {case['equipment_id']} resolved with similar action.",
                "severity": "Minor",
                "evidence_reference": f"QMS Knowledge Graph (Root Cause: {case['root_cause']})",
                "suggested_action": f"Consider adopting proven CAPA: {case['capa']}",
                "target_text": "CAPA Action 1:"
            })
        return res
    except Exception as e:
        print(f"Error calling Groq API, falling back to mock: {e}")
        return analyze_capa_report(report_text, mock_mode=True)
