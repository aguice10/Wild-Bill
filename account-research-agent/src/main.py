import click
import json
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))

from config import Config
from research.company_signals import CompanySignalsResearcher
from research.job_scraper import JobScraper
from research.contact_finder import ContactFinder
from intelligence.trigger_scorer import TriggerScorer
from intelligence.pattern_matcher import PatternMatcher
from output.formatter import ReportFormatter
from output.templates import OutputTemplates


@click.group()
def cli():
    """Account Research + Trigger Radar Agent"""
    pass


@cli.command()
@click.option("--company", "-c", required=True, help="Company name")
@click.option("--website", "-w", help="Company website URL")
@click.option(
    "--roles",
    "-r",
    multiple=True,
    help="Target role keywords (can specify multiple)",
)
@click.option(
    "--offering", "-o", help="Your service offering (for personalization)"
)
@click.option(
    "--output", "-f", type=click.Path(), help="Output file path (optional)"
)
@click.option(
    "--format",
    "fmt",
    type=click.Choice(["text", "json"]),
    default="text",
    help="Output format",
)
def research(company, website, roles, offering, output, fmt):
    """Research a target account and generate trigger report."""

    click.echo(f"\n Researching {company}...\n")

    # Initialize components
    config = Config()

    if not config.ANTHROPIC_API_KEY:
        click.echo("Error: ANTHROPIC_API_KEY not set in .env file", err=True)
        raise SystemExit(1)

    signals_researcher = CompanySignalsResearcher(config.ANTHROPIC_API_KEY)
    job_scraper = JobScraper(config.ANTHROPIC_API_KEY)
    contact_finder = ContactFinder(config.ANTHROPIC_API_KEY)
    trigger_scorer = TriggerScorer(config)
    pattern_matcher = PatternMatcher()
    report_formatter = ReportFormatter(config.ANTHROPIC_API_KEY)

    # Step 1: Gather company signals
    click.echo("Gathering company signals (news, funding, leadership)...")
    signals = signals_researcher.research_company(company, website)

    # Step 2: Scrape jobs
    click.echo("Analyzing job postings...")
    target_roles = list(roles) if roles else None
    jobs = job_scraper.fetch_jobs(company, target_roles)

    # Step 3: Analyze patterns
    click.echo("Identifying patterns and risks...")
    patterns = pattern_matcher.identify_patterns(jobs, signals)

    # Step 4: Score triggers
    click.echo("Scoring trigger events...")
    triggers = trigger_scorer.score_triggers(signals, jobs)

    # Step 5: Suggest contacts
    click.echo("Recommending contacts...")
    hiring_departments = list(jobs.get("jobs_by_department", {}).keys())
    contacts = contact_finder.suggest_contacts(company, hiring_departments)

    # Step 6: Generate report
    click.echo("Generating final report...\n")
    report_data = report_formatter.create_report(
        triggers, contacts, patterns, company, offering
    )

    # Output
    if fmt == "json":
        result = json.dumps(report_data, indent=2)
    else:
        result = OutputTemplates.format_full_report(report_data)

    if output:
        output_path = Path(output)
        output_path.write_text(result)
        click.echo(f"Report saved to: {output_path}")
    else:
        click.echo(result)

    click.echo("\nResearch complete!\n")


@cli.command()
@click.option(
    "--accounts-file",
    "-f",
    type=click.Path(exists=True),
    required=True,
    help="JSON file with list of accounts",
)
@click.option(
    "--output-dir",
    "-o",
    type=click.Path(),
    default="./reports",
    help="Output directory for reports",
)
def batch(accounts_file, output_dir):
    """Research multiple accounts from a JSON file."""

    # Load accounts
    with open(accounts_file, "r") as f:
        accounts = json.load(f)

    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)

    click.echo(f"\nProcessing {len(accounts)} accounts...\n")

    for i, account in enumerate(accounts, 1):
        company = account.get("company_name")
        website = account.get("website")

        click.echo(f"[{i}/{len(accounts)}] Researching {company}...")

        # Build output filename
        safe_name = company.replace(" ", "_").replace("/", "_")
        output_file = (
            output_path / f"{safe_name}_{datetime.now().strftime('%Y%m%d')}.txt"
        )

        # Invoke research via CliRunner
        from click.testing import CliRunner

        runner = CliRunner()
        args = ["--company", company, "--output", str(output_file)]
        if website:
            args.extend(["--website", website])

        result = runner.invoke(research, args)

        if result.exit_code == 0:
            click.echo(f"  Saved to {output_file}")
        else:
            click.echo(f"  Error processing {company}")

    click.echo("\nBatch processing complete!\n")


if __name__ == "__main__":
    cli()
