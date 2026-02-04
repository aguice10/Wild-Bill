import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from intelligence.pattern_matcher import PatternMatcher


def make_matcher():
    return PatternMatcher()


# --- _analyze_hiring_pattern ---


def test_hiring_pattern_limited():
    m = make_matcher()
    assert m._analyze_hiring_pattern({}) == "limited_hiring"
    assert m._analyze_hiring_pattern({"jobs_by_department": {}}) == "limited_hiring"


def test_hiring_pattern_aggressive_expansion():
    m = make_matcher()
    jobs = {"jobs_by_department": {"Eng": 8, "Sales": 4, "HR": 3}, "total_jobs_found": 15}
    assert m._analyze_hiring_pattern(jobs) == "aggressive_expansion"


def test_hiring_pattern_department_buildout():
    m = make_matcher()
    jobs = {"jobs_by_department": {"Engineering": 6}, "total_jobs_found": 6}
    assert m._analyze_hiring_pattern(jobs) == "department_buildout"


def test_hiring_pattern_broad_hiring():
    m = make_matcher()
    jobs = {
        "jobs_by_department": {"Eng": 2, "Sales": 2, "HR": 2, "Marketing": 2},
        "total_jobs_found": 8,
    }
    assert m._analyze_hiring_pattern(jobs) == "broad_hiring"


def test_hiring_pattern_steady_growth():
    m = make_matcher()
    jobs = {"jobs_by_department": {"Engineering": 2, "Sales": 1}, "total_jobs_found": 3}
    assert m._analyze_hiring_pattern(jobs) == "steady_growth"


def test_hiring_pattern_selective():
    m = make_matcher()
    jobs = {"jobs_by_department": {"Engineering": 1}, "total_jobs_found": 1}
    assert m._analyze_hiring_pattern(jobs) == "selective_hiring"


# --- _infer_growth_stage ---


def test_growth_stage_scale_up():
    m = make_matcher()
    jobs = {"total_jobs_found": 12}
    signals = {"funding_events": [{"headline": "Series C"}], "leadership_changes": []}
    assert m._infer_growth_stage(jobs, signals) == "scale_up"


def test_growth_stage_transformation():
    m = make_matcher()
    jobs = {"total_jobs_found": 7}
    signals = {"funding_events": [], "leadership_changes": [{"headline": "New CEO"}]}
    assert m._infer_growth_stage(jobs, signals) == "transformation"


def test_growth_stage_rapid_growth():
    m = make_matcher()
    jobs = {"total_jobs_found": 18}
    signals = {"funding_events": [], "leadership_changes": []}
    assert m._infer_growth_stage(jobs, signals) == "rapid_growth"


def test_growth_stage_steady():
    m = make_matcher()
    jobs = {"total_jobs_found": 6}
    signals = {"funding_events": [], "leadership_changes": []}
    assert m._infer_growth_stage(jobs, signals) == "steady_growth"


def test_growth_stage_stable_mature():
    m = make_matcher()
    jobs = {"total_jobs_found": 2}
    signals = {"funding_events": [], "leadership_changes": []}
    assert m._infer_growth_stage(jobs, signals) == "stable_mature"


# --- _analyze_tech_direction ---


def test_tech_direction_unknown():
    m = make_matcher()
    result = m._analyze_tech_direction({"tech_stack_signals": []})
    assert result["direction"] == "unknown"
    assert result["technologies"] == []


def test_tech_direction_modernization():
    m = make_matcher()
    jobs = {
        "tech_stack_signals": [
            {"technology": "AWS", "mention_count": 3},
            {"technology": "Kubernetes", "mention_count": 2},
            {"technology": "React", "mention_count": 2},
        ]
    }
    result = m._analyze_tech_direction(jobs)
    assert result["direction"] == "modernization"
    assert result["signal_strength"] == "strong"


def test_tech_direction_maintaining_legacy():
    m = make_matcher()
    jobs = {
        "tech_stack_signals": [
            {"technology": "Oracle", "mention_count": 4},
            {"technology": "Mainframe", "mention_count": 2},
        ]
    }
    result = m._analyze_tech_direction(jobs)
    assert result["direction"] == "maintaining_legacy"


def test_tech_direction_mixed():
    m = make_matcher()
    jobs = {
        "tech_stack_signals": [
            {"technology": "AWS", "mention_count": 2},
            {"technology": "Java", "mention_count": 2},
        ]
    }
    result = m._analyze_tech_direction(jobs)
    assert result["direction"] == "mixed_stack"


# --- _analyze_org_changes ---


def test_org_changes_stable():
    m = make_matcher()
    signals = {"leadership_changes": [], "funding_events": [], "tech_initiatives": []}
    assert m._analyze_org_changes(signals) == ["stable_organization"]


def test_org_changes_all():
    m = make_matcher()
    signals = {
        "leadership_changes": [{"headline": "New VP"}],
        "funding_events": [{"headline": "Series A"}],
        "tech_initiatives": [{"headline": "Cloud migration"}],
    }
    result = m._analyze_org_changes(signals)
    assert "new_leadership" in result
    assert "capital_influx" in result
    assert "technology_transformation" in result


# --- _identify_risks ---


def test_risks_internal_recruiting():
    m = make_matcher()
    jobs = {
        "recent_postings": [{"title": "Senior Recruiter"}],
        "jobs_by_department": {"HR": 2},
        "total_jobs_found": 2,
    }
    risks = m._identify_risks(jobs, {})
    types = [r["risk_type"] for r in risks]
    assert "internal_recruiting" in types


def test_risks_budget_constraint():
    m = make_matcher()
    jobs = {
        "recent_postings": [{"title": "Software Engineer"}],
        "jobs_by_department": {"Engineering": 1},
        "total_jobs_found": 1,
    }
    risks = m._identify_risks(jobs, {})
    types = [r["risk_type"] for r in risks]
    assert "budget_constraint" in types


def test_risks_default_timing():
    m = make_matcher()
    # Enough jobs to avoid selective_hiring, no recruiter titles
    jobs = {
        "recent_postings": [{"title": "Engineer"}, {"title": "Designer"}],
        "jobs_by_department": {"Engineering": 2, "Design": 1},
        "total_jobs_found": 3,
    }
    risks = m._identify_risks(jobs, {})
    types = [r["risk_type"] for r in risks]
    assert "timing" in types


# --- identify_patterns (integration) ---


def test_identify_patterns_returns_all_keys():
    m = make_matcher()
    jobs = {
        "jobs_by_department": {"Engineering": 3},
        "total_jobs_found": 3,
        "recent_postings": [],
        "tech_stack_signals": [],
    }
    signals = {
        "funding_events": [],
        "leadership_changes": [],
        "tech_initiatives": [],
    }
    result = m.identify_patterns(jobs, signals)
    assert "hiring_pattern" in result
    assert "growth_stage" in result
    assert "tech_direction" in result
    assert "organizational_changes" in result
    assert "risk_signals" in result
