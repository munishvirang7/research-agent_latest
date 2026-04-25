import os
import re
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
from reportlab.lib.enums import TA_JUSTIFY
import streamlit as st


def extract_references(text: str) -> str:
    """Extract references section from paper text."""
    # Try multiple patterns to find references section
    patterns = [
        r'##\s*References\s*\n(.*?)(?=\n##\s|\Z)',  # ## References followed by content until next ## or end
        r'#\s*References\s*\n(.*?)(?=\n#\s|\Z)',    # # References
        r'###\s*References\s*\n(.*?)(?=\n###\s|\Z)', # ### References
        r'References\s*\n[-=]+\s*\n(.*?)(?=\n[A-Z]|\Z)',  # References with underline
        r'(?:^|\n)References\s*\n(.*?)$',  # References at end of document
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
        if match:
            refs = match.group(1).strip()
            if refs and len(refs) > 10:  # Make sure we got actual content
                return refs
    
    # Fallback: look for the references section by splitting on "## References"
    if "## References" in text or "## references" in text.lower():
        parts = re.split(r'##\s*[Rr]eferences\s*\n', text)
        if len(parts) > 1:
            # Get everything after "## References" until next section or end
            refs_section = parts[-1]
            # Remove any trailing sections
            refs_section = re.split(r'\n##\s', refs_section)[0]
            return refs_section.strip()
    
    return ""


def _get_chart_paths() -> list:
    """Retrieve chart paths from session state if available."""
    try:
        return st.session_state.get("chart_paths", [])
    except Exception:
        return []


# ── Unified chart labels — covers all possible chart filenames ──
CHART_LABELS = {
    "metrics_overview.png":       "Figure 1: Key Metrics Overview",
    "baseline_vs_followup.png":   "Figure 2: Baseline vs Follow-up Outcomes",
    "category_distribution.png":  "Figure 3: Category Distribution",
    "survey_distribution.png":    "Figure 3: Survey Response Distribution",
    "outcome_trend.png":          "Figure 4: Outcome Trend Over Time",
    "correlation.png":            "Figure 5: Variable Correlation Matrix",
}


def export_to_word(text: str, output_path: str = "outputs/research_paper.docx") -> str:
    """Export markdown text to a formatted Word document with embedded charts."""
    os.makedirs("outputs", exist_ok=True)
    doc = Document()

    for section in doc.sections:
        section.top_margin    = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin   = Inches(1.25)
        section.right_margin  = Inches(1.25)

    lines = text.split('\n')

    for line in lines:
        line = line.strip()
        if not line:
            doc.add_paragraph()
            continue

        if line.startswith('# ') and not line.startswith('## '):
            p = doc.add_heading(line[2:].strip(), level=1)
            if p.runs:
                p.runs[0].font.color.rgb = RGBColor(0x1B, 0x2B, 0x5E)

        elif line.startswith('## ') and not line.startswith('### '):
            doc.add_heading(line[3:].strip(), level=2)

        elif line.startswith('### '):
            doc.add_heading(line[4:].strip(), level=3)

        elif line.startswith('**') and line.endswith('**') and len(line) > 4:
            p = doc.add_paragraph()
            run = p.add_run(line.strip('*'))
            run.bold = True

        elif line.startswith('- ') or line.startswith('* '):
            doc.add_paragraph(line[2:].strip(), style='List Bullet')

        elif re.match(r'^\d+\.\s', line):
            doc.add_paragraph(re.sub(r'^\d+\.\s', '', line), style='List Number')

        elif line.startswith('---'):
            doc.add_paragraph('_' * 60)

        else:
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            parts = re.split(r'\*\*(.*?)\*\*', line)
            for i, part in enumerate(parts):
                run = p.add_run(part)
                run.font.size = Pt(11)
                if i % 2 == 1:
                    run.bold = True

    # ── Embed charts ─────────────────────────────────────────
    chart_paths  = _get_chart_paths()
    valid_charts = [c for c in chart_paths if c and os.path.exists(c)]

    if valid_charts:
        doc.add_heading("Data Visualisations", level=2)
        for i, chart_path in enumerate(valid_charts, 1):
            fname = os.path.basename(chart_path)
            label = CHART_LABELS.get(fname, f"Figure {i}: {fname.replace('.png','').replace('_',' ').title()}")
            p = doc.add_paragraph(label)
            p.runs[0].bold = True
            try:
                doc.add_picture(chart_path, width=Inches(5.5))
            except Exception as e:
                doc.add_paragraph(f"[Chart could not be embedded: {e}]")
            doc.add_paragraph()

    doc.save(output_path)
    return output_path


def export_to_pdf(text: str, output_path: str = "outputs/research_paper.pdf") -> str:
    """Export markdown text to a formatted PDF with embedded charts."""
    os.makedirs("outputs", exist_ok=True)

    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        rightMargin=inch,
        leftMargin=inch,
        topMargin=inch,
        bottomMargin=inch
    )

    styles = getSampleStyleSheet()

    h1_style = ParagraphStyle(
        'H1', parent=styles['Heading1'],
        fontSize=14, spaceAfter=8, spaceBefore=12,
        textColor="#1B2B5E"
    )
    h2_style = ParagraphStyle(
        'H2', parent=styles['Heading2'],
        fontSize=12, spaceAfter=6, spaceBefore=10
    )
    h3_style = ParagraphStyle(
        'H3', parent=styles['Heading3'],
        fontSize=11, spaceAfter=4, spaceBefore=8
    )
    body_style = ParagraphStyle(
        'Body', parent=styles['Normal'],
        fontSize=10, spaceAfter=6,
        alignment=TA_JUSTIFY, leading=14
    )
    bullet_style = ParagraphStyle(
        'Bullet', parent=styles['Normal'],
        fontSize=10, spaceAfter=4,
        leftIndent=20, bulletIndent=10
    )
    caption_style = ParagraphStyle(
        'Caption', parent=styles['Normal'],
        fontSize=9, spaceAfter=4,
        textColor="#555555", leading=12
    )

    story = []
    lines = text.split('\n')

    for line in lines:
        line = line.strip()
        if not line:
            story.append(Spacer(1, 6))
            continue

        line_clean = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', line)
        line_clean = re.sub(r'\*(.*?)\*',     r'<i>\1</i>', line_clean)

        if line.startswith('# ') and not line.startswith('## '):
            story.append(Paragraph(line[2:].strip(), h1_style))
        elif line.startswith('## ') and not line.startswith('### '):
            story.append(Paragraph(line[3:].strip(), h2_style))
        elif line.startswith('### '):
            story.append(Paragraph(line[4:].strip(), h3_style))
        elif line.startswith('- ') or line.startswith('* '):
            story.append(Paragraph(f"• {line_clean[2:]}", bullet_style))
        elif re.match(r'^\d+\.\s', line):
            story.append(Paragraph(line_clean, bullet_style))
        elif line.startswith('---'):
            story.append(Spacer(1, 12))
        else:
            try:
                story.append(Paragraph(line_clean, body_style))
            except Exception:
                story.append(Paragraph(line, body_style))

    # ── Embed charts ─────────────────────────────────────────
    chart_paths  = _get_chart_paths()
    valid_charts = [c for c in chart_paths if c and os.path.exists(c)]

    if valid_charts:
        story.append(Spacer(1, 12))
        story.append(Paragraph("Data Visualisations", h2_style))
        for i, chart_path in enumerate(valid_charts, 1):
            fname = os.path.basename(chart_path)
            label = CHART_LABELS.get(fname, f"Figure {i}: {fname.replace('.png','').replace('_',' ').title()}")
            try:
                img = Image(chart_path, width=5.5 * inch, height=3.5 * inch)
                story.append(img)
                story.append(Paragraph(label, caption_style))
                story.append(Spacer(1, 12))
            except Exception as e:
                story.append(Paragraph(f"[Chart could not be embedded: {e}]", caption_style))

    doc.build(story)
    return output_path


if __name__ == "__main__":
    sample = """# Sample Research Paper

## Executive Summary
This paper explores **adaptive guidelines** in modern healthcare.

## Results
Key findings are presented below.

## Conclusion
The future of guidelines is **dynamic and personalized**.

## References

Smith et al. (2023). Adaptive AI in Healthcare. JAMIA. https://doi.org/10.1234/test

Jones et al. (2022). Machine Learning in Medicine. Nature. https://doi.org/10.5678/test2
"""
    print(f"Word: {export_to_word(sample)}")
    print(f"PDF:  {export_to_pdf(sample)}")
    refs = extract_references(sample)
    print(f"Refs extracted: {len(refs)} chars")
    print(f"Refs: {refs}")
