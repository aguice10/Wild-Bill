import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from output.templates import OutputTemplates


def sample_trigger(index=1):
    return {
        "headline": "10 open Engineering roles",
        "what_happened": "Posted 10 positions in Engineering",
        "why_it_matters": "Rapid team growth",
        "your_angle": "Specialized talent is scarce",
        "evidence": "10 roles in Engineering",
        "score": 8.6,
    }


def sample_contact(index=1):
    return {
        "suggested_title": "VP of Engineering",
        "role_type": "director_level",
        "why_contact": "Decision maker for engineering hires",
        "outreach_priority": "high",
        "search_tip": "Search LinkedIn for VP Engineering at CompanyCo",
    }


def sample_report_data():
    return {
        "company_name": "Acme Corp",
        "timestamp": "2026-02-04T12:00:00",
        "executive_summary": "Acme is aggressively hiring across Engineering.",
        "triggers": [sample_trigger()],
        "contacts": [sample_contact()],
        "value_hypothesis": "Because Acme is scaling, we can cut TTFP by 40%.",
        "risks": [
            {
                "description": "May have existing partners",
                "mitigation": "Lead with immediate value",
            }
        ],
        "subject_line": "Noticed Acme's hiring surge",
        "patterns": {
            "hiring_pattern": "aggressive_expansion",
            "growth_stage": "scale_up",
            "tech_direction": {"direction": "modernization"},
        },
        "total_jobs": 10,
    }


# --- format_trigger ---


def test_format_trigger_contains_headline():
    result = OutputTemplates.format_trigger(sample_trigger(), 1)
    assert "10 open Engineering roles" in result


def test_format_trigger_contains_index():
    result = OutputTemplates.format_trigger(sample_trigger(), 3)
    assert "Trigger #3:" in result


def test_format_trigger_contains_score():
    result = OutputTemplates.format_trigger(sample_trigger(), 1)
    assert "8.6/10" in result


def test_format_trigger_contains_all_fields():
    result = OutputTemplates.format_trigger(sample_trigger(), 1)
    assert "What:" in result
    assert "Why:" in result
    assert "Your Angle:" in result
    assert "Evidence:" in result
    assert "Score:" in result


# --- format_contact ---


def test_format_contact_contains_title():
    result = OutputTemplates.format_contact(sample_contact(), 1)
    assert "VP of Engineering" in result


def test_format_contact_contains_role_type():
    result = OutputTemplates.format_contact(sample_contact(), 2)
    assert "director_level" in result
    assert "Contact #2:" in result


def test_format_contact_contains_all_fields():
    result = OutputTemplates.format_contact(sample_contact(), 1)
    assert "Why:" in result
    assert "Priority:" in result
    assert "How to Find:" in result


# --- format_value_hypothesis ---


def test_format_value_hypothesis():
    result = OutputTemplates.format_value_hypothesis("Because X, we can Y.")
    assert "VALUE HYPOTHESIS:" in result
    assert "Because X, we can Y." in result


# --- format_full_report ---


def test_format_full_report_contains_company():
    result = OutputTemplates.format_full_report(sample_report_data())
    assert "ACCOUNT RESEARCH REPORT: Acme Corp" in result


def test_format_full_report_contains_all_sections():
    result = OutputTemplates.format_full_report(sample_report_data())
    assert "EXECUTIVE SUMMARY" in result
    assert "TOP TRIGGER EVENTS" in result
    assert "RECOMMENDED CONTACTS" in result
    assert "VALUE HYPOTHESIS" in result
    assert "POTENTIAL OBJECTIONS & MITIGATION" in result
    assert "RECOMMENDED SUBJECT LINE" in result
    assert "ACCOUNT INTELLIGENCE" in result


def test_format_full_report_contains_trigger_data():
    result = OutputTemplates.format_full_report(sample_report_data())
    assert "10 open Engineering roles" in result


def test_format_full_report_contains_contact_data():
    result = OutputTemplates.format_full_report(sample_report_data())
    assert "VP of Engineering" in result


def test_format_full_report_contains_subject_line():
    result = OutputTemplates.format_full_report(sample_report_data())
    assert "Noticed Acme's hiring surge" in result


def test_format_full_report_contains_intelligence():
    result = OutputTemplates.format_full_report(sample_report_data())
    assert "aggressive_expansion" in result
    assert "scale_up" in result
    assert "modernization" in result
    assert "Total Open Roles: 10" in result


def test_format_full_report_contains_risks():
    result = OutputTemplates.format_full_report(sample_report_data())
    assert "May have existing partners" in result
    assert "Lead with immediate value" in result


def test_format_full_report_empty_triggers():
    data = sample_report_data()
    data["triggers"] = []
    result = OutputTemplates.format_full_report(data)
    # Should still render the section header
    assert "TOP TRIGGER EVENTS" in result


def test_format_full_report_empty_contacts():
    data = sample_report_data()
    data["contacts"] = []
    result = OutputTemplates.format_full_report(data)
    assert "RECOMMENDED CONTACTS" in result
