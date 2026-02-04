class OutputTemplates:
    @staticmethod
    def format_trigger(trigger: dict, index: int) -> str:
        """Format a single trigger for display."""
        return f"""
Trigger #{index}: {trigger['headline']}
What: {trigger['what_happened']}
Why: {trigger['why_it_matters']}
Your Angle: {trigger['your_angle']}
Evidence: {trigger['evidence']}
Score: {trigger['score']}/10
"""

    @staticmethod
    def format_contact(contact: dict, index: int) -> str:
        """Format a contact recommendation."""
        return f"""
Contact #{index}: {contact['suggested_title']} ({contact['role_type']})
Why: {contact['why_contact']}
Priority: {contact['outreach_priority']}
How to Find: {contact['search_tip']}
"""

    @staticmethod
    def format_value_hypothesis(hypothesis: str) -> str:
        """Format value hypothesis."""
        return f"""
VALUE HYPOTHESIS:
{hypothesis}
"""

    @staticmethod
    def format_full_report(data: dict) -> str:
        """Format complete account research report."""

        report = f"""
{'=' * 80}
ACCOUNT RESEARCH REPORT: {data['company_name']}
Generated: {data['timestamp']}
{'=' * 80}

EXECUTIVE SUMMARY
{data.get('executive_summary', 'N/A')}

{'=' * 80}
TOP TRIGGER EVENTS (Why Reach Out Today)
{'=' * 80}
"""

        for i, trigger in enumerate(data.get("triggers", []), 1):
            report += OutputTemplates.format_trigger(trigger, i)

        report += f"""
{'=' * 80}
RECOMMENDED CONTACTS (Multi-Threading Strategy)
{'=' * 80}
"""

        for i, contact in enumerate(data.get("contacts", []), 1):
            report += OutputTemplates.format_contact(contact, i)

        report += f"""
{'=' * 80}
{OutputTemplates.format_value_hypothesis(data.get('value_hypothesis', 'N/A'))}

{'=' * 80}
POTENTIAL OBJECTIONS & MITIGATION
{'=' * 80}
"""

        for risk in data.get("risks", []):
            report += f"""
Objection: {risk['description']}
Mitigation: {risk['mitigation']}
"""

        report += f"""
{'=' * 80}
RECOMMENDED SUBJECT LINE
{'=' * 80}
{data.get('subject_line', 'N/A')}

{'=' * 80}
ACCOUNT INTELLIGENCE
{'=' * 80}
Hiring Pattern: {data.get('patterns', {}).get('hiring_pattern', 'N/A')}
Growth Stage: {data.get('patterns', {}).get('growth_stage', 'N/A')}
Tech Direction: {data.get('patterns', {}).get('tech_direction', {}).get('direction', 'N/A')}
Total Open Roles: {data.get('total_jobs', 0)}

{'=' * 80}
"""

        return report
