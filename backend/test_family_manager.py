import sqlite3
import pytest

import backend.family_manager as fm


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    """Create an isolated temporary database."""

    db_path = tmp_path / "test_kinlogic.db"

    connection = sqlite3.connect(db_path)
    cursor = connection.cursor()

    cursor.executescript("""
        CREATE TABLE families (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        );

        CREATE TABLE persons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            gender TEXT NOT NULL,
            family_id INTEGER NOT NULL,
            UNIQUE(name, family_id)
        );

        CREATE TABLE relationships (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            parent_id INTEGER NOT NULL,
            child_id INTEGER NOT NULL,
            family_id INTEGER NOT NULL,
            UNIQUE(parent_id, child_id, family_id)
        );

        CREATE TABLE spouse_relationships (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            person1_id INTEGER NOT NULL,
            person2_id INTEGER NOT NULL,
            family_id INTEGER NOT NULL,
            UNIQUE(family_id, person1_id, person2_id)
        );

        INSERT INTO families (name)
        VALUES ('Test Family'), ('Second Test Family');

        INSERT INTO persons (name, gender, family_id)
        VALUES
            ('Ali', 'Male', 1),
            ('Fatima', 'Female', 1),
            ('Ahmed', 'Male', 1),
            ('Ayesha', 'Female', 1);
    """)

    connection.commit()
    connection.close()

    monkeypatch.setattr(fm, "DB_PATH", db_path)

    return db_path


def test_get_families(test_db):
    families = fm.get_families()

    assert len(families) == 2
    assert families[0][1] == "Test Family"


def test_create_family(test_db):
    success, message = fm.create_family("New Family")

    assert success is True

    families = fm.get_families()

    assert any(f[1] == "New Family" for f in families)


def test_create_duplicate_family(test_db):
    success, message = fm.create_family("Test Family")

    assert success is False
    assert "already exists" in message


def test_add_individual(test_db):
    success, message = fm.add_individual(
        "Hassan", "Male", 1
    )

    assert success is True


def test_add_invalid_gender(test_db):
    success, message = fm.add_individual(
        "Hassan", "Unknown", 1
    )

    assert success is False


def test_add_spouse(test_db):
    success, message = fm.add_spouse(
        "Sara", "Female", "Ahmed", 1
    )

    assert success is True

    connection = sqlite3.connect(test_db)
    cursor = connection.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM spouse_relationships"
    )

    assert cursor.fetchone()[0] == 1

    connection.close()


def test_add_spouse_same_gender(test_db):
    success, message = fm.add_spouse(
        "Hassan", "Male", "Ahmed", 1
    )

    assert success is False


def test_add_family_member(test_db):
    success, message = fm.add_family_member(
        "Bilal", "Male", "Ali", "Fatima", 1
    )

    assert success is True

    connection = sqlite3.connect(test_db)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM relationships
    """)

    assert cursor.fetchone()[0] == 2

    connection.close()


def test_add_parent(test_db):
    success, message = fm.add_parent(
        "Usman", "Male", "Ahmed", "Father", 1
    )

    assert success is True


def test_add_existing_parent(test_db):
    success, message = fm.add_existing_parent(
        "Ali", "Ahmed", "Father", 1
    )

    assert success is True


def test_prevent_duplicate_parent(test_db):
    fm.add_existing_parent(
        "Ali", "Ahmed", "Father", 1
    )

    success, message = fm.add_existing_parent(
        "Ali", "Ahmed", "Father", 1
    )

    assert success is False


def test_prevent_self_parent(test_db):
    success, message = fm.add_existing_parent(
        "Ali", "Ali", "Father", 1
    )

    assert success is False


def test_delete_member(test_db):
    success, message = fm.delete_member("Ayesha", 1)

    assert success is True

    connection = sqlite3.connect(test_db)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM persons
        WHERE name = 'Ayesha'
    """)

    assert cursor.fetchone()[0] == 0

    connection.close()


def test_delete_nonexistent_member(test_db):
    success, message = fm.delete_member(
        "Unknown", 1
    )

    assert success is False


def test_delete_family(test_db):
    success, message = fm.delete_family(2)

    assert success is True

    families = fm.get_families()

    assert len(families) == 1