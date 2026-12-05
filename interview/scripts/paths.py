"""Shared paths for the interview bank; independent of the working directory."""
import json
from pathlib import Path

INTERVIEW_DIR = Path(__file__).resolve().parent.parent
PROJECT_DIR = INTERVIEW_DIR.parent
SOURCES_DIR = INTERVIEW_DIR / 'sources'
CATALOG_PATH = SOURCES_DIR / 'catalog.json'
EXTRACTED_DIR = INTERVIEW_DIR / 'data' / 'extracted'
QUESTIONS_DIR = INTERVIEW_DIR / 'data' / 'questions'
OVERRIDES_PATH = INTERVIEW_DIR / 'data' / 'overrides.json'
DATABASE_PATH = INTERVIEW_DIR / 'database' / 'interview.sqlite3'
SCHEMA_PATH = INTERVIEW_DIR / 'database' / 'schema.sql'
REPORT_PATH = INTERVIEW_DIR / 'reports' / 'import-report.json'


def load_catalog():
    catalog = json.loads(CATALOG_PATH.read_text(encoding='utf-8'))
    ids = set()
    files = set()
    for source in catalog['sources']:
        topic = source['id']
        filename = source['file']
        if (not topic or any(c not in 'abcdefghijklmnopqrstuvwxyz0123456789-' for c in topic)
                or topic in ids):
            raise ValueError(f'Invalid or duplicate topic ID: {topic}')
        if Path(filename).name != filename or not filename.lower().endswith('.pdf') or filename in files:
            raise ValueError(f'Invalid or duplicate PDF filename: {filename}')
        ids.add(topic)
        files.add(filename)
    return catalog
