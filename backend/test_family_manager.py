import pytest
import backend.family_manager as fm


FAMILY_ID = "11111111-1111-4111-8111-111111111111"
SECOND_FAMILY_ID = "22222222-2222-4222-8222-222222222222"


@pytest.fixture
def test_db(monkeypatch):
    """Create isolated mock data without connecting to Supabase."""

    state = {
        "families": [
            {
                "id": FAMILY_ID,
                "name": "Test Family",
                "is_demo": False,
                "owner_id": "test-user"
            },
            {
                "id": SECOND_FAMILY_ID,
                "name": "Second Test Family",
                "is_demo": False,
                "owner_id": "test-user"
            }
        ],
        "persons": [
            {
                "id": "person-1",
                "name": "Ali",
                "gender": "Male",
                "family_id": FAMILY_ID
            },
            {
                "id": "person-2",
                "name": "Fatima",
                "gender": "Female",
                "family_id": FAMILY_ID
            },
            {
                "id": "person-3",
                "name": "Ahmed",
                "gender": "Male",
                "family_id": FAMILY_ID
            },
            {
                "id": "person-4",
                "name": "Ayesha",
                "gender": "Female",
                "family_id": FAMILY_ID
            }
        ],
        "relationships": [],
        "spouse_relationships": [],
        "next_person_id": 5
    }

    def get_family(family_id):
        return next(
            (
                family for family in state["families"]
                if str(family["id"]) == str(family_id)
            ),
            None
        )

    def get_family_data(family_id):
        family = get_family(family_id)

        if not family:
            raise ValueError("Family not found.")

        return {
            "family": family,
            "persons": [
                p for p in state["persons"]
                if p["family_id"] == str(family_id)
            ],
            "relationships": [
                r for r in state["relationships"]
                if r["family_id"] == str(family_id)
            ],
            "spouse_relationships": [
                r for r in state["spouse_relationships"]
                if r["family_id"] == str(family_id)
            ]
        }

    def get_families():
        return [
            (f["id"], f["name"])
            for f in state["families"]
        ]

    def create_family(name):
        if any(
            f["name"].lower() == name.lower()
            for f in state["families"]
        ):
            raise ValueError("duplicate family name")

        family = {
            "id": f"family-{len(state['families']) + 1}",
            "name": name,
            "is_demo": False,
            "owner_id": "test-user"
        }

        state["families"].append(family)
        return family

    def add_person(family_id, name, gender):
        if not get_family(family_id):
            raise ValueError("Family not found.")

        person = {
            "id": f"person-{state['next_person_id']}",
            "name": name,
            "gender": gender,
            "family_id": str(family_id)
        }

        state["next_person_id"] += 1
        state["persons"].append(person)

        return person

    def add_parent_relationship(family_id, parent_id, child_id):
        relationship = {
            "parent_id": parent_id,
            "child_id": child_id,
            "family_id": str(family_id)
        }

        state["relationships"].append(relationship)
        return relationship

    def add_spouse_relationship(family_id, person1_id, person2_id):
        relationship = {
            "person1_id": person1_id,
            "person2_id": person2_id,
            "family_id": str(family_id)
        }

        state["spouse_relationships"].append(relationship)
        return relationship

    def delete_person(family_id, person_id):
        state["persons"] = [
            p for p in state["persons"]
            if not (
                p["id"] == person_id
                and p["family_id"] == str(family_id)
            )
        ]

        state["relationships"] = [
            r for r in state["relationships"]
            if not (
                r["family_id"] == str(family_id)
                and person_id in (
                    r["parent_id"],
                    r["child_id"]
                )
            )
        ]

        state["spouse_relationships"] = [
            r for r in state["spouse_relationships"]
            if not (
                r["family_id"] == str(family_id)
                and person_id in (
                    r["person1_id"],
                    r["person2_id"]
                )
            )
        ]

    def delete_family(family_id):
        state["families"] = [
            f for f in state["families"]
            if str(f["id"]) != str(family_id)
        ]

        state["persons"] = [
            p for p in state["persons"]
            if p["family_id"] != str(family_id)
        ]

        state["relationships"] = [
            r for r in state["relationships"]
            if r["family_id"] != str(family_id)
        ]

        state["spouse_relationships"] = [
            r for r in state["spouse_relationships"]
            if r["family_id"] != str(family_id)
        ]

    monkeypatch.setattr(fm, "repository_get_families", get_families)
    monkeypatch.setattr(fm, "get_family", get_family)
    monkeypatch.setattr(fm, "get_family_data", get_family_data)
    monkeypatch.setattr(fm, "repository_create_family", create_family)
    monkeypatch.setattr(fm, "add_person", add_person)
    monkeypatch.setattr(fm, "add_parent_relationship", add_parent_relationship)
    monkeypatch.setattr(fm, "add_spouse_relationship", add_spouse_relationship)
    monkeypatch.setattr(fm, "delete_person", delete_person)
    monkeypatch.setattr(fm, "repository_delete_family", delete_family)

    return state


