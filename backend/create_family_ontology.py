import uuid

from owlready2 import (
    Thing,
    ObjectProperty,
    SymmetricProperty,
    get_ontology
)

from backend.supabase_repository import (
    get_family,
    get_family_data
)


def create_family_ontology(family_id, family_name):

    # Always fetch current authorized data from Supabase.

    family = get_family(family_id)

    if not family:
        raise ValueError("Family not found or access denied.")

    data = get_family_data(family_id)

    persons = data["persons"]
    relationships = data["relationships"]
    spouse_relationships = data["spouse_relationships"]

    # Unique ontology IRI prevents stale cached individuals.

    ontology_id = uuid.uuid4().hex

    onto = get_ontology(
        f"http://kinlogic.org/ontology/{ontology_id}"
    )

    with onto:

        class Person(Thing):
            pass

        class Male(Person):
            pass

        class Female(Person):
            pass

        class hasParent(ObjectProperty):
            domain = [Person]
            range = [Person]

        class hasChild(ObjectProperty):
            domain = [Person]
            range = [Person]

        hasChild.inverse_property = hasParent

        class hasSpouse(ObjectProperty, SymmetricProperty):
            domain = [Person]
            range = [Person]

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

        individuals = {}

        # Only currently existing database members are included.

        for person in persons:

            person_id = person["id"]

            individual_name = (
                "person_" + str(person_id).replace("-", "_")
            )

            if person["gender"].lower() == "male":
                individual = Male(individual_name)

            else:
                individual = Female(individual_name)

            # Human-readable label, safely attached as ontology data.
            individual.label = [person["name"]]

            individuals[person_id] = individual

        # Parent relationships.

        for relationship in relationships:

            parent = individuals.get(
                relationship["parent_id"]
            )

            child = individuals.get(
                relationship["child_id"]
            )

            if parent and child:
                child.hasParent.append(parent)

        # Spouse relationships.

        for relationship in spouse_relationships:

            person1 = individuals.get(
                relationship["person1_id"]
            )

            person2 = individuals.get(
                relationship["person2_id"]
            )

            if person1 and person2:
                person1.hasSpouse.append(person2)

    # No ontology file is saved to shared disk.
    # Each call creates a fresh in-memory ontology.

    print("Family Ontology Created Successfully!")
    print("Family:", family_name)
    print("Current Members:", len(persons))
    print("Parent Relationships:", len(relationships))
    print("Spouse Relationships:", len(spouse_relationships))

    return onto


if __name__ == "__main__":
    print("KinLogic In-Memory Ontology Generator Ready!")