"""
PDF Report Generator for CodeGuardian
Creates detailed PDF reports with charts and recommendations
"""

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, 
    Spacer, PageBreak, Image, KeepTogether
)
from reportlab.graphics.shapes import Drawing
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics.charts.barcharts import VerticalBarChart
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any
from collections import defaultdict


class PDFReportGenerator:
    """Generate professional PDF reports with charts and recommendations"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._add_custom_styles()
    
    def _add_custom_styles(self):
        """Add custom paragraph styles"""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=30,
            alignment=1  # Center
        ))
        
        # Section header
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#34495e'),
            spaceAfter=12,
            spaceBefore=12,
            borderPadding=5
        ))
        
        # Issue title
        self.styles.add(ParagraphStyle(
            name='IssueTitle',
            parent=self.styles['Heading3'],
            fontSize=12,
            textColor=colors.HexColor('#e74c3c'),
            spaceAfter=6
        ))
        
        # Code snippet
        self.styles.add(ParagraphStyle(
            name='CodeSnippet',
            parent=self.styles['Code'],
            fontSize=9,
            fontName='Courier',
            textColor=colors.HexColor('#2c3e50'),
            backColor=colors.HexColor('#ecf0f1'),
            leftIndent=20,
            rightIndent=20,
            spaceBefore=6,
            spaceAfter=6
        ))
    
    def generate_pdf(self, report_data: dict, output_path: str):
        """
        Generate PDF report from analysis data
        
        Args:
            report_data: Dictionary with analysis results
            output_path: Path to save PDF file
        """
        doc = SimpleDocTemplate(
            output_path,
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=18
        )
        
        story = []
        
        # Title page
        story.extend(self._create_title_page(report_data))
        story.append(PageBreak())
        
        # Executive summary
        story.extend(self._create_executive_summary(report_data))
        story.append(PageBreak())
        
        # Statistics and charts
        story.extend(self._create_statistics_section(report_data))
        story.append(PageBreak())
        
        # Critical issues
        critical_issues = [i for i in report_data.get('issues', []) 
                          if i.get('severity') == 'CRITICAL']
        if critical_issues:
            story.extend(self._create_critical_issues_section(critical_issues))
            story.append(PageBreak())
        
        # All issues by severity
        story.extend(self._create_all_issues_section(report_data))
        story.append(PageBreak())
        
        # Recommendations
        story.extend(self._create_recommendations_section(report_data))
        
        # Build PDF
        doc.build(story)
        return output_path
    
    def _create_title_page(self, report_data: dict) -> List:
        """Create title page elements"""
        elements = []
        
        # Title
        title = Paragraph(
            "CodeGuardian<br/>Security & Quality Analysis Report",
            self.styles['CustomTitle']
        )
        elements.append(title)
        elements.append(Spacer(1, 0.5*inch))
        
        # Repository info
        metadata = report_data.get('metadata', {})
        repo_name = metadata.get('repository', 'Unknown Repository')
        
        info_style = self.styles['Normal']
        info_style.alignment = 1  # Center
        
        elements.append(Paragraph(f"<b>Repository:</b> {repo_name}", info_style))
        elements.append(Spacer(1, 0.2*inch))
        
        analysis_date = metadata.get('analysis_date', datetime.now().isoformat())
        try:
            date_obj = datetime.fromisoformat(analysis_date.replace('Z', '+00:00'))
            formatted_date = date_obj.strftime('%B %d, %Y at %H:%M:%S')
        except:
            formatted_date = analysis_date
        
        elements.append(Paragraph(f"<b>Analysis Date:</b> {formatted_date}", info_style))
        elements.append(Spacer(1, 0.2*inch))
        
        version = metadata.get('codeguardian_version', '1.0.0')
        elements.append(Paragraph(f"<b>CodeGuardian Version:</b> {version}", info_style))
        
        return elements
    
    def _create_executive_summary(self, report_data: dict) -> List:
        """Create executive summary section"""
        elements = []
        
        elements.append(Paragraph("Executive Summary", self.styles['SectionHeader']))
        elements.append(Spacer(1, 0.2*inch))
        
        stats = report_data.get('statistics', {})
        total = stats.get('total_issues', 0)
        critical = stats.get('severity_critical', 0)
        high = stats.get('severity_high', 0)
        medium = stats.get('severity_medium', 0)
        low = stats.get('severity_low', 0)
        
        # Summary text
        summary_text = f"""
        This report presents the results of an automated security and code quality analysis 
        performed by CodeGuardian. The analysis identified <b>{total} total issues</b> across 
        the codebase, including <b><font color="red">{critical} CRITICAL</font></b> and 
        <b><font color="orange">{high} HIGH</font></b> severity issues that require immediate attention.
        """
        
        elements.append(Paragraph(summary_text, self.styles['Normal']))
        elements.append(Spacer(1, 0.3*inch))
        
        # Key findings table
        key_findings = [
            ['Severity Level', 'Count', 'Priority'],
            ['CRITICAL', str(critical), 'Immediate Action Required'],
            ['HIGH', str(high), 'Address Within 24-48 Hours'],
            ['MEDIUM', str(medium), 'Address Within 1 Week'],
            ['LOW', str(low), 'Address When Convenient']
        ]
        
        t = Table(key_findings, colWidths=[2*inch, 1.5*inch, 3*inch])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
        ]))
        
        elements.append(t)
        
        return elements
    
    def _create_statistics_section(self, report_data: dict) -> List:
        """Create statistics section with charts"""
        elements = []
        
        elements.append(Paragraph("Analysis Statistics", self.styles['SectionHeader']))
        elements.append(Spacer(1, 0.2*inch))
        
        stats = report_data.get('statistics', {})
        
        # Severity pie chart
        severity_data = {
            'CRITICAL': stats.get('severity_critical', 0),
            'HIGH': stats.get('severity_high', 0),
            'MEDIUM': stats.get('severity_medium', 0),
            'LOW': stats.get('severity_low', 0)
        }
        
        if sum(severity_data.values()) > 0:
            elements.append(Paragraph("Issues by Severity", self.styles['Heading3']))
            elements.append(self._create_pie_chart(severity_data, 'Severity Distribution'))
            elements.append(Spacer(1, 0.3*inch))
        
        # Category bar chart
        category_data = {
            'Security': stats.get('category_security', 0),
            'Code Quality': stats.get('category_code_quality', 0),
            'Performance': stats.get('category_performance', 0),
            'Testing': stats.get('category_testing', 0)
        }
        
        if sum(category_data.values()) > 0:
            elements.append(Paragraph("Issues by Category", self.styles['Heading3']))
            elements.append(self._create_bar_chart(category_data, 'Category Distribution'))
        
        return elements
    
    def _create_pie_chart(self, data: dict, title: str) -> Drawing:
        """Create a pie chart"""
        drawing = Drawing(400, 200)
        
        pie = Pie()
        pie.x = 150
        pie.y = 50
        pie.width = 150
        pie.height = 150
        
        # Filter out zero values
        filtered_data = {k: v for k, v in data.items() if v > 0}
        
        pie.data = list(filtered_data.values())
        pie.labels = list(filtered_data.keys())
        
        # Colors
        colors_map = {
            'CRITICAL': colors.red,
            'HIGH': colors.orange,
            'MEDIUM': colors.yellow,
            'LOW': colors.green,
            'Security': colors.red,
            'Code Quality': colors.blue,
            'Performance': colors.purple,
            'Testing': colors.green
        }
        
        pie.slices.strokeWidth = 0.5
        for i, label in enumerate(pie.labels):
            pie.slices[i].fillColor = colors_map.get(label, colors.grey)
        
        drawing.add(pie)
        
        return drawing
    
    def _create_bar_chart(self, data: dict, title: str) -> Drawing:
        """Create a bar chart"""
        drawing = Drawing(400, 200)
        
        bc = VerticalBarChart()
        bc.x = 50
        bc.y = 50
        bc.height = 125
        bc.width = 300
        
        # Filter out zero values
        filtered_data = {k: v for k, v in data.items() if v > 0}
        
        bc.data = [list(filtered_data.values())]
        bc.categoryAxis.categoryNames = list(filtered_data.keys())
        
        bc.bars[0].fillColor = colors.HexColor('#3498db')
        bc.valueAxis.valueMin = 0
        bc.valueAxis.valueMax = max(filtered_data.values()) * 1.2 if filtered_data else 10
        
        drawing.add(bc)
        
        return drawing
    
    def _create_critical_issues_section(self, critical_issues: List[dict]) -> List:
        """Create section for critical issues"""
        elements = []
        
        elements.append(Paragraph(
            f"🔴 Critical Issues ({len(critical_issues)})", 
            self.styles['SectionHeader']
        ))
        elements.append(Spacer(1, 0.2*inch))
        
        for idx, issue in enumerate(critical_issues[:20], 1):  # Top 20
            issue_elements = self._format_issue(issue, idx)
            elements.append(KeepTogether(issue_elements))
            elements.append(Spacer(1, 0.2*inch))
        
        return elements
    
    def _create_all_issues_section(self, report_data: dict) -> List:
        """Create section with all issues organized by severity"""
        elements = []
        
        elements.append(Paragraph("All Issues", self.styles['SectionHeader']))
        elements.append(Spacer(1, 0.2*inch))
        
        issues = report_data.get('issues', [])
        
        # Group by severity
        by_severity = defaultdict(list)
        for issue in issues:
            severity = issue.get('severity', 'UNKNOWN')
            by_severity[severity].append(issue)
        
        # Display in order: CRITICAL, HIGH, MEDIUM, LOW
        for severity in ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW']:
            if severity in by_severity and by_severity[severity]:
                severity_issues = by_severity[severity]
                
                emoji = {'CRITICAL': '🔴', 'HIGH': '🟡', 'MEDIUM': '🔵', 'LOW': '🟢'}
                elements.append(Paragraph(
                    f"{emoji.get(severity, '⚪')} {severity} Issues ({len(severity_issues)})",
                    self.styles['Heading3']
                ))
                elements.append(Spacer(1, 0.1*inch))
                
                for idx, issue in enumerate(severity_issues[:10], 1):  # Top 10 per severity
                    issue_elements = self._format_issue(issue, idx)
                    elements.append(KeepTogether(issue_elements))
                    elements.append(Spacer(1, 0.15*inch))
                
                if len(severity_issues) > 10:
                    elements.append(Paragraph(
                        f"<i>... and {len(severity_issues) - 10} more {severity} issues</i>",
                        self.styles['Normal']
                    ))
                
                elements.append(Spacer(1, 0.2*inch))
        
        return elements
    
    def _format_issue(self, issue: dict, number: int) -> List:
        """Format a single issue for display"""
        elements = []
        
        # Issue title
        issue_type = issue.get('type', 'Unknown')
        file_path = Path(issue.get('file_path', ''))
        line_number = issue.get('line_number', 0)
        
        title_text = f"{number}. [{issue_type}] {file_path.name}:{line_number}"
        elements.append(Paragraph(title_text, self.styles['IssueTitle']))
        
        # Helper to escape HTML so ReportLab doesn't choke on code snippets
        def _esc(text):
            if not text:
                return text
            return str(text).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

        # Tool message
        tool_msg = issue.get('tool_message', 'No description available')
        elements.append(Paragraph(f"<b>Description:</b> {_esc(tool_msg)}", self.styles['Normal']))
        
        # Code snippet
        code_snippet = issue.get('code_snippet', '')
        if code_snippet:
            elements.append(Paragraph(f"<b>Code:</b>", self.styles['Normal']))
            elements.append(Paragraph(_esc(code_snippet), self.styles['CodeSnippet']))
        
        # LLM explanation (if available)
        explanation = issue.get('explanation')
        if explanation:
            elements.append(Paragraph(f"<b>Explanation:</b> {_esc(explanation)}", self.styles['Normal']))
        
        # Fix suggestion (if available)
        fix_suggestion = issue.get('fix_suggestion')
        if fix_suggestion:
            elements.append(Paragraph(
                f"<b>💡 Fix Suggestion:</b> {_esc(fix_suggestion)}", 
                self.styles['Normal']
            ))
        
        return elements
    
    def _create_recommendations_section(self, report_data: dict) -> List:
        """Create recommendations section"""
        elements = []
        
        elements.append(Paragraph("Recommendations", self.styles['SectionHeader']))
        elements.append(Spacer(1, 0.2*inch))
        
        stats = report_data.get('statistics', {})
        critical = stats.get('severity_critical', 0)
        high = stats.get('severity_high', 0)
        security = stats.get('category_security', 0)
        
        recommendations = []
        
        if critical > 0:
            recommendations.append(
                f"<b>1. Address {critical} CRITICAL issues immediately</b><br/>"
                "Critical vulnerabilities pose an immediate security risk and should be fixed "
                "before deploying to production."
            )
        
        if high > 0:
            recommendations.append(
                f"<b>2. Prioritize {high} HIGH severity issues</b><br/>"
                "High severity issues should be addressed within 24-48 hours to maintain "
                "code security and quality."
            )
        
        if security > 0:
            recommendations.append(
                f"<b>3. Security review required ({security} security issues)</b><br/>"
                "Consider a comprehensive security audit and implement security best practices "
                "such as input validation, secure authentication, and data encryption."
            )
        
        recommendations.append(
            "<b>4. Implement continuous monitoring</b><br/>"
            "Integrate CodeGuardian into your CI/CD pipeline to catch issues early in the "
            "development cycle."
        )
        
        recommendations.append(
            "<b>5. Developer training</b><br/>"
            "Provide security and code quality training to help prevent similar issues in "
            "future development."
        )
        
        for rec in recommendations:
            elements.append(Paragraph(rec, self.styles['Normal']))
            elements.append(Spacer(1, 0.15*inch))
        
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
