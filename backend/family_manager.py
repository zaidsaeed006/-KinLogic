from backend.supabase_client import get_supabase_client

from backend.supabase_repository import (
    get_families as repository_get_families,
    get_family,
    get_family_data,
    create_family as repository_create_family,
    add_person,
    add_parent_relationship,
    add_spouse_relationship,
    delete_person,
    delete_family as repository_delete_family,
)


# =====================================
# DATABASE / FAMILY HELPERS
# =====================================

def get_connection():
    return get_supabase_client()


def _get_family_data(family_id):
    return get_family_data(family_id)


def _get_person(name, family_id):

    if not name:
        return None

    data = _get_family_data(family_id)

    for person in data["persons"]:

        if person["name"].lower() == name.strip().lower():
            return person

    return None


def _check_editable_family(family_id):

    family = get_family(family_id)

    if not family:
        return False, "Selected family does not exist."

    if family.get("is_demo"):
        return False, "Khan Family demo is read-only."

    return True, family


def _cleanup_person_relationships(family_id, person_id):

    client = get_connection()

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


# =====================================
# GET FAMILIES
# =====================================

def get_families():

    try:
        return repository_get_families()

    except Exception as error:
        print(f"Family loading error: {error}")
        return []


# =====================================
# CREATE FAMILY
# =====================================

def create_family(name):

    name = name.strip()

    if not name:
        return False, "Please enter a family name."

    try:

        repository_create_family(name)

        return True, f"{name} created successfully!"

    except Exception as error:

        message = str(error)

        if "duplicate" in message.lower() or "unique" in message.lower():
            return False, "This family name already exists."

        return False, message


# =====================================
# VALIDATE MEMBER
# =====================================

def validate_member(name, gender):

    name = name.strip()

    if not name:
        return False, "Please enter a member name."

    if not name.replace(" ", "").isalpha():
        return False, "Name must contain letters only."

    if gender not in ["Male", "Female"]:
        return False, "Invalid gender."

    return True, name


# =====================================
# ADD INDIVIDUAL
# =====================================

def add_individual(name, gender, family_id):

    valid, result = validate_member(name, gender)

    if not valid:
        return False, result

    try:

        editable, message = _check_editable_family(family_id)

        if not editable:
            return False, message

        add_person(family_id, result, gender)

        return True, f"{result} added successfully!"

    except Exception as error:
        return False, str(error)


# =====================================
# ADD CHILD
# =====================================

def add_family_member(name, gender, father, mother, family_id):

    valid, result = validate_member(name, gender)

    if not valid:
        return False, result

    name = result

    if not father or not mother:
        return False, "Select both father and mother."

    if father == mother:
        return False, "Father and mother cannot be the same person."

    try:

        editable, message = _check_editable_family(family_id)

        if not editable:
            return False, message

        father_record = _get_person(father, family_id)

        mother_record = _get_person(mother, family_id)

        if not father_record:
            return False, "Father not found."

        if father_record["gender"] != "Male":
            return False, "Selected father must be male."

        if not mother_record:
            return False, "Mother not found."

        if mother_record["gender"] != "Female":
            return False, "Selected mother must be female."

        child = add_person(family_id, name, gender)

        try:

            add_parent_relationship(
                family_id,
                father_record["id"],
                child["id"]
            )

            add_parent_relationship(
                family_id,
                mother_record["id"],
                child["id"]
            )

        except Exception:

            _cleanup_person_relationships(
                family_id,
                child["id"]
            )

            get_connection().table("persons").delete().eq(
                "id", child["id"]
            ).eq(
                "family_id", str(family_id)
            ).execute()

            raise

        return True, f"{name} added successfully!"

    except Exception as error:
        return False, str(error)


# =====================================
# ADD NEW SPOUSE
# =====================================

def add_spouse(name, gender, person_name, family_id):

    valid, result = validate_member(name, gender)

    if not valid:
        return False, result

    name = result

    try:

        editable, message = _check_editable_family(family_id)

        if not editable:
            return False, message

        person = _get_person(person_name, family_id)

        if not person:
            return False, "Selected person not found."

        if person["gender"] == gender:
            return False, "Spouses must have different genders."

        spouse = add_person(family_id, name, gender)

        try:

            first_id, second_id = sorted([
                person["id"],
                spouse["id"]
            ])

            add_spouse_relationship(
                family_id,
                first_id,
                second_id
            )

        except Exception:

            get_connection().table("persons").delete().eq(
                "id", spouse["id"]
            ).eq(
                "family_id", str(family_id)
            ).execute()

            raise

        return True, f"{name} added as spouse successfully!"

    except Exception as error:
        return False, str(error)


# =====================================
# ADD EXISTING MEMBER AS SPOUSE
# =====================================

