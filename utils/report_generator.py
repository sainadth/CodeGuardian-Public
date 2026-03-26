"""
Report Generator for Repository-wide Analysis
Aggregates results from multiple files into comprehensive reports
"""

import json
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime
from collections import defaultdict


MAX_CRITICAL_DISPLAY = 10
MAX_SUGGESTIONS = 15


class ReportGenerator:
    """Generate comprehensive analysis reports"""
    
    def __init__(self, repo_path: str, repo_info: dict = None):
        """
        Initialize report generator
        
        Args:
            repo_path: Path to analyzed repository
            repo_info: Repository information (owner, name, etc.)
        """
        self.repo_path = Path(repo_path)
        self.repo_info = repo_info or {}
        self.all_issues = []
        self.stats = defaultdict(int)
        self.files_analyzed = set()
    
    def add_file_results(self, file_path: str, issues: List[Any]):
        """
        Add analysis results for a file
        
        Args:
            file_path: Path to analyzed file
            issues: List of Issue objects
        """
        self.files_analyzed.add(str(file_path))
        self.all_issues.extend(issues)
        
        # Update statistics
        for issue in issues:
            severity = self._effective_severity(issue)
            category = self._issue_attr(issue, 'category', 'general')
            agent_key = self._agent_bucket(self._issue_attr(issue, 'agent_name', ''))

            self.stats['total_issues'] += 1
            self.stats[f'severity_{severity.lower()}'] += 1
            self.stats[f'category_{category}'] += 1
            self.stats[f'agent_{agent_key}'] += 1
            if self._is_llm_enhanced(issue):
                self.stats['llm_enhanced_issues'] += 1
    
    def generate_summary(self) -> str:
        """
        Generate text summary of analysis
        
        Returns:
            Formatted summary string
        """
        lines = []
        lines.append("=" * 80)
        lines.append("📊 CODEGUARDIAN REPOSITORY ANALYSIS REPORT")
        lines.append("=" * 80)
        lines.append("")
        
        # Repository info
        if self.repo_info.get('full_name'):
            lines.append(f"📦 Repository: {self.repo_info['full_name']}")
        lines.append(f"📁 Path: {self.repo_path}")
        lines.append(f"📅 Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("")
        
        # Overall statistics
        lines.append("📈 OVERALL STATISTICS")
        lines.append("-" * 80)
        lines.append(f"Total Issues Found: {self.stats['total_issues']}")
        lines.append("")
        
        # By severity
        lines.append("By Severity:")
        critical = self.stats.get('severity_critical', 0)
        high = self.stats.get('severity_high', 0)
        medium = self.stats.get('severity_medium', 0)
        low = self.stats.get('severity_low', 0)
        
        if critical > 0:
            lines.append(f"  🔴 CRITICAL: {critical}")
        if high > 0:
            lines.append(f"  🟡 HIGH: {high}")
        if medium > 0:
            lines.append(f"  🔵 MEDIUM: {medium}")
        if low > 0:
            lines.append(f"  🟢 LOW: {low}")
        lines.append("")
        
        # By category
        lines.append("By Category:")
        security = self.stats.get('category_security', 0)
        quality = self.stats.get('category_code_quality', 0)
        performance = self.stats.get('category_performance', 0)
        testing = self.stats.get('category_testing', 0)
        
        lines.append(f"  🔒 Security: {security}")
        lines.append(f"  ✨ Quality: {quality}")
        lines.append(f"  ⚡ Performance: {performance}")
        lines.append(f"  🧪 Testing: {testing}")
        lines.append("")
        
        # Top issues
        critical_issues = [i for i in self.all_issues if i.severity == 'CRITICAL']
        if critical_issues:
            lines.append(f"⚠️  CRITICAL ISSUES ({len(critical_issues)})")
            lines.append("-" * 80)
            for idx, issue in enumerate(critical_issues[:MAX_CRITICAL_DISPLAY], 1):
                rel_path = Path(issue.file_path).relative_to(self.repo_path)
                lines.append(f"{idx}. [{issue.type}] {rel_path}:{issue.line_number}")
                lines.append(f"   {issue.tool_message[:100]}...")
                lines.append("")
        
        lines.append("=" * 80)
        
        return "\n".join(lines)
    
    def generate_json_report(self, output_file: str = None) -> dict:
        """
        Generate JSON report
        
        Args:
            output_file: Optional file path to save JSON report
            
        Returns:
            Report dictionary
        """
        ui_issues = [self._to_ui_issue(issue) for issue in self.all_issues]
        suggestions = self._build_suggestions(ui_issues)

        summary = {
            'total_issues': self.stats.get('total_issues', 0),
            'critical': self.stats.get('severity_critical', 0),
            'high': self.stats.get('severity_high', 0),
            'medium': self.stats.get('severity_medium', 0),
            'low': self.stats.get('severity_low', 0),
            'files_analyzed': len(self.files_analyzed),
            'by_agent': {
                'security': self.stats.get('agent_security', 0),
                'quality': self.stats.get('agent_quality', 0),
                'performance': self.stats.get('agent_performance', 0),
                'coverage': self.stats.get('agent_coverage', 0),
            },
            'by_category': {
                'security': self.stats.get('category_security', 0),
                'code_quality': self.stats.get('category_code_quality', 0),
                'performance': self.stats.get('category_performance', 0),
                'testing': self.stats.get('category_testing', 0),
            },
            'llm_enhanced_issues': self.stats.get('llm_enhanced_issues', 0),
        }

        report = {
            'metadata': {
                'repository': self.repo_info.get('full_name', 'Unknown'),
                'path': str(self.repo_path),
                'analysis_date': datetime.now().isoformat(),
                'codeguardian_version': '1.0.0'
            },
            'statistics': dict(self.stats),
            'summary': summary,
            'issues': ui_issues,
            'suggestions': suggestions,
        }
        
        if output_file:
            with open(output_file, 'w') as f:
                json.dump(report, f, indent=2)
            print(f"💾 JSON report saved to: {output_file}")
        
        return report

    def _issue_attr(self, issue: Any, key: str, default=None):
        if isinstance(issue, dict):
            return issue.get(key, default)
        return getattr(issue, key, default)

    def _effective_severity(self, issue: Any) -> str:
        severity = self._issue_attr(issue, 'contextual_severity') or self._issue_attr(issue, 'severity', 'MEDIUM')
        return str(severity).upper()

    def _is_llm_enhanced(self, issue: Any) -> bool:
        return bool(
            self._issue_attr(issue, 'explanation') or
            self._issue_attr(issue, 'fix_suggestion') or
            self._issue_attr(issue, 'contextual_severity')
        )

    def _agent_bucket(self, agent_name: str) -> str:
        agent = str(agent_name or '').lower()
        if 'security' in agent:
            return 'security'
        if 'quality' in agent:
            return 'quality'
        if 'performance' in agent:
            return 'performance'
        if 'coverage' in agent or 'test' in agent:
            return 'coverage'
        return 'other'

    def _to_ui_issue(self, issue: Any) -> Dict[str, Any]:
        issue_type = self._issue_attr(issue, 'type', 'issue')
        severity = self._effective_severity(issue)
        file_path = self._issue_attr(issue, 'file_path', '')
        line_number = self._issue_attr(issue, 'line_number', 0)
        code_snippet = self._issue_attr(issue, 'code_snippet', '')
        tool_message = self._issue_attr(issue, 'tool_message', '')
        explanation = self._issue_attr(issue, 'explanation')
        fix_suggestion = self._issue_attr(issue, 'fix_suggestion')
        category = self._issue_attr(issue, 'category', 'general')
        agent_name = self._issue_attr(issue, 'agent_name', '')
        rule_id = self._issue_attr(issue, 'rule_id', '')
        contextual_severity = self._issue_attr(issue, 'contextual_severity')
        learning_resources = self._issue_attr(issue, 'learning_resources', []) or []

        # Extract TC/SC/optimization from metadata if present
        metadata = self._issue_attr(issue, 'metadata', {}) or {}
        time_complexity = metadata.get('time_complexity', '')
        space_complexity = metadata.get('space_complexity', '')
        optimization_hint = metadata.get('optimization_hint', '')

        title = str(issue_type).replace('_', ' ').title()
        description = explanation or tool_message or "Issue detected"

        # Append complexity info to description if available
        if time_complexity or space_complexity:
            complexity_note = []
            if time_complexity:
                complexity_note.append(f"TC: {time_complexity}")
            if space_complexity:
                complexity_note.append(f"SC: {space_complexity}")
            description += f" [{', '.join(complexity_note)}]"

        # Prefer optimization_hint over generic fix_suggestion for performance issues
        effective_recommendation = fix_suggestion or optimization_hint or None

        return {
            # UI-friendly fields
            'title': title,
            'severity': severity,
            'category': category,
            'file': file_path,
            'line': line_number,
            'description': description,
            'recommendation': effective_recommendation,
            'suggestion': effective_recommendation,
            'code_snippet': code_snippet,
            'agent': agent_name,
            'rule_id': rule_id or "",
            'llm_enhanced': self._is_llm_enhanced(issue),
            'learning_resources': learning_resources,
            # Complexity & design pattern fields
            'time_complexity': time_complexity,
            'space_complexity': space_complexity,
            'optimization_hint': optimization_hint,
            # Backward-compatible/raw fields for existing consumers (PDF)
            'type': issue_type,
            'file_path': file_path,
            'line_number': line_number,
            'tool_message': tool_message,
            'agent_name': agent_name,
            'fix_suggestion': fix_suggestion,
            'explanation': explanation,
            'contextual_severity': contextual_severity,
        }

    def _build_suggestions(self, issues: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        severity_score = {'CRITICAL': 4, 'HIGH': 3, 'MEDIUM': 2, 'LOW': 1}
        ranked = sorted(
            issues,
            key=lambda issue: severity_score.get(issue.get('severity', 'LOW'), 1),
            reverse=True
        )

        suggestions = []
        seen = set()

        for issue in ranked:
            suggestion = (issue.get('recommendation') or '').strip()
            if not suggestion:
                continue

            signature = (issue.get('category'), issue.get('severity'), suggestion[:160])
            if signature in seen:
                continue
            seen.add(signature)

            suggestions.append({
                'title': issue.get('title', 'Suggested improvement'),
                'severity': issue.get('severity', 'MEDIUM'),
                'category': issue.get('category', 'general'),
                'file': issue.get('file', ''),
                'line': issue.get('line', 0),
                'suggestion': suggestion,
                'time_complexity': issue.get('time_complexity', ''),
                'space_complexity': issue.get('space_complexity', ''),
            })

            if len(suggestions) >= MAX_SUGGESTIONS:
                break

        if not suggestions:
            total = self.stats.get('total_issues', 0)
            if total == 0:
                return [{
                    'title': 'No immediate changes required',
                    'severity': 'LOW',
                    'category': 'general',
                    'file': '',
                    'line': 0,
                    'suggestion': 'No issues were detected. Continue enforcing quality checks in CI/CD.'
                }]
            return [{
                'title': 'Prioritize critical and high severity issues',
                'severity': 'HIGH',
                'category': 'general',
                'file': '',
                'line': 0,
                'suggestion': 'Address critical/high findings first, then iterate through medium and low issues.'
            }]

        return suggestions
    
    def generate_html_report(self, output_file: str):
        """
        Generate HTML report (Future implementation)
        
        Args:
            output_file: Path to save HTML report
        """
        # TODO: Implement HTML report generation
        pass
    
    def get_file_rankings(self) -> List[Dict[str, Any]]:
        """
        Get files ranked by number of issues
        
        Returns:
            List of dictionaries with file info and issue counts
        """
        file_issues = defaultdict(list)
        
        for issue in self.all_issues:
            file_issues[issue.file_path].append(issue)
        
        rankings = []
        for file_path, issues in file_issues.items():
            rel_path = Path(file_path).relative_to(self.repo_path)
            rankings.append({
                'file': str(rel_path),
                'total_issues': len(issues),
                'critical': len([i for i in issues if i.severity == 'CRITICAL']),
                'high': len([i for i in issues if i.severity == 'HIGH']),
                'medium': len([i for i in issues if i.severity == 'MEDIUM']),
                'low': len([i for i in issues if i.severity == 'LOW'])
            })
        
        # Sort by total issues, then by critical
        rankings.sort(key=lambda x: (x['total_issues'], x['critical']), reverse=True)
        
        return rankings
