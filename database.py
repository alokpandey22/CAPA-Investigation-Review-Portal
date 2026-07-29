import sqlite3
import os
import pandas as pd
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "mock_qms.db")

def get_connection():
    return sqlite3.connect(DB_PATH)

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    
    # 1. TrackWise (capa_records)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS capa_records (
        capa_id TEXT PRIMARY KEY,
        deviation_id TEXT,
        classification TEXT,
        date_opened TEXT,
        date_closed TEXT,
        status TEXT,
        product TEXT,
        batch_id TEXT
    )
    """)
    
    # 2. LIMS (lab_results)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS lab_results (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        batch_id TEXT,
        test_name TEXT,
        spec_limit_low REAL,
        spec_limit_high REAL,
        result_value REAL,
        oos_flag INTEGER,
        test_date TEXT
    )
    """)
    
    # 3. SAP (batch_master)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS batch_master (
        batch_id TEXT PRIMARY KEY,
        material_id TEXT,
        equipment_id TEXT,
        bom_reference TEXT,
        batch_genealogy TEXT
    )
    """)
    
    # 4. MES batch_execution
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS batch_execution (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        batch_id TEXT,
        equipment_id TEXT,
        step_name TEXT,
        operator_name TEXT,
        timestamp TEXT,
        deviation_flag INTEGER
    )
    """)
    
    # 5. MES process_params
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS process_params (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        batch_id TEXT,
        parameter_name TEXT,
        parameter_value REAL,
        unit TEXT,
        timestamp TEXT,
        deviation_flag INTEGER
    )
    """)
    
    # 6. Audit Trail (audit_log)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS audit_log (
        flag_id TEXT PRIMARY KEY,
        capa_id TEXT,
        module TEXT,
        flag_text TEXT,
        severity TEXT,
        evidence_reference TEXT,
        disposition TEXT,
        disposition_reason TEXT,
        user_id TEXT,
        timestamp TEXT,
        model_version TEXT
    )
    """)
    
    conn.commit()
    conn.close()

def seed_db():
    init_db()
    conn = get_connection()
    cursor = conn.cursor()
    
    # Clear existing mock data (but keep audit_log)
    cursor.execute("DELETE FROM capa_records")
    cursor.execute("DELETE FROM lab_results")
    cursor.execute("DELETE FROM batch_master")
    cursor.execute("DELETE FROM batch_execution")
    cursor.execute("DELETE FROM process_params")
    
    # Seed TrackWise records
    capas = [
        ("CAPA-2026-0810", "DEV-2026-114", "Critical", "2026-07-25", "", "Open", "Covax-9 Formulation", "VAC-2026-079"),
        ("CAPA-2026-0412", "DEV-2026-052", "Major", "2026-04-12", "2026-05-10", "Closed", "Covax-9 Formulation", "VAC-2026-021"),
        ("CAPA-2025-1102", "DEV-2025-288", "Minor", "2025-11-01", "2025-11-20", "Closed", "Covax-9 Formulation", "VAC-2025-199")
    ]
    cursor.executemany("INSERT INTO capa_records VALUES (?, ?, ?, ?, ?, ?, ?, ?)", capas)
    
    # Seed LIMS (Lab) results
    lims = [
        ("VAC-2026-079", "pH", 7.0, 7.8, 8.2, 1, "2026-07-26 10:15:00"), # Out of Spec!
        ("VAC-2026-079", "Purity", 95.0, 100.0, 97.4, 0, "2026-07-26 11:30:00"),
        ("VAC-2026-079", "Sterility", 1.0, 1.0, 1.0, 0, "2026-07-28 09:00:00"),
        
        ("VAC-2026-021", "pH", 7.0, 7.8, 7.5, 0, "2026-04-13 14:00:00"),
        ("VAC-2026-021", "Purity", 95.0, 100.0, 94.1, 1, "2026-04-13 15:20:00") # Out of Spec in past!
    ]
    cursor.executemany("INSERT INTO lab_results (batch_id, test_name, spec_limit_low, spec_limit_high, result_value, oos_flag, test_date) VALUES (?, ?, ?, ?, ?, ?, ?)", lims)
    
    # Seed SAP records
    sap = [
        ("VAC-2026-079", "MAT-7709", "VESS-402", "BOM-V9-02", "Raw Material: Lot RAW-5521 (Exp 2028), Buffer Lot BUF-889"),
        ("VAC-2026-021", "MAT-7709", "VESS-402", "BOM-V9-02", "Raw Material: Lot RAW-5100 (Exp 2027), Buffer Lot BUF-774"),
        ("VAC-2025-199", "MAT-7709", "VESS-101", "BOM-V9-01", "Raw Material: Lot RAW-4990 (Exp 2026), Buffer Lot BUF-511")
    ]
    cursor.executemany("INSERT INTO batch_master VALUES (?, ?, ?, ?, ?)", sap)
    
    # Seed MES batch_execution
    mes_exec = [
        ("VAC-2026-079", "VESS-402", "Sterilization", "J. Doe", "2026-07-25 08:00:00", 0),
        ("VAC-2026-079", "VESS-402", "Charging Active", "J. Doe", "2026-07-25 09:30:00", 0),
        ("VAC-2026-079", "VESS-402", "Agitation & pH Adjustment", "A. Smith", "2026-07-25 10:45:00", 1), # High deviation!
        
        ("VAC-2026-021", "VESS-402", "Agitation & pH Adjustment", "M. Jones", "2026-04-12 11:00:00", 0)
    ]
    cursor.executemany("INSERT INTO batch_execution (batch_id, equipment_id, step_name, operator_name, timestamp, deviation_flag) VALUES (?, ?, ?, ?, ?, ?)", mes_exec)
    
    # Seed MES process_params
    mes_params = [
        ("VAC-2026-079", "Temperature", 38.5, "C", "2026-07-25 10:45:00", 1), # Out of spec temperature spike (Spec 2.0 - 8.0 C)
        ("VAC-2026-079", "Agitation Speed", 120, "RPM", "2026-07-25 10:45:00", 0),
        ("VAC-2026-079", "Cooling Water Flow", 1.2, "L/min", "2026-07-25 10:30:00", 1), # Low water flow rate
        
        ("VAC-2026-021", "Temperature", 5.2, "C", "2026-04-12 11:00:00", 0)
    ]
    cursor.executemany("INSERT INTO process_params (batch_id, parameter_name, parameter_value, unit, timestamp, deviation_flag) VALUES (?, ?, ?, ?, ?, ?)", mes_params)
    
    conn.commit()
    conn.close()

def log_audit_disposition(flag_id, capa_id, module, flag_text, severity, evidence_reference, disposition, disposition_reason, user_id, model_version):
    conn = get_connection()
    cursor = conn.cursor()
    timestamp = datetime.now().isoformat()
    cursor.execute("""
    INSERT OR REPLACE INTO audit_log (
        flag_id, capa_id, module, flag_text, severity, evidence_reference, disposition, disposition_reason, user_id, timestamp, model_version
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (flag_id, capa_id, module, flag_text, severity, evidence_reference, disposition, disposition_reason, user_id, timestamp, model_version))
    conn.commit()
    conn.close()

def get_audit_trail(capa_id=None):
    conn = get_connection()
    if capa_id:
        df = pd.read_sql_query("SELECT * FROM audit_log WHERE capa_id = ? ORDER BY timestamp DESC", conn, params=(capa_id,))
    else:
        df = pd.read_sql_query("SELECT * FROM audit_log ORDER BY timestamp DESC", conn)
    conn.close()
    return df

if __name__ == "__main__":
    seed_db()
    print("Database initialized and seeded.")
