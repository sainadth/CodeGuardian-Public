"""
Report Generator for Repository-wide Analysis
Aggregates results from multiple files into comprehensive reports
"""

import json
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime
from collections import defaultdict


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
    
    def add_file_results(self, file_path: str, issues: List[Any]):
        """
        Add analysis results for a file
        
        Args:
            file_path: Path to analyzed file
            issues: List of Issue objects
        """
        self.all_issues.extend(issues)
        
        # Update statistics
        for issue in issues:
            self.stats['total_issues'] += 1
            self.stats[f'severity_{issue.severity.lower()}'] += 1
            self.stats[f'category_{issue.category}'] += 1
    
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
            for idx, issue in enumerate(critical_issues[:10], 1):  # Top 10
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
        report = {
            'metadata': {
                'repository': self.repo_info.get('full_name', 'Unknown'),
                'path': str(self.repo_path),
                'analysis_date': datetime.now().isoformat(),
                'codeguardian_version': '1.0.0'
            },
            'statistics': dict(self.stats),
            'issues': [issue.to_dict() for issue in self.all_issues]
        }
        
        if output_file:
            with open(output_file, 'w') as f:
                json.dump(report, f, indent=2)
            print(f"💾 JSON report saved to: {output_file}")
        
        return report
    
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
