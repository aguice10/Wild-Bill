from anthropic import Anthropic
from datetime import datetime
import json
import re


class CompanySignalsResearcher:
    def __init__(self, api_key: str):
        self.client = Anthropic(api_key=api_key)

    def research_company(self, company_name: str, website: str = None) -> dict:
        """
        Fetch company signals: news, funding, leadership changes, tech initiatives.
        Returns structured data about recent company activities.
        """

        search_queries = [
            f"{company_name} funding news",
            f"{company_name} leadership changes",
            f"{company_name} hiring expansion",
            f"{company_name} technology migration cloud",
        ]

        signals = {
            "company_name": company_name,
            "website": website,
            "news_events": [],
            "funding_events": [],
            "leadership_changes": [],
            "tech_initiatives": [],
            "timestamp": datetime.now().isoformat(),
        }

        # Use Claude with web search to gather signals
        for query in search_queries:
            result = self._search_and_extract(query, company_name)
            if result:
                self._categorize_signal(result, signals)

        return signals

    def _search_and_extract(self, query: str, company_name: str) -> dict:
        """Use Claude with web search to find and structure information."""

        message = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=2000,
            tools=[{"type": "web_search_20250305", "name": "web_search"}],
            messages=[
                {
                    "role": "user",
                    "content": f"""Search for: {query}

Find recent information (last 30 days preferred) about {company_name}.

Extract and return ONLY relevant, verifiable events in this JSON format:
{{
    "events": [
        {{
            "type": "funding|leadership|hiring|technology",
            "headline": "brief description",
            "date": "YYYY-MM-DD or 'recent' if unclear",
            "source": "source name",
            "business_impact": "why this matters for sales outreach"
        }}
    ]
}}

If no relevant recent information found, return {{"events": []}}""",
                }
            ],
        )

        # Extract JSON from response
        response_text = self._extract_text_from_response(message)
        try:
            return json.loads(response_text)
        except json.JSONDecodeError:
            # Attempt to extract JSON from markdown or text
            json_match = re.search(r"\{.*\}", response_text, re.DOTALL)
            if json_match:
                try:
                    return json.loads(json_match.group())
                except json.JSONDecodeError:
                    return {"events": []}
            return {"events": []}

    def _extract_text_from_response(self, message) -> str:
        """Extract text content from Claude response."""
        text_parts = []
        for block in message.content:
            if block.type == "text":
                text_parts.append(block.text)
        return "\n".join(text_parts)

    def _categorize_signal(self, result: dict, signals: dict):
        """Categorize extracted events into appropriate signal types."""
        for event in result.get("events", []):
            event_type = event.get("type", "").lower()

            if "funding" in event_type:
                signals["funding_events"].append(event)
            elif "leadership" in event_type:
                signals["leadership_changes"].append(event)
            elif "hiring" in event_type or "expansion" in event_type:
                signals["news_events"].append(event)
            elif "technology" in event_type or "tech" in event_type:
                signals["tech_initiatives"].append(event)
            else:
                signals["news_events"].append(event)
