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
    Spacer, PageBreak, KeepTogether, HRFlowable, Image
)
from pathlib import Path as _Path
from reportlab.graphics.shapes import Drawing, Rect, String, Line
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.charts.legends import Legend
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any
from collections import defaultdict
import re as _re
from utils.text_utils import strip_markdown as _strip_markdown, normalize_unicode as _normalize_unicode

# ── Brand palette ──────────────────────────────────────────────
BRAND = colors.HexColor('#0A84FF')       # Primary blue
BRAND_DARK = colors.HexColor('#003D99')  # Deep navy for headers
BG_DARK = colors.HexColor('#1C1C1E')
BG_CARD = colors.HexColor('#F4F6FB')     # Slightly cool white
BG_LIGHT = colors.HexColor('#FFFFFF')
TEXT_PRIMARY = colors.HexColor('#111827')
TEXT_SECONDARY = colors.HexColor('#6B7280')
DIVIDER = colors.HexColor('#D1D5DB')
ACCENT_BLUE = colors.HexColor('#1D4ED8')

SEV_COLORS = {
    'CRITICAL': colors.HexColor('#B91C1C'),  # deeper red
    'HIGH':     colors.HexColor('#C2410C'),  # deeper orange
    'MEDIUM':   colors.HexColor('#92400E'),  # amber-brown
    'LOW':      colors.HexColor('#166534'),  # deep green
}
SEV_BG = {
    'CRITICAL': colors.HexColor('#FEE2E2'),  # red-50
    'HIGH':     colors.HexColor('#FFEDD5'),  # orange-50
    'MEDIUM':   colors.HexColor('#FEF3C7'),  # amber-50
    'LOW':      colors.HexColor('#DCFCE7'),  # green-50
}
SEV_ACCENT = {
    'CRITICAL': colors.HexColor('#EF4444'),
    'HIGH':     colors.HexColor('#F97316'),
    'MEDIUM':   colors.HexColor('#F59E0B'),
    'LOW':      colors.HexColor('#22C55E'),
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
    """Normalize Unicode then HTML-escape text for ReportLab Paragraph."""
    if not text:
        return ''
    s = _normalize_unicode(str(text))
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def _format_llm_text(text: str) -> str:
    """
    Convert LLM-style numbered list text (e.g. '1. A 2. B 3. C') into
    multi-line ReportLab Paragraph markup using <br/> tags.
    Also converts bullet-point text starting with '• ' or '- '.
    Strips markdown bold/italic markers before escaping.
    """
    if not text:
        return ''
    text = _strip_markdown(text)
    escaped = _esc(text)
    # Insert line break before numbered items (except the very first)
    formatted = _re.sub(r'\s+(\d+\.\s)', r'<br/>\1', escaped)
    # Insert line break before bullet points
    formatted = _re.sub(r'\s+([-•]\s)', r'<br/>\1', formatted)
    return formatted.strip()


class PDFReportGenerator:
    """Generate professional PDF reports with charts and recommendations"""

    # Resolve logo relative to this file's location (project root/logo.png)
    _LOGO_PATH = str(_Path(__file__).resolve().parent.parent / 'logo.png')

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
            fontSize=17, fontName='Helvetica-Bold',
            textColor=ACCENT_BLUE, spaceBefore=18, spaceAfter=10,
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
            textColor=TEXT_PRIMARY, leading=15,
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
            textColor=colors.HexColor('#1E293B'),
            backColor=colors.HexColor('#E2E8F0'),
            leftIndent=12, rightIndent=12,
            spaceBefore=4, spaceAfter=4,
            leading=13, borderPadding=6,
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
        self.styles.add(ParagraphStyle(
            name='TableCell',
            fontSize=8, fontName='Helvetica',
            textColor=TEXT_PRIMARY, leading=11,
            spaceAfter=0,
        ))
        self.styles.add(ParagraphStyle(
            name='TableCellMono',
            fontSize=7.5, fontName='Courier',
            textColor=TEXT_SECONDARY, leading=10,
            spaceAfter=0,
        ))
        self.styles.add(ParagraphStyle(
            name='CodeChangeBlock',
            fontSize=8, fontName='Courier',
            textColor=colors.HexColor('#0F2942'),
            backColor=colors.HexColor('#EBF4FF'),
            leftIndent=12, rightIndent=12,
            spaceBefore=3, spaceAfter=4,
            leading=12, borderPadding=6,
        ))

    # ── Section divider ────────────────────────────────────
    def _section_line(self):
        return HRFlowable(
            width="100%", thickness=2,
            color=ACCENT_BLUE, spaceBefore=4, spaceAfter=10,
        )

    def _section_badge(self, label: str, count: int, color_hex: str) -> Table:
        """Colored badge row showing section label + count."""
        badge = Table(
            [[Paragraph(
                f'<font color="white"><b>{label}</b></font>'
                f'<font color="#CCCCCC">  ·  {count} issues</font>',
                ParagraphStyle('badge', fontSize=11, fontName='Helvetica-Bold',
                               textColor=colors.white, leading=14),
            )]],
            colWidths=[6.8 * inch],
        )
        badge.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor(color_hex)),
            ('LEFTPADDING', (0, 0), (-1, -1), 14),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('ROUNDEDCORNERS', [6, 6, 6, 6]),
        ]))
        return badge

    def _truncate(self, text: str, limit: int = 160) -> str:
        """Trim to limit chars; prefer breaking at a sentence boundary when possible."""
        if not text:
            return ''
        s = ' '.join(str(text).split())
        if len(s) <= limit:
            return s
        # Try to break at the last sentence end before the limit
        for sep in ('. ', '! ', '? '):
            pos = s.rfind(sep, 0, limit - 1)
            if pos != -1 and pos > limit // 2:
                return s[:pos + 1]
        return s[:limit - 1].rstrip() + '...'

    def _verification_label(self, issue: dict) -> str:
        status = issue.get('verification_status')
        if not status:
            return '—'

        label = str(status).replace('_', ' ').title()
        conf = issue.get('verification_confidence')
        if conf is None:
            return label

        try:
            conf_val = float(conf)
            pct = round(conf_val * 100) if conf_val <= 1 else round(conf_val)
            return f'{label} ({pct}%)'
        except (TypeError, ValueError):
            return label

    def _issue_ai_fix_suggestion(self, issue: dict) -> str:
        """Return per-issue AI fix text with a practical fallback for older reports."""
        explicit = (
            issue.get('ai_fix_suggestion')
            or issue.get('fix_suggestion')
            or issue.get('recommendation')
            or issue.get('suggestion')
        )
        if explicit:
            return str(explicit)

        issue_text = f"{issue.get('type', '')} {issue.get('title', '')} {issue.get('tool_message', '')}".lower()
        category = str(issue.get('category', '')).lower()

        if 'xss' in issue_text or 'innerhtml' in issue_text:
            return 'Replace unsafe HTML injection with textContent or sanitize user input before rendering.'
        if 'sql' in issue_text and 'inject' in issue_text:
            return 'Use prepared statements and strict input validation before database operations.'
        if 'command' in issue_text and 'inject' in issue_text:
            return 'Avoid shell command concatenation. Use argument arrays and allowlisted values.'
        if 'buffer overflow' in issue_text:
            return 'Add bounds checks for all reads/writes and switch to bounded APIs.'
        if 'malloc' in issue_text and 'check' in issue_text:
            return 'Check allocation results for NULL before dereferencing and handle failures safely.'
        if 'missing tests' in issue_text or category == 'testing':
            return 'Add focused unit tests for this code path and include edge-case/error scenarios.'
        if category == 'performance':
            return 'Profile this path and reduce repeated work by caching, batching, and simplifying loops.'

        # Code quality — issue-type-specific fallbacks
        if category in ('code_quality', 'quality'):
            if 'console' in issue_text or 'debug' in issue_text or 'log statement' in issue_text:
                return 'Remove console.log/debug statements before production. Use a structured logging library with configurable log levels instead.'
            if 'loose equality' in issue_text or '==' in issue_text:
                return 'Replace == with === (strict equality) to avoid unintended type coercion and subtle comparison bugs.'
            if 'magic number' in issue_text or 'magic_number' in issue_text:
                return 'Extract magic numbers into named constants or enums with descriptive names to improve readability and maintainability.'
            if 'no_var' in issue_text or 'var declaration' in issue_text:
                return 'Replace var with const or let to ensure block-scoping, prevent hoisting bugs, and enforce immutability where applicable.'
            if 'unused' in issue_text:
                return 'Remove unused variables, imports, and parameters to reduce dead code. Enable lint rules (no-unused-vars) to catch these automatically.'
            if 'complex' in issue_text or 'complexity' in issue_text or 'long function' in issue_text:
                return 'Break this function into smaller, single-purpose helpers. Aim for functions under 20 lines with one clear responsibility.'
            if 'duplicate' in issue_text or 'duplication' in issue_text:
                return 'Extract duplicated logic into a shared utility function. Apply the DRY principle to eliminate maintenance burden.'
            if 'error handling' in issue_text or 'missing_error' in issue_text:
                return 'Add explicit error handling with try/catch. Log errors with context and fail gracefully with a meaningful response.'
            if 'null' in issue_text or 'undefined' in issue_text:
                return 'Add null/undefined guards before accessing properties. Use optional chaining (?.) and nullish coalescing (??) where appropriate.'
            if 'async' in issue_text or 'promise' in issue_text:
                return 'Ensure all async operations are awaited and wrapped in error handling. Avoid unhandled promise rejections.'
            if 'hardcoded' in issue_text or 'credential' in issue_text or 'secret' in issue_text:
                return 'Move hardcoded values to environment variables or a config file. Never commit credentials or secrets to source control.'
            if 'deprecated' in issue_text:
                return 'Replace the deprecated API with the recommended modern alternative. Check the library migration guide for the correct replacement.'
            if 'import' in issue_text or 'dependency' in issue_text:
                return 'Remove unused imports and avoid wildcard imports. Ensure all dependencies are explicitly declared.'
            return 'Extract shared logic into helper functions, add meaningful names, and enforce lint rules to prevent this pattern recurring.'

        return 'Apply input validation and defensive checks, then add a regression test for this issue pattern.'

    def _issue_ai_code_change(self, issue: dict) -> str:
        """
        Return the concrete code-level change snippet for an issue.
        Prefers the pre-computed ai_code_change field from the report; falls back to
        pattern-based snippet generation so older reports without the field still get output.
        """
        explicit = issue.get('ai_code_change', '')
        if explicit:
            return str(explicit)

        issue_text = f"{issue.get('type', '')} {issue.get('title', '')} {issue.get('tool_message', '')}".lower()
        category = str(issue.get('category', '')).lower()

        if 'xss' in issue_text or 'innerhtml' in issue_text:
            return (
                "// Before:\nelement.innerHTML = userInput;\n"
                "// After:\nelement.textContent = userInput;\n"
                "// Or: element.innerHTML = DOMPurify.sanitize(userInput);"
            )
        if 'sql' in issue_text and 'inject' in issue_text:
            return (
                "# Before:\ncursor.execute(f\"SELECT * FROM t WHERE id={uid}\")\n"
                "# After:\ncursor.execute(\"SELECT * FROM t WHERE id = %s\", (uid,))"
            )
        if 'command' in issue_text and 'inject' in issue_text:
            return (
                "# Before:\nsubprocess.run(f\"ls {path}\", shell=True)\n"
                "# After:\nsubprocess.run([\"ls\", path], shell=False)"
            )
        if 'buffer overflow' in issue_text:
            return (
                "// Before: strcpy(buf, input);\n"
                "// After:\nstrncpy(buf, input, sizeof(buf) - 1);\nbuf[sizeof(buf) - 1] = '\\0';"
            )
        if 'malloc' in issue_text and 'check' in issue_text:
            return (
                "// Before: int *p = malloc(n*sizeof(int)); p[0]=val;\n"
                "// After:\nint *p = malloc(n * sizeof(int));\nif (!p) { return -1; }\np[0] = val;"
            )
        if 'missing tests' in issue_text or category == 'testing':
            return (
                "def test_<function_name>():\n"
                "    result = <function_under_test>(valid_input)\n"
                "    assert result == expected_value\n"
                "    with pytest.raises(ValueError):\n"
                "        <function_under_test>(invalid_input)"
            )
        if category == 'performance':
            return (
                "# Before: for item in items: process(item, expensive_fn())\n"
                "# After:\ncached = expensive_fn()\nfor item in items:\n    process(item, cached)"
            )
        if category in ('code_quality', 'quality'):
            if 'console' in issue_text or 'debug' in issue_text or 'log statement' in issue_text:
                return (
                    "// Before:\nconsole.log('debug:', data);\n"
                    "// After:\nimport logger from './logger';\nlogger.debug('debug:', data);"
                )
            if 'loose equality' in issue_text or '==' in issue_text:
                return (
                    "// Before:\nif (value == null) { ... }\n"
                    "// After (strict equality):\nif (value === null || value === undefined) { ... }"
                )
            if 'magic number' in issue_text:
                return (
                    "// Before:\nif (retries > 3) { ... }\n"
                    "// After:\nconst MAX_RETRIES = 3;\nif (retries > MAX_RETRIES) { ... }"
                )
            if 'no_var' in issue_text or 'var declaration' in issue_text:
                return (
                    "// Before:\nvar count = 0;\n"
                    "// After:\nlet count = 0;  // or const if never reassigned"
                )
            if 'unused' in issue_text:
                return (
                    "// Before:\nfunction process(data, _unused) { return data; }\n"
                    "// After:\nfunction process(data) { return data; }"
                )
            if 'error handling' in issue_text or 'missing_error' in issue_text:
                return (
                    "// Before:\nasync function load() { return await api.get('/data'); }\n"
                    "// After:\nasync function load() {\n    try { return await api.get('/data'); }\n    catch (err) { logger.error(err); throw err; }\n}"
                )
            return (
                "# Before:\ndef process(data): ...40+ lines...\n"
                "# After:\ndef _validate(data): ...\ndef _transform(data): ...\ndef process(data):\n    _validate(data)\n    return _transform(data)"
            )
        return (
            "# Validate inputs at the entry point:\ndef handle(raw_input):\n"
            "    if not isinstance(raw_input, str) or not raw_input.strip():\n"
            "        raise ValueError(\"Invalid input\")\n"
            "    # proceed with validated input"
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

        # Issues by Agent
        agent_section = self._create_agent_breakdown_section(report_data)
        if agent_section:
            story.extend(agent_section)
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

        # Logo above the banner (centered, max height 0.9 inch)
        import os as _os
        if _os.path.isfile(self._LOGO_PATH):
            try:
                logo = Image(self._LOGO_PATH)
                max_h = 0.9 * inch
                scale = min(1.0, max_h / logo.drawHeight) if logo.drawHeight else 1.0
                logo.drawWidth = logo.drawWidth * scale
                logo.drawHeight = logo.drawHeight * scale
                logo.hAlign = 'CENTER'
                elements.append(logo)
                elements.append(Spacer(1, 0.2 * inch))
            except Exception:
                pass  # silently skip if logo can't be loaded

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
            ('BACKGROUND', (0, 0), (-1, 0), ACCENT_BLUE),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('TOPPADDING', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 11),
            # Global
            ('ALIGN', (1, 0), (1, -1), 'CENTER'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
            ('TOPPADDING', (0, 1), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 9),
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

        # AI review summary (from ReviewAgent, stored under report_data["review"])
        review = report_data.get('review') or {}
        risk_summary = _strip_markdown(str(review.get('risk_summary') or '').strip())
        if risk_summary:
            max_len = 280
            truncated = risk_summary if len(risk_summary) <= max_len else risk_summary[:max_len - 1] + '…'
            elements.append(Spacer(1, 0.15 * inch))
            elements.append(Paragraph('AI Review Summary', self.styles['SubHeader']))
            elements.append(Paragraph(_esc(truncated), self.styles['BodyText2']))

        verification = (report_data.get('summary', {}) or {}).get('verification') or {}
        if verification:
            elements.append(Spacer(1, 0.18 * inch))
            elements.append(Paragraph('Verification Breakdown', self.styles['SubHeader']))

            ver_rows = [
                ['Status', 'Count', 'Meaning'],
                ['Confirmed', str(verification.get('confirmed', 0)), 'High confidence true positives'],
                ['Likely', str(verification.get('likely', 0)), 'Likely real issues, should be reviewed soon'],
                ['Uncertain', str(verification.get('uncertain', 0)), 'Needs manual validation'],
                ['False Positive', str(verification.get('false_positive', 0)), 'Likely not actionable'],
            ]

            ver_table = Table(ver_rows, colWidths=[1.6 * inch, 0.9 * inch, 4.3 * inch])
            ver_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0E7490')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('ALIGN', (1, 0), (1, -1), 'CENTER'),
                ('TOPPADDING', (0, 0), (-1, 0), 8),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [BG_LIGHT, BG_CARD]),
                ('GRID', (0, 0), (-1, -1), 0.5, DIVIDER),
                ('LEFTPADDING', (0, 0), (-1, -1), 10),
                ('TOPPADDING', (0, 1), (-1, -1), 7),
                ('BOTTOMPADDING', (0, 1), (-1, -1), 7),
            ]))
            elements.append(ver_table)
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
    #  ISSUES BY AGENT
    # ═══════════════════════════════════════════════════════
    AGENT_META = [
        ('security',    'Security Agent',    '#DC3545', '#FEE2E2'),
        ('quality',     'Quality Agent',     '#0A84FF', '#EFF6FF'),
        ('performance', 'Performance Agent', '#8B5CF6', '#F5F3FF'),
        ('coverage',    'Coverage Agent',    '#28A745', '#DCFCE7'),
    ]

    def _normalize_agent(self, issue: dict) -> str:
        """Return lowercase agent key from issue agent/agent_name field."""
        a = (issue.get('agent') or issue.get('agent_name') or '').lower()
        for key in ('security', 'quality', 'performance', 'coverage'):
            if key in a:
                return key
        return 'other'

    def _create_agent_breakdown_section(self, report_data: dict) -> List:
        """Group issues by the agent that found them, one coloured section per agent."""
        issues = report_data.get('issues', [])
        if not issues:
            return []

        by_agent: Dict[str, list] = defaultdict(list)
        for issue in issues:
            by_agent[self._normalize_agent(issue)].append(issue)

        # Only include agents that have issues
        agents_present = [(key, label, fg, bg)
                          for key, label, fg, bg in self.AGENT_META
                          if by_agent.get(key)]
        if not agents_present:
            return []

        elements: List = []
        elements.append(Paragraph("Issues by Agent", self.styles['SectionHeader']))
        elements.append(self._section_line())
        elements.append(Paragraph(
            "Issues grouped by the specialist agent that detected them.",
            self.styles['BodyMuted']
        ))
        elements.append(Spacer(1, 0.15 * inch))

        hdr_style = ParagraphStyle(
            'AgentTblHdr', fontSize=9, fontName='Helvetica-Bold',
            textColor=colors.white, leading=12,
        )
        cell_style = self.styles['TableCell']

        for key, label, fg_hex, bg_hex in agents_present:
            agent_issues = by_agent[key]
            fg = colors.HexColor(fg_hex)
            bg = colors.HexColor(bg_hex)

            # Coloured section badge
            elements.append(KeepTogether([
                self._section_badge(label, len(agent_issues), fg_hex),
                Spacer(1, 0.06 * inch),
            ]))

            # Summary table
            table_rows = [[
                Paragraph('#', hdr_style),
                Paragraph('Severity', hdr_style),
                Paragraph('File', hdr_style),
                Paragraph('Line', hdr_style),
                Paragraph('Issue', hdr_style),
                Paragraph('Verification', hdr_style),
                Paragraph('AI Fix Suggestion', hdr_style),
            ]]

            SEV_HEX = {
                'CRITICAL': '#B91C1C',
                'HIGH':     '#C2410C',
                'MEDIUM':   '#92400E',
                'LOW':      '#166534',
            }

            for idx, issue in enumerate(agent_issues[:25], 1):
                sev   = issue.get('severity', '')
                fp    = Path(issue.get('file_path', '')).name or issue.get('file', '') or '—'
                ln    = str(issue.get('line_number', issue.get('line', '')) or '—')
                title = (issue.get('title') or issue.get('type') or 'Unknown')[:50]
                ver   = self._verification_label(issue)
                fix   = self._issue_ai_fix_suggestion(issue)
                sev_hex = SEV_HEX.get(sev, '#6B7280')

                table_rows.append([
                    Paragraph(str(idx), cell_style),
                    Paragraph(
                        f'<font color="{sev_hex}"><b>{_esc(sev)}</b></font>',
                        ParagraphStyle('SevCell', fontSize=8, fontName='Helvetica-Bold', leading=11)
                    ),
                    Paragraph(_esc(str(fp)), self.styles['TableCellMono']),
                    Paragraph(ln, cell_style),
                    Paragraph(_esc(title), cell_style),
                    Paragraph(_esc(ver), cell_style),
                    Paragraph(_format_llm_text(fix), cell_style),
                ])

            t = Table(
                table_rows,
                colWidths=[0.3*inch, 0.8*inch, 1.2*inch, 0.4*inch, 1.45*inch, 0.9*inch, 1.75*inch],
            )
            style_cmds = [
                ('BACKGROUND',    (0, 0), (-1, 0),  fg),
                ('TEXTCOLOR',     (0, 0), (-1, 0),  colors.white),
                ('FONTNAME',      (0, 0), (-1, 0),  'Helvetica-Bold'),
                ('FONTSIZE',      (0, 0), (-1, 0),  9),
                ('TOPPADDING',    (0, 0), (-1, 0),  8),
                ('BOTTOMPADDING', (0, 0), (-1, 0),  8),
                ('LEFTPADDING',   (0, 0), (-1, -1), 8),
                ('FONTSIZE',      (0, 1), (-1, -1), 8),
                ('TOPPADDING',    (0, 1), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
                ('GRID',          (0, 0), (-1, -1), 0.4, DIVIDER),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [bg, BG_LIGHT]),
                ('ROUNDEDCORNERS', [4, 4, 4, 4]),
            ]
            t.setStyle(TableStyle(style_cmds))
            elements.append(t)

            if len(agent_issues) > 25:
                elements.append(Paragraph(
                    f'… and {len(agent_issues) - 25} more {label} issues (see full issues section)',
                    self.styles['BodyMuted']
                ))

            elements.append(Spacer(1, 0.2 * inch))

        return elements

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

        hdr_style = ParagraphStyle(
            'CritHdr', fontSize=9, fontName='Helvetica-Bold',
            textColor=colors.white, leading=12,
        )
        table_rows = [[
            Paragraph('#', hdr_style),
            Paragraph('File', hdr_style),
            Paragraph('Line', hdr_style),
            Paragraph('Issue', hdr_style),
            Paragraph('Description', hdr_style),
            Paragraph('Verification', hdr_style),
            Paragraph('AI Fix', hdr_style),
        ]]
        for idx, issue in enumerate(critical_issues[:30], 1):
            fp  = Path(issue.get('file_path', '')).name or issue.get('file', '')
            ln  = str(issue.get('line_number', issue.get('line', '')) or '')
            itype = _esc((issue.get('type', issue.get('title', 'Unknown')))[:40])
            desc  = _esc(self._truncate(issue.get('tool_message', '') or '', 120))
            ver   = _esc(self._verification_label(issue))
            fix   = _format_llm_text(self._issue_ai_fix_suggestion(issue))
            table_rows.append([
                Paragraph(str(idx), self.styles['TableCell']),
                Paragraph(_esc(str(fp)), self.styles['TableCellMono']),
                Paragraph(ln, self.styles['TableCell']),
                Paragraph(itype, self.styles['TableCell']),
                Paragraph(desc, self.styles['TableCell']),
                Paragraph(ver, self.styles['TableCell']),
                Paragraph(fix, self.styles['TableCell']),
            ])

        col_w = [0.28*inch, 1.05*inch, 0.4*inch, 1.15*inch, 1.5*inch, 0.75*inch, 1.67*inch]
        t = Table(table_rows, colWidths=col_w, repeatRows=1)
        t.setStyle(TableStyle([
            ('BACKGROUND',    (0, 0), (-1, 0),  SEV_ACCENT['CRITICAL']),
            ('TEXTCOLOR',     (0, 0), (-1, 0),  colors.white),
            ('TOPPADDING',    (0, 0), (-1, 0),  8),
            ('BOTTOMPADDING', (0, 0), (-1, 0),  8),
            ('TOPPADDING',    (0, 1), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
            ('LEFTPADDING',   (0, 0), (-1, -1), 6),
            ('RIGHTPADDING',  (0, 0), (-1, -1), 6),
            ('VALIGN',        (0, 0), (-1, -1), 'TOP'),
            ('ALIGN',         (0, 0), (0, -1),  'CENTER'),
            ('ALIGN',         (2, 0), (2, -1),  'CENTER'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [BG_LIGHT, SEV_BG['CRITICAL']]),
            ('GRID',          (0, 0), (-1, -1), 0.5, DIVIDER),
        ]))
        elements.append(t)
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

        SEV_BADGE_COLORS = {
            'CRITICAL': '#B91C1C',
            'HIGH':     '#C2410C',
            'MEDIUM':   '#92400E',
            'LOW':      '#166534',
        }

        for sev in ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW']:
            sev_issues = by_severity.get(sev, [])
            if not sev_issues:
                continue

            elements.append(self._section_badge(
                f'{sev} Issues', len(sev_issues), SEV_BADGE_COLORS[sev]
            ))
            elements.append(Spacer(1, 0.08 * inch))

            # Summary table for this severity
            hdr_style = ParagraphStyle(
                'TblHdr', fontSize=9, fontName='Helvetica-Bold',
                textColor=colors.white, leading=12,
            )
            table_rows = [[
                Paragraph('#', hdr_style),
                Paragraph('File', hdr_style),
                Paragraph('Line', hdr_style),
                Paragraph('Issue Type', hdr_style),
                Paragraph('Description', hdr_style),
                Paragraph('Verification', hdr_style),
                Paragraph('AI Fix', hdr_style),
            ]]
            for idx, issue in enumerate(sev_issues[:20], 1):
                fp    = Path(issue.get('file_path', '')).name or issue.get('file', '')
                ln    = str(issue.get('line_number', issue.get('line', '')) or '')
                itype = issue.get('type', issue.get('title', 'Unknown'))[:40]
                # Use tool_message for Description — short, accurate, no LLM padding
                desc_raw = issue.get('tool_message', '') or issue.get('description', '') or ''
                ver   = self._verification_label(issue)
                fix   = self._issue_ai_fix_suggestion(issue)
                table_rows.append([
                    Paragraph(str(idx), self.styles['TableCell']),
                    Paragraph(_esc(str(fp)), self.styles['TableCellMono']),
                    Paragraph(ln, self.styles['TableCell']),
                    Paragraph(_esc(itype), self.styles['TableCell']),
                    Paragraph(_esc(self._truncate(desc_raw, 120)), self.styles['TableCell']),
                    Paragraph(_esc(ver), self.styles['TableCell']),
                    Paragraph(_format_llm_text(fix), self.styles['TableCell']),
                ])

            col_w = [0.28 * inch, 1.05 * inch, 0.4 * inch, 1.15 * inch, 1.5 * inch, 0.75 * inch, 1.67 * inch]
            t = Table(table_rows, colWidths=col_w, repeatRows=1)
            t.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), SEV_ACCENT.get(sev, BRAND)),
                ('TOPPADDING', (0, 0), (-1, 0), 8),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
                ('TOPPADDING', (0, 1), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
                ('LEFTPADDING', (0, 0), (-1, -1), 6),
                ('RIGHTPADDING', (0, 0), (-1, -1), 6),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('ALIGN', (0, 0), (0, -1), 'CENTER'),
                ('ALIGN', (2, 0), (2, -1), 'CENTER'),
                ('ALIGN', (5, 0), (5, -1), 'CENTER'),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1),
                 [BG_LIGHT, SEV_BG[sev]]),
                ('GRID', (0, 0), (-1, -1), 0.5, DIVIDER),
                ('ROUNDEDCORNERS', [4, 4, 4, 4]),
            ]))
            elements.append(t)

            if len(sev_issues) > 20:
                elements.append(Paragraph(
                    f'<i>... and {len(sev_issues) - 20} more {sev} issues</i>',
                    self.styles['BodyMuted'],
                ))
            elements.append(Spacer(1, 0.2 * inch))

        return elements

    # ═══════════════════════════════════════════════════════
    #  FORMAT SINGLE ISSUE  (colored card)
    # ═══════════════════════════════════════════════════════
    def _format_issue(self, issue: dict, number: int, severity: str = 'MEDIUM') -> List:
        """Format a single issue as a colored card"""
        elements = []

        sev_color = SEV_COLORS.get(severity, BRAND)
        sev_accent = SEV_ACCENT.get(severity, BRAND)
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

        # Description (prefer the UI description field which may include complexity notes)
        desc = issue.get('description') or issue.get('tool_message') or 'No description'
        elements.append(Paragraph(_format_llm_text(desc), self.styles['BodyText2']))

        # Code snippet
        code = issue.get('code_snippet', '')
        if code:
            elements.append(Paragraph(
                '<font color="#6C757D"><b>Code:</b></font>', self.styles['BodyMuted']
            ))
            elements.append(Paragraph(_esc(code), self.styles['CodeBlock']))

        # Explanation (LLM) — only if different from the description
        explanation = issue.get('explanation', '')
        if explanation and explanation != desc:
            elements.append(Paragraph(
                f'<b>Explanation:</b> {_format_llm_text(explanation)}',
                self.styles['ExplanationText'],
            ))

        # Verification details
        ver_label = self._verification_label(issue)
        if ver_label != '—':
            ver_reason = issue.get('verification_reason', '')
            ver_text = f'<b>Verification:</b> {_esc(ver_label)}'
            if ver_reason:
                ver_text += f' — {_format_llm_text(ver_reason)}'
            elements.append(Paragraph(ver_text, self.styles['BodyMuted']))

        # Fix suggestion (always include an AI fix recommendation)
        fix = self._issue_ai_fix_suggestion(issue)
        if fix:
            elements.append(Paragraph(
                f'<b>AI Fix Suggestion:</b> {_format_llm_text(fix)}',
                self.styles['SuggestionText'],
            ))

        # Concrete code change (monospace block)
        code_change = self._issue_ai_code_change(issue)
        if code_change:
            elements.append(Paragraph(
                '<font color="#1D4ED8"><b>AI Code Change:</b></font>',
                self.styles['BodyMuted'],
            ))
            # Render each line separately to preserve newlines in the code block
            for line in code_change.split('\n'):
                elements.append(Paragraph(
                    _esc(line) if line.strip() else '&#160;',
                    self.styles['CodeChangeBlock'],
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
            ('TOPPADDING', (0, 0), (0, 0), 10),
            ('BOTTOMPADDING', (0, -1), (-1, -1), 10),
            ('LINEBEFORE', (0, 0), (0, -1), 5, sev_accent),
            ('BOX', (0, 0), (-1, -1), 0.8, sev_accent),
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