def test_get_families(test_db):
    families = fm.get_families()

    assert len(families) == 2
    assert families[0][1] == "Test Family"


def test_create_family(test_db):
    success, message = fm.create_family("New Family")

    assert success is True
    assert any(
        f["name"] == "New Family"
        for f in test_db["families"]
    )


def test_create_duplicate_family(test_db):
    success, message = fm.create_family("Test Family")

    assert success is False
    assert "already exists" in message


def test_add_individual(test_db):
    success, message = fm.add_individual(
        "Hassan", "Male", FAMILY_ID
    )

    assert success is True

    assert any(
        p["name"] == "Hassan"
        for p in test_db["persons"]
    )


def test_add_invalid_gender(test_db):
    success, message = fm.add_individual(
        "Hassan", "Unknown", FAMILY_ID
    )

    assert success is False


def test_add_spouse(test_db):
    success, message = fm.add_spouse(
        "Sara", "Female", "Ahmed", FAMILY_ID
    )

    assert success is True
    assert len(test_db["spouse_relationships"]) == 1


def test_add_spouse_same_gender(test_db):
    success, message = fm.add_spouse(
        "Hassan", "Male", "Ahmed", FAMILY_ID
    )

    assert success is False


def test_add_family_member(test_db):
    success, message = fm.add_family_member(
        "Bilal", "Male", "Ali", "Fatima", FAMILY_ID
    )

    assert success is True
    assert len(test_db["relationships"]) == 2


def test_add_parent(test_db):
    success, message = fm.add_parent(
        "Usman", "Male", "Ahmed", "Father", FAMILY_ID
    )

    assert success is True


def test_add_existing_parent(test_db):
    success, message = fm.add_existing_parent(
        "Ali", "Ahmed", "Father", FAMILY_ID
    )

    assert success is True


def test_prevent_duplicate_parent(test_db):
    fm.add_existing_parent(
        "Ali", "Ahmed", "Father", FAMILY_ID
    )

    success, message = fm.add_existing_parent(
        "Ali", "Ahmed", "Father", FAMILY_ID
    )

    assert success is False


def test_prevent_self_parent(test_db):
    success, message = fm.add_existing_parent(
        "Ali", "Ali", "Father", FAMILY_ID
    )

    assert success is False


def test_delete_member(test_db):
    success, message = fm.delete_member(
        "Ayesha", FAMILY_ID
    )

    assert success is True

    assert not any(
        p["name"] == "Ayesha"
        for p in test_db["persons"]
    )


def test_delete_nonexistent_member(test_db):
    success, message = fm.delete_member(
        "Unknown", FAMILY_ID
    )

    assert success is False


def test_delete_family(test_db):
    success, message = fm.delete_family(SECOND_FAMILY_ID)

    assert success is True

    assert len(test_db["families"]) == 1