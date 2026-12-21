
import sqlite3
import subprocess
import shutil
from pathlib import Path
from backend.config import DB_PATH

BASE_DIR = Path(__file__).resolve().parent.parent


RULES_PATH = BASE_DIR / "prolog" / "rules.pl"
FACTS_PATH = BASE_DIR / "backend" / "database_facts.pl"

# Automatically detect SWI-Prolog
SWIPL = shutil.which("swipl")

if not SWIPL:
    windows_path = Path(r"C:\Program Files\swipl\bin\swipl.exe")
    if windows_path.exists():
        SWIPL = str(windows_path)


def load_facts(family_id):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT name, gender
        FROM persons
        WHERE family_id = ?
    """, (family_id,))

    persons = cursor.fetchall()

    cursor.execute("""
        SELECT p1.name, p2.name
        FROM relationships r
        JOIN persons p1 ON r.parent_id = p1.id
        JOIN persons p2 ON r.child_id = p2.id
        WHERE r.family_id = ?
    """, (family_id,))

    relationships = cursor.fetchall()

    cursor.execute("""
        SELECT p1.name, p2.name
        FROM spouse_relationships s
        JOIN persons p1 ON s.person1_id = p1.id
        JOIN persons p2 ON s.person2_id = p2.id
        WHERE s.family_id = ?
    """, (family_id,))

    spouses = cursor.fetchall()

    connection.close()

    with open(FACTS_PATH, "w", encoding="utf-8") as file:

        for name, gender in persons:
            name = name.lower()

            if gender.lower() == "male":
                file.write(f"male({name}).\n")
            else:
                file.write(f"female({name}).\n")

        for parent, child in relationships:
            file.write(
                f"parent({parent.lower()}, {child.lower()}).\n"
            )

        for person1, person2 in spouses:
            file.write(
                f"spouse_fact({person1.lower()}, {person2.lower()}).\n"
            )
            file.write(
                f"spouse_fact({person2.lower()}, {person1.lower()}).\n"
            )


def run_query(predicate, person, family_id=1):

    allowed = [
        "father", "mother", "child", "sibling",
        "brother", "sister", "grandparent",
        "grandfather", "grandmother", "uncle",
        "aunt", "cousin", "great_grandparent",
        "spouse", "husband", "wife"
    ]

    if predicate not in allowed:
        return "Invalid relationship"

    person = person.strip().lower()

    if not person.isalpha():
        return "Invalid person name"

    if not SWIPL:
        return "SWI-Prolog is not installed or not available in PATH."

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id
        FROM persons
        WHERE LOWER(name) = LOWER(?)
        AND family_id = ?
    """, (person, family_id))

    exists = cursor.fetchone()
    connection.close()

    if not exists:
        return "Person not found in selected family."

    load_facts(family_id)

    goal = (
        f"findall(X, {predicate}(X,{person}), Results), "
        f"writeln(Results)"
    )

    result = subprocess.run(
        [
            SWIPL,
            "-q",
            "-s", str(RULES_PATH),
            "-s", str(FACTS_PATH),
            "-g", goal,
            "-t", "halt"
        ],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        return result.stderr

    return result.stdout.strip()


if __name__ == "__main__":

    print("KinLogic Prolog Engine Test")

    answer = run_query("wife", "Ahmed", 2)

    print("Wife of Ahmed:", answer)

