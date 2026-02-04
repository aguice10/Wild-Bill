import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from intelligence.trigger_scorer import TriggerScorer


class MockConfig:
    RECENCY_WEIGHT = 0.4
    RELEVANCE_WEIGHT = 0.4
    URGENCY_WEIGHT = 0.2
    MAX_TRIGGERS = 3


def make_scorer():
    return TriggerScorer(MockConfig())


def test_calculate_score_bounds():
    scorer = make_scorer()
    # All zeros -> 0
    assert scorer._calculate_score(0.0, 0.0, 0.0) == 0.0
    # All ones -> 10
    assert scorer._calculate_score(1.0, 1.0, 1.0) == 10.0


def test_calculate_score_weights():
    scorer = make_scorer()
    # Only recency at 1.0 -> 0.4 * 10 = 4.0
    assert scorer._calculate_score(1.0, 0.0, 0.0) == 4.0
    # Only relevance at 1.0 -> 0.4 * 10 = 4.0
    assert scorer._calculate_score(0.0, 1.0, 0.0) == 4.0
    # Only urgency at 1.0 -> 0.2 * 10 = 2.0
    assert scorer._calculate_score(0.0, 0.0, 1.0) == 2.0


def test_score_event_recency_none():
    scorer = make_scorer()
    assert scorer._score_event_recency(None) == 0.7
    assert scorer._score_event_recency("recent") == 0.7


def test_score_event_recency_days():
    scorer = make_scorer()
    assert scorer._score_event_recency("3 days ago") == 1.0
    assert scorer._score_event_recency("10 days ago") == 0.9
    assert scorer._score_event_recency("25 days ago") == 0.7
    assert scorer._score_event_recency("45 days ago") == 0.5


def test_score_event_recency_iso_date():
    from datetime import datetime, timedelta

    scorer = make_scorer()
    today = datetime.now().strftime("%Y-%m-%d")
    assert scorer._score_event_recency(today) == 1.0

    five_days_ago = (datetime.now() - timedelta(days=5)).strftime("%Y-%m-%d")
    assert scorer._score_event_recency(five_days_ago) == 1.0

    forty_days_ago = (datetime.now() - timedelta(days=40)).strftime("%Y-%m-%d")
    assert scorer._score_event_recency(forty_days_ago) == 0.5


def test_score_event_recency_unparseable():
    scorer = make_scorer()
    assert scorer._score_event_recency("sometime last quarter") == 0.6


def test_score_triggers_empty_inputs():
    scorer = make_scorer()
    triggers = scorer.score_triggers(signals={}, jobs={})
    assert triggers == []


def test_score_triggers_hiring_velocity():
    scorer = make_scorer()
    jobs = {
        "jobs_by_department": {"Engineering": 5},
        "recent_postings": [],
        "urgency_signals": [],
        "tech_stack_signals": [],
    }
    triggers = scorer.score_triggers(signals={}, jobs=jobs)
    assert len(triggers) >= 1
    assert triggers[0]["type"] == "hiring_velocity"
    assert "5" in triggers[0]["headline"]
    assert "Engineering" in triggers[0]["headline"]


def test_score_triggers_posting_surge():
    scorer = make_scorer()
    jobs = {
        "jobs_by_department": {"Sales": 2},
        "recent_postings": [{"title": f"Role {i}"} for i in range(6)],
        "urgency_signals": [],
        "tech_stack_signals": [],
    }
    triggers = scorer.score_triggers(signals={}, jobs=jobs)
    types = [t["type"] for t in triggers]
    assert "posting_surge" in types


def test_score_triggers_urgency_signals():
    scorer = make_scorer()
    jobs = {
        "jobs_by_department": {},
        "recent_postings": [],
        "urgency_signals": [
            {"job_title": "Senior Dev", "signals": ["ASAP", "immediate"]},
        ],
        "tech_stack_signals": [],
    }
    triggers = scorer.score_triggers(signals={}, jobs=jobs)
    assert len(triggers) == 1
    assert triggers[0]["type"] == "urgency_signal"
    assert "ASAP" in triggers[0]["evidence"]


def test_score_triggers_funding_event():
    scorer = make_scorer()
    signals = {
        "funding_events": [
            {
                "headline": "Series B $50M",
                "date": "2026-01-30",
                "source": "TechCrunch",
            }
        ],
        "leadership_changes": [],
    }
    triggers = scorer.score_triggers(signals=signals, jobs={})
    assert len(triggers) == 1
    assert triggers[0]["type"] == "funding"
    assert triggers[0]["headline"] == "Series B $50M"


def test_score_triggers_leadership_change():
    scorer = make_scorer()
    signals = {
        "funding_events": [],
        "leadership_changes": [
            {
                "headline": "New CTO appointed",
                "date": "recent",
                "source": "LinkedIn",
            }
        ],
    }
    triggers = scorer.score_triggers(signals=signals, jobs={})
    assert len(triggers) == 1
    assert triggers[0]["type"] == "leadership"


def test_score_triggers_tech_migration():
    scorer = make_scorer()
    jobs = {
        "jobs_by_department": {},
        "recent_postings": [],
        "urgency_signals": [],
        "tech_stack_signals": [{"technology": "Kubernetes", "mention_count": 4}],
    }
    triggers = scorer.score_triggers(signals={}, jobs=jobs)
    assert len(triggers) == 1
    assert triggers[0]["type"] == "tech_migration"
    assert "Kubernetes" in triggers[0]["headline"]


def test_score_triggers_respects_max_triggers():
    scorer = make_scorer()
    # Feed enough data to generate more than MAX_TRIGGERS (3) candidates
    signals = {
        "funding_events": [
            {"headline": f"Funding {i}", "date": "recent", "source": "News"}
            for i in range(3)
        ],
        "leadership_changes": [
            {"headline": f"Leader {i}", "date": "recent", "source": "News"}
            for i in range(3)
        ],
    }
    jobs = {
        "jobs_by_department": {"Engineering": 4, "Sales": 4, "HR": 4},
        "recent_postings": [{"title": f"R{i}"} for i in range(7)],
        "urgency_signals": [
            {"job_title": f"Urgent {i}", "signals": ["ASAP"]} for i in range(3)
        ],
        "tech_stack_signals": [{"technology": "AWS", "mention_count": 3}],
    }
    triggers = scorer.score_triggers(signals=signals, jobs=jobs)
    assert len(triggers) <= 3


def test_score_triggers_sorted_descending():
    scorer = make_scorer()
    signals = {
        "funding_events": [
            {"headline": "Funding", "date": "recent", "source": "News"}
        ],
        "leadership_changes": [
            {"headline": "New leader", "date": "90 days ago", "source": "News"}
        ],
    }
    jobs = {
        "jobs_by_department": {"Engineering": 4},
        "recent_postings": [],
        "urgency_signals": [],
        "tech_stack_signals": [],
    }
    triggers = scorer.score_triggers(signals=signals, jobs=jobs)
    scores = [t["score"] for t in triggers]
    assert scores == sorted(scores, reverse=True)
