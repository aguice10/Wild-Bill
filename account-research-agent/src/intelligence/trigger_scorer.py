from datetime import datetime
from typing import List, Dict
import re


class TriggerScorer:
    def __init__(self, config):
        self.config = config
        self.recency_weight = config.RECENCY_WEIGHT
        self.relevance_weight = config.RELEVANCE_WEIGHT
        self.urgency_weight = config.URGENCY_WEIGHT

    def score_triggers(self, signals: dict, jobs: dict) -> List[Dict]:
        """
        Score all potential trigger events and return ranked list.

        Returns:
            List of triggers sorted by score (highest first)
        """

        triggers = []

        # Score hiring velocity triggers
        triggers.extend(self._score_hiring_triggers(jobs))

        # Score company signal triggers
        triggers.extend(self._score_signal_triggers(signals))

        # Score tech stack triggers
        triggers.extend(self._score_tech_triggers(jobs))

        # Sort by score
        triggers.sort(key=lambda x: x["score"], reverse=True)

        return triggers[: self.config.MAX_TRIGGERS]

    def _score_hiring_triggers(self, jobs: dict) -> List[Dict]:
        """Score triggers based on hiring patterns."""
        triggers = []

        # Multi-role in same department
        for dept, count in jobs.get("jobs_by_department", {}).items():
            if count >= 3:
                trigger = {
                    "type": "hiring_velocity",
                    "headline": f"{count} open {dept} roles indicate team expansion",
                    "what_happened": f"Posted {count} positions in {dept} department",
                    "why_it_matters": "Suggests rapid growth or replacement needs",
                    "your_angle": "Speed to hire becomes critical with multiple open roles",
                    "score": self._calculate_score(
                        recency=0.8, relevance=0.9, urgency=0.7
                    ),
                    "evidence": f"{count} roles in {dept}",
                }
                triggers.append(trigger)

        # Recent postings
        recent_count = len(jobs.get("recent_postings", []))
        if recent_count >= 5:
            trigger = {
                "type": "posting_surge",
                "headline": f"{recent_count} roles posted in last 30 days",
                "what_happened": f"Significant hiring activity with {recent_count} recent postings",
                "why_it_matters": "Active hiring window means receptivity to talent partners",
                "your_angle": "Timing aligns with their current needs",
                "score": self._calculate_score(recency=1.0, relevance=0.8, urgency=0.8),
                "evidence": f"{recent_count} recent postings",
            }
            triggers.append(trigger)

        # Urgency signals
        if jobs.get("urgency_signals"):
            for signal in jobs["urgency_signals"][:2]:  # Top 2
                trigger = {
                    "type": "urgency_signal",
                    "headline": f"Urgent hiring need: {signal['job_title']}",
                    "what_happened": "Job posting shows urgency indicators",
                    "why_it_matters": "Time-sensitive role means expedited decision process",
                    "your_angle": "Pre-vetted candidates can compress timeline",
                    "score": self._calculate_score(
                        recency=0.9, relevance=0.85, urgency=1.0
                    ),
                    "evidence": ", ".join(signal.get("signals", [])),
                }
                triggers.append(trigger)

        return triggers

    def _score_signal_triggers(self, signals: dict) -> List[Dict]:
        """Score triggers from company signals."""
        triggers = []

        # Funding events
        for event in signals.get("funding_events", [])[:2]:
            trigger = {
                "type": "funding",
                "headline": event.get("headline", "Recent funding round"),
                "what_happened": event.get("headline"),
                "why_it_matters": "New capital often precedes hiring surge",
                "your_angle": "Help them deploy capital efficiently through talent",
                "score": self._calculate_score(
                    recency=self._score_event_recency(event.get("date")),
                    relevance=0.9,
                    urgency=0.6,
                ),
                "evidence": event.get("source", ""),
            }
            triggers.append(trigger)

        # Leadership changes
        for event in signals.get("leadership_changes", [])[:2]:
            trigger = {
                "type": "leadership",
                "headline": event.get("headline", "Leadership change"),
                "what_happened": event.get("headline"),
                "why_it_matters": "New leaders evaluate existing vendors and processes",
                "your_angle": "Fresh perspective means open door for new partnerships",
                "score": self._calculate_score(
                    recency=self._score_event_recency(event.get("date")),
                    relevance=0.75,
                    urgency=0.7,
                ),
                "evidence": event.get("source", ""),
            }
            triggers.append(trigger)

        return triggers

    def _score_tech_triggers(self, jobs: dict) -> List[Dict]:
        """Score triggers from tech stack signals."""
        triggers = []

        tech_signals = jobs.get("tech_stack_signals", [])
        if tech_signals:
            # Top technology mentioned
            top_tech = tech_signals[0]
            trigger = {
                "type": "tech_migration",
                "headline": f"Multiple roles require {top_tech['technology']} skills",
                "what_happened": f"{top_tech['mention_count']} job postings mention {top_tech['technology']}",
                "why_it_matters": "Indicates technology investment or migration",
                "your_angle": f"Specialized {top_tech['technology']} talent may be scarce",
                "score": self._calculate_score(
                    recency=0.7, relevance=0.85, urgency=0.6
                ),
                "evidence": f"{top_tech['mention_count']} mentions across postings",
            }
            triggers.append(trigger)

        return triggers

    def _calculate_score(self, recency: float, relevance: float, urgency: float) -> float:
        """Calculate weighted trigger score (0-10)."""
        score = (
            recency * self.recency_weight
            + relevance * self.relevance_weight
            + urgency * self.urgency_weight
        ) * 10
        return round(score, 2)

    def _score_event_recency(self, date_str: str) -> float:
        """Score recency of event (1.0 = today, decreasing over time)."""
        if not date_str or date_str == "recent":
            return 0.7  # Default for unspecified recent

        # Simple pattern matching for common formats
        if "day" in date_str.lower():
            match = re.search(r"(\d+)\s*day", date_str.lower())
            if match:
                days_ago = int(match.group(1))
                if days_ago <= 7:
                    return 1.0
                elif days_ago <= 14:
                    return 0.9
                elif days_ago <= 30:
                    return 0.7
                else:
                    return 0.5

        # If we can parse a date
        try:
            event_date = datetime.fromisoformat(date_str.split("T")[0])
            days_diff = (datetime.now() - event_date).days

            if days_diff <= 7:
                return 1.0
            elif days_diff <= 14:
                return 0.9
            elif days_diff <= 30:
                return 0.7
            elif days_diff <= 60:
                return 0.5
            else:
                return 0.3
        except (ValueError, AttributeError):
            return 0.6  # Default
