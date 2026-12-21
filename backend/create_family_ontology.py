import sqlite3
from pathlib import Path
from owlready2 import *
from backend.config import DB_PATH

BASE_DIR = Path(__file__).resolve().parent.parent

ONTOLOGY_DIR = BASE_DIR / "ontology"


def create_family_ontology(family_id, family_name):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    try:

        # Check Family
        cursor.execute("""
            SELECT f.id
            FROM families AS f
            WHERE f.id = ?
        """, (family_id,))

        if not cursor.fetchone():
            raise ValueError("Family not found!")

        # Get Family Members
        cursor.execute("""
            SELECT p.id, p.name, p.gender
            FROM persons AS p
            WHERE p.family_id = ?
            ORDER BY p.id
        """, (family_id,))

        persons = cursor.fetchall()

        # Get Parent Relationships
        cursor.execute("""
            SELECT r.parent_id, r.child_id
            FROM relationships AS r
            WHERE r.family_id = ?
        """, (family_id,))

        relationships = cursor.fetchall()

        # Get Spouse Relationships
        cursor.execute("""
            SELECT s.person1_id, s.person2_id
            FROM spouse_relationships AS s
            WHERE s.family_id = ?
        """, (family_id,))

        spouse_relationships = cursor.fetchall()

    finally:
        connection.close()

    # Create Separate Ontology
    onto = get_ontology(
        f"http://kinlogic.org/ontology/family_{family_id}"
    )

    with onto:

        # Classes
        class Person(Thing):
            pass

        class Male(Person):
            pass

        class Female(Person):
            pass

        # Parent Properties
        class hasParent(ObjectProperty):
            domain = [Person]
            range = [Person]

        class hasChild(ObjectProperty):
            domain = [Person]
            range = [Person]

        hasChild.inverse_property = hasParent

        # Spouse Property
        class hasSpouse(ObjectProperty, SymmetricProperty):
            domain = [Person]
            range = [Person]

        # Other Properties
        class hasSibling(ObjectProperty, SymmetricProperty):
            domain = [Person]
            range = [Person]

        class hasGrandparent(ObjectProperty):
            domain = [Person]
            range = [Person]

        class hasUncle(ObjectProperty):
            domain = [Person]
            range = [Person]

        class hasAunt(ObjectProperty):
            domain = [Person]
            range = [Person]

        class hasCousin(ObjectProperty, SymmetricProperty):
            domain = [Person]
            range = [Person]

        # Create Individuals
        individuals = {}

        for person_id, name, gender in persons:

            individual_name = (
                name.strip().lower().replace(" ", "_")
            )

            if gender.lower() == "male":
                individual = Male(individual_name)

            else:
                individual = Female(individual_name)

            individuals[person_id] = individual

        # Add Parent Relationships
        for parent_id, child_id in relationships:

            if parent_id in individuals and child_id in individuals:

                child = individuals[child_id]
                parent = individuals[parent_id]

                child.hasParent.append(parent)

        # Add Spouse Relationships
        for person1_id, person2_id in spouse_relationships:

            if person1_id in individuals and person2_id in individuals:

                person1 = individuals[person1_id]
                person2 = individuals[person2_id]

                person1.hasSpouse.append(person2)

    # Save Separate Ontology
    ONTOLOGY_DIR.mkdir(exist_ok=True)

    output_path = ONTOLOGY_DIR / f"family_{family_id}.owl"

    onto.save(
        file=str(output_path),
        format="rdfxml"
    )

    print("\nFamily Ontology Created Successfully!")
    print("Family:", family_name)
    print("Family ID:", family_id)
    print("Total Members:", len(persons))
    print("Parent Relationships:", len(relationships))
    print("Spouse Relationships:", len(spouse_relationships))
    print("Saved File:", output_path)

    return onto


if __name__ == "__main__":

    print("Family Ontology Generator Ready!")
    print("Existing Khan Family ontology will remain unchanged.")
