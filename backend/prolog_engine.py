import re
import shutil
import subprocess
import tempfile

from pathlib import Path

from backend.supabase_repository import get_family_data


BASE_DIR = Path(__file__).resolve().parent.parent

RULES_PATH = BASE_DIR / "prolog" / "rules.pl"

# Automatically detect SWI-Prolog
SWIPL = shutil.which("swipl")

if not SWIPL:
    windows_path = Path(r"C:\Program Files\swipl\bin\swipl.exe")

    if windows_path.exists():
        SWIPL = str(windows_path)


# =====================================
# ALLOWED RELATIONSHIPS
# =====================================

ALLOWED_PREDICATES = [
    "father",
    "mother",
    "child",
    "sibling",
    "brother",
    "sister",
    "grandparent",
    "grandfather",
    "grandmother",
    "uncle",
    "aunt",
    "cousin",
    "great_grandparent",
    "spouse",
    "husband",
    "wife"
]


# =====================================
# SAFE PROLOG ATOM
# =====================================

def _safe_atom(name):

    name = name.strip().lower()

    if not name.replace(" ", "").isalpha():
        raise ValueError("Invalid person name.")

    return re.sub(r"\s+", "_", name)


# =====================================
# LOAD FACTS
# =====================================

def load_facts(family_id):

    data = get_family_data(family_id)

    persons = data["persons"]
    relationships = data["relationships"]
    spouses = data["spouse_relationships"]

    facts = []

    person_atoms = {
        person["id"]: _safe_atom(person["name"])
        for person in persons
    }

    # Person facts
    for person in persons:

        name = _safe_atom(person["name"])
        gender = person["gender"].lower()

        if gender == "male":
            facts.append(f"male({name}).")

        elif gender == "female":
            facts.append(f"female({name}).")

    # Parent relationships
    for relationship in relationships:

        parent = person_atoms.get(
            relationship["parent_id"]
        )

        child = person_atoms.get(
            relationship["child_id"]
        )

        if parent and child:
            facts.append(
                f"parent({parent}, {child})."
            )

    # Spouse relationships
    for relationship in spouses:

        person1 = person_atoms.get(
            relationship["person1_id"]
        )

        person2 = person_atoms.get(
            relationship["person2_id"]
        )

        if person1 and person2:

            facts.append(
                f"spouse_fact({person1}, {person2})."
            )

            facts.append(
                f"spouse_fact({person2}, {person1})."
            )

    return facts, person_atoms


# =====================================
# RUN RELATIONSHIP QUERY
# =====================================

def run_query(predicate, person, family_id=1):

    if predicate not in ALLOWED_PREDICATES:
        return "Invalid relationship"

    try:
        person_atom = _safe_atom(person)

    except ValueError:
        return "Invalid person name"

    if not SWIPL:
        return (
            "SWI-Prolog is not installed "
            "or not available in PATH."
        )

    if not RULES_PATH.exists():
        return "Prolog rules file not found."

    try:

        # Fetch family facts from Supabase
        facts, person_atoms = load_facts(family_id)

        # Check whether person exists
        if person_atom not in person_atoms.values():
            return "Person not found in selected family."

        # Build query
        goal = (
            f"findall(X, {predicate}(X,{person_atom}), Results), "
            f"writeln(Results)"
        )

        # Separate temporary file for every query
        with tempfile.TemporaryDirectory(
            prefix="kinlogic_"
        ) as temp_directory:

            facts_path = (
                Path(temp_directory) / "family_facts.pl"
            )

            with open(
                facts_path,
                "w",
                encoding="utf-8"
            ) as file:

                file.write("\n".join(facts))
                file.write("\n")

            result = subprocess.run(
                [
                    SWIPL,
                    "-q",
                    "-s", str(RULES_PATH),
                    "-s", str(facts_path),
                    "-g", goal,
                    "-t", "halt"
                ],
                capture_output=True,
                text=True,
                timeout=15
            )

        if result.returncode != 0:
            return result.stderr.strip() or "Prolog query failed."

        return result.stdout.strip()

    except subprocess.TimeoutExpired:
        return "Prolog query timed out."

    except Exception as error:
        return str(error)


# =====================================
# READY
# =====================================

if __name__ == "__main__":

    print("KinLogic Supabase Prolog Engine Ready!")