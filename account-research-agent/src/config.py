from dotenv import load_dotenv
import os

load_dotenv()


class Config:
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

    # Search preferences
    MAX_JOB_RESULTS = 20
    MAX_NEWS_RESULTS = 10
    TRIGGER_LOOKBACK_DAYS = 30

    # Scoring weights
    RECENCY_WEIGHT = 0.4
    RELEVANCE_WEIGHT = 0.4
    URGENCY_WEIGHT = 0.2

    # Output preferences
    MAX_TRIGGERS = 3
    MAX_CONTACTS = 4
