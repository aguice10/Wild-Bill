# Account Research Agent

A command-line tool that analyzes target accounts and delivers actionable sales intelligence: trigger events, recommended contacts, and personalized outreach angles. Completes in under 60 seconds what normally takes 10-15 minutes of manual research.

## Architecture

```
account-research-agent/
├── src/
│   ├── main.py                 # CLI entry point
│   ├── config.py               # Configuration and API keys
│   ├── research/
│   │   ├── company_signals.py  # News, funding, leadership changes
│   │   ├── job_scraper.py      # Job board parsing
│   │   └── contact_finder.py   # Contact identification logic
│   ├── intelligence/
│   │   ├── trigger_scorer.py   # Score and rank trigger events
│   │   └── pattern_matcher.py  # Identify hiring patterns
│   └── output/
│       ├── formatter.py        # Structure final deliverable
│       └── templates.py        # Output templates
├── tests/                      # Unit test suite
├── data/
│   ├── crm_history.json        # Past interactions (optional)
│   └── accounts.json           # Sample batch input
├── requirements.txt
├── .env.example
└── README.md
```

## Setup

1. Clone the repository and navigate to the project directory.

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure your API key:
   ```bash
   cp .env.example .env
   # Edit .env and set ANTHROPIC_API_KEY=sk-ant-...
   ```

## Usage

### Single Account Research

```bash
python src/main.py research \
  --company "Stripe" \
  --website "https://stripe.com" \
  --roles "Engineering" \
  --roles "Product" \
  --offering "technical recruiting for fintech" \
  --output ./stripe_report.txt
```

### JSON Output

```bash
python src/main.py research \
  --company "Airbnb" \
  --format json \
  --output ./airbnb_data.json
```

### Batch Processing

Provide a JSON file with a list of accounts (see `data/accounts.json` for the expected format):

```bash
python src/main.py batch \
  --accounts-file ./data/accounts.json \
  --output-dir ./reports
```

### CLI Options

| Flag | Short | Description |
|------|-------|-------------|
| `--company` | `-c` | Target company name (required) |
| `--website` | `-w` | Company website URL |
| `--roles` | `-r` | Target role keywords (repeatable) |
| `--offering` | `-o` | Your service offering for personalization |
| `--output` | `-f` | Output file path |
| `--format` | | Output format: `text` (default) or `json` |

## How It Works

1. **Company Signals** — Uses Claude with web search to gather recent news, funding rounds, leadership changes, and tech initiatives.
2. **Job Scraping** — Searches for open positions, extracts tech stack and urgency signals, and groups roles by department.
3. **Pattern Matching** — Classifies hiring velocity, growth stage, tech direction, org changes, and potential objections.
4. **Trigger Scoring** — Scores all events using a weighted formula (recency 40%, relevance 40%, urgency 20%) and surfaces the top triggers.
5. **Contact Recommendations** — Suggests multi-threading targets based on which departments are actively hiring.
6. **Report Generation** — Assembles triggers, contacts, a value hypothesis, a subject line, and risk mitigations into a single deliverable.

## Configuration

Scoring weights and output limits are controlled in `src/config.py`:

```python
# Scoring weights (must sum to 1.0)
RECENCY_WEIGHT  = 0.4
RELEVANCE_WEIGHT = 0.4
URGENCY_WEIGHT  = 0.2

# Output limits
MAX_TRIGGERS = 3
MAX_CONTACTS = 4
```

## Running Tests

```bash
pip install pytest
pytest tests/
```

## Future Enhancements

- CRM integration (Salesforce / HubSpot read/write)
- Contact enrichment via Apollo.io or ZoomInfo
- Scheduled monitoring with trigger alerts
- Personalized email draft generation
- Response-rate-driven scoring weight optimization
