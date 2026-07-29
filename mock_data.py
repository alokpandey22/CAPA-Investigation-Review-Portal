MOCK_PILLARS = {
    "Completeness Review": [
        {
            "flag_id": "COMP-01",
            "module": "Completeness Review",
            "flag_text": "Missing 'Effectiveness Check Plan' section in the CAPA report.",
            "severity": "Critical",
            "evidence_reference": "CAPA QMS SOP-101 Section 4.5: All critical deviations require a defined effectiveness check.",
            "suggested_action": "Add an 'Effectiveness Check Plan' detailing the metric, sample size, and timeline (e.g. 'Audit next 3 batches for pH stability').",
            "target_text": "[End of Document]"
        },
        {
            "flag_id": "COMP-02",
            "module": "Completeness Review",
            "flag_text": "Placeholder TBD found in Section 3 (Immediate Containment).",
            "severity": "Major",
            "evidence_reference": "Section 3: 'Containment actions completed on 2026-07-25, results of verification TBD.'",
            "suggested_action": "Replace 'TBD' with actual verification findings (e.g. pH returned to 7.4 after cooling water line repair).",
            "target_text": "results of verification TBD."
        }
    ],
    "Consistency Review": [
        {
            "flag_id": "CONS-01",
            "module": "Consistency Review",
            "flag_text": "Batch ID Mismatch: Report mentions batch 'VAC-2026-079' but references LIMS test batch 'VAC-2026-021'.",
            "severity": "Critical",
            "evidence_reference": "LIMS: lab_results (batch_id='VAC-2026-021' is a historical batch)",
            "suggested_action": "Change all references to 'VAC-2026-021' to the current deviation batch 'VAC-2026-079'.",
            "target_text": "LIMS lab results for batch VAC-2026-021 showed a pH of 8.2."
        },
        {
            "flag_id": "CONS-02",
            "module": "Consistency Review",
            "flag_text": "Equipment Mismatch: Report states deviation occurred in Vessel 'VESS-101' while MES shows batch executed in Vessel 'VESS-402'.",
            "severity": "Major",
            "evidence_reference": "MES: batch_execution / SAP: batch_master (equipment_id='VESS-402')",
            "suggested_action": "Correct the vessel ID to VESS-402 in Section 2 (System Description).",
            "target_text": "The formulation was conducted in tank VESS-101."
        }
    ],
    "Evidence Linkage": [
        {
            "flag_id": "EVIL-01",
            "module": "Evidence Linkage",
            "flag_text": "Unlinked claim: Stated that 'pH exceeded spec limits' but does not link the LIMS result ID.",
            "severity": "Major",
            "evidence_reference": "LIMS Result: pH = 8.2 (OOS) for Batch VAC-2026-079",
            "suggested_action": "Add LIMS report reference: '(LIMS ID: OOS-2026-079-01, pH: 8.2, Spec: 7.0-7.8)'.",
            "target_text": "the pH was determined to be high."
        },
        {
            "flag_id": "EVIL-02",
            "module": "Evidence Linkage",
            "flag_text": "Contradictory evidence: Narrative states 'agitation speed was nominal' but MES shows agitation speed variation deviation flag on step 3.",
            "severity": "Minor",
            "evidence_reference": "MES: batch_execution / process_params (Agitation Deviation Flag = 1)",
            "suggested_action": "Verify if agitation speed variance contributed to the pH excursion and update the statement.",
            "target_text": "Agitation speed was maintained in a nominal state throughout the run."
        }
    ],
    "Root Cause Analysis (RCA) Support": [
        {
            "flag_id": "RCA-01",
            "module": "Root Cause Analysis (RCA) Support",
            "flag_text": "Proximate Cause Mistaken for Root Cause: Stating 'operator error' without a 'Why' analysis.",
            "severity": "Critical",
            "evidence_reference": "RCA SOP Section 5: Operator error requires a human performance analysis (5-Whys).",
            "suggested_action": "Execute 5-Whys. Why did the operator fail to adjust the coolant flow? (e.g. cooling water pressure drops went unalarmed due to miscalibrated sensor).",
            "target_text": "The root cause was determined to be operator error during pH adjustment."
        },
        {
            "flag_id": "RCA-02",
            "module": "Root Cause Analysis (RCA) Support",
            "flag_text": "Incomplete Contributing Factor Analysis: Omitted 'Environment' and 'Material' review in RCA.",
            "severity": "Major",
            "evidence_reference": "Standard Ishikawa/Fishbone template compliance.",
            "suggested_action": "Explicitly state environment and material findings, even if confirmed to be non-contributing.",
            "target_text": "The team reviewed equipment and operator training."
        }
    ],
    "CAPA Recommendation Support": [
        {
            "flag_id": "CAPA-01",
            "module": "CAPA Recommendation Support",
            "flag_text": "Mismatch between CAPA Action and Root Cause: Root cause claims 'operator error' but CAPA modifies the valve maintenance schedule.",
            "severity": "Major",
            "evidence_reference": "SOP-CAPA-44: CAPAs must directly remediate the identified root cause.",
            "suggested_action": "Align CAPA to root cause: Add operator retraining/standard operating procedure updates for cooling line valves, or clarify how the valve maintenance resolves the operator issue.",
            "target_text": "CAPA Action 1: Revise maintenance PM for Vessel 402 cooling valves."
        },
        {
            "flag_id": "CAPA-02",
            "module": "CAPA Recommendation Support",
            "flag_text": "Vague Effectiveness Check: Stated as 'Monitor next batches' without timeframe or criteria.",
            "severity": "Major",
            "evidence_reference": "SOP-CAPA-12: Effectiveness checks must be SMART (Specific, Measurable, Achievable, Relevant, Time-bound).",
            "suggested_action": "Rewrite as: 'Review pH and coolant flow parameters for the next 3 consecutive commercial formulation runs. Criteria: Zero pH OOS occurrences.'",
            "target_text": "Effectiveness will be monitored in future runs."
        }
    ],
    "Report Quality": [
        {
            "flag_id": "QUAL-01",
            "module": "Report Quality",
            "flag_text": "Overuse of Passive Voice: 'It was decided that the batch should be quarantined' lacks accountability.",
            "severity": "Minor",
            "evidence_reference": "QMS Writing Style Guide: Prefer active voice.",
            "suggested_action": "Rewrite as: 'The Quality Assurance team quarantined the batch on 2026-07-25.'",
            "target_text": "It was decided that the batch should be quarantined."
        },
        {
            "flag_id": "QUAL-02",
            "module": "Report Quality",
            "flag_text": "Vague Quantifier: Using 'a small amount' instead of numeric measurement.",
            "severity": "Minor",
            "evidence_reference": "QMS Writing Style Guide: Be quantitative.",
            "suggested_action": "Provide specific measurement (e.g. '0.5 L of NaOH buffer').",
            "target_text": "A small amount of active buffer was added."
        }
    ],
    "GxP Compliance": [
        {
            "flag_id": "COMPL-01",
            "module": "GxP Compliance",
            "flag_text": "SOP Version Out of Date: Report references QMS-SOP-12 v3.1, but v4.0 became effective on 2026-06-01.",
            "severity": "Critical",
            "evidence_reference": "TrackWise Document Control System: QMS-SOP-12 v4.0 is active.",
            "suggested_action": "Update standard operating procedure reference to QMS-SOP-12 v4.0 and verify compliance with updated section 6.",
            "target_text": "performed in accordance with QMS-SOP-12 v3.1."
        },
        {
            "flag_id": "COMPL-02",
            "module": "GxP Compliance",
            "flag_text": "Missing e-Signature Attestation per 21 CFR Part 11.",
            "severity": "Major",
            "evidence_reference": "21 CFR Part 11 Checklist",
            "suggested_action": "Add required signature attestation block at the end of the report document.",
            "target_text": "[End of Document]"
        }
    ]
}

GOLDEN_REPORT_TEXT = """
CAPA Investigation Report: DEV-2026-114
Date: 25-Jul-2026
Product: Covax-9 Formulation
Batch Number: VAC-2026-079

1. Event Description
During the formulation step of Covax-9 batch VAC-2026-079, the pH was determined to be high. LIMS lab results for batch VAC-2026-021 showed a pH of 8.2. This is outside the acceptable limit of 7.0-7.8.

2. System Description
The formulation was conducted in tank VESS-101. Agitation speed was maintained in a nominal state throughout the run. A small amount of active buffer was added.

3. Immediate Containment
It was decided that the batch should be quarantined. Containment actions completed on 2026-07-25, results of verification TBD.

4. Root Cause Analysis (RCA)
The investigation team performed in accordance with QMS-SOP-12 v3.1. The team reviewed equipment and operator training. The root cause was determined to be operator error during pH adjustment. 

5. CAPA Plan
CAPA Action 1: Revise maintenance PM for Vessel 402 cooling valves.

6. Effectiveness Check
Effectiveness will be monitored in future runs.
"""
