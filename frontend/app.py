
import streamlit as st
import sqlite3
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

from backend.prolog_engine import run_query
from backend.ontology_engine import load_ontology
from backend.family_manager import (
    get_families,
    create_family,
    add_individual,
    add_family_member,
    add_spouse,
    add_parent,
    add_existing_parent,
    delete_member,
    delete_family
)
from backend.create_family_ontology import create_family_ontology
from backend.family_tree import generate_family_tree
from backend.config import DB_PATH



st.set_page_config(
    page_title="KinLogic",
    page_icon="👨‍👩‍👧‍👦",
    layout="centered"
)

st.markdown("""
<style>
.main {
    background-color: #f4f7fb;
}
.title {
    text-align: center;
    color: #1769F5;
    font-size: 42px;
    font-weight: bold;
}
.subtitle {
    text-align: center;
    color: #52627a;
    font-size: 17px;
}
</style>
""", unsafe_allow_html=True)

st.markdown(
    '<div class="title">KinLogic</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Intelligent Family Relationship Expert System</div>',
    unsafe_allow_html=True
)

st.divider()

# =================================
# FAMILY MANAGEMENT
# =================================

st.subheader("Select Family")

families = get_families()

if not families:
    st.error("No family found in database.")
    st.stop()

family_options = {
    name: family_id
    for family_id, name in families
}

family_names = list(family_options.keys())

if (
    "selected_family_id" not in st.session_state
    or st.session_state.selected_family_id not in family_options.values()
):
    st.session_state.selected_family_id = families[0][0]

selected_index = next(
    (
        index
        for index, (family_id, name) in enumerate(families)
        if family_id == st.session_state.selected_family_id
    ),
    0
)

selected_family_name = st.selectbox(
    "Choose a family",
    family_names,
    index=selected_index
)

selected_family_id = family_options[selected_family_name]
st.session_state.selected_family_id = selected_family_id

# CREATE FAMILY

with st.expander("➕ Create New Family"):

    with st.form("create_family_form"):

        new_family_name = st.text_input("Enter Family Name")

        create_button = st.form_submit_button(
            "Create Family",
            use_container_width=True
        )

        if create_button:

            success, message = create_family(new_family_name)

            if success:

                updated_families = get_families()

                for family_id, family_name in updated_families:
                    if family_name == new_family_name.strip():
                        st.session_state.selected_family_id = family_id
                        break

                st.success(message)
                st.rerun()

            else:
                st.error(message)

st.info(f"Currently Selected: {selected_family_name}")

st.divider()

# =================================
# FAMILY MEMBERS
# =================================

connection = sqlite3.connect(DB_PATH)
cursor = connection.cursor()

cursor.execute("""
    SELECT name
    FROM persons
    WHERE family_id = ?
    ORDER BY name
""", (selected_family_id,))

people = [row[0] for row in cursor.fetchall()]

connection.close()

# =================================
# ONTOLOGY
# =================================

try:

    create_family_ontology(
        selected_family_id,
        selected_family_name
    )

    ontology = load_ontology(selected_family_id)

except Exception as error:

    st.error(f"Ontology Error: {error}")
    st.stop()

with st.expander("View Ontology Information"):

    st.write("### Ontology Classes")

    for cls in ontology.classes():
        st.write("•", cls.name)

    st.write("### Family Members (Individuals)")

    for individual in ontology.individuals():
        st.write("•", individual.name.title())

# =================================
# RELATIONSHIP SEARCH
# =================================

relationships = {
    "Father": "father",
    "Mother": "mother",
    "Child": "child",
    "Sibling": "sibling",
    "Brother": "brother",
    "Sister": "sister",
    "Grandparent": "grandparent",
    "Grandfather": "grandfather",
    "Grandmother": "grandmother",
    "Uncle": "uncle",
    "Aunt": "aunt",
    "Cousin": "cousin",
    "Great Grandparent": "great_grandparent",
    "Spouse": "spouse",
    "Husband": "husband",
    "Wife": "wife"
}

st.subheader("Find Family Relationships")

if people:

    selected_person = st.selectbox(
        "Select a Family Member",
        people
    )

    selected_relationship = st.selectbox(
        "Select Relationship",
        list(relationships.keys())
    )

    if st.button("Find Relationship", use_container_width=True):

        predicate = relationships[selected_relationship]

        with st.spinner("Analyzing family relationships..."):

            result = run_query(
                predicate,
                selected_person,
                selected_family_id
            )

        st.subheader("Result")

        if isinstance(result, list):

            if result:
                for name in result:
                    st.success(
                        str(name).replace("_", " ").title()
                    )
            else:
                st.info("No relationship found.")

        elif isinstance(result, str):

            if result.startswith("[") and result.endswith("]"):

                names = [
                    name.strip()
                    for name in result[1:-1].split(",")
                    if name.strip()
                ]

                if names:
                    for name in names:
                        st.success(
                            name.replace("_", " ").title()
                        )
                else:
                    st.info("No relationship found.")

            else:
                st.error(result)

        else:
            st.info("No relationship found.")

else:

    st.info("This family has no members yet. Add a member below.")

st.divider()

# =================================
# FAMILY TREE
# =================================

st.subheader("🌳 Family Tree")

