import io
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
import docx

def generate_pdf_report(filename: str, summary: str, compliance_score: float, overall_risk_level: str, risk_flags: list) -> io.BytesIO:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
    story = []
    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'ReportTitle',
        parent=styles['Heading1'],
        fontSize=24,
        leading=28,
        textColor=colors.HexColor("#1e1b4b"),  # Deep Indigo
        spaceAfter=15
    )
    h2_style = ParagraphStyle(
        'ReportH2',
        parent=styles['Heading2'],
        fontSize=16,
        leading=20,
        textColor=colors.HexColor("#312e81"),
        spaceBefore=15,
        spaceAfter=10
    )
    body_style = ParagraphStyle(
        'ReportBody',
        parent=styles['BodyText'],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#374151")
    )
    bold_style = ParagraphStyle(
        'ReportBold',
        parent=body_style,
        fontName='Helvetica-Bold'
    )
    card_title_style = ParagraphStyle(
        'CardTitle',
        parent=body_style,
        fontSize=11,
        fontName='Helvetica-Bold',
        textColor=colors.HexColor("#111827")
    )

    # Document Header
    story.append(Paragraph("Contract Analysis & Risk Assessment Report", title_style))
    story.append(Paragraph(f"<b>Document:</b> {filename}", body_style))
    story.append(Paragraph(f"<b>Date Processed:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", body_style))
    story.append(Spacer(1, 15))

    # Metrics Summary Box
    risk_color = "#10b981"  # green
    if overall_risk_level == "medium":
        risk_color = "#f59e0b"  # amber
    elif overall_risk_level == "high":
        risk_color = "#ef4444"  # red
    elif overall_risk_level == "critical":
        risk_color = "#7f1d1d"  # dark red

    score_val = f"{compliance_score:.1f}%" if compliance_score is not None else "N/A"
    summary_data = [
        [Paragraph("<b>Compliance Score</b>", bold_style), Paragraph("<b>Overall Risk Level</b>", bold_style)],
        [Paragraph(f"<font size=16 color='#1e1b4b'><b>{score_val}</b></font>", body_style),
         Paragraph(f"<font size=16 color='{risk_color}'><b>{overall_risk_level.upper()}</b></font>", body_style)]
    ]
    summary_table = Table(summary_data, colWidths=[250, 250])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f3f4f6")),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#e5e7eb")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#e5e7eb")),
        ('TOPPADDING', (0,0), (-1,-1), 10),
        ('BOTTOMPADDING', (0,0), (-1,-1), 10),
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 15))

    # Executive Summary
    story.append(Paragraph("Executive Summary", h2_style))
    story.append(Paragraph(summary or "No summary available.", body_style))
    story.append(Spacer(1, 15))

    # Risk Flags
    story.append(Paragraph("Identified Risk Flags", h2_style))
    if not risk_flags:
        story.append(Paragraph("No critical risk flags identified in this contract.", body_style))
    else:
        for idx, flag in enumerate(risk_flags, 1):
            category = flag.category.title() if hasattr(flag, "category") and flag.category else (flag.get("category", "General").title() if isinstance(flag, dict) else "General")
            level = (flag.risk_level.value if hasattr(flag.risk_level, "value") else flag.risk_level) if hasattr(flag, "risk_level") else (flag.get("risk_level", "medium").upper() if isinstance(flag, dict) else "MEDIUM")
            if isinstance(level, str):
                level = level.upper()
            clause = flag.clause_text if hasattr(flag, "clause_text") else (flag.get("clause_text", "") if isinstance(flag, dict) else "")
            explanation = flag.explanation if hasattr(flag, "explanation") else (flag.get("explanation", "") if isinstance(flag, dict) else "")

            # Set level color
            lvl_color = "#10b981"
            if level == "MEDIUM":
                lvl_color = "#f59e0b"
            elif level in ["HIGH", "CRITICAL"]:
                lvl_color = "#ef4444"

            flag_data = [
                [Paragraph(f"<b>Flag #{idx}: {category}</b>", card_title_style),
                 Paragraph(f"<font color='{lvl_color}'><b>{level} RISK</b></font>", ParagraphStyle('RLevel', parent=bold_style, alignment=2))],
                [Paragraph(f"<b>Detected Clause:</b><br/><i>\"{clause}\"</i>", body_style), ""],
                [Paragraph(f"<b>Explanation:</b> {explanation}", body_style), ""]
            ]
            flag_table = Table(flag_data, colWidths=[380, 120])
            flag_table.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f9fafb")),
                ('SPAN', (0,1), (1,1)),
                ('SPAN', (0,2), (1,2)),
                ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#e5e7eb")),
                ('LINEBELOW', (0,0), (1,0), 0.5, colors.HexColor("#e5e7eb")),
                ('TOPPADDING', (0,0), (-1,-1), 8),
                ('BOTTOMPADDING', (0,0), (-1,-1), 8),
                ('LEFTPADDING', (0,0), (-1,-1), 10),
                ('RIGHTPADDING', (0,0), (-1,-1), 10),
            ]))
            story.append(flag_table)
            story.append(Spacer(1, 10))

    doc.build(story)
    buffer.seek(0)
    return buffer

