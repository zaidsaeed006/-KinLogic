import pytest
from types import SimpleNamespace

import backend.prolog_engine as pe


FAMILY_ID = "11111111-1111-4111-8111-111111111111"


@pytest.fixture
def mock_family_data(monkeypatch):

    data = {
        "family": {
            "id": FAMILY_ID,
            "name": "Khan Family",
            "is_demo": True
        },

        "persons": [
            {
                "id": "person-1",
                "name": "Ali",
                "gender": "Male"
            },
            {
                "id": "person-2",
                "name": "Fatima",
                "gender": "Female"
            },
            {
                "id": "person-3",
                "name": "Usman",
                "gender": "Male"
            },
            {
                "id": "person-4",
                "name": "Nadia",
                "gender": "Female"
            },
            {
                "id": "person-5",
                "name": "Ahsan",
                "gender": "Male"
            }
        ],

        "relationships": [
            {
                "parent_id": "person-1",
                "child_id": "person-3"
            },
            {
                "parent_id": "person-2",
                "child_id": "person-3"
            },
            {
                "parent_id": "person-3",
                "child_id": "person-5"
            },
            {
                "parent_id": "person-4",
                "child_id": "person-5"
            }
        ],

        "spouse_relationships": []
    }

    monkeypatch.setattr(
        pe,
        "get_family_data",
        lambda family_id: data
    )

    return data


def test_load_facts(mock_family_data):

    facts, person_atoms = pe.load_facts(FAMILY_ID)

    assert "male(ali)." in facts
    assert "female(fatima)." in facts

    assert "parent(ali, usman)." in facts
    assert "parent(usman, ahsan)." in facts

    assert person_atoms["person-4"] == "nadia"


def test_aunt_relationship(mock_family_data, monkeypatch, tmp_path):
    """Verify that the aunt relationship query is constructed."""

    monkeypatch.setattr(pe, "SWIPL", "swipl")

    rules_file = tmp_path / "rules.pl"
    rules_file.write_text("% Test rules", encoding="utf-8")

    monkeypatch.setattr(pe, "RULES_PATH", rules_file)

    def mock_run(command, **kwargs):

        assert any(
            "aunt(X,ahsan)" in str(arg)
            for arg in command
        )

        return SimpleNamespace(
            returncode=0,
            stdout="[nadia]\n",
            stderr=""
        )

    monkeypatch.setattr(pe.subprocess, "run", mock_run)

    result = pe.run_query("aunt", "Ahsan", FAMILY_ID)

    assert "nadia" in result


def test_father_relationship(mock_family_data, monkeypatch, tmp_path):
    """Verify that the father relationship query is constructed."""

    monkeypatch.setattr(pe, "SWIPL", "swipl")

    rules_file = tmp_path / "rules.pl"
    rules_file.write_text("% Test rules", encoding="utf-8")

    monkeypatch.setattr(pe, "RULES_PATH", rules_file)

    def mock_run(command, **kwargs):

        assert any(
            "father(X,usman)" in str(arg)
            for arg in command
        )

        return SimpleNamespace(
            returncode=0,
            stdout="[ali]\n",
            stderr=""
        )

    monkeypatch.setattr(pe.subprocess, "run", mock_run)

    result = pe.run_query("father", "Usman", FAMILY_ID)

    assert "ali" in result


def test_invalid_relationship():

    result = pe.run_query(
        "invalid_predicate",
        "Ahsan",
        FAMILY_ID
    )

    assert result == "Invalid relationship"


def test_invalid_person_name():

    result = pe.run_query(
        "aunt",
        "Ahsan123",
        FAMILY_ID
    )

    assert result == "Invalid person name"