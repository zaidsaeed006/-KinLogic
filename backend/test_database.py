import sqlite3
from pathlib import Path

import pytest

# Project database path
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "kinlogic.db"


@pytest.fixture
def connection():
    """Create a database connection for testing."""
    assert DB_PATH.exists(), "Database file does not exist!"

    conn = sqlite3.connect(DB_PATH)
    yield conn
    conn.close()


def test_database_exists():
    """Check whether database file exists."""
    assert DB_PATH.exists()


def test_database_connection(connection):
    """Check whether database connection works."""
    cursor = connection.cursor()
    cursor.execute("SELECT 1")
    assert cursor.fetchone()[0] == 1


def test_persons_table(connection):
    """Check whether persons table exists."""
    cursor = connection.cursor()
    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type='table' AND name='persons'
    """)
    assert cursor.fetchone() is not None


def test_families_table(connection):
    """Check whether families table exists."""
    cursor = connection.cursor()
    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type='table' AND name='families'
    """)
    assert cursor.fetchone() is not None


def test_relationships_table(connection):
    """Check whether relationships table exists."""
    cursor = connection.cursor()
    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type='table' AND name='relationships'
    """)
    assert cursor.fetchone() is not None


def test_persons_exist(connection):
    """Check whether family members exist."""
    cursor = connection.cursor()
    cursor.execute("SELECT COUNT(*) FROM persons")
    assert cursor.fetchone()[0] > 0


def test_families_exist(connection):
    """Check whether families exist."""
    cursor = connection.cursor()
    cursor.execute("SELECT COUNT(*) FROM families")
    assert cursor.fetchone()[0] > 0


def test_relationships_table_accessible(connection):
    """Check whether relationships can be queried."""
    cursor = connection.cursor()
    cursor.execute("SELECT COUNT(*) FROM relationships")
    assert cursor.fetchone()[0] >= 0


def test_person_gender_values(connection):
    """Check that stored gender values are valid."""
    cursor = connection.cursor()
    cursor.execute("SELECT DISTINCT gender FROM persons")
    genders = {row[0] for row in cursor.fetchall()}

    assert genders.issubset({"Male", "Female"})