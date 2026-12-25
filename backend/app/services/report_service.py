"""PDF cost report. Numbers come from the saved estimate JSON."""

import io
from datetime import datetime
from pathlib import Path

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.config import Settings
from app.models import Design, Project
from app.services.measurement_service import PERSPECTIVE_WARNING
from app.utils.files import absolute_path

_FONT_REGISTERED = False


def _register_font() -> str:
    global _FONT_REGISTERED
    if _FONT_REGISTERED:
        return "DejaVuSans"
    try:
        import reportlab

        candidate = Path(reportlab.__file__).resolve().parent / "fonts" / "DejaVuSans.ttf"
        if candidate.exists():
            pdfmetrics.registerFont(TTFont("DejaVuSans", str(candidate)))
            _FONT_REGISTERED = True
            return "DejaVuSans"
    except Exception:
        pass
    return "Helvetica"


def _money(value: float) -> str:
    return f"₹{value:,.2f}"


def _image_flow(path: Path, max_width: float) -> Image | Paragraph:
    if not path.exists():
        return Paragraph("Image not available.", getSampleStyleSheet()["Normal"])
    with PILImage.open(path) as img:
        w, h = img.size
    scale = min(max_width / w, 1.0)
    return Image(str(path), width=w * scale, height=h * scale)


def build_report_pdf(
    settings: Settings,
    project: Project,
    design: Design,
    estimate: dict,
    output_path: Path,
) -> None:
    font = _register_font()
    styles = getSampleStyleSheet()
    title = ParagraphStyle("Title", parent=styles["Heading1"], fontName=font, fontSize=18, spaceAfter=12)
    heading = ParagraphStyle("Heading", parent=styles["Heading2"], fontName=font, fontSize=14, spaceAfter=8)
    body = ParagraphStyle("Body", parent=styles["Normal"], fontName=font, fontSize=10, leading=14)

    doc = SimpleDocTemplate(str(output_path), pagesize=A4, rightMargin=48, leftMargin=48, topMargin=48, bottomMargin=48)
    story = []

    story.append(Paragraph("Exterior renovation estimate", title))
    story.append(Paragraph(f"Project: {project.name}", body))
    story.append(Paragraph(f"Design: {design.name}", body))
    story.append(Paragraph(f"Generated: {datetime.now().strftime('%d %b %Y')}", body))
    story.append(Spacer(1, 0.2 * inch))

    if project.processed_path:
        story.append(Paragraph("Original photo", heading))
        story.append(_image_flow(absolute_path(settings, project.processed_path), 6.5 * inch))
    story.append(PageBreak())

    story.append(Paragraph("Redesigned preview and materials", heading))
    if design.preview_path:
        story.append(_image_flow(absolute_path(settings, design.preview_path), 6.5 * inch))
    else:
        story.append(Paragraph("No preview saved yet.", body))
    story.append(Spacer(1, 0.15 * inch))
    material_lines = ", ".join({line["material_name"] for line in estimate["lines"]})
    story.append(Paragraph(f"Materials: {material_lines}", body))
    story.append(PageBreak())

    story.append(Paragraph("Areas and quantities", heading))
    qty_data = [["Region", "Measure", "Material", "Qty", "Unit"]]
    for line in estimate["lines"]:
        qty_data.append(
            [
                line["region_label"],
                f"{line['measurement_value']} {line['measurement_unit']}",
                line["material_name"],
                f"{line['quantity']}",
                line["quantity_unit"],
            ]
        )
    qty_table = Table(qty_data, colWidths=[1.4 * inch, 1.2 * inch, 1.8 * inch, 0.8 * inch, 0.8 * inch])
    qty_table.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, -1), font),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f5f5f4")),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
            ]
        )
    )
    story.append(qty_table)
    story.append(PageBreak())

    story.append(Paragraph("Cost breakdown", heading))
    story.append(Paragraph(estimate["rate_note"], body))
    story.append(Spacer(1, 0.1 * inch))
    cost_data = [["Region", "Material", "Labour", "Line total"]]
    for line in estimate["lines"]:
        cost_data.append(
            [
                line["region_label"],
                _money(line["material_cost"]),
                _money(line["labour_cost"]),
                _money(line["line_total"]),
            ]
        )
    cost_data.append(["", "Material subtotal", "", _money(estimate["material_total"])])
    cost_data.append(["", "Labour subtotal", "", _money(estimate["labour_total"])])
    cost_data.append(["", "Grand total", "", _money(estimate["grand_total"])])
    cost_table = Table(cost_data, colWidths=[1.5 * inch, 1.3 * inch, 1.3 * inch, 1.3 * inch])
    cost_table.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, -1), font),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f5f5f4")),
                ("GRID", (0, 0), (-1, -4), 0.25, colors.grey),
                ("LINEABOVE", (0, -3), (-1, -1), 1, colors.black),
            ]
        )
    )
    story.append(cost_table)
    if estimate.get("by_category"):
        story.append(Spacer(1, 0.15 * inch))
        cat_data = [["Category", "Total"]]
        for item in estimate["by_category"]:
            cat_data.append([item["category"], _money(item["total"])])
        cat_table = Table(cat_data, colWidths=[3 * inch, 2 * inch])
        cat_table.setStyle(
            TableStyle(
                [
                    ("FONTNAME", (0, 0), (-1, -1), font),
                    ("FONTSIZE", (0, 0), (-1, -1), 9),
                    ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
                ]
            )
        )
        story.append(cat_table)
    story.append(PageBreak())

    story.append(Paragraph("Assumptions and limitations", heading))
    bullets = [
        estimate["rate_note"],
        PERSPECTIVE_WARNING,
        "Quantities include wastage where the material catalogue says so. Labour is on net area or length without wastage.",
        "This PDF is a planning tool, not a construction contract.",
        "Preview images are conceptual only.",
    ]
    for text in bullets:
        story.append(Paragraph(f"• {text}", body))
        story.append(Spacer(1, 0.05 * inch))

    doc.build(story)


def render_report_bytes(settings: Settings, project: Project, design: Design, estimate: dict) -> bytes:
    buffer = io.BytesIO()
    path = settings.data_dir / "tmp_report.pdf"
    build_report_pdf(settings, project, design, estimate, path)
    buffer.write(path.read_bytes())
    path.unlink(missing_ok=True)
    return buffer.getvalue()