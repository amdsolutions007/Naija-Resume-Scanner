#!/usr/bin/env python3
"""
Convert sample_resume.txt to resume.pdf
Requires: pip install reportlab
"""

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from pathlib import Path


def create_resume_pdf():
    """Convert sample_resume.txt to resume.pdf"""
    
    # Read text resume
    text_file = Path(__file__).parent / "sample_resume.txt"
    with open(text_file, 'r', encoding='utf-8') as f:
        resume_text = f.read()
    
    # Create PDF
    pdf_file = Path(__file__).parent / "resume.pdf"
    doc = SimpleDocTemplate(
        str(pdf_file),
        pagesize=letter,
        rightMargin=0.75*inch,
        leftMargin=0.75*inch,
        topMargin=0.75*inch,
        bottomMargin=0.75*inch
    )
    
    # Styles
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor='#000000',
        spaceAfter=6,
        alignment=TA_CENTER
    )
    
    subtitle_style = ParagraphStyle(
        'CustomSubtitle',
        parent=styles['Normal'],
        fontSize=12,
        textColor='#666666',
        spaceAfter=12,
        alignment=TA_CENTER
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor='#000000',
        spaceAfter=6,
        spaceBefore=12
    )
    
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['Normal'],
        fontSize=10,
        textColor='#000000',
        spaceAfter=6
    )
    
    # Build story (content)
    story = []
    
    # Parse resume text
    lines = resume_text.strip().split('\n')
    
    for i, line in enumerate(lines):
        line = line.strip()
        
        if not line:
            story.append(Spacer(1, 0.1*inch))
            continue
        
        # Title (first line)
        if i == 0:
            story.append(Paragraph(line, title_style))
        # Subtitle (second line)
        elif i == 1:
            story.append(Paragraph(line, subtitle_style))
        # Section headers (all caps)
        elif line.isupper() and len(line) > 3:
            story.append(Paragraph(f"<b>{line}</b>", heading_style))
        # Bullet points
        elif line.startswith('•'):
            story.append(Paragraph(line, body_style))
        # Regular text
        else:
            story.append(Paragraph(line, body_style))
    
    # Build PDF
    doc.build(story)
    print(f"✅ PDF created: {pdf_file}")


if __name__ == '__main__':
    create_resume_pdf()