with st.expander(
    f"View {selected_family_name} Family Tree",
    expanded=True
):

    if people:

        try:

            with st.spinner("Generating Family Tree..."):

                family_tree = generate_family_tree(
                    family_id=selected_family_id,
                    family_name=selected_family_name
                )

                tree_image = family_tree.pipe(format="png")

            st.image(
                tree_image,
                caption=f"{selected_family_name} - Family Tree",
                use_container_width=True
            )

            st.success(
                f"{selected_family_name} Family Tree generated successfully!"
            )

        except Exception as error:

            st.error(f"Family Tree Error: {error}")

    else:

        st.info(
            "This family has no members yet. Add members to generate its Family Tree."
        )

st.divider()

st.caption(
    "Powered by Python • SQLite • SWI-Prolog • Ontology • Graphviz"
)

st.divider()

# =================================
# ADD NEW FAMILY MEMBER
# =================================

st.subheader("➕ Add New Family Member")

add_mode = st.selectbox(
    "Select Member Type",
    [
        "Add Individual",
        "Add Child",
        "Add Spouse (Wife/Husband)",
        "Add Parent (Father/Mother)",
        "Add Existing Member as Parent"
    ]
)

with st.form("add_member_form"):

    new_name = st.text_input("Member Name")

    new_gender = st.selectbox(
        "Gender",
        ["Male", "Female"]
    )

    if add_mode == "Add Individual":

        st.info(
            "Add a family member without specifying any relationship."
        )

    elif add_mode == "Add Child":

        if people:

            father_name = st.selectbox("Select Father", people)
            mother_name = st.selectbox("Select Mother", people)

        else:
            st.warning("Add an individual first.")

    elif add_mode == "Add Spouse (Wife/Husband)":

        if people:
            person_name = st.selectbox(
                "Select Existing Family Member",
                people
            )
        else:
            st.warning("Add an individual first.")

    elif add_mode == "Add Parent (Father/Mother)":

        if people:

            child_name = st.selectbox("Select Their Child", people)

            parent_role = st.selectbox(
                "Parent Role",
                ["Father", "Mother"]
            )

            expected_gender = (
                "Male" if parent_role == "Father" else "Female"
            )

            st.info(
                f"Selected parent role requires gender: {expected_gender}"
            )

        else:
            st.warning("Add an individual first.")

    elif add_mode == "Add Existing Member as Parent":

        if len(people) >= 2:

            existing_parent_name = st.selectbox(
                "Select Existing Parent",
                people
            )

            existing_child_name = st.selectbox(
                "Select Their Child",
                people
            )

            existing_parent_role = st.selectbox(
                "Parent Role",
                ["Father", "Mother"]
            )

            st.info(
                "This option connects two existing members. "
                "No new person will be created."
            )

        else:
            st.warning("At least two existing members are required.")

    submit = st.form_submit_button(
        "Add Family Member",
        use_container_width=True
    )

    if submit:

        if add_mode != "Add Existing Member as Parent" and not new_name.strip():

            st.warning("Please enter a name.")

        elif add_mode == "Add Individual":

            success, message = add_individual(
                new_name,
                new_gender,
                selected_family_id
            )

            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)

        elif add_mode == "Add Child":

            if people:

                success, message = add_family_member(
                    new_name,
                    new_gender,
                    father_name,
                    mother_name,
                    selected_family_id
                )

                if success:
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)

        elif add_mode == "Add Spouse (Wife/Husband)":

            success, message = add_spouse(
                new_name,
                new_gender,
                person_name,
                selected_family_id
            )

            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)

        elif add_mode == "Add Parent (Father/Mother)":

            success, message = add_parent(
                new_name,
                new_gender,
                child_name,
                parent_role,
                selected_family_id
            )

            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)

        elif add_mode == "Add Existing Member as Parent":

            success, message = add_existing_parent(
                existing_parent_name,
                existing_child_name,
                existing_parent_role,
                selected_family_id
            )

            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)

st.divider()

# =================================
# DELETE FAMILY MEMBER
# =================================

st.subheader("🗑️ Delete Family Member")

if people:

    with st.expander("Delete a Member"):

        member_to_delete = st.selectbox(
            "Select Member to Delete",
            people,
            key="delete_member_select"
        )

        st.warning(
            "Deleting this member will also remove their direct parent-child "
            "and spouse relationships from this family."
        )

        confirm_member = st.checkbox(
            f"I confirm that I want to delete {member_to_delete}.",
            key="confirm_member_delete"
        )

        if st.button(
            "Delete Member",
            use_container_width=True
        ):

            if not confirm_member:

                st.warning("Please confirm before deleting.")

            else:

                success, message = delete_member(
                    member_to_delete,
                    selected_family_id
                )

                if success:
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)

else:

    st.info("No members available to delete.")

st.divider()

# =================================
# DELETE FAMILY
# =================================

st.subheader("⚠️ Delete Complete Family")

with st.expander("Delete Selected Family"):

    st.warning(
        f"This will permanently delete {selected_family_name}, "
        "including all its members and relationships."
    )

    st.error("This action cannot be undone.")

    delete_confirmation = st.text_input(
        f"Type DELETE to confirm deletion of {selected_family_name}",
        key="delete_family_confirmation"
    )

    if st.button(
        "Delete Complete Family",
        use_container_width=True
    ):

        if delete_confirmation.strip() != "DELETE":

            st.warning("Please type DELETE exactly to confirm.")

        elif len(families) <= 1:

            st.error(
                "You cannot delete the last remaining family."
            )

        else:

            success, message = delete_family(selected_family_id)

            if success:

                remaining_families = get_families()

                st.session_state.selected_family_id = remaining_families[0][0]

                st.success(message)
                st.rerun()

            else:
                st.error(message)

