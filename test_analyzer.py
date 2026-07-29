import os
import sys
import unittest
import docx

# Add parent directory/current folder to python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import database
import analyzer
from mock_data import GOLDEN_REPORT_TEXT

class TestCAPAAnalyzer(unittest.TestCase):
    
    @classmethod
    def setUpClass(cls):
        # Reset and seed db
        database.seed_db()
        
    def test_database_seeding(self):
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM capa_records")
        capa_count = cursor.fetchone()[0]
        conn.close()
        self.assertGreater(capa_count, 0)
        
    def test_similar_investigation_retrieval(self):
        # Retrieve similarities for Vessel 402
        results = analyzer.find_similar_past_investigations("VESS-402", "Covax-9 Formulation")
        self.assertGreater(len(results), 0)
        # Verify it has deviation ID and CAPA suggestions
        self.assertIn("deviation_id", results[0])
        
    def test_mock_analysis_structure(self):
        res = analyzer.analyze_capa_report(GOLDEN_REPORT_TEXT, mock_mode=True)
        # Check that we have the 7 pillars
        pillars = [
            "Completeness Review",
            "Consistency Review",
            "Evidence Linkage",
            "Root Cause Analysis (RCA) Support",
            "CAPA Recommendation Support",
            "Report Quality",
            "GxP Compliance"
        ]
        for p in pillars:
            self.assertIn(p, res)
            self.assertGreater(len(res[p]), 0)
            
    def test_audit_log_write(self):
        # Simulate user audit action
        database.log_audit_disposition(
            "TEST-FID", "CAPA-TEST", "Completeness Review", 
            "Test flag text", "Minor", "None", "Accept", 
            "", "Test Role", "Test-Model"
        )
        # Fetch audit trail
        df = database.get_audit_trail("CAPA-TEST")
        self.assertEqual(len(df), 1)
        self.assertEqual(df.iloc[0]["flag_id"], "TEST-FID")
        self.assertEqual(df.iloc[0]["disposition"], "Accept")

if __name__ == "__main__":
    unittest.main()
