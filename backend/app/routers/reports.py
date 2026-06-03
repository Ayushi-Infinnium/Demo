from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import io
import csv
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

from app.database import get_db, Job, Detection

router = APIRouter()

@router.get("/export/csv/{job_id}")
async def export_csv(job_id: str, db: Session = Depends(get_db)):
    """Export detections as CSV"""
    job = db.query(Job).filter(Job.id == job_id).first()

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    detections = db.query(Detection).filter(Detection.job_id == job_id).all()

    # Create CSV
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Timestamp Start", "Timestamp End", "Category", "Confidence",
        "Severity", "Transcript", "Frame Number", "Bounding Box"
    ])

    for detection in detections:
        writer.writerow([
            detection.timestamp_start,
            detection.timestamp_end,
            detection.category,
            f"{detection.confidence:.2f}",
            detection.severity,
            detection.transcript_snippet or "",
            detection.frame_number or "",
            detection.bounding_box or ""
        ])

    output.seek(0)
    # Sanitize filename: remove special characters, keep only alphanumeric, dash, underscore
    safe_filename = "".join(c if c.isalnum() or c in '-_.' else '_' for c in job.filename)
    filename = f"report_{safe_filename}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.csv"

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'}
    )

@router.get("/export/pdf/{job_id}")
async def export_pdf(job_id: str, db: Session = Depends(get_db)):
    """Export detections as PDF report"""
    job = db.query(Job).filter(Job.id == job_id).first()

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    detections = db.query(Detection).filter(Detection.job_id == job_id).all()

    # Create PDF
    pdf_buffer = io.BytesIO()
    doc = SimpleDocTemplate(pdf_buffer, pagesize=letter)
    elements = []
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1565C0'),
        spaceAfter=30
    )

    # Title
    elements.append(Paragraph("Detection Report", title_style))
    elements.append(Spacer(1, 0.2 * inch))

    # Job metadata
    elements.append(Paragraph(f"<b>File:</b> {job.filename}", styles['Normal']))
    elements.append(Paragraph(f"<b>Type:</b> {job.file_type}", styles['Normal']))
    elements.append(Paragraph(f"<b>Duration:</b> {job.duration_seconds:.2f}s", styles['Normal']))
    elements.append(Paragraph(f"<b>Status:</b> {job.status}", styles['Normal']))
    elements.append(Paragraph(f"<b>Analyzed:</b> {job.analyzed_at or 'N/A'}", styles['Normal']))
    elements.append(Spacer(1, 0.3 * inch))

    # Detections table
    if detections:
        elements.append(Paragraph("Detections", styles['Heading2']))

        table_data = [["Time (s)", "Category", "Confidence", "Severity", "Details"]]
        for det in detections:
            details = det.transcript_snippet or f"Frame {det.frame_number}" or ""
            table_data.append([
                f"{det.timestamp_start:.2f}",
                det.category.replace('_', ' ').title(),
                f"{det.confidence:.2%}",
                det.severity.title(),
                details[:40] + ("..." if len(details) > 40 else "")
            ])

        table = Table(table_data, colWidths=[1*inch, 1.2*inch, 1*inch, 0.9*inch, 1.9*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1565C0')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(table)
    else:
        elements.append(Paragraph("No detections found", styles['Normal']))

    doc.build(elements)
    pdf_buffer.seek(0)

    safe_filename = "".join(c if c.isalnum() or c in '-_.' else '_' for c in job.filename)
    filename = f"report_{safe_filename}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.pdf"

    return StreamingResponse(
        iter([pdf_buffer.getvalue()]),
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'}
    )
