"""Shared paths for the interview bank; independent of the working directory."""
import json
from pathlib import Path

INTERVIEW_DIR = Path(__file__).resolve().parent.parent
PROJECT_DIR = INTERVIEW_DIR.parent
ACTIVE_TOPICS_PATH = INTERVIEW_DIR / 'data' / 'active-topics.json'
QUESTIONS_DIR = INTERVIEW_DIR / 'data' / 'questions'
OVERRIDES_PATH = INTERVIEW_DIR / 'data' / 'overrides.json'
DATABASE_PATH = INTERVIEW_DIR / 'database' / 'interview.sqlite3'
REPORT_PATH = INTERVIEW_DIR / 'reports' / 'import-report.json'


def load_active_topics():
    active = json.loads(ACTIVE_TOPICS_PATH.read_text(encoding='utf-8'))['topic_ids']
    if (not active or any(not isinstance(topic, str) or not topic or
                          any(c not in 'abcdefghijklmnopqrstuvwxyz0123456789-' for c in topic)
                          for topic in active) or len(active) != len(set(active))):
        raise ValueError('Active topics must be a non-empty list of unique topic IDs')
    return active