def add_existing_spouse(person1_name, person2_name, family_id):

    if not person1_name or not person2_name:
        return False, "Select both family members."

    if person1_name.strip().lower() == person2_name.strip().lower():
        return False, "A member cannot be their own spouse."

    try:

        editable, message = _check_editable_family(family_id)

        if not editable:
            return False, message

        person1 = _get_person(person1_name, family_id)

        person2 = _get_person(person2_name, family_id)

        if not person1 or not person2:
            return False, "One or both members were not found."

        if person1["gender"] == person2["gender"]:
            return False, "Husband and wife must have different genders."

        data = _get_family_data(family_id)

        for relationship in data["spouse_relationships"]:

            existing_pair = {
                relationship["person1_id"],
                relationship["person2_id"]
            }

            selected_pair = {
                person1["id"],
                person2["id"]
            }

            if existing_pair == selected_pair:
                return False, "These members are already spouses."

        first_id, second_id = sorted([
            person1["id"],
            person2["id"]
        ])

        add_spouse_relationship(
            family_id,
            first_id,
            second_id
        )

        return True, (
            f"{person1_name} and {person2_name} "
            "are now linked as spouses!"
        )

    except Exception as error:
        return False, str(error)


# =====================================
# ADD NEW PARENT
# =====================================

def add_parent(name, gender, child_name, parent_role, family_id):

    valid, result = validate_member(name, gender)

    if not valid:
        return False, result

    name = result

    if parent_role not in ["Father", "Mother"]:
        return False, "Invalid parent role."

    required_gender = {
        "Father": "Male",
        "Mother": "Female"
    }

    if gender != required_gender[parent_role]:
        return False, f"{parent_role} must be {required_gender[parent_role]}."

    try:

        editable, message = _check_editable_family(family_id)

        if not editable:
            return False, message

        child = _get_person(child_name, family_id)

        if not child:
            return False, "Selected family member not found."

        data = _get_family_data(family_id)

        for relationship in data["relationships"]:

            if relationship["child_id"] == child["id"]:

                parent = next(
                    (
                        person for person in data["persons"]
                        if person["id"] == relationship["parent_id"]
                    ),
                    None
                )

                if parent and parent["gender"] == required_gender[parent_role]:
                    return False, f"This member already has a {parent_role.lower()}."

        parent = add_person(family_id, name, gender)

        try:

            add_parent_relationship(
                family_id,
                parent["id"],
                child["id"]
            )

        except Exception:

            get_connection().table("persons").delete().eq(
                "id", parent["id"]
            ).eq(
                "family_id", str(family_id)
            ).execute()

            raise

        return True, f"{name} added as {parent_role.lower()} successfully!"

    except Exception as error:
        return False, str(error)


# =====================================
# ADD EXISTING MEMBER AS PARENT
# =====================================

def add_existing_parent(parent_name, child_name, parent_role, family_id):

    if parent_role not in ["Father", "Mother"]:
        return False, "Invalid parent role."

    if not parent_name or not child_name:
        return False, "Select both family members."

    if parent_name.strip().lower() == child_name.strip().lower():
        return False, "A member cannot be their own parent."

    required_gender = {
        "Father": "Male",
        "Mother": "Female"
    }

    try:

        editable, message = _check_editable_family(family_id)

        if not editable:
            return False, message

        parent = _get_person(parent_name, family_id)

        child = _get_person(child_name, family_id)

        if not parent or not child:
            return False, "Selected member not found."

        if parent["gender"] != required_gender[parent_role]:
            return False, f"Selected parent must be {required_gender[parent_role]}."

        data = _get_family_data(family_id)

        for relationship in data["relationships"]:

            if (
                relationship["parent_id"] == parent["id"]
                and relationship["child_id"] == child["id"]
            ):
                return False, "This parent relationship already exists."

            if relationship["child_id"] == child["id"]:

                existing_parent = next(
                    (
                        person for person in data["persons"]
                        if person["id"] == relationship["parent_id"]
                    ),
                    None
                )

                if (
                    existing_parent
                    and existing_parent["gender"] == required_gender[parent_role]
                ):
                    return False, f"This member already has a {parent_role.lower()}."

        # Prevent ancestry cycles.

        descendants = set()
        frontier = {child["id"]}

        while frontier:

            current = frontier.pop()

            for relationship in data["relationships"]:

                if relationship["parent_id"] == current:

                    descendant = relationship["child_id"]

                    if descendant not in descendants:
                        descendants.add(descendant)
                        frontier.add(descendant)

        if parent["id"] in descendants:
            return False, "This relationship would create a family cycle."

        add_parent_relationship(
            family_id,
            parent["id"],
            child["id"]
        )

        return True, f"{parent_name} added as {parent_role.lower()} of {child_name}!"

    except Exception as error:
        return False, str(error)


# =====================================
# DELETE FAMILY MEMBER
# =====================================

def delete_member(member_name, family_id):

    try:

        editable, message = _check_editable_family(family_id)

        if not editable:
            return False, message

        member = _get_person(member_name, family_id)

        if not member:
            return False, "Member not found."

        data = _get_family_data(family_id)

        if len(data["persons"]) <= 1:
            return False, "Cannot delete the last family member."

        delete_person(family_id, member["id"])

        return True, f"{member_name} deleted successfully!"

    except Exception as error:
        return False, str(error)


# =====================================
# DELETE FAMILY
# =====================================

def delete_family(family_id):

    try:

        family = get_family(family_id)

        if not family:
            return False, "Family not found."

        if family.get("is_demo"):
            return False, "Khan Family demo cannot be deleted."

        repository_delete_family(family_id)

        return True, f"{family['name']} deleted successfully!"

    except Exception as error:
        return False, str(error)


if __name__ == "__main__":
    print("KinLogic Supabase Family Manager Ready!")