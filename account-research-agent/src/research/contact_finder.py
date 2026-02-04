from anthropic import Anthropic
import json
import re


class ContactFinder:
    def __init__(self, api_key: str):
        self.client = Anthropic(api_key=api_key)

    def suggest_contacts(
        self, company_name: str, hiring_departments: list, crm_history: dict = None
    ) -> dict:
        """
        Suggest contacts to reach out to based on hiring patterns.

        Args:
            company_name: Target company
            hiring_departments: List of departments with open roles
            crm_history: Optional dict of past interactions

        Returns:
            Structured contact recommendations
        """

        contacts = {
            "company_name": company_name,
            "recommended_contacts": [],
            "search_instructions": [],
        }

        # Generate contact recommendations based on hiring pattern
        recommendations = self._generate_contact_strategy(
            company_name, hiring_departments, crm_history
        )

        contacts["recommended_contacts"] = recommendations.get("contacts", [])
        contacts["search_instructions"] = recommendations.get("search_tips", [])

        return contacts

    def _generate_contact_strategy(
        self, company_name: str, departments: list, crm_history: dict
    ) -> dict:
        """Use Claude to recommend contact strategy."""

        crm_context = ""
        if crm_history:
            crm_context = f"\n\nPast interactions:\n{json.dumps(crm_history, indent=2)}"

        message = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=2000,
            messages=[
                {
                    "role": "user",
                    "content": f"""Company: {company_name}
Departments hiring: {', '.join(departments)}
{crm_context}

Recommend 4 contacts to multi-thread with, in this JSON format:
{{
    "contacts": [
        {{
            "role_type": "hiring_manager|HR_TA|director_level|practitioner",
            "suggested_title": "exact title to search for",
            "why_contact": "one sentence explaining their relevance",
            "outreach_priority": "high|medium|low",
            "search_tip": "how to find this person on LinkedIn"
        }}
    ],
    "search_tips": [
        "general advice for finding these contacts"
    ]
}}

Focus on actionable titles and clear rationale. Consider any past interactions to avoid duplicates.""",
                }
            ],
        )

        response_text = self._extract_text_from_response(message)
        try:
            return json.loads(response_text)
        except json.JSONDecodeError:
            json_match = re.search(r"\{.*\}", response_text, re.DOTALL)
            if json_match:
                try:
                    return json.loads(json_match.group())
                except json.JSONDecodeError:
                    return {"contacts": [], "search_tips": []}
            return {"contacts": [], "search_tips": []}

    def _extract_text_from_response(self, message) -> str:
        """Extract text content from Claude response."""
        text_parts = []
        for block in message.content:
            if block.type == "text":
                text_parts.append(block.text)
        return "\n".join(text_parts)