def generate_docx_report(filename: str, summary: str, compliance_score: float, overall_risk_level: str, risk_flags: list) -> io.BytesIO:
    doc = docx.Document()
    
    # Custom styles & headings
    doc.add_heading('Contract Analysis & Risk Assessment Report', 0)
    
    p = doc.add_paragraph()
    p.add_run('Document: ').bold = True
    p.add_run(f'{filename}\n')
    p.add_run('Date Processed: ').bold = True
    p.add_run(f'{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}\n')
    
    doc.add_heading('Metadata Summary', level=1)
    table = doc.add_table(rows=2, cols=2)
    table.style = 'Light Shading Accent 1'
    
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = 'Compliance Score'
    hdr_cells[1].text = 'Overall Risk Level'
    hdr_cells[0].paragraphs[0].runs[0].font.bold = True
    hdr_cells[1].paragraphs[0].runs[0].font.bold = True
    
    row_cells = table.rows[1].cells
    row_cells[0].text = f"{compliance_score:.1f}%" if compliance_score is not None else "N/A"
    row_cells[1].text = (overall_risk_level.value if hasattr(overall_risk_level, "value") else overall_risk_level).upper()
    row_cells[0].paragraphs[0].runs[0].font.bold = True
    row_cells[1].paragraphs[0].runs[0].font.bold = True
    
    doc.add_paragraph() # Spacer
    
    doc.add_heading('Executive Summary', level=1)
    doc.add_paragraph(summary or "No summary available.")
    
    doc.add_heading('Identified Risk Flags', level=1)
    if not risk_flags:
        doc.add_paragraph('No critical risk flags identified in this contract.')
    else:
        for idx, flag in enumerate(risk_flags, 1):
            category = flag.category.title() if hasattr(flag, "category") and flag.category else (flag.get("category", "General").title() if isinstance(flag, dict) else "General")
            level = (flag.risk_level.value if hasattr(flag.risk_level, "value") else flag.risk_level) if hasattr(flag, "risk_level") else (flag.get("risk_level", "medium").upper() if isinstance(flag, dict) else "MEDIUM")
            if isinstance(level, str):
                level = level.upper()
            clause = flag.clause_text if hasattr(flag, "clause_text") else (flag.get("clause_text", "") if isinstance(flag, dict) else "")
            explanation = flag.explanation if hasattr(flag, "explanation") else (flag.get("explanation", "") if isinstance(flag, dict) else "")
            
            p_flag = doc.add_paragraph()
            p_flag.add_run(f'Flag #{idx}: {category} ').bold = True
            p_flag.add_run(f'({level} RISK)\n').bold = True
            
            p_clause = doc.add_paragraph()
            p_clause.add_run('Detected Clause:\n').bold = True
            p_clause.add_run(f'"{clause}"\n').italic = True
            
            p_exp = doc.add_paragraph()
            p_exp.add_run('Explanation:\n').bold = True
            p_exp.add_run(explanation)
            
            doc.add_paragraph() # Spacer
            
    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer
