from typing import Dict, List


class PatternMatcher:
    """Identify hiring and company patterns to inform outreach strategy."""

    def identify_patterns(self, jobs: dict, signals: dict) -> Dict:
        """
        Analyze data to identify meaningful patterns.

        Returns:
            Dict with pattern insights
        """

        patterns = {
            "hiring_pattern": self._analyze_hiring_pattern(jobs),
            "growth_stage": self._infer_growth_stage(jobs, signals),
            "tech_direction": self._analyze_tech_direction(jobs),
            "organizational_changes": self._analyze_org_changes(signals),
            "risk_signals": self._identify_risks(jobs, signals),
        }

        return patterns

    def _analyze_hiring_pattern(self, jobs: dict) -> str:
        """Determine hiring pattern type."""

        dept_counts = jobs.get("jobs_by_department", {})
        total_jobs = jobs.get("total_jobs_found", 0)

        if not dept_counts:
            return "limited_hiring"

        # Check for concentration
        max_dept = max(dept_counts.values()) if dept_counts else 0

        if total_jobs >= 15:
            return "aggressive_expansion"
        elif max_dept >= 5:
            return "department_buildout"
        elif len(dept_counts) >= 4:
            return "broad_hiring"
        elif total_jobs >= 3:
            return "steady_growth"
        else:
            return "selective_hiring"

    def _infer_growth_stage(self, jobs: dict, signals: dict) -> str:
        """Infer company growth stage from signals."""

        has_funding = len(signals.get("funding_events", [])) > 0
        has_leadership_change = len(signals.get("leadership_changes", [])) > 0
        total_jobs = jobs.get("total_jobs_found", 0)

        if has_funding and total_jobs >= 10:
            return "scale_up"
        elif has_leadership_change and total_jobs >= 5:
            return "transformation"
        elif total_jobs >= 15:
            return "rapid_growth"
        elif total_jobs >= 5:
            return "steady_growth"
        else:
            return "stable_mature"

    def _analyze_tech_direction(self, jobs: dict) -> Dict:
        """Analyze technology direction from job requirements."""

        tech_signals = jobs.get("tech_stack_signals", [])

        if not tech_signals:
            return {"direction": "unknown", "technologies": []}

        # Look for cloud/modern tech indicators
        modern_tech = ["AWS", "Azure", "GCP", "Kubernetes", "React", "Python", "Go"]
        legacy_tech = ["Java", ".NET", "Oracle", "Mainframe"]

        tech_list = [t["technology"] for t in tech_signals]

        modern_count = sum(1 for t in tech_list if any(m in t for m in modern_tech))
        legacy_count = sum(1 for t in tech_list if any(l in t for l in legacy_tech))

        if modern_count > legacy_count:
            direction = "modernization"
        elif legacy_count > modern_count:
            direction = "maintaining_legacy"
        else:
            direction = "mixed_stack"

        return {
            "direction": direction,
            "technologies": tech_list[:3],
            "signal_strength": "strong" if len(tech_signals) >= 3 else "moderate",
        }

    def _analyze_org_changes(self, signals: dict) -> List[str]:
        """Identify organizational change indicators."""

        changes = []

        if signals.get("leadership_changes"):
            changes.append("new_leadership")

        if signals.get("funding_events"):
            changes.append("capital_influx")

        tech_initiatives = signals.get("tech_initiatives", [])
        if tech_initiatives:
            changes.append("technology_transformation")

        return changes if changes else ["stable_organization"]

    def _identify_risks(self, jobs: dict, signals: dict) -> List[Dict]:
        """Identify potential objections or risks."""

        risks = []

        # Check if they might be building internal recruiting
        for job in jobs.get("recent_postings", []):
            title = job.get("title", "").lower()
            if "recruiter" in title or "talent acquisition" in title:
                risks.append(
                    {
                        "risk_type": "internal_recruiting",
                        "description": "Building internal TA team",
                        "mitigation": "Position as complementary for specialized/hard-to-fill roles",
                    }
                )
                break

        # Check for potential budget concerns
        hiring_pattern = self._analyze_hiring_pattern(jobs)
        if hiring_pattern == "selective_hiring":
            risks.append(
                {
                    "risk_type": "budget_constraint",
                    "description": "Limited hiring suggests tight budgets",
                    "mitigation": "Emphasize ROI and time-to-productivity metrics",
                }
            )

        # Default if no risks identified
        if not risks:
            risks.append(
                {
                    "risk_type": "timing",
                    "description": "May already have recruiting partners",
                    "mitigation": "Lead with specific, immediate value for open roles",
                }
            )

        return risks
