"""
PDF Report Generator for CodeGuardian
Creates professional, colorful PDF reports with charts and recommendations
"""

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph,
    Spacer, PageBreak, KeepTogether, HRFlowable
)
from reportlab.graphics.shapes import Drawing, Rect, String, Line
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.charts.legends import Legend
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any
from collections import defaultdict

# ── Brand palette ──────────────────────────────────────────────
BRAND = colors.HexColor('#0A84FF')       # Primary blue
BRAND_DARK = colors.HexColor('#0066CC')
BG_DARK = colors.HexColor('#1C1C1E')
BG_CARD = colors.HexColor('#F8F9FA')
TEXT_PRIMARY = colors.HexColor('#1A1A2E')
TEXT_SECONDARY = colors.HexColor('#6C757D')
DIVIDER = colors.HexColor('#DEE2E6')

SEV_COLORS = {
    'CRITICAL': colors.HexColor('#DC3545'),
    'HIGH':     colors.HexColor('#FD7E14'),
    'MEDIUM':   colors.HexColor('#FFC107'),
    'LOW':      colors.HexColor('#28A745'),
}
SEV_BG = {
    'CRITICAL': colors.HexColor('#FDE8EA'),
    'HIGH':     colors.HexColor('#FFF3E0'),
    'MEDIUM':   colors.HexColor('#FFF8E1'),
    'LOW':      colors.HexColor('#E8F5E9'),
}
SEV_LABELS = {
    'CRITICAL': 'CRITICAL',
    'HIGH': 'HIGH',
    'MEDIUM': 'MEDIUM',
    'LOW': 'LOW',
}
CAT_COLORS = {
    'Security':     colors.HexColor('#DC3545'),
    'Code Quality': colors.HexColor('#0A84FF'),
    'Performance':  colors.HexColor('#8B5CF6'),
    'Testing':      colors.HexColor('#28A745'),
}


def _esc(text):
    """Escape HTML entities for ReportLab Paragraph"""
    if not text:
        return ''
    return str(text).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


