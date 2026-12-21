import sqlite3
from pathlib import Path
from graphviz import Digraph
from backend.config import DB_PATH

BASE_DIR = Path(__file__).resolve().parent.parent



def generate_family_tree(family_id=1, family_name="Khan Family"):

    # Database Connection
    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, name, gender
        FROM persons
        WHERE family_id = ?
        ORDER BY id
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

    spouse_relationships = cursor.fetchall()

    connection.close()

    # Main Family Tree
    tree = Digraph("KinLogic")

    tree.attr(
        rankdir="TB",
        bgcolor="#F4F7FC",
        pad="0.5",
        nodesep="0.6",
        ranksep="1.0",
        splines="ortho",
        label=f"KINLOGIC\n{family_name.upper()} FAMILY TREE",
        labelloc="t",
        fontsize="24",
        fontname="Arial",
        fontcolor="#172B4D"
    )

    # Person Card Design
    tree.attr(
        "node",
        shape="box",
        style="rounded,filled",
        fontname="Arial",
        fontsize="15",
        margin="0.30,0.20",
        penwidth="2.0"
    )

    # Create Person Cards
    for person_id, name, gender in persons:

        if gender.lower() == "male":
            fill = "#DBEAFE"
            border = "#2563EB"
        else:
            fill = "#FCE7F3"
            border = "#DB2777"

        tree.node(
            name.lower(),
            label=f"{name.title()}\n{gender.capitalize()}",
            fillcolor=fill,
            color=border,
            fontcolor="#172B4D"
        )

    # Identify Parents
    family_groups = {}

    for parent, child in relationships:

        parent = parent.lower()
        child = child.lower()

        family_groups.setdefault(child, set()).add(parent)

    # Identify Couples
    couples = {}

    # Existing parent-based couples
    for child, parents in family_groups.items():

        if len(parents) == 2:

            couple = tuple(sorted(parents))
            couples.setdefault(couple, []).append(child)

    # Explicit spouse relationships
    for person1, person2 in spouse_relationships:

        couple = tuple(sorted((
            person1.lower(),
            person2.lower()
        )))

        couples.setdefault(couple, [])

    # Calculate Generations
    generations = {
        name.lower(): 0 for _, name, _ in persons
    }

    for _ in range(len(persons) * 2):

        changed = False

        for parent, child in relationships:

            parent = parent.lower()
            child = child.lower()

            required_level = generations[parent] + 1

            if generations[child] < required_level:

                generations[child] = required_level
                changed = True

        # Align Couples
        for couple in couples:

            first, second = couple

            common_level = max(
                generations[first],
                generations[second]
            )

            if generations[first] != common_level:
                generations[first] = common_level
                changed = True

            if generations[second] != common_level:
                generations[second] = common_level
                changed = True

        if not changed:
            break

    # Create Couple Connections
    for couple, children in couples.items():

        first, second = couple

        couple_id = "couple_" + "_".join(couple)

        tree.node(
            couple_id,
            label="",
            shape="point",
            width="0.13",
            height="0.13",
            color="#9333EA",
            fillcolor="#9333EA",
            style="filled"
        )

        # Purple Dashed Couple Lines
        tree.edge(
            first,
            couple_id,
            color="#9333EA",
            style="dashed",
            penwidth="2.5",
            arrowhead="none"
        )

        tree.edge(
            second,
            couple_id,
            color="#9333EA",
            style="dashed",
            penwidth="2.5",
            arrowhead="none"
        )

        # Blue Solid Parent-Child Lines
        for child in children:

            tree.edge(
                couple_id,
                child,
                color="#2563EB",
                style="solid",
                penwidth="2.5",
                arrowhead="none"
            )

    # Single Parent Connections
    for child, parents in family_groups.items():

        if len(parents) == 1:

            parent = next(iter(parents))

            tree.edge(
                parent,
                child,
                color="#2563EB",
                style="solid",
                penwidth="2.5",
                arrowhead="none"
            )

    # Organize Generations
    for generation in sorted(set(generations.values())):

        with tree.subgraph() as group:

            group.attr(rank="same")

            for person, level in generations.items():

                if level == generation:
                    group.node(person)

    # =================================
    # COMPACT RELATIONSHIP LEGEND
    # =================================

    with tree.subgraph(name="cluster_legend") as legend:

        legend.attr(
            label="RELATIONSHIP LEGEND",
            labelloc="t",
            fontsize="12",
            fontname="Arial",
            fontcolor="#172B4D",
            color="#CBD5E1",
            style="rounded",
            margin="12"
        )

        legend.attr(
            "node",
            shape="plaintext",
            fontname="Arial",
            fontsize="10",
            fontcolor="#172B4D"
        )

        # Couple Row
        legend.node(
            "couple_legend",
            label="Couple Relationship",
            group="legend"
        )

        legend.node(
            "couple_line_start",
            label="",
            shape="point",
            width="0.01"
        )

        legend.node(
            "couple_line_end",
            label="",
            shape="point",
            width="0.01"
        )

        # Parent-Child Row
        legend.node(
            "child_legend",
            label="Parent-Child Relationship",
            group="legend"
        )

        legend.node(
            "child_line_start",
            label="",
            shape="point",
            width="0.01"
        )

        legend.node(
            "child_line_end",
            label="",
            shape="point",
            width="0.01"
        )

        # Couple Line
        legend.edge(
            "couple_line_start",
            "couple_line_end",
            color="#9333EA",
            style="dashed",
            penwidth="2.5",
            arrowhead="none"
        )

        # Parent-Child Line
        legend.edge(
            "child_line_start",
            "child_line_end",
            color="#2563EB",
            style="solid",
            penwidth="2.5",
            arrowhead="none"
        )

        # Keep rows aligned
        with legend.subgraph() as row1:
            row1.attr(rank="same")
            row1.node("couple_line_start")
            row1.node("couple_line_end")
            row1.node("couple_legend")

        with legend.subgraph() as row2:
            row2.attr(rank="same")
            row2.node("child_line_start")
            row2.node("child_line_end")
            row2.node("child_legend")

        # Vertical spacing between rows
        legend.edge(
            "couple_legend",
            "child_legend",
            style="invis",
            weight="1",
            minlen="0"
        )

    # Keep Legend Below Family Tree
    if generations:

        last_generation = max(generations.values())

        for person, level in generations.items():

            if level == last_generation:

                tree.edge(
                    person,
                    "couple_line_start",
                    style="invis",
                    weight="10",
                    minlen="2",
                    arrowhead="none"
                )

    return tree


if __name__ == "__main__":

    family_tree = generate_family_tree(
        family_id=1,
        family_name="Khan Family"
    )

    output_path = BASE_DIR / "family_tree_1"

    family_tree.render(
        filename=str(output_path),
        format="png",
        cleanup=True,
        view=True
    )

    print("Professional Family Tree Generated Successfully!")
