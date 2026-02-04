from anthropic import Anthropic
import json
from .templates import OutputTemplates


class ReportFormatter:
    def __init__(self, api_key: str):
        self.client = Anthropic(api_key=api_key)
        self.templates = OutputTemplates()

    def create_report(
        self,
        triggers: list,
        contacts: dict,
        patterns: dict,
        company_name: str,
        user_offering: str = None,
    ) -> dict:
        """
        Compile all intelligence into final deliverable.

        Args:
            triggers: Scored and ranked trigger events
            contacts: Contact recommendations
            patterns: Pattern analysis results
            company_name: Target company
            user_offering: Description of what user sells (for personalization)

        Returns:
            Complete report data structure
        """

        # Generate value hypothesis
        value_hypothesis = self._generate_value_hypothesis(
            triggers, patterns, company_name, user_offering
        )

        # Generate subject line
        subject_line = self._generate_subject_line(
            triggers[0] if triggers else None, company_name
        )

        # Generate executive summary
        exec_summary = self._generate_executive_summary(triggers, patterns, company_name)

        report_data = {
            "company_name": company_name,
            "timestamp": triggers[0].get("timestamp") if triggers else "",
            "executive_summary": exec_summary,
            "triggers": triggers,
            "contacts": contacts.get("recommended_contacts", []),
            "value_hypothesis": value_hypothesis,
            "risks": patterns.get("risk_signals", []),
            "subject_line": subject_line,
            "patterns": patterns,
            "total_jobs": sum(patterns.get("hiring_pattern_data", {}).values())
            if patterns
            else 0,
        }

        return report_data

    def _generate_value_hypothesis(
        self, triggers: list, patterns: dict, company_name: str, user_offering: str
    ) -> str:
        """Generate personalized value hypothesis."""

        context = {
            "company": company_name,
            "top_trigger": triggers[0] if triggers else {},
            "hiring_pattern": patterns.get("hiring_pattern"),
            "tech_direction": patterns.get("tech_direction"),
            "offering": user_offering or "talent acquisition services",
        }

        message = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=500,
            messages=[
                {
                    "role": "user",
                    "content": f"""Create a one-sentence value hypothesis for outreach to {company_name}.

Context:
- Top trigger: {context['top_trigger'].get('headline', 'N/A')}
- Hiring pattern: {context['hiring_pattern']}
- Tech direction: {context.get('tech_direction', {}).get('direction', 'N/A')}
- Our offering: {context['offering']}

Format: "Because [their situation], I believe we can [specific outcome with metric] through [our approach]."

Make it concrete, specific, and focused on business impact.""",
                }
            ],
        )

        return self._extract_text(message).strip()

    def _generate_subject_line(self, top_trigger: dict, company_name: str) -> str:
        """Generate email subject line."""

        if not top_trigger:
            return f"Re: {company_name} hiring"

        message = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=200,
            messages=[
                {
                    "role": "user",
                    "content": f"""Write a compelling email subject line for outreach to {company_name}.

Key trigger: {top_trigger.get('headline')}

Requirements:
- Under 60 characters
- Reference the trigger naturally
- Avoid spam words
- Create curiosity without being clickbait

Return just the subject line, nothing else.""",
                }
            ],
        )

        return self._extract_text(message).strip()

    def _generate_executive_summary(
        self, triggers: list, patterns: dict, company_name: str
    ) -> str:
        """Generate 2-3 sentence executive summary."""

        message = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=400,
            messages=[
                {
                    "role": "user",
                    "content": f"""Create a 2-3 sentence executive summary for {company_name} account research.

Key findings:
- Top triggers: {[t.get('headline') for t in triggers[:2]]}
- Hiring pattern: {patterns.get('hiring_pattern')}
- Growth stage: {patterns.get('growth_stage')}

Focus on: What's happening, why it matters for sales outreach, and the window of opportunity.
Be concise and actionable.""",
                }
            ],
        )

        return self._extract_text(message).strip()

    def _extract_text(self, message) -> str:
        """Extract text from Claude response."""
        text_parts = []
        for block in message.content:
            if block.type == "text":
                text_parts.append(block.text)
        return "\n".join(text_parts)