class PDFReportGenerator:
    """Generate professional PDF reports with charts and recommendations"""

    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._add_custom_styles()

    # ── Custom styles ──────────────────────────────────────
    def _add_custom_styles(self):
        self.styles.add(ParagraphStyle(
            name='CoverTitle',
            fontSize=32, fontName='Helvetica-Bold',
            textColor=colors.white, alignment=TA_CENTER,
            spaceAfter=8, leading=38,
        ))
        self.styles.add(ParagraphStyle(
            name='CoverSub',
            fontSize=14, fontName='Helvetica',
            textColor=colors.HexColor('#B0C4DE'), alignment=TA_CENTER,
            spaceAfter=6, leading=18,
        ))
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            fontSize=18, fontName='Helvetica-Bold',
            textColor=BRAND_DARK, spaceBefore=18, spaceAfter=10,
            borderPadding=(0, 0, 4, 0),
        ))
        self.styles.add(ParagraphStyle(
            name='SubHeader',
            fontSize=13, fontName='Helvetica-Bold',
            textColor=TEXT_PRIMARY, spaceBefore=10, spaceAfter=6,
        ))
        self.styles.add(ParagraphStyle(
            name='BodyText2',
            fontSize=10, fontName='Helvetica',
            textColor=TEXT_PRIMARY, leading=14,
            spaceAfter=6,
        ))
        self.styles.add(ParagraphStyle(
            name='BodyMuted',
            fontSize=9, fontName='Helvetica',
            textColor=TEXT_SECONDARY, leading=13,
            spaceAfter=4,
        ))
        self.styles.add(ParagraphStyle(
            name='IssueTitle',
            fontSize=11, fontName='Helvetica-Bold',
            textColor=TEXT_PRIMARY, spaceAfter=4,
        ))
        self.styles.add(ParagraphStyle(
            name='CodeBlock',
            fontSize=8.5, fontName='Courier',
            textColor=colors.HexColor('#212529'),
            backColor=colors.HexColor('#F1F3F5'),
            leftIndent=12, rightIndent=12,
            spaceBefore=4, spaceAfter=4,
            leading=12, borderPadding=6,
        ))
        self.styles.add(ParagraphStyle(
            name='SuggestionText',
            fontSize=9.5, fontName='Helvetica',
            textColor=colors.HexColor('#155724'),
            backColor=colors.HexColor('#D4EDDA'),
            leftIndent=12, rightIndent=12,
            spaceBefore=3, spaceAfter=3,
            leading=13, borderPadding=6,
        ))
        self.styles.add(ParagraphStyle(
            name='ExplanationText',
            fontSize=9.5, fontName='Helvetica-Oblique',
            textColor=colors.HexColor('#1B4F72'),
            backColor=colors.HexColor('#D6EAF8'),
            leftIndent=12, rightIndent=12,
            spaceBefore=3, spaceAfter=3,
            leading=13, borderPadding=6,
        ))
        self.styles.add(ParagraphStyle(
            name='RecBox',
            fontSize=10, fontName='Helvetica',
            textColor=TEXT_PRIMARY, leading=14,
            leftIndent=10, spaceAfter=8,
        ))

    # ── Section divider ────────────────────────────────────
    def _section_line(self):
        return HRFlowable(
            width="100%", thickness=1.5,
            color=BRAND, spaceBefore=4, spaceAfter=10,
        )

    # ── Main generate ──────────────────────────────────────
    def generate_pdf(self, report_data: dict, output_path: str):
        doc = SimpleDocTemplate(
            output_path, pagesize=letter,
            rightMargin=54, leftMargin=54,
            topMargin=54, bottomMargin=36,
        )

        story = []

        # Title page
        story.extend(self._create_title_page(report_data))
        story.append(PageBreak())

        # Executive summary
        story.extend(self._create_executive_summary(report_data))
        story.append(PageBreak())

        # Statistics / charts
        story.extend(self._create_statistics_section(report_data))
        story.append(PageBreak())

        # Critical issues
        critical = [i for i in report_data.get('issues', [])
                    if i.get('severity') == 'CRITICAL']
        if critical:
            story.extend(self._create_critical_issues_section(critical))
            story.append(PageBreak())

        # All issues by severity
        story.extend(self._create_all_issues_section(report_data))
        story.append(PageBreak())

        # Suggestions (LLM)
        suggestions = report_data.get('suggestions', [])
        if suggestions:
            story.extend(self._create_suggestions_section(suggestions))
            story.append(PageBreak())

        # Recommendations
        story.extend(self._create_recommendations_section(report_data))

        # Footer callback
        def _footer(canvas, doc):
            canvas.saveState()
            canvas.setFont('Helvetica', 7)
            canvas.setFillColor(TEXT_SECONDARY)
            canvas.drawString(54, 22, f"CodeGuardian Report  |  Generated {datetime.now().strftime('%Y-%m-%d %H:%M')}")
            canvas.drawRightString(letter[0] - 54, 22, f"Page {doc.page}")
            # thin top‑line
            canvas.setStrokeColor(DIVIDER)
            canvas.setLineWidth(0.5)
            canvas.line(54, 30, letter[0] - 54, 30)
            canvas.restoreState()

        doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
        return output_path

    # ═══════════════════════════════════════════════════════
    #  TITLE PAGE
    # ═══════════════════════════════════════════════════════
    def _create_title_page(self, report_data: dict) -> List:
        elements = []
        metadata = report_data.get('metadata', {})
        repo_name = metadata.get('repository', 'Unknown Repository')
        analysis_date = metadata.get('analysis_date', datetime.now().isoformat())
        try:
            date_obj = datetime.fromisoformat(analysis_date.replace('Z', '+00:00'))
            formatted_date = date_obj.strftime('%B %d, %Y at %H:%M')
        except Exception:
            formatted_date = analysis_date
        version = metadata.get('codeguardian_version', '1.0.0')

        # Dark hero banner as table
        banner_data = [[
            Paragraph(
                "CODEGUARDIAN<br/>"
                "<font size='14'>Security &amp; Quality Analysis Report</font>",
                self.styles['CoverTitle']
            )
        ]]
        banner = Table(banner_data, colWidths=[6.8 * inch], rowHeights=[2.2 * inch])
        banner.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), BG_DARK),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('LEFTPADDING', (0, 0), (-1, -1), 20),
            ('RIGHTPADDING', (0, 0), (-1, -1), 20),
            ('TOPPADDING', (0, 0), (-1, -1), 30),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 20),
            ('ROUNDEDCORNERS', [12, 12, 12, 12]),
        ]))
        elements.append(banner)
        elements.append(Spacer(1, 0.6 * inch))

        # Info card
        info_rows = [
            ['Repository', repo_name],
            ['Analysis Date', formatted_date],
            ['Engine Version', f'CodeGuardian v{version}'],
        ]
        stats = report_data.get('statistics', {})
        total = stats.get('total_issues', 0)
        info_rows.append(['Total Issues Found', str(total)])

        t = Table(info_rows, colWidths=[2 * inch, 4.8 * inch])
        t.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('TEXTCOLOR', (0, 0), (0, -1), BRAND_DARK),
            ('TEXTCOLOR', (1, 0), (1, -1), TEXT_PRIMARY),
            ('BACKGROUND', (0, 0), (-1, -1), BG_CARD),
            ('GRID', (0, 0), (-1, -1), 0.5, DIVIDER),
            ('TOPPADDING', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
            ('LEFTPADDING', (0, 0), (-1, -1), 14),
            ('ROUNDEDCORNERS', [8, 8, 8, 8]),
        ]))
        elements.append(t)
        return elements

    # ═══════════════════════════════════════════════════════
    #  EXECUTIVE SUMMARY
    # ═══════════════════════════════════════════════════════
    def _create_executive_summary(self, report_data: dict) -> List:
        elements = []
        elements.append(Paragraph("Executive Summary", self.styles['SectionHeader']))
        elements.append(self._section_line())

        stats = report_data.get('statistics', {})
        total = stats.get('total_issues', 0)
        critical = stats.get('severity_critical', 0)
        high = stats.get('severity_high', 0)
        medium = stats.get('severity_medium', 0)
        low = stats.get('severity_low', 0)

        summary = (
            f"CodeGuardian identified <b>{total} issues</b> across the codebase. "
            f'<font color="#DC3545"><b>{critical} CRITICAL</b></font> and '
            f'<font color="#FD7E14"><b>{high} HIGH</b></font> severity issues '
            f"require prompt attention."
        )
        elements.append(Paragraph(summary, self.styles['BodyText2']))
        elements.append(Spacer(1, 0.25 * inch))

        # Severity summary table with colored rows
        header = ['Severity', 'Count', 'Action Required']
        rows_data = [
            ('CRITICAL', str(critical), 'Immediate action required'),
            ('HIGH', str(high), 'Address within 24-48 hours'),
            ('MEDIUM', str(medium), 'Plan for next sprint'),
            ('LOW', str(low), 'Address when convenient'),
        ]
        table_data = [header] + [[s, c, a] for s, c, a in rows_data]

        t = Table(table_data, colWidths=[1.8 * inch, 1.2 * inch, 3.8 * inch])
        style_cmds = [
            # Header
            ('BACKGROUND', (0, 0), (-1, 0), BRAND_DARK),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('TOPPADDING', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            # Global
            ('ALIGN', (1, 0), (1, -1), 'CENTER'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
            ('TOPPADDING', (0, 1), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
            ('LEFTPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 0.5, DIVIDER),
            ('ROUNDEDCORNERS', [6, 6, 6, 6]),
        ]
        # Row backgrounds by severity
        for i, (sev, _, _) in enumerate(rows_data, start=1):
            style_cmds.append(('BACKGROUND', (0, i), (-1, i), SEV_BG[sev]))
            style_cmds.append(('TEXTCOLOR', (0, i), (0, i), SEV_COLORS[sev]))

        t.setStyle(TableStyle(style_cmds))
        elements.append(t)
        return elements

    # ═══════════════════════════════════════════════════════
    #  STATISTICS / CHARTS
    # ═══════════════════════════════════════════════════════
    def _create_statistics_section(self, report_data: dict) -> List:
        elements = []
        elements.append(Paragraph("Analysis Statistics", self.styles['SectionHeader']))
        elements.append(self._section_line())

        stats = report_data.get('statistics', {})
        severity_data = {
            'CRITICAL': stats.get('severity_critical', 0),
            'HIGH': stats.get('severity_high', 0),
            'MEDIUM': stats.get('severity_medium', 0),
            'LOW': stats.get('severity_low', 0),
        }

        if sum(severity_data.values()) > 0:
            elements.append(Paragraph("Severity Distribution", self.styles['SubHeader']))
            elements.append(self._create_pie_chart(severity_data))
            elements.append(Spacer(1, 0.3 * inch))

        category_data = {
            'Security': stats.get('category_security', 0),
            'Code Quality': stats.get('category_code_quality', 0),
            'Performance': stats.get('category_performance', 0),
            'Testing': stats.get('category_testing', 0),
        }
        if sum(category_data.values()) > 0:
            elements.append(Paragraph("Category Distribution", self.styles['SubHeader']))
            elements.append(self._create_bar_chart(category_data))

        return elements

    def _create_pie_chart(self, data: dict) -> Drawing:
        drawing = Drawing(470, 210)
        # background card
        drawing.add(Rect(0, 0, 470, 210, fillColor=BG_CARD,
                         strokeColor=DIVIDER, strokeWidth=0.5, rx=8, ry=8))

        filtered = {k: v for k, v in data.items() if v > 0}
        if not filtered:
            return drawing

        pie = Pie()
        pie.x = 60
        pie.y = 30
        pie.width = 150
        pie.height = 150
        pie.data = list(filtered.values())
        pie.labels = None  # legend handles labels
        pie.slices.strokeWidth = 1
        pie.slices.strokeColor = colors.white

        for i, label in enumerate(filtered.keys()):
            pie.slices[i].fillColor = SEV_COLORS.get(label, colors.grey)
            pie.slices[i].popout = 3

        drawing.add(pie)

        # Legend on the right
        legend = Legend()
        legend.x = 280
        legend.y = 160
        legend.alignment = 'right'
        legend.columnMaximum = 5
        legend.fontName = 'Helvetica'
        legend.fontSize = 9
        legend.boxAnchor = 'nw'
        legend.deltax = 10
        legend.deltay = 14
        legend.dx = 12
        legend.dy = 12
        legend.dxTextSpace = 6
        legend.colorNamePairs = [
            (SEV_COLORS.get(k, colors.grey), f'{k}  ({v})')
            for k, v in filtered.items()
        ]
        drawing.add(legend)
        return drawing

    def _create_bar_chart(self, data: dict) -> Drawing:
        drawing = Drawing(470, 220)
        drawing.add(Rect(0, 0, 470, 220, fillColor=BG_CARD,
                         strokeColor=DIVIDER, strokeWidth=0.5, rx=8, ry=8))

        filtered = {k: v for k, v in data.items() if v > 0}
        if not filtered:
            return drawing

        bc = VerticalBarChart()
        bc.x = 60
        bc.y = 40
        bc.height = 140
        bc.width = 350
        bc.data = [list(filtered.values())]
        bc.categoryAxis.categoryNames = list(filtered.keys())
        bc.categoryAxis.labels.fontName = 'Helvetica'
        bc.categoryAxis.labels.fontSize = 9
        bc.valueAxis.valueMin = 0
        bc.valueAxis.valueMax = max(filtered.values()) * 1.3 if filtered else 10
        bc.valueAxis.labels.fontName = 'Helvetica'
        bc.valueAxis.labels.fontSize = 8
        bc.barWidth = 28
        bc.groupSpacing = 12

        for i, label in enumerate(filtered.keys()):
            bc.bars[0].fillColor = CAT_COLORS.get(label, BRAND)
            if i < len(list(filtered.keys())):
                try:
                    bc.bars[(0, i)].fillColor = CAT_COLORS.get(label, BRAND)
                except Exception:
                    pass

        drawing.add(bc)
        return drawing

    # ═══════════════════════════════════════════════════════
    #  CRITICAL ISSUES
    # ═══════════════════════════════════════════════════════
    def _create_critical_issues_section(self, critical_issues: List[dict]) -> List:
        elements = []
        elements.append(Paragraph(
            f'<font color="#DC3545">[!]</font> Critical Issues ({len(critical_issues)})',
            self.styles['SectionHeader']
        ))
        elements.append(self._section_line())

        for idx, issue in enumerate(critical_issues[:20], 1):
            elements.append(KeepTogether(self._format_issue(issue, idx, 'CRITICAL')))
            elements.append(Spacer(1, 0.15 * inch))
        return elements

    # ═══════════════════════════════════════════════════════
    #  ALL ISSUES BY SEVERITY
    # ═══════════════════════════════════════════════════════
    def _create_all_issues_section(self, report_data: dict) -> List:
        elements = []
        elements.append(Paragraph("All Issues", self.styles['SectionHeader']))
        elements.append(self._section_line())

        issues = report_data.get('issues', [])
        by_severity = defaultdict(list)
        for issue in issues:
            by_severity[issue.get('severity', 'UNKNOWN')].append(issue)

        markers = {
            'CRITICAL': '[!]', 'HIGH': '[!!]', 'MEDIUM': '[~]', 'LOW': '[i]'
        }

        for sev in ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW']:
            sev_issues = by_severity.get(sev, [])
            if not sev_issues:
                continue

            color_hex = SEV_COLORS[sev].hexval()
            elements.append(Paragraph(
                f'<font color="{color_hex}">{markers[sev]}</font> '
                f'{sev} Issues ({len(sev_issues)})',
                self.styles['SubHeader'],
            ))
            elements.append(Spacer(1, 0.05 * inch))

            # Summary table for this severity
            table_rows = [['#', 'File', 'Line', 'Issue Type', 'Description']]
            for idx, issue in enumerate(sev_issues[:15], 1):
                fp = Path(issue.get('file_path', '')).name or issue.get('file', '')
                ln = str(issue.get('line_number', issue.get('line', '')))
                itype = issue.get('type', issue.get('title', 'Unknown'))[:30]
                desc = (issue.get('tool_message', issue.get('description', ''))[:60] or '')
                table_rows.append([str(idx), _esc(str(fp)), ln, _esc(itype), _esc(desc)])

            col_w = [0.4 * inch, 1.6 * inch, 0.6 * inch, 1.6 * inch, 2.6 * inch]
            t = Table(table_rows, colWidths=col_w, repeatRows=1)
            t.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), SEV_COLORS[sev]),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 9),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('ALIGN', (0, 0), (0, -1), 'CENTER'),
                ('ALIGN', (2, 0), (2, -1), 'CENTER'),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('LEFTPADDING', (0, 0), (-1, -1), 6),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1),
                 [colors.white, SEV_BG[sev]]),
                ('GRID', (0, 0), (-1, -1), 0.4, DIVIDER),
                ('ROUNDEDCORNERS', [4, 4, 4, 4]),
            ]))
            elements.append(t)

            if len(sev_issues) > 15:
                elements.append(Paragraph(
                    f'<i>... and {len(sev_issues) - 15} more {sev} issues</i>',
                    self.styles['BodyMuted'],
                ))
            elements.append(Spacer(1, 0.2 * inch))

            # Detailed view of top issues
            for idx, issue in enumerate(sev_issues[:8], 1):
                elements.append(KeepTogether(self._format_issue(issue, idx, sev)))
                elements.append(Spacer(1, 0.1 * inch))

            if sev in ('CRITICAL', 'HIGH') and len(sev_issues) > 8:
                elements.append(PageBreak())

        return elements

    # ═══════════════════════════════════════════════════════
    #  FORMAT SINGLE ISSUE  (colored card)
    # ═══════════════════════════════════════════════════════
    def _format_issue(self, issue: dict, number: int, severity: str = 'MEDIUM') -> List:
        """Format a single issue as a colored card"""
        elements = []

        sev_color = SEV_COLORS.get(severity, BRAND)
        sev_bg = SEV_BG.get(severity, BG_CARD)

        issue_type = issue.get('type', issue.get('title', 'Unknown'))
        file_path = Path(issue.get('file_path', issue.get('file', ''))).name
        line_number = issue.get('line_number', issue.get('line', 0))

        # Title row with severity badge
        color_hex = sev_color.hexval()
        title_text = (
            f'<font color="{color_hex}"><b>{number}.</b></font> '
            f'<b>{_esc(issue_type)}</b>'
            f'<font color="#6C757D"> &mdash; {_esc(file_path)}'
            f'{(":" + str(line_number)) if line_number else ""}</font>'
        )
        elements.append(Paragraph(title_text, self.styles['IssueTitle']))

        # Description
        tool_msg = issue.get('tool_message', issue.get('description', 'No description'))
        elements.append(Paragraph(_esc(tool_msg), self.styles['BodyText2']))

        # Code snippet
        code = issue.get('code_snippet', '')
        if code:
            elements.append(Paragraph(
                '<font color="#6C757D"><b>Code:</b></font>', self.styles['BodyMuted']
            ))
            elements.append(Paragraph(_esc(code), self.styles['CodeBlock']))

        # Explanation (LLM)
        explanation = issue.get('explanation', '')
        if explanation:
            elements.append(Paragraph(
                f'<b>Explanation:</b> {_esc(explanation)}',
                self.styles['ExplanationText'],
            ))

        # Fix suggestion
        fix = issue.get('fix_suggestion', issue.get('recommendation', ''))
        if fix:
            elements.append(Paragraph(
                f'<b>Fix:</b> {_esc(fix)}',
                self.styles['SuggestionText'],
            ))

        # Wrap in a table to give colored left‑border
        inner = []
        for el in elements:
            inner.append([el])
        card_table = Table(inner, colWidths=[6.5 * inch])
        card_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), sev_bg),
            ('LEFTPADDING', (0, 0), (-1, -1), 14),
            ('RIGHTPADDING', (0, 0), (-1, -1), 10),
            ('TOPPADDING', (0, 0), (0, 0), 8),
            ('BOTTOMPADDING', (0, -1), (-1, -1), 8),
            ('LINEBEFOREEEE', (0, 0), (0, -1), 4, sev_color),
            ('ROUNDEDCORNERS', [0, 6, 6, 0]),
        ]))
        # Fallback: use BOX + left border via manual line
        card_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), sev_bg),
            ('LEFTPADDING', (0, 0), (-1, -1), 14),
            ('RIGHTPADDING', (0, 0), (-1, -1), 10),
            ('TOPPADDING', (0, 0), (0, 0), 8),
            ('BOTTOMPADDING', (0, -1), (-1, -1), 8),
            ('LINEBEFORE', (0, 0), (0, -1), 4, sev_color),
            ('BOX', (0, 0), (-1, -1), 0.5, DIVIDER),
        ]))

        return [card_table]

    # ═══════════════════════════════════════════════════════
    #  SUGGESTIONS SECTION  (LLM-generated)
    # ═══════════════════════════════════════════════════════
    def _create_suggestions_section(self, suggestions: list) -> List:
        elements = []
        elements.append(Paragraph(
            '<font color="#28A745">[*]</font> AI-Powered Suggestions',
            self.styles['SectionHeader'],
        ))
        elements.append(self._section_line())
        elements.append(Paragraph(
            "The following suggestions were generated by CodeGuardian's AI engine "
            "to help improve code quality and security.",
            self.styles['BodyMuted'],
        ))
        elements.append(Spacer(1, 0.15 * inch))

        for idx, sug in enumerate(suggestions[:30], 1):
            sug_elements = []

            # Handle both string and dict suggestions
            if isinstance(sug, str):
                sug_text = sug
                sug_elements.append(Paragraph(
                    f'<b>{idx}.</b> {_esc(sug_text)}',
                    self.styles['BodyText2'],
                ))
            elif isinstance(sug, dict):
                title = sug.get('title', sug.get('type', f'Suggestion {idx}'))
                desc = sug.get('description', sug.get('message', ''))
                fix = sug.get('fix', sug.get('suggestion', sug.get('fix_suggestion', '')))
                severity = sug.get('severity', 'MEDIUM')

                sev_color = SEV_COLORS.get(severity, BRAND)
                color_hex = sev_color.hexval()

                sug_elements.append(Paragraph(
                    f'<font color="{color_hex}"><b>{idx}.</b></font> '
                    f'<b>{_esc(title)}</b>',
                    self.styles['IssueTitle'],
                ))
                if desc:
                    sug_elements.append(Paragraph(_esc(desc), self.styles['BodyText2']))
                if fix:
                    sug_elements.append(Paragraph(
                        f'<b>Suggested Fix:</b> {_esc(fix)}',
                        self.styles['SuggestionText'],
                    ))
            else:
                sug_elements.append(Paragraph(
                    f'<b>{idx}.</b> {_esc(str(sug))}',
                    self.styles['BodyText2'],
                ))

            # Card wrapper
            inner = [[el] for el in sug_elements]
            card = Table(inner, colWidths=[6.5 * inch])
            card.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F0FFF0')),
                ('LEFTPADDING', (0, 0), (-1, -1), 14),
                ('RIGHTPADDING', (0, 0), (-1, -1), 10),
                ('TOPPADDING', (0, 0), (0, 0), 6),
                ('BOTTOMPADDING', (0, -1), (-1, -1), 6),
                ('LINEBEFORE', (0, 0), (0, -1), 3, colors.HexColor('#28A745')),
                ('BOX', (0, 0), (-1, -1), 0.5, DIVIDER),
            ]))
            elements.append(KeepTogether([card]))
            elements.append(Spacer(1, 0.08 * inch))

        return elements

    # ═══════════════════════════════════════════════════════
    #  RECOMMENDATIONS
    # ═══════════════════════════════════════════════════════
    def _create_recommendations_section(self, report_data: dict) -> List:
        elements = []
        elements.append(Paragraph("Recommendations", self.styles['SectionHeader']))
        elements.append(self._section_line())

        stats = report_data.get('statistics', {})
        critical = stats.get('severity_critical', 0)
        high = stats.get('severity_high', 0)
        security = stats.get('category_security', 0)

        recs = []
        if critical > 0:
            recs.append((
                f'Address {critical} CRITICAL issues immediately',
                'Critical vulnerabilities pose immediate security risk. '
                'Fix before deploying to production.',
                '#DC3545',
            ))
        if high > 0:
            recs.append((
                f'Prioritize {high} HIGH severity issues',
                'High severity issues should be resolved within 24-48 hours '
                'to maintain code security and quality.',
                '#FD7E14',
            ))
        if security > 0:
            recs.append((
                f'Security review ({security} issues)',
                'Conduct a comprehensive security audit. Implement input validation, '
                'secure authentication, and data encryption.',
                '#DC3545',
            ))
        recs.append((
            'Implement continuous monitoring',
            'Integrate CodeGuardian into your CI/CD pipeline to catch issues early.',
            '#0A84FF',
        ))
        recs.append((
            'Developer training',
            'Provide security and code quality training to prevent recurrence.',
            '#0A84FF',
        ))

        for idx, (title, desc, color_hex) in enumerate(recs, 1):
            inner = [[Paragraph(
                f'<font color="{color_hex}"><b>{idx}.</b></font> '
                f'<b>{_esc(title)}</b><br/>'
                f'<font color="#6C757D">{_esc(desc)}</font>',
                self.styles['RecBox'],
            )]]
            card = Table(inner, colWidths=[6.5 * inch])
            card.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), BG_CARD),
                ('LEFTPADDING', (0, 0), (-1, -1), 14),
                ('RIGHTPADDING', (0, 0), (-1, -1), 10),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('LINEBEFORE', (0, 0), (0, -1), 3, colors.HexColor(color_hex)),
                ('BOX', (0, 0), (-1, -1), 0.5, DIVIDER),
            ]))
            elements.append(card)
            elements.append(Spacer(1, 0.08 * inch))

        return elements


def generate_pdf_report(report_data: dict, output_path: str) -> str:
    """
    Convenience function to generate PDF report

    Args:
        report_data: Dictionary with analysis results
        output_path: Path to save PDF file

    Returns:
        Path to generated PDF file
    """
    generator = PDFReportGenerator()
    return generator.generate_pdf(report_data, output_path)
