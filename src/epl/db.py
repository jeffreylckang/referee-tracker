"""Neon connection for the EPL collector. DATABASE_URL is read from .env (never printed)."""
import os

import psycopg2
from dotenv import load_dotenv

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
load_dotenv(os.path.join(ROOT, ".env"))


def connect():
    return psycopg2.connect(os.environ["DATABASE_URL"], connect_timeout=15)

