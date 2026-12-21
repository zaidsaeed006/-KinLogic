
import sqlite3
from pathlib import Path
from backend.config import DB_PATH

BASE_DIR = Path(__file__).resolve().parent.parent



# =====================================
# DATABASE CONNECTION
# =====================================

def get_connection():
    return sqlite3.connect(DB_PATH)


# =====================================
# GET FAMILIES
# =====================================

def get_families():

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT id, name
            FROM families
            ORDER BY id
        """)

        return cursor.fetchall()

    finally:
        connection.close()


# =====================================
# CREATE FAMILY
# =====================================

def create_family(name):

    name = name.strip()

    if not name:
        return False, "Please enter a family name."

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute("""
            INSERT INTO families (name)
            VALUES (?)
        """, (name,))

        connection.commit()

        return True, f"{name} created successfully!"

    except sqlite3.IntegrityError:

        connection.rollback()

        return False, "This family name already exists."

    except Exception as error:

        connection.rollback()

        return False, str(error)

    finally:
        connection.close()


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

    name = result

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute("""
            SELECT id
            FROM families
            WHERE id = ?
        """, (family_id,))

        if not cursor.fetchone():
            return False, "Selected family does not exist."

        cursor.execute("""
            INSERT INTO persons (name, gender, family_id)
            VALUES (?, ?, ?)
        """, (name, gender, family_id))

        connection.commit()

        return True, f"{name} added successfully!"

    except sqlite3.IntegrityError:

        connection.rollback()

        return False, "This member already exists in the selected family."

    except Exception as error:

        connection.rollback()

        return False, str(error)

    finally:
        connection.close()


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

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute("""
            SELECT id, gender
            FROM persons
            WHERE name = ? AND family_id = ?
        """, (father, family_id))

        father_record = cursor.fetchone()

        if not father_record:
            return False, "Father not found in selected family."

        father_id, father_gender = father_record

        if father_gender != "Male":
            return False, "Selected father must be male."

        cursor.execute("""
            SELECT id, gender
            FROM persons
            WHERE name = ? AND family_id = ?
        """, (mother, family_id))

        mother_record = cursor.fetchone()

        if not mother_record:
            return False, "Mother not found in selected family."

        mother_id, mother_gender = mother_record

        if mother_gender != "Female":
            return False, "Selected mother must be female."

        cursor.execute("""
            INSERT INTO persons (name, gender, family_id)
            VALUES (?, ?, ?)
        """, (name, gender, family_id))

        child_id = cursor.lastrowid

        cursor.execute("""
            INSERT INTO relationships
                (parent_id, child_id, family_id)
            VALUES (?, ?, ?)
        """, (father_id, child_id, family_id))

        cursor.execute("""
            INSERT INTO relationships
                (parent_id, child_id, family_id)
            VALUES (?, ?, ?)
        """, (mother_id, child_id, family_id))

        connection.commit()

        return True, f"{name} added successfully!"

    except sqlite3.IntegrityError:

        connection.rollback()

        return False, "Member already exists or relationship is invalid."

    except Exception as error:

        connection.rollback()

        return False, str(error)

    finally:
        connection.close()


# =====================================
# ADD SPOUSE
# =====================================

def add_spouse(name, gender, person_name, family_id):

    valid, result = validate_member(name, gender)

    if not valid:
        return False, result

    name = result

    if not person_name:
        return False, "Please select a family member."

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute("""
            SELECT id, gender
            FROM persons
            WHERE name = ? AND family_id = ?
        """, (person_name, family_id))

        person = cursor.fetchone()

        if not person:
            return False, "Selected person not found."

        person_id, person_gender = person

        if person_gender == gender:
            return False, "Spouses must have different genders."

        cursor.execute("""
            INSERT INTO persons (name, gender, family_id)
            VALUES (?, ?, ?)
        """, (name, gender, family_id))

        spouse_id = cursor.lastrowid

        first_id = min(person_id, spouse_id)
        second_id = max(person_id, spouse_id)

        cursor.execute("""
            INSERT INTO spouse_relationships
                (person1_id, person2_id, family_id)
            VALUES (?, ?, ?)
        """, (first_id, second_id, family_id))

        connection.commit()

        return True, f"{name} added as spouse successfully!"

    except sqlite3.IntegrityError:

        connection.rollback()

        return False, "Member already exists or spouse relationship is invalid."

    except Exception as error:

        connection.rollback()

        return False, str(error)

    finally:
        connection.close()


# =====================================
# ADD NEW PARENT
# =====================================

def add_parent(name, gender, child_name, parent_role, family_id):

    valid, result = validate_member(name, gender)

    if not valid:
        return False, result

    name = result

    if not child_name:
        return False, "Please select a family member."

    if parent_role not in ["Father", "Mother"]:
        return False, "Invalid parent role."

    required_gender = {
        "Father": "Male",
        "Mother": "Female"
    }

    if gender != required_gender[parent_role]:
        return False, f"{parent_role} must have gender {required_gender[parent_role]}."

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute("""
            SELECT id
            FROM persons
            WHERE name = ? AND family_id = ?
        """, (child_name, family_id))

        child = cursor.fetchone()

        if not child:
            return False, "Selected family member not found."

        child_id = child[0]

        cursor.execute("""
            SELECT r.id
            FROM relationships r
            JOIN persons p ON r.parent_id = p.id
            WHERE r.child_id = ?
            AND r.family_id = ?
            AND p.gender = ?
        """, (child_id, family_id, required_gender[parent_role]))

        if cursor.fetchone():
            return False, f"This member already has a {parent_role.lower()} recorded."

        cursor.execute("""
            INSERT INTO persons (name, gender, family_id)
            VALUES (?, ?, ?)
        """, (name, gender, family_id))

        parent_id = cursor.lastrowid

        cursor.execute("""
            INSERT INTO relationships
                (parent_id, child_id, family_id)
            VALUES (?, ?, ?)
        """, (parent_id, child_id, family_id))

        connection.commit()

        return True, f"{name} added as {parent_role.lower()} successfully!"

    except sqlite3.IntegrityError:

        connection.rollback()

        return False, "Member already exists or relationship is invalid."

    except Exception as error:

        connection.rollback()

        return False, str(error)

    finally:
        connection.close()


# =====================================
# ADD EXISTING MEMBER AS PARENT
# =====================================

def add_existing_parent(parent_name, child_name, parent_role, family_id):

    if parent_role not in ["Father", "Mother"]:
        return False, "Invalid parent role."

    if parent_name == child_name:
        return False, "A member cannot be their own parent."

    required_gender = {
        "Father": "Male",
        "Mother": "Female"
    }

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute("""
            SELECT id, gender
            FROM persons
            WHERE name = ? AND family_id = ?
        """, (parent_name, family_id))

        parent = cursor.fetchone()

        if not parent:
            return False, "Selected parent does not exist."

        parent_id, parent_gender = parent

        if parent_gender != required_gender[parent_role]:
            return False, f"Selected parent must be {required_gender[parent_role]}."

        cursor.execute("""
            SELECT id
            FROM persons
            WHERE name = ? AND family_id = ?
        """, (child_name, family_id))

        child = cursor.fetchone()

        if not child:
            return False, "Selected child does not exist."

        child_id = child[0]

        cursor.execute("""
            SELECT id
            FROM relationships
            WHERE parent_id = ?
            AND child_id = ?
            AND family_id = ?
        """, (parent_id, child_id, family_id))

        if cursor.fetchone():
            return False, "This parent relationship already exists."

        cursor.execute("""
            SELECT r.id
            FROM relationships r
            JOIN persons p ON r.parent_id = p.id
            WHERE r.child_id = ?
            AND r.family_id = ?
            AND p.gender = ?
        """, (child_id, family_id, required_gender[parent_role]))

        if cursor.fetchone():
            return False, f"This member already has a {parent_role.lower()} recorded."

        # Prevent circular ancestry
        cursor.execute("""
            WITH RECURSIVE descendants(id) AS (
                SELECT child_id
                FROM relationships
                WHERE parent_id = ? AND family_id = ?

                UNION

                SELECT r.child_id
                FROM relationships r
                JOIN descendants d ON r.parent_id = d.id
                WHERE r.family_id = ?
            )
            SELECT id FROM descendants
            WHERE id = ?
        """, (child_id, family_id, family_id, parent_id))

        if cursor.fetchone():
            return False, "This relationship would create a family cycle."

        cursor.execute("""
            INSERT INTO relationships
                (parent_id, child_id, family_id)
            VALUES (?, ?, ?)
        """, (parent_id, child_id, family_id))

        connection.commit()

        return True, f"{parent_name} added as {parent_role.lower()} of {child_name}!"

    except sqlite3.IntegrityError:

        connection.rollback()

        return False, "Relationship is invalid."

    except Exception as error:

        connection.rollback()

        return False, str(error)

    finally:
        connection.close()


# =====================================
# DELETE FAMILY MEMBER
# =====================================

def delete_member(member_name, family_id):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute("""
            SELECT id
            FROM persons
            WHERE name = ? AND family_id = ?
        """, (member_name, family_id))

        member = cursor.fetchone()

        if not member:
            return False, "Member not found in selected family."

        member_id = member[0]

        # Count family members
        cursor.execute("""
            SELECT COUNT(*)
            FROM persons
            WHERE family_id = ?
        """, (family_id,))

        total_members = cursor.fetchone()[0]

        # Preserve at least one member
        if total_members <= 1:
            return False, "Cannot delete the last member of a family. Delete the entire family instead."

        # Delete parent-child relationships
        cursor.execute("""
            DELETE FROM relationships
            WHERE family_id = ?
            AND (parent_id = ? OR child_id = ?)
        """, (family_id, member_id, member_id))

        # Delete spouse relationships
        cursor.execute("""
            DELETE FROM spouse_relationships
            WHERE family_id = ?
            AND (person1_id = ? OR person2_id = ?)
        """, (family_id, member_id, member_id))

        # Delete member
        cursor.execute("""
            DELETE FROM persons
            WHERE id = ? AND family_id = ?
        """, (member_id, family_id))

        connection.commit()

        return True, f"{member_name} deleted successfully!"

    except Exception as error:

        connection.rollback()

        return False, str(error)

    finally:
        connection.close()


# =====================================
# DELETE ENTIRE FAMILY
# =====================================

def delete_family(family_id):

    connection = get_connection()
    cursor = connection.cursor()

    ontology_path = None

    try:

        cursor.execute("""
            SELECT name
            FROM families
            WHERE id = ?
        """, (family_id,))

        family = cursor.fetchone()

        if not family:
            return False, "Family not found."

        family_name = family[0]

        # Prevent deleting the last family
        cursor.execute("""
            SELECT COUNT(*)
            FROM families
        """)

        total_families = cursor.fetchone()[0]

        if total_families <= 1:
            return False, "Cannot delete the last remaining family."

        # Delete parent-child relationships
        cursor.execute("""
            DELETE FROM relationships
            WHERE family_id = ?
        """, (family_id,))

        # Delete spouse relationships
        cursor.execute("""
            DELETE FROM spouse_relationships
            WHERE family_id = ?
        """, (family_id,))

        # Delete family members
        cursor.execute("""
            DELETE FROM persons
            WHERE family_id = ?
        """, (family_id,))

        # Delete family
        cursor.execute("""
            DELETE FROM families
            WHERE id = ?
        """, (family_id,))

        connection.commit()

        # Remove generated ontology for this family
        if family_id != 1:

            ontology_path = (
                BASE_DIR / "ontology" / f"family_{family_id}.owl"
            )

            if ontology_path.exists():
                ontology_path.unlink()

        return True, f"{family_name} and all its data deleted successfully!"

    except Exception as error:

        connection.rollback()

        return False, str(error)

    finally:
        connection.close()


# =====================================
# READY
# =====================================

if __name__ == "__main__":
    print("KinLogic Family Manager Ready!")

