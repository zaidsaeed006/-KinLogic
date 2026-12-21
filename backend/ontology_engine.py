from owlready2 import get_ontology
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Ontology directory
ONTOLOGY_DIR = BASE_DIR / "ontology"


def load_ontology(family_id=1):

    # Each family has its own ontology file
    ontology_path = ONTOLOGY_DIR / f"family_{family_id}.owl"

    if not ontology_path.exists():
        raise FileNotFoundError(
            f"Ontology file not found for Family ID {family_id}!"
        )

    with open(ontology_path, "rb") as ontology_file:

        onto = get_ontology(
            f"http://kinlogic.org/ontology/family_{family_id}"
        ).load(fileobj=ontology_file)

    print("KinLogic Ontology Loaded Successfully!")

    print("\nOntology Classes:")

    for cls in onto.classes():
        print("-", cls.name)

    print("\nOntology Individuals:")

    for individual in onto.individuals():
        print("-", individual.name)

    return onto


if __name__ == "__main__":

    ontology = load_ontology(1)

    print("\nTotal Classes:", len(list(ontology.classes())))
    print("Total Individuals:", len(list(ontology.individuals())))