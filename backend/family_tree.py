from pathlib import Path
from graphviz import Digraph

from backend.supabase_repository import get_family_data


BASE_DIR = Path(__file__).resolve().parent.parent


def generate_family_tree(family_id=1, family_name="Khan Family"):

    # =====================================
    # FETCH DATA FROM SUPABASE
    # =====================================

    data = get_family_data(family_id)

    persons = data["persons"]
    relationships = data["relationships"]
    spouse_relationships = data["spouse_relationships"]

    if not persons:
        raise ValueError("No family members found.")

    # Map database IDs to safe Graphviz node IDs
    person_nodes = {
        person["id"]: f"person_{person['id'].replace('-', '_')}"
        for person in persons
    }

    person_names = {
        person_nodes[person["id"]]: person["name"]
        for person in persons
    }

    # =====================================
    # MAIN FAMILY TREE
    # =====================================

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

    # =====================================
    # PERSON CARD DESIGN
    # =====================================

    tree.attr(
        "node",
        shape="box",
        style="rounded,filled",
        fontname="Arial",
        fontsize="15",
        margin="0.30,0.20",
        penwidth="2.0"
    )

    # =====================================
    # CREATE PERSON CARDS
    # =====================================

    for person in persons:

        node_id = person_nodes[person["id"]]
        name = person["name"]
        gender = person["gender"]

        if gender.lower() == "male":
            fill = "#DBEAFE"
            border = "#2563EB"
        else:
            fill = "#FCE7F3"
            border = "#DB2777"

        tree.node(
            node_id,
            label=f"{name.title()}\n{gender.capitalize()}",
            fillcolor=fill,
            color=border,
            fontcolor="#172B4D"
        )

    # =====================================
    # IDENTIFY PARENTS
    # =====================================

    family_groups = {}

    for relationship in relationships:

        parent = person_nodes.get(
            relationship["parent_id"]
        )

        child = person_nodes.get(
            relationship["child_id"]
        )

        if parent and child:
            family_groups.setdefault(child, set()).add(parent)

    # =====================================
    # IDENTIFY COUPLES
    # =====================================

    couples = {}

    # Existing parent-based couples
    for child, parents in family_groups.items():

        if len(parents) == 2:

            couple = tuple(sorted(parents))
            couples.setdefault(couple, []).append(child)

    # Explicit spouse relationships
    for relationship in spouse_relationships:

        person1 = person_nodes.get(
            relationship["person1_id"]
        )

        person2 = person_nodes.get(
            relationship["person2_id"]
        )

        if person1 and person2:

            couple = tuple(sorted((person1, person2)))
            couples.setdefault(couple, [])

    # =====================================
    # CALCULATE GENERATIONS
    # =====================================

    generations = {
        person_nodes[person["id"]]: 0
        for person in persons
    }

    for _ in range(len(persons) * 2):

        changed = False

        for relationship in relationships:

            parent = person_nodes.get(
                relationship["parent_id"]
            )

            child = person_nodes.get(
                relationship["child_id"]
            )

            if not parent or not child:
                continue

            required_level = generations[parent] + 1

            if generations[child] < required_level:

                generations[child] = required_level
                changed = True

        # Align couples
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

    # =====================================
    # CREATE COUPLE CONNECTIONS
    # =====================================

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

    # =====================================
    # SINGLE PARENT CONNECTIONS
    # =====================================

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

    # =====================================
    # ORGANIZE GENERATIONS
    # =====================================

    for generation in sorted(set(generations.values())):

        with tree.subgraph() as group:

            group.attr(rank="same")

            for person, level in generations.items():

                if level == generation:
                    group.node(person)

    # =====================================
    # COMPACT RELATIONSHIP LEGEND
    # =====================================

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

        # Vertical spacing
        legend.edge(
            "couple_legend",
            "child_legend",
            style="invis",
            weight="1",
            minlen="0"
        )

    # =====================================
    # KEEP LEGEND BELOW FAMILY TREE
    # =====================================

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

    print("Professional Supabase Family Tree Generated Successfully!")