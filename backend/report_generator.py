
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable
)


def generate_pdf_report(result: dict) -> bytes:
    """Generate a professionally formatted DocuVeyra comparison report."""

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    styles = getSampleStyleSheet()

    # --------------------------------------------------
    # COLOR PALETTE
    # --------------------------------------------------

    emerald = colors.HexColor("#059669")
    dark_green = colors.HexColor("#065F46")
    light_green = colors.HexColor("#ECFDF5")
    cyan = colors.HexColor("#0891B2")
    light_cyan = colors.HexColor("#ECFEFF")
    dark_text = colors.HexColor("#1F2937")
    muted = colors.HexColor("#64748B")
    border_color = colors.HexColor("#D1D5DB")

    # --------------------------------------------------
    # TEXT STYLES
    # --------------------------------------------------

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        textColor=emerald,
        alignment=TA_CENTER,
        fontSize=25,
        leading=30,
        spaceAfter=6
    )

    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        alignment=TA_CENTER,
        textColor=muted,
        fontSize=10,
        spaceAfter=4
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        textColor=dark_green,
        fontSize=14,
        leading=18,
        spaceBefore=15,
        spaceAfter=8
    )

    subheading_style = ParagraphStyle(
        "SubHeading",
        parent=styles["Heading3"],
        textColor=dark_text,
        fontSize=11,
        leading=14,
        spaceBefore=9,
        spaceAfter=6
    )

    body_style = ParagraphStyle(
        "ReportBody",
        parent=styles["BodyText"],
        textColor=dark_text,
        fontSize=9,
        leading=13,
        spaceAfter=5,
        wordWrap="CJK"
    )

    small_style = ParagraphStyle(
        "SmallText",
        parent=body_style,
        fontSize=8,
        leading=11,
        textColor=muted
    )

    story = []

    # --------------------------------------------------
    # HELPER FUNCTIONS
    # --------------------------------------------------

    def safe_text(value):
        """Escape text safely for ReportLab Paragraph."""
        return escape(str(value))

    def get_text(value):
        """Convert text lists or strings into readable text."""

        if isinstance(value, list):
            return " ".join(map(str, value))

        if value is None:
            return ""

        return str(value)

    def add_section_heading(title):
        story.append(Paragraph(title, heading_style))

        story.append(
            HRFlowable(
                width="100%",
                thickness=0.8,
                color=border_color,
                spaceAfter=8
            )
        )

    # --------------------------------------------------
    # 1. REPORT HEADER
    # --------------------------------------------------

    story.append(Spacer(1, 5))
    story.append(Paragraph("DocuVeyra", title_style))

    story.append(
        Paragraph(
            "DOCUMENT COMPARISON REPORT",
            subtitle_style
        )
    )

    story.append(Spacer(1, 15))

    # --------------------------------------------------
    # 2. COMPARED DOCUMENTS
    # --------------------------------------------------

    add_section_heading("Compared Documents")

    document_data = [
        [
            Paragraph("<b>Document 1</b>", body_style),
            Paragraph(
                safe_text(result.get("document1", "Unknown")),
                body_style
            )
        ],
        [
            Paragraph("<b>Document 2</b>", body_style),
            Paragraph(
                safe_text(result.get("document2", "Unknown")),
                body_style
            )
        ]
    ]

    document_table = Table(
        document_data,
        colWidths=[35 * mm, 139 * mm]
    )

    document_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), light_green),
        ("BACKGROUND", (1, 0), (1, -1), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, border_color),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8)
    ]))

    story.append(document_table)

    # --------------------------------------------------
    # 3. COMPARISON SUMMARY
    # --------------------------------------------------

    add_section_heading("Comparison Summary")

    summary_data = [
        ["Metric", "Result"],
        [
            "Text Similarity",
            f"{result.get('similarity_percentage', 0)}%"
        ],
        [
            "Text Difference",
            f"{result.get('difference_percentage', 0)}%"
        ],
        [
            "Added Sentences",
            str(result.get("added_count", 0))
        ],
        [
            "Removed Sentences",
            str(result.get("removed_count", 0))
        ],
        [
            "Modified Sentences",
            str(len(result.get("modified_sentences", [])))
        ]
    ]

    summary_table = Table(
        summary_data,
        colWidths=[87 * mm, 87 * mm]
    )

    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), dark_green),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("BACKGROUND", (0, 1), (-1, -1), light_green),
        ("TEXTCOLOR", (0, 1), (-1, -1), dark_green),
        ("GRID", (0, 0), (-1, -1), 0.5, border_color),
        ("ALIGN", (1, 1), (1, -1), "CENTER"),
        ("PADDING", (0, 0), (-1, -1), 9),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
    ]))

    story.append(summary_table)

    # --------------------------------------------------
    # 4. DOCUMENT STATISTICS
    # --------------------------------------------------

    add_section_heading("Document Statistics")

    statistics_data = [
        ["Statistic", "Document 1", "Document 2"],
        [
            "Word Count",
            str(result.get("document1_word_count", 0)),
            str(result.get("document2_word_count", 0))
        ],
        [
            "Sentence Count",
            str(result.get("document1_sentence_count", 0)),
            str(result.get("document2_sentence_count", 0))
        ]
    ]

    statistics_table = Table(
        statistics_data,
        colWidths=[58 * mm, 58 * mm, 58 * mm]
    )

    statistics_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), cyan),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("BACKGROUND", (0, 1), (-1, -1), light_cyan),
        ("TEXTCOLOR", (0, 1), (-1, -1), dark_text),
        ("GRID", (0, 0), (-1, -1), 0.5, border_color),
        ("ALIGN", (1, 1), (-1, -1), "CENTER"),
        ("PADDING", (0, 0), (-1, -1), 9)
    ]))

    story.append(statistics_table)

    # --------------------------------------------------
    # 5. ADDED AND REMOVED SENTENCES
    # --------------------------------------------------

    def add_sentence_section(title, sentences, number_color):

        add_section_heading(title)

        if not sentences:
            story.append(
                Paragraph("No sentences detected.", small_style)
            )
            return

        for index, sentence in enumerate(sentences, 1):

            sentence_text = (
                f'<font color="{number_color.hexval()}">'
                f"<b>{index}.</b></font> "
                f"{safe_text(sentence)}"
            )

            story.append(
                Paragraph(sentence_text, body_style)
            )

    add_sentence_section(
        "Added Sentences",
        result.get("added_sentences", result.get("added_lines", [])),
        emerald
    )

    add_sentence_section(
        "Removed Sentences",
        result.get("removed_sentences", result.get("removed_lines", [])),
        colors.HexColor("#DC2626")
    )

    # --------------------------------------------------
    # 6. MODIFIED SENTENCES
    # --------------------------------------------------

    modified_sentences = result.get("modified_sentences", [])

    add_section_heading("Modified Sentences")

    if not modified_sentences:

        story.append(
            Paragraph("No modified sentences detected.", small_style)
        )

    else:

        for index, item in enumerate(modified_sentences, 1):

            old_text = get_text(item.get("old", []))
            new_text = get_text(item.get("new", []))

            story.append(
                Paragraph(
                    f"<b>Modification #{index}</b>",
                    subheading_style
                )
            )

            modified_data = [
                [
                    Paragraph("<b>Original</b>", body_style),
                    Paragraph(safe_text(old_text), body_style)
                ],
                [
                    Paragraph("<b>Updated</b>", body_style),
                    Paragraph(safe_text(new_text), body_style)
                ]
            ]

            modified_table = Table(
                modified_data,
                colWidths=[30 * mm, 144 * mm]
            )

            modified_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (0, 0),
                 colors.HexColor("#FEF2F2")),
                ("BACKGROUND", (0, 1), (0, 1), light_green),
                ("BACKGROUND", (1, 0), (1, -1), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, border_color),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8)
            ]))

            story.append(modified_table)
            story.append(Spacer(1, 8))

    # --------------------------------------------------
    # 7. CHANGE IMPACT ANALYSIS
    # --------------------------------------------------

    impact_analysis = result.get("impact_analysis", [])

    add_section_heading("Change Impact Analysis")

    critical_count = sum(
        1 for item in impact_analysis
        if item.get("impact") == "Critical"
    )

    moderate_count = sum(
        1 for item in impact_analysis
        if item.get("impact") == "Moderate"
    )

    minor_count = sum(
        1 for item in impact_analysis
        if item.get("impact") == "Minor"
    )

    impact_summary = [
        ["Critical", "Moderate", "Minor"],
        [
            str(critical_count),
            str(moderate_count),
            str(minor_count)
        ]
    ]

    impact_table = Table(
        impact_summary,
        colWidths=[58 * mm, 58 * mm, 58 * mm]
    )

    impact_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0),
         colors.HexColor("#991B1B")),
        ("BACKGROUND", (1, 0), (1, 0),
         colors.HexColor("#B45309")),
        ("BACKGROUND", (2, 0), (2, 0),
         colors.HexColor("#047857")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("BACKGROUND", (0, 1), (-1, 1),
         colors.HexColor("#F1F5F9")),
        ("TEXTCOLOR", (0, 1), (-1, 1), dark_text),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 0.5, border_color),
        ("PADDING", (0, 0), (-1, -1), 9)
    ]))

    story.append(impact_table)
    story.append(Spacer(1, 12))

    # --------------------------------------------------
    # GROUP CHANGES BY TYPE
    # --------------------------------------------------

    change_types = ["Added", "Removed", "Modified"]

    impact_colors = {
        "Critical": colors.HexColor("#991B1B"),
        "Moderate": colors.HexColor("#B45309"),
        "Minor": colors.HexColor("#047857")
    }

    for change_type in change_types:

        # Only select changes belonging to this exact group
        grouped_items = [
            item for item in impact_analysis
            if item.get("type") == change_type
        ]

        if not grouped_items:
            continue

        story.append(
            Paragraph(
                f"{change_type} Changes ({len(grouped_items)})",
                subheading_style
            )
        )

        for index, item in enumerate(grouped_items, 1):

            impact = str(item.get("impact", "N/A"))
            priority = str(item.get("priority", "N/A"))
            reason = str(item.get("reason", "N/A"))

            impact_color = impact_colors.get(impact, muted)

            story.append(
                Paragraph(
                    f"<b>{change_type} Change #{index}</b>",
                    body_style
                )
            )

            story.append(
                Paragraph(
                    f'<font color="{impact_color.hexval()}">'
                    f"<b>Impact: {safe_text(impact)}</b></font>"
                    f" &nbsp;&nbsp; "
                    f"<b>Priority:</b> {safe_text(priority)}",
                    body_style
                )
            )

            story.append(
                Paragraph(
                    f"<b>Reason:</b> {safe_text(reason)}",
                    body_style
                )
            )

            # Added changes display only the new content
            if change_type == "Added":

                new_text = get_text(item.get("new", []))

                if new_text:
                    story.append(
                        Paragraph(
                            f"<b>Added:</b> {safe_text(new_text)}",
                            body_style
                        )
                    )

            # Removed changes display only the original content
            elif change_type == "Removed":

                old_text = get_text(item.get("old", []))

                if old_text:
                    story.append(
                        Paragraph(
                            f"<b>Removed:</b> {safe_text(old_text)}",
                            body_style
                        )
                    )

            # Modified text is already displayed in Section 6.
            # Do not repeat it here.

            story.append(Spacer(1, 8))

    # --------------------------------------------------
    # 8. FOOTER
    # --------------------------------------------------

    story.append(Spacer(1, 18))

    story.append(
        HRFlowable(
            width="100%",
            thickness=0.7,
            color=border_color,
            spaceAfter=10
        )
    )

    footer_style = ParagraphStyle(
        "Footer",
        parent=styles["Normal"],
        alignment=TA_CENTER,
        textColor=muted,
        fontSize=8
    )

    story.append(
        Paragraph(
            "Generated by DocuVeyra - Document Intelligence Platform",
            footer_style
        )
    )

    # --------------------------------------------------
    # GENERATE PDF
    # --------------------------------------------------

    document.build(story)

    pdf_bytes = buffer.getvalue()
    buffer.close()

    return pdf_bytes
