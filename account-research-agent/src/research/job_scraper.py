from anthropic import Anthropic
from datetime import datetime
import json
import re


class JobScraper:
    def __init__(self, api_key: str):
        self.client = Anthropic(api_key=api_key)

    def fetch_jobs(self, company_name: str, target_roles: list = None) -> dict:
        """
        Fetch and parse job postings for a company.

        Args:
            company_name: Name of the target company
            target_roles: List of role keywords (e.g., ["Engineering Manager", "HR"])

        Returns:
            Structured job data with patterns identified
        """

        if target_roles is None:
            target_roles = ["Engineering", "HR", "Talent", "Technology", "IT"]

        jobs_data = {
            "company_name": company_name,
            "total_jobs_found": 0,
            "jobs_by_department": {},
            "recent_postings": [],
            "tech_stack_signals": [],
            "urgency_signals": [],
            "timestamp": datetime.now().isoformat(),
        }

        # Search for company jobs
        search_query = (
            f"{company_name} careers open positions {' OR '.join(target_roles)}"
        )

        jobs_result = self._search_jobs(search_query, company_name, target_roles)

        if jobs_result:
            jobs_data["total_jobs_found"] = len(jobs_result.get("jobs", []))
            self._analyze_job_patterns(jobs_result.get("jobs", []), jobs_data)

        return jobs_data

    def _search_jobs(self, query: str, company_name: str, target_roles: list) -> dict:
        """Search for job postings and extract structured data."""

        message = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=3000,
            tools=[{"type": "web_search_20250305", "name": "web_search"}],
            messages=[
                {
                    "role": "user",
                    "content": f"""Search for current job openings at {company_name}, focusing on: {', '.join(target_roles)}

Extract and return job postings in this JSON format:
{{
    "jobs": [
        {{
            "title": "exact job title",
            "department": "Engineering|HR|IT|Sales|etc",
            "location": "location",
            "posted_date": "YYYY-MM-DD or 'X days ago'",
            "required_skills": ["skill1", "skill2"],
            "tech_stack": ["technology1", "technology2"],
            "seniority": "junior|mid|senior|lead|director",
            "urgency_indicators": ["immediate need", "ASAP", etc],
            "source_url": "job posting URL if available"
        }}
    ]
}}

Focus on recent postings (last 30 days). Extract tech stack and urgency signals carefully.
If no jobs found, return {{"jobs": []}}""",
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
                    return {"jobs": []}
            return {"jobs": []}

    def _extract_text_from_response(self, message) -> str:
        """Extract text content from Claude response."""
        text_parts = []
        for block in message.content:
            if block.type == "text":
                text_parts.append(block.text)
        return "\n".join(text_parts)

    def _analyze_job_patterns(self, jobs: list, jobs_data: dict):
        """Analyze jobs to identify patterns and signals."""

        department_counts = {}
        tech_mentions = {}
        recent_jobs = []

        for job in jobs:
            # Count by department
            dept = job.get("department", "Other")
            department_counts[dept] = department_counts.get(dept, 0) + 1

            # Track tech stack
            for tech in job.get("tech_stack", []):
                tech_mentions[tech] = tech_mentions.get(tech, 0) + 1

            # Flag recent postings
            posted = job.get("posted_date", "")
            if "day" in posted or "hour" in posted or "2024" in posted or "2025" in posted or "2026" in posted:
                recent_jobs.append(job)

            # Check for urgency
            if job.get("urgency_indicators"):
                jobs_data["urgency_signals"].append(
                    {"job_title": job.get("title"), "signals": job.get("urgency_indicators")}
                )

        jobs_data["jobs_by_department"] = department_counts
        jobs_data["recent_postings"] = recent_jobs[:10]  # Top 10 most recent

        # Identify trending technologies
        if tech_mentions:
            sorted_tech = sorted(tech_mentions.items(), key=lambda x: x[1], reverse=True)
            jobs_data["tech_stack_signals"] = [
                {"technology": tech, "mention_count": count}
                for tech, count in sorted_tech[:5]
            ]
