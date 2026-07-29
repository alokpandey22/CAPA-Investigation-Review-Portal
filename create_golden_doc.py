import docx
import os
from mock_data import GOLDEN_REPORT_TEXT

def create_docx():
    doc = docx.Document()
    doc.add_heading("CAPA Investigation Draft Report", level=1)
    
    # Split content by lines
    lines = GOLDEN_REPORT_TEXT.strip().split("\n")
    for line in lines:
        if line.strip().startswith(("1.", "2.", "3.", "4.", "5.", "6.")):
            doc.add_heading(line, level=2)
        elif line.strip():
            doc.add_paragraph(line)
            
    out_path = os.path.join(os.path.dirname(__file__), "golden_capa_report.docx")
    doc.save(out_path)
    print(f"Created docx at {out_path}")

if __name__ == "__main__":
    create_docx()
