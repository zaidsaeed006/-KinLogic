from backend.supabase_client import get_supabase_client
from backend.auth import get_current_user


def get_client():
    return get_supabase_client()


def get_user_id():
    user = get_current_user()

    if not user:
        raise PermissionError("Please log in first.")

    return user.id


def get_families():
    """Return public demo and current user's private families."""

    response = (
        get_client()
        .table("families")
        .select("id, name, is_demo, owner_id")
        .order("name")
        .execute()
    )

    return [
        (family["id"], family["name"])
        for family in response.data
    ]


def get_family(family_id):
    response = (
        get_client()
        .table("families")
        .select("*")
        .eq("id", str(family_id))
        .limit(1)
        .execute()
    )

    return response.data[0] if response.data else None


def get_family_data(family_id):
    """Fetch members and relationships for one accessible family."""

    client = get_client()
    family_id = str(family_id)

    family = get_family(family_id)

    if not family:
        raise ValueError("Family not found or access denied.")

    persons = (
        client.table("persons")
        .select("*")
        .eq("family_id", family_id)
        .order("name")
        .execute()
        .data
    )

    relationships = (
        client.table("relationships")
        .select("*")
        .eq("family_id", family_id)
        .execute()
        .data
    )

    spouses = (
        client.table("spouse_relationships")
        .select("*")
        .eq("family_id", family_id)
        .execute()
        .data
    )

    return {
        "family": family,
        "persons": persons,
        "relationships": relationships,
        "spouse_relationships": spouses
    }


def create_family(name):
    """Create a private family owned by the logged-in user."""

    name = name.strip()

    if not name:
        raise ValueError("Family name cannot be empty.")

    user_id = get_user_id()

    response = (
        get_client()
        .table("families")
        .insert({
            "name": name,
            "owner_id": user_id,
            "is_demo": False
        })
        .execute()
    )

    return response.data[0]


def add_person(family_id, name, gender):
    """Add a person to an accessible private family."""

    family = get_family(family_id)

    if not family:
        raise ValueError("Family not found.")

    if family.get("is_demo"):
        raise PermissionError("Demo family is read-only.")

    name = name.strip()
    gender = gender.strip().capitalize()

    if not name:
        raise ValueError("Person name cannot be empty.")

    if gender not in ("Male", "Female"):
        raise ValueError("Gender must be Male or Female.")

    response = (
        get_client()
        .table("persons")
        .insert({
            "name": name,
            "gender": gender,
            "family_id": str(family_id)
        })
        .execute()
    )

    return response.data[0]


def add_parent_relationship(family_id, parent_id, child_id):
    """Create a parent-child relationship."""

    family = get_family(family_id)

    if not family:
        raise ValueError("Family not found.")

    if family.get("is_demo"):
        raise PermissionError("Demo family is read-only.")

    if str(parent_id) == str(child_id):
        raise ValueError("A person cannot be their own parent.")

    response = (
        get_client()
        .table("relationships")
        .insert({
            "parent_id": str(parent_id),
            "child_id": str(child_id),
            "family_id": str(family_id)
        })
        .execute()
    )

    return response.data[0]


def add_spouse_relationship(family_id, person1_id, person2_id):
    """Create a spouse relationship."""

    family = get_family(family_id)

    if not family:
        raise ValueError("Family not found.")

    if family.get("is_demo"):
        raise PermissionError("Demo family is read-only.")

    if str(person1_id) == str(person2_id):
        raise ValueError("A person cannot be their own spouse.")

    response = (
        get_client()
        .table("spouse_relationships")
        .insert({
            "person1_id": str(person1_id),
            "person2_id": str(person2_id),
            "family_id": str(family_id)
        })
        .execute()
    )

    return response.data[0]


def delete_person(family_id, person_id):
    """Delete a person from an accessible private family."""

    family = get_family(family_id)

    if not family:
        raise ValueError("Family not found.")

    if family.get("is_demo"):
        raise PermissionError("Demo family cannot be modified.")

    client = get_client()

    client.table("relationships").delete().eq(
        "family_id", str(family_id)
    ).or_(
        f"parent_id.eq.{person_id},child_id.eq.{person_id}"
    ).execute()

    client.table("spouse_relationships").delete().eq(
        "family_id", str(family_id)
    ).or_(
        f"person1_id.eq.{person_id},person2_id.eq.{person_id}"
    ).execute()

    return (
        client.table("persons")
        .delete()
        .eq("id", str(person_id))
        .eq("family_id", str(family_id))
        .execute()
    )


def delete_family(family_id):
    """Delete an accessible private family."""

    family = get_family(family_id)

    if not family:
        raise ValueError("Family not found.")

    if family.get("is_demo"):
        raise PermissionError("Khan Family demo cannot be deleted.")

    return (
        get_client()
        .table("families")
        .delete()
        .eq("id", str(family_id))
        .execute()
    )