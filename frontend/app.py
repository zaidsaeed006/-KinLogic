
import streamlit as st
import sys
import html
import logging
import base64
from pathlib import Path
from collections import defaultdict
from datetime import datetime

logger = logging.getLogger(__name__)
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

from backend.auth import (
    sign_up,
    sign_in,
    sign_out,
    get_current_user
)

from backend.supabase_repository import (
    get_family,
    get_family_data
)

from backend.prolog_engine import run_query

from backend.family_manager import (
    get_families,
    create_family,
    add_individual,
    add_family_member,
    add_spouse,
    add_parent,
    add_existing_parent,
    add_existing_spouse,
    delete_member,
    delete_family
)

from backend.create_family_ontology import create_family_ontology
from backend.family_tree import generate_family_tree


# =====================================
# PROFESSIONAL KINLOGIC LOGO
# =====================================

LOGO_SVG = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">
    <rect width="100" height="100" rx="23" fill="#1769F5"/>
    <g stroke="#FFFFFF" stroke-width="5" stroke-linecap="round">
        <path d="M50 49 L27 27"/>
        <path d="M50 49 L73 27"/>
        <path d="M50 49 L50 78"/>
    </g>
    <g fill="#FFFFFF">
        <circle cx="27" cy="25" r="10"/>
        <circle cx="73" cy="25" r="10"/>
        <circle cx="50" cy="78" r="10"/>
        <circle cx="50" cy="49" r="13"/>
    </g>
</svg>
"""

LOGO_PATH = Path(__file__).resolve().parent / "kinlogic_logo.svg"

try:
    LOGO_PATH.write_text(LOGO_SVG, encoding="utf-8")
except OSError:
    pass

LOGO_BASE64 = base64.b64encode(
    LOGO_SVG.encode("utf-8")
).decode("utf-8")


# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="KinLogic | Family Intelligence",
    page_icon=str(LOGO_PATH) if LOGO_PATH.exists() else "👨‍👩‍👧‍👦",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================
# DESIGN SYSTEM
# =====================================

st.markdown("""
<style>

:root {
    --primary: #1769F5;
    --primary-dark: #1255C7;
    --navy: #17243B;
    --muted: #718198;
    --background: #F5F7FC;
    --border: #E6ECF5;
    --white: #FFFFFF;
}

/* GLOBAL */

.stApp {
    background: var(--background);
    color: var(--navy);
}

.block-container {
    max-width: 1500px;
    padding: 2rem 2.4rem 3rem !important;
}

h1, h2, h3 {
    color: var(--navy) !important;
    font-weight: 750 !important;
}

[data-testid="stMain"] label,
[data-testid="stMain"] [data-testid="stWidgetLabel"] {
    color: var(--navy) !important;
    font-weight: 650 !important;
    opacity: 1 !important;
}

[data-testid="stMain"] .stCaption,
[data-testid="stMain"] small {
    color: #63738A !important;
}


/* =====================================
   FIXED SIDEBAR NAVIGATION
===================================== */

[data-testid="stSidebar"] {
    background: #17243B !important;
    border-right: 1px solid #263650 !important;
    width: 82px !important;
    min-width: 82px !important;
    max-width: 82px !important;
}

[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
    height: 100vh !important;
    max-height: 100vh !important;
    overflow: hidden !important;
    padding: 0 !important;
}

[data-testid="stSidebar"] .st-key-sidebar_nav {
    height: 100vh !important;
    min-height: 100vh !important;
    max-height: 100vh !important;
    width: 100% !important;
    overflow: hidden !important;
    box-sizing: border-box !important;
    padding: 8px 7px !important;
}

[data-testid="stSidebar"] .st-key-sidebar_nav [data-testid="stVerticalBlock"] {
    height: 100% !important;
    min-height: 100% !important;
    display: flex !important;
    flex-direction: column !important;
    justify-content: space-evenly !important;
    align-items: stretch !important;
    gap: 0 !important;
}

[data-testid="stSidebar"] .st-key-sidebar_nav [data-testid="stButton"] {
    width: 100% !important;
    flex: 0 0 auto !important;
    margin: 0 !important;
    padding: 0 !important;
}

[data-testid="stSidebar"] .st-key-sidebar_nav [data-testid="stButton"] > button {
    width: 100% !important;
    height: 54px !important;
    min-height: 54px !important;
    padding: 0 !important;
    margin: 0 !important;
    background: transparent !important;
    background-color: transparent !important;
    background-image: none !important;
    border: none !important;
    border-radius: 12px !important;
    box-shadow: none !important;
    outline: none !important;
    color: #FFFFFF !important;
    font-size: 25px !important;
    font-weight: 500 !important;
    transition: background-color .15s ease !important;
}

[data-testid="stSidebar"] .st-key-sidebar_nav [data-testid="stButton"] > button:hover {
    background: rgba(255,255,255,0.09) !important;
    background-color: rgba(255,255,255,0.09) !important;
    color: #FFFFFF !important;
}

[data-testid="stSidebar"] .st-key-sidebar_nav [data-testid="stButton"] > button:focus,
[data-testid="stSidebar"] .st-key-sidebar_nav [data-testid="stButton"] > button:active {
    background: transparent !important;
    background-color: transparent !important;
    border: none !important;
    box-shadow: none !important;
    outline: none !important;
}

[data-testid="stSidebar"] .st-key-sidebar_nav [data-testid="stButton"] p,
[data-testid="stSidebar"] .st-key-sidebar_nav [data-testid="stButton"] span {
    color: #FFFFFF !important;
    font-size: 25px !important;
    margin: 0 !important;
}

[data-testid="stTooltipContent"] {
    background: #17243B !important;
    color: #FFFFFF !important;
    border: 1px solid #34445D !important;
    border-radius: 8px !important;
}


/* =====================================
   TOP HEADER
===================================== */

.top-header {
    display: flex;
    align-items: center;
    gap: 13px;
    padding: 10px 0 20px;
    margin-top: 5px;
}

.top-header img {
    width: 55px;
    height: 55px;
}

.top-header h1 {
    color: var(--navy) !important;
    font-size: 31px;
    margin: 0;
    line-height: 1.2;
}

.top-header p {
    color: var(--muted);
    margin: 5px 0 0;
    font-size: 12px;
}


/* =====================================
   PROFILE ICON
===================================== */

[data-testid="stPopover"] {
    display: flex;
    justify-content: flex-end;
    align-items: center;
    margin-top: 0 !important;
}

[data-testid="stPopover"] button {
    background: transparent !important;
    background-color: transparent !important;
    color: #1769F5 !important;
    border: none !important;
    border-radius: 50% !important;
    width: 68px !important;
    height: 68px !important;
    min-width: 68px !important;
    min-height: 68px !important;
    padding: 0 !important;
    font-size: 70px !important;
    font-weight: 800 !important;
    box-shadow: none !important;
    outline: none !important;
}

[data-testid="stPopover"] button:hover,
[data-testid="stPopover"] button:focus,
[data-testid="stPopover"] button:active {
    background: transparent !important;
    background-color: transparent !important;
    border: none !important;
    box-shadow: none !important;
    outline: none !important;
}

[data-testid="stPopover"] button p {
    color: #1769F5 !important;
    font-size: 50px !important;
    line-height: 1 !important;
    display: block !important;
    margin: 0 !important;
}

[data-testid="stPopover"] button span {
    color: #1769F5 !important;
    font-size: 50px !important;
    line-height: 1 !important;
}


/* =====================================
   PROFILE POPOVER
===================================== */

[data-testid="stPopoverBody"] {
    background: #EEF4FF !important;
    border: 1px solid #D8E5FA !important;
    border-radius: 18px !important;
    box-shadow: 0 14px 40px rgba(23,36,59,.13) !important;
    min-width: 340px !important;
    padding: 20px !important;
}

[data-testid="stPopoverBody"] * {
    color: var(--navy);
}

[data-testid="stPopoverBody"] label,
[data-testid="stPopoverBody"] p,
[data-testid="stPopoverBody"] h1,
[data-testid="stPopoverBody"] h2,
[data-testid="stPopoverBody"] h3 {
    color: var(--navy) !important;
}


/* =====================================
   LOGIN PANEL INPUTS
===================================== */

[data-testid="stPopoverBody"] input {
    background: #C8D5E6 !important;
    background-color: #C8D5E6 !important;
    color: #17243B !important;
    -webkit-text-fill-color: #17243B !important;
    border: 1px solid #B8C8DC !important;
    border-radius: 9px !important;
    min-height: 44px !important;
}

/* Placeholder visibility */

[data-testid="stPopoverBody"] input::placeholder {
    color: #526781 !important;
    opacity: 1 !important;
    -webkit-text-fill-color: #526781 !important;
}

/* Input focus */

[data-testid="stPopoverBody"] input:focus {
    background: #D3DFED !important;
    border-color: #1769F5 !important;
    box-shadow: 0 0 0 2px rgba(23,105,245,.12) !important;
}


/* =====================================
   PASSWORD SHOW / HIDE EYE ICON
   EXACT MATERIAL ICON SPAN FIX
===================================== */

[data-testid="stPopoverBody"] [data-testid="stIconMaterial"] {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}


/* =====================================
   LOGIN / SIGNUP TABS
===================================== */

[data-testid="stPopoverBody"] [data-baseweb="tab-list"] {
    display: flex !important;
    width: 100% !important;
    gap: 5px !important;
    background: #DFE9F8 !important;
    border-radius: 10px !important;
    padding: 5px !important;
}

[data-testid="stPopoverBody"] [data-baseweb="tab"] {
    flex: 1 1 50% !important;
    width: 50% !important;
    justify-content: center !important;
    text-align: center !important;
    color: #263B59 !important;
    border-radius: 8px !important;
    font-weight: 750 !important;
}

[data-testid="stPopoverBody"] [data-baseweb="tab"] p {
    color: #263B59 !important;
    text-align: center !important;
}

[data-testid="stPopoverBody"] [data-baseweb="tab-highlight"] {
    background: var(--primary) !important;
}

/* Signed in text */

[data-testid="stPopoverBody"] .stAlert,
[data-testid="stPopoverBody"] .stAlert * {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}


/* =====================================
   BUTTONS
===================================== */

.stButton > button,
.stFormSubmitButton > button {
    background: var(--primary) !important;
    color: #FFFFFF !important;
    border: 1px solid var(--primary) !important;
    border-radius: 10px !important;
    min-height: 43px;
    font-weight: 700 !important;
}

.stButton > button *,
.stFormSubmitButton > button * {
    color: #FFFFFF !important;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: var(--primary-dark) !important;
    border-color: var(--primary-dark) !important;
}

/* Navigation buttons remain transparent */

[data-testid="stSidebar"] .st-key-sidebar_nav .stButton > button,
[data-testid="stSidebar"] .st-key-sidebar_nav .stButton > button:hover,
[data-testid="stSidebar"] .st-key-sidebar_nav .stButton > button:focus,
[data-testid="stSidebar"] .st-key-sidebar_nav .stButton > button:active {
    background: transparent !important;
    background-color: transparent !important;
    background-image: none !important;
    border: none !important;
    box-shadow: none !important;
}


/* =====================================
   INPUTS
===================================== */

[data-testid="stMain"] .stTextInput input,
[data-testid="stMain"] .stTextArea textarea {
    background: #FFFFFF !important;
    color: var(--navy) !important;
    border: 1px solid #C9D4E4 !important;
    border-radius: 9px !important;
}

[data-testid="stMain"] [data-baseweb="select"] > div {
    background: #FFFFFF !important;
    border-color: #C9D4E4 !important;
    border-radius: 9px !important;
}

[data-testid="stMain"] [data-baseweb="select"] * {
    color: var(--navy) !important;
}


/* =====================================
   WORKSPACE STATUS
===================================== */

.workspace-status {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 7px 13px;
    border-radius: 9px;
    font-size: 12px;
    font-weight: 750;
    margin: 5px 0 17px;
}

.demo-status {
    background: #EDF3FC;
    color: #45617F;
    border: 1px solid #D9E4F2;
}

.private-status {
    background: #EAF7EF;
    color: #207346;
    border: 1px solid #CDEBD9;
}


/* =====================================
   WORKSPACE METRICS
===================================== */

.metric-card {
    background: #FFFFFF;
    border: 1px solid #E6ECF5;
    border-radius: 14px;
    padding: 17px 18px;
    min-height: 118px;
    box-shadow: 0 3px 12px rgba(23,36,59,.035);
    transition: transform .2s ease, box-shadow .2s ease;
}

.metric-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 7px 18px rgba(23,36,59,.07);
}

.metric-icon {
    font-size: 22px;
    margin-bottom: 7px;
}

.metric-label {
    color: #718198;
    font-size: 12px;
    font-weight: 700;
}

.metric-value {
    color: #17243B;
    font-size: 27px;
    font-weight: 850;
    margin-top: 3px;
}


/* =====================================
   DASHBOARD INTELLIGENCE PANEL
===================================== */

.intelligence-panel {
    background: linear-gradient(135deg, #1769F5 0%, #174C9A 100%);
    border-radius: 14px;
    padding: 17px 19px;
    min-height: 118px;
    box-shadow: 0 5px 16px rgba(23,105,245,.15);
}

.intelligence-label {
    color: #DCEAFF;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.2px;
    margin-bottom: 8px;
}

.intelligence-name {
    color: #FFFFFF;
    font-size: 19px;
    font-weight: 850;
    margin-bottom: 7px;
    overflow-wrap: anywhere;
}

.intelligence-detail {
    color: #E4EEFF;
    font-size: 11px;
    font-weight: 600;
}


/* =====================================
   GENERATION CARDS
===================================== */

.generation-card {
    background: #FFFFFF;
    border: 1px solid #E6ECF5;
    border-radius: 14px;
    padding: 16px 18px;
    margin: 10px 0 12px;
    box-shadow: 0 3px 12px rgba(23,36,59,.035);
}

.generation-title {
    color: #1769F5;
    font-size: 16px;
    font-weight: 800;
}


/* =====================================
   MEMBER CARDS
===================================== */

.member-card {
    background: #FFFFFF;
    border: 1px solid #E6ECF5;
    border-radius: 13px;
    padding: 13px 16px;
    min-height: 105px;
    margin-bottom: 12px;
    box-shadow: 0 3px 12px rgba(23,36,59,.035);
    transition: transform .2s ease, box-shadow .2s ease;
}

.member-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 7px 18px rgba(23,36,59,.07);
}

.member-icon {
    font-size: 23px;
}

.member-name {
    color: #17243B;
    font-weight: 750;
    font-size: 15px;
    margin-top: 5px;
    overflow-wrap: anywhere;
}

.member-gender {
    color: #8190A5;
    font-size: 12px;
    margin-top: 4px;
}


/* =====================================
   SECTION HEADINGS
===================================== */

.section-heading {
    color: #17243B;
    font-size: 23px;
    font-weight: 800;
    margin: 15px 0 17px;
}


/* =====================================
   ONTOLOGY
===================================== */

.ontology-heading {
    color: #1769F5;
    font-size: 22px;
    font-weight: 800;
    margin: 22px 0 14px;
}

.ontology-item {
    color: #263445;
    background: #FFFFFF;
    border: 1px solid #E6ECF5;
    border-radius: 9px;
    padding: 11px 15px;
    margin-bottom: 8px;
    font-size: 15px;
    font-weight: 600;
}

.ontology-count {
    background: #EAF2FF;
    color: #174C9A;
    padding: 12px 15px;
    border-radius: 9px;
    font-size: 14px;
    font-weight: 750;
    margin-top: 14px;
}


/* =====================================
   DANGER ZONE
===================================== */

.danger-card {
    background: #FFFFFF;
    border: 1px solid #F0C6C6;
    border-left: 5px solid #D64545;
    border-radius: 12px;
    padding: 18px;
    margin: 10px 0 16px;
}

.danger-title {
    color: #A32222;
    font-size: 19px;
    font-weight: 800;
}

.danger-description {
    color: #59677B;
    font-size: 14px;
    margin-top: 7px;
}


/* =====================================
   EXPANDER
===================================== */

[data-testid="stExpander"] {
    background: #FFFFFF;
    border: 1px solid #E6ECF5;
    border-radius: 12px;
}

[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary p {
    color: #17243B !important;
    font-weight: 700 !important;
}


/* =====================================
   FOOTER
===================================== */

.footer {
    text-align: center;
    color: #8794A8;
    font-size: 12px;
    padding: 25px 0;
}


/* =====================================
   RESPONSIVE
===================================== */

@media (max-width: 768px) {

    .block-container {
        padding: 1rem !important;
    }

    .top-header h1 {
        font-size: 25px;
    }

    .top-header img {
        width: 45px;
        height: 45px;
    }

    .metric-card {
        padding: 12px;
        min-height: 105px;
    }

    .metric-value {
        font-size: 23px;
    }

    [data-testid="stPopoverBody"] {
        min-width: 260px !important;
    }

    [data-testid="stSidebar"] {
        width: 70px !important;
        min-width: 70px !important;
        max-width: 70px !important;
    }
}

</style>
""", unsafe_allow_html=True)


# =====================================
# GENERATION CALCULATION
# =====================================

def calculate_generations(persons, relationships):

    person_map = {
        str(person["id"]): person
        for person in persons
    }

    parent_map = defaultdict(list)

    for relation in relationships:

        parent_id = str(relation["parent_id"])
        child_id = str(relation["child_id"])

        if parent_id in person_map and child_id in person_map:
            parent_map[child_id].append(parent_id)

    generation_cache = {}
    visiting = set()

    def get_generation(person_id):

        if person_id in generation_cache:
            return generation_cache[person_id]

        if person_id in visiting:
            return 1

        visiting.add(person_id)

        parents = parent_map.get(person_id, [])

        if not parents:
            level = 1

        else:

            parent_levels = [
                get_generation(parent_id)
                for parent_id in parents
            ]

            level = max(parent_levels) + 1

        visiting.remove(person_id)

        generation_cache[person_id] = level

        return level

    generations = defaultdict(list)

    for person_id, person in person_map.items():

        level = get_generation(person_id)

        generations[level].append(person)

    return dict(sorted(generations.items()))


# =====================================
# AUTHENTICATION STATE
# =====================================

try:
    current_user = get_current_user()

except Exception:
    current_user = None


# =====================================
# LEFT ICON-ONLY NAVIGATION
# =====================================

navigation_items = [
    ("🏠", "Dashboard"),
    ("➕", "Create Family"),
    ("🔗", "Relationships"),
    ("🌳", "Family Tree"),
    ("👥", "Manage Members"),
    ("🧠", "Ontology")
]

if "main_navigation" not in st.session_state:
    st.session_state.main_navigation = "Dashboard"

with st.sidebar:

    with st.container(key="sidebar_nav"):

        for icon, page_name in navigation_items:

            if st.button(
                icon,
                key=f"nav_{page_name}",
                help=page_name,
                use_container_width=True
            ):

                st.session_state.main_navigation = page_name
                st.rerun()

page = st.session_state.main_navigation


# =====================================
# TOP HEADER AND PROFILE
# =====================================

header_col, profile_col = st.columns(
    [0.88, 0.12],
    vertical_alignment="center"
)

with header_col:

    st.html(
        f"""
        <div class="top-header">
            <img src="data:image/svg+xml;base64,{LOGO_BASE64}">
            <div>
                <h1>KinLogic</h1>
                <p>Intelligent Family Relationship Expert System</p>
            </div>
        </div>
        """
    )

with profile_col:

    with st.popover("👤", help="Account and Login"):

        if current_user:

            safe_email = html.escape(str(current_user.email))

            st.markdown("### Your Account")
            st.success("Signed in")
            st.markdown(f"**{safe_email}**")

            st.divider()

            if st.button(
                "↪ Logout",
                use_container_width=True,
                key="profile_logout"
            ):

                try:
                    sign_out()
                    st.session_state.pop("selected_family_id", None)
                    st.rerun()

                except Exception:
                    st.error("Logout failed. Please try again.")

        else:

            # LOGIN PANEL BRANDING

            st.html(
                f"""
                <div style="
                    display:flex;
                    align-items:center;
                    gap:12px;
                    margin-bottom:8px;
                ">
                    <img
                        src="data:image/svg+xml;base64,{LOGO_BASE64}"
                        style="
                            width:48px;
                            height:48px;
                            flex-shrink:0;
                        "
                    >
                    <div>
                        <div style="
                            color:#17243B;
                            font-size:21px;
                            font-weight:800;
                            line-height:1.25;
                        ">
                            Welcome to KinLogic
                        </div>
                        <div style="
                            color:#63738A;
                            font-size:12px;
                            margin-top:4px;
                        ">
                            Intelligent Family Relationship System
                        </div>
                    </div>
                </div>
                """
            )

            st.caption("Sign in to manage your private family.")

            login_tab, signup_tab = st.tabs(
                ["Login", "Create Account"]
            )

            with login_tab:

                with st.form("login_form"):

                    login_email = st.text_input(
                        "Email Address",
                        key="profile_login_email",
                        placeholder="Enter your email"
                    )

                    login_password = st.text_input(
                        "Password",
                        type="password",
                        key="profile_login_password",
                        placeholder="Enter your password"
                    )

                    login_button = st.form_submit_button(
                        "Sign In",
                        use_container_width=True
                    )

                    if login_button:

                        if not login_email.strip() or not login_password:

                            st.error("Enter email and password.")

                        else:

                            try:

                                response = sign_in(
                                    login_email.strip(),
                                    login_password
                                )

                                if response.session:

                                    st.success("Login successful!")
                                    st.rerun()

                                else:

                                    st.error(
                                        "Unable to login. Check your credentials."
                                    )

                            except Exception:

                                st.error(
                                    "Login failed. Please check your credentials."
                                )

            with signup_tab:

                with st.form("signup_form"):

                    signup_email = st.text_input(
                        "Email Address",
                        key="profile_signup_email",
                        placeholder="Enter your email"
                    )

                    signup_password = st.text_input(
                        "Password",
                        type="password",
                        key="profile_signup_password",
                        placeholder="Create a password"
                    )

                    confirm_password = st.text_input(
                        "Confirm Password",
                        type="password",
                        key="profile_confirm_password",
                        placeholder="Confirm your password"
                    )

                    signup_button = st.form_submit_button(
                        "Create Account",
                        use_container_width=True
                    )

                    if signup_button:

                        if not signup_email.strip():

                            st.error("Enter your email.")

                        elif len(signup_password) < 6:

                            st.error(
                                "Password must contain at least 6 characters."
                            )

                        elif signup_password != confirm_password:

                            st.error("Passwords do not match.")

                        else:

                            try:

                                response = sign_up(
                                    signup_email.strip(),
                                    signup_password
                                )

                                if response.session:

                                    st.success("Account created!")
                                    st.rerun()

                                else:

                                    st.success(
                                        "Account created. Verify your email before login."
                                    )

                            except Exception as error:

                                logger.error(
                                    "KinLogic signup failed. Error type: %s",
                                    type(error).__name__
                                )

                                st.error(
                                    f"Signup failed. Error type: {type(error).__name__}"
                                )


# =====================================
# LOAD ACCESSIBLE FAMILIES
# =====================================

try:

    families = get_families()

except Exception:

    st.error(
        "Unable to load accessible families. Please refresh the application."
    )

    st.stop()

if not families:

    st.error("No accessible family found.")
    st.stop()

families.sort(
    key=lambda item: (
        item[1].lower() != "khan family",
        item[1].lower()
    )
)

family_options = {
    name: family_id
    for family_id, name in families
}

family_names = list(family_options.keys())

if (
    "selected_family_id" not in st.session_state
    or st.session_state.selected_family_id
    not in family_options.values()
):

    st.session_state.selected_family_id = families[0][0]

selected_index = next(
    (
        index
        for index, (family_id, name) in enumerate(families)
        if str(family_id)
        == str(st.session_state.selected_family_id)
    ),
    0
)


# =====================================
# FAMILY WORKSPACE
# =====================================

workspace_col, intelligence_col = st.columns(
    [1.35, 1],
    vertical_alignment="center"
)

with workspace_col:

    st.html(
        '<div class="section-heading">Family Workspace</div>'
    )

    selected_family_name = st.selectbox(
        "Select your family",
        family_names,
        index=selected_index,
        key="family_workspace_selector"
    )

    selected_family_id = family_options[selected_family_name]
    st.session_state.selected_family_id = selected_family_id

with intelligence_col:

    safe_family_name = html.escape(str(selected_family_name))

    workspace_type = (
        "PUBLIC DEMO WORKSPACE"
        if str(selected_family_name).lower() == "khan family"
        else "PRIVATE FAMILY WORKSPACE"
    )

    current_date = datetime.now().strftime("%d %B %Y")

    st.html(
        f"""
        <div class="intelligence-panel">

            <div class="intelligence-label">
                KINLOGIC FAMILY INTELLIGENCE
            </div>

            <div class="intelligence-name">
                {safe_family_name}
            </div>

            <div class="intelligence-detail">
                {workspace_type}
            </div>

            <div class="intelligence-detail">
                📅 {current_date}
            </div>

        </div>
        """
    )


# =====================================
# LOAD SELECTED FAMILY DATA
# =====================================

try:

    selected_family = get_family(selected_family_id)

    if not selected_family:

        st.error("Family not found or access denied.")
        st.stop()

    is_demo = selected_family.get("is_demo", False)

    family_data = get_family_data(selected_family_id)

    persons = family_data["persons"]

    people = sorted(
        [person["name"] for person in persons],
        key=str.lower
    )

except Exception:

    st.error(
        "Family loading failed. Access may have changed. Please refresh."
    )

    st.stop()


# =====================================
# FAMILY STATUS
# =====================================

if is_demo:

    st.html("""
        <div class="workspace-status demo-status">
            🌐 Public Demo &nbsp; • &nbsp; Read Only
        </div>
    """)

else:

    st.html("""
        <div class="workspace-status private-status">
            🔒 Private Family
        </div>
    """)


# =====================================
# FAMILY STATISTICS
# =====================================

total_members = len(persons)

male_count = sum(
    1 for person in persons
    if str(person["gender"]).lower() == "male"
)

female_count = sum(
    1 for person in persons
    if str(person["gender"]).lower() == "female"
)

total_relationships = (
    len(family_data["relationships"])
    + len(family_data["spouse_relationships"])
)

metric_data = [
    ("👥", "Total Members", total_members),
    ("👨", "Male Members", male_count),
    ("👩", "Female Members", female_count),
    ("🔗", "Relationships", total_relationships)
]

metric_columns = st.columns(4)

for column, (icon, label, value) in zip(
    metric_columns,
    metric_data
):

    with column:

        st.html(
            f"""
            <div class="metric-card">
                <div class="metric-icon">{icon}</div>
                <div class="metric-label">{label}</div>
                <div class="metric-value">{value}</div>
            </div>
            """
        )

st.write("")


# =====================================
# ONTOLOGY GENERATION
# =====================================

try:

    ontology = create_family_ontology(
        selected_family_id,
        selected_family_name
    )

except Exception:

    st.error("Ontology generation failed.")
    st.stop()


# =====================================
# DASHBOARD
# =====================================

if page == "Dashboard":

    st.html(
        '<div class="section-heading">Family Overview</div>'
    )

    st.caption(
        "Explore your family's structure and generations."
    )

    st.markdown("### Generation-wise Members")

    if persons:

        generations = calculate_generations(
            persons,
            family_data["relationships"]
        )

        for generation_number, generation_members in generations.items():

            generation_members = sorted(
                generation_members,
                key=lambda person: person["name"].lower()
            )

            st.html(
                f"""
                <div class="generation-card">
                    <div class="generation-title">
                        🌳 Generation {generation_number}
                        &nbsp; • &nbsp;
                        {len(generation_members)} Members
                    </div>
                </div>
                """
            )

            member_columns = st.columns(3)

            for index, person in enumerate(generation_members):

                safe_name = html.escape(str(person["name"]))

                gender = str(person["gender"]).lower()

                member_icon = "👨" if gender == "male" else "👩"

                with member_columns[index % 3]:

                    st.html(
                        f"""
                        <div class="member-card">

                            <div class="member-icon">
                                {member_icon}
                            </div>

                            <div class="member-name">
                                {safe_name}
                            </div>

                            <div class="member-gender">
                                Generation {generation_number}
                            </div>

                        </div>
                        """
                    )

    else:

        st.info("No family members available yet.")

    st.caption(
        "Generation levels are calculated from recorded parent-child relationships."
    )


# =====================================
# CREATE FAMILY
# =====================================

elif page == "Create Family":

    st.html(
        '<div class="section-heading">Create Your Family</div>'
    )

    st.caption(
        "Create a private family workspace to manage your family relationships."
    )

    if not current_user:

        st.warning(
            "Please login to create your private family."
        )

        st.info(
            "Click the profile icon at the top-right corner to sign in or create an account."
        )

    else:

        st.html("""
        <div class="intelligence-panel">
            <div class="intelligence-label">
                PRIVATE FAMILY WORKSPACE
            </div>
            <div class="intelligence-name">
                Start Your Family Journey
            </div>
            <div class="intelligence-detail">
                Create a separate and private space for your family data.
            </div>
        </div>
        """)

        st.write("")

        with st.form("create_family_form"):

            new_family_name = st.text_input(
                "Family Name",
                placeholder="Enter your family name"
            )

            create_button = st.form_submit_button(
                "＋ Create Family",
                use_container_width=True
            )

            if create_button:

                if not new_family_name.strip():

                    st.warning("Please enter a family name.")

                else:

                    success, message = create_family(
                        new_family_name.strip()
                    )

                    if success:

                        updated_families = get_families()

                        matching_family = next(
                            (
                                fid
                                for fid, fname in updated_families
                                if fname.lower()
                                == new_family_name.strip().lower()
                                and fname.lower() != "khan family"
                            ),
                            None
                        )

                        if matching_family:

                            st.session_state.selected_family_id = (
                                matching_family
                            )

                        st.success(message)
                        st.rerun()

                    else:

                        st.error(message)


# =====================================
# RELATIONSHIPS
# =====================================

elif page == "Relationships":

    st.html(
        '<div class="section-heading">Relationship Intelligence</div>'
    )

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

    if people:

        col1, col2 = st.columns(2)

        with col1:

            selected_person = st.selectbox(
                "Select Family Member",
                people,
                key="relationship_person"
            )

        with col2:

            selected_relationship = st.selectbox(
                "Select Relationship",
                list(relationships.keys()),
                key="relationship_type"
            )

        if st.button(
            "Find Relationship",
            use_container_width=True
        ):

            try:

                with st.spinner("Analyzing family relationships..."):

                    result = run_query(
                        relationships[selected_relationship],
                        selected_person,
                        selected_family_id
                    )

                st.markdown("### Results")

                if isinstance(result, list):

                    if result:

                        for name in result:

                            safe_result = html.escape(str(name))
                            st.success(safe_result)

                    else:

                        st.info("No relationship found.")

                elif isinstance(result, str):

                    if (
                        result.startswith("[")
                        and result.endswith("]")
                    ):

                        names = [
                            name.strip()
                            for name in result[1:-1].split(",")
                            if name.strip()
                        ]

                        if names:

                            for name in names:
                                st.success(html.escape(name))

                        else:

                            st.info("No relationship found.")

                    else:

                        st.error(result)

                else:

                    st.info("No relationship found.")

            except Exception:

                st.error("Relationship search failed. Please try again.")

    else:

        st.info("Add family members to search relationships.")


# =====================================
# FAMILY TREE
# =====================================

elif page == "Family Tree":

    st.html(
        '<div class="section-heading">Family Tree Visualization</div>'
    )

    if people:

        try:

            with st.spinner("Generating Family Tree..."):

                family_graph = generate_family_tree(
                    family_id=selected_family_id,
                    family_name=selected_family_name
                )

                tree_image = family_graph.pipe(format="png")

            st.image(
                tree_image,
                caption=f"{selected_family_name} — Family Tree",
                use_container_width=True
            )

        except Exception:

            st.error("Family Tree generation failed.")

    else:

        st.info("Add members to generate the family tree.")


# =====================================
# MEMBER MANAGEMENT
# =====================================

elif page == "Manage Members":

    st.html(
        '<div class="section-heading">Family Management</div>'
    )

    if is_demo:

        st.info("Khan Family is a public read-only demo.")

    elif not current_user:

        st.warning("Please login to manage your private family.")

    else:

        add_mode = st.selectbox(
            "Select Action",
            [
                "Add Individual",
                "Add Child",
                "Add Spouse (Wife/Husband)",
                "Add Parent (Father/Mother)",
                "Add Existing Member as Parent",
                "Link Existing Members as Husband/Wife"
            ],
            key="member_action"
        )

        with st.form("add_member_form"):

            new_name = st.text_input("Member Name")

            new_gender = st.selectbox(
                "Gender",
                ["Male", "Female"]
            )

            if add_mode == "Add Individual":

                st.caption(
                    "Add a member without specifying a relationship."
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
                        "Select Existing Member",
                        people
                    )

                else:

                    st.warning("Add an individual first.")

            elif add_mode == "Add Parent (Father/Mother)":

                if people:

                    child_name = st.selectbox(
                        "Select Their Child",
                        people
                    )

                    parent_role = st.selectbox(
                        "Parent Role",
                        ["Father", "Mother"]
                    )

                    expected_gender = (
                        "Male" if parent_role == "Father" else "Female"
                    )

                    st.caption(f"Required gender: {expected_gender}")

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

                else:

                    st.warning("At least two members are required.")

            elif add_mode == "Link Existing Members as Husband/Wife":

                male_members = sorted(
                    [
                        person["name"]
                        for person in persons
                        if person["gender"].lower() == "male"
                    ],
                    key=str.lower
                )

                female_members = sorted(
                    [
                        person["name"]
                        for person in persons
                        if person["gender"].lower() == "female"
                    ],
                    key=str.lower
                )

                if male_members and female_members:

                    existing_husband = st.selectbox(
                        "Select Existing Husband",
                        male_members
                    )

                    existing_wife = st.selectbox(
                        "Select Existing Wife",
                        female_members
                    )

                    st.caption(
                        "Connects two existing members without creating new people."
                    )

                else:

                    st.warning(
                        "At least one existing male and one existing female member are required."
                    )

            submit = st.form_submit_button(
                "Save Family Member",
                use_container_width=True
            )

            if submit:

                if (
                    add_mode not in [
                        "Add Existing Member as Parent",
                        "Link Existing Members as Husband/Wife"
                    ]
                    and not new_name.strip()
                ):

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

                elif add_mode == "Add Child" and people:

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

                elif add_mode == "Add Spouse (Wife/Husband)" and people:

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

                elif add_mode == "Add Parent (Father/Mother)" and people:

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

                elif add_mode == "Link Existing Members as Husband/Wife":

                    if not male_members or not female_members:

                        st.warning(
                            "An existing husband and wife are required."
                        )

                    else:

                        success, message = add_existing_spouse(
                            existing_husband,
                            existing_wife,
                            selected_family_id
                        )

                        if success:

                            st.success(message)
                            st.rerun()

                        else:

                            st.error(message)


        # DELETE MEMBER

        st.divider()

        st.markdown("### Delete Family Member")

        if people:

            member_to_delete = st.selectbox(
                "Select Member",
                people,
                key="delete_member"
            )

            st.warning(
                "Deleting a member also removes their direct relationships."
            )

            confirm_member = st.checkbox(
                "I confirm this deletion.",
                key="confirm_member_delete"
            )

            if st.button(
                "Delete Member",
                use_container_width=True
            ):

                if not confirm_member:

                    st.warning("Please confirm deletion.")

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


        # DANGER ZONE

        st.divider()

        st.html("""
        <div class="danger-card">
            <div class="danger-title">⚠ Danger Zone</div>
            <div class="danger-description">
                Permanent family deletion. This action cannot be undone.
                Carefully verify the family name before proceeding.
            </div>
        </div>
        """)

        with st.expander("Open Family Deletion Controls"):

            st.markdown(
                f"**Selected family:** {html.escape(selected_family_name)}"
            )

            delete_confirmation = st.text_input(
                "Type DELETE to confirm",
                key="delete_family_confirmation",
                placeholder="Type DELETE here"
            )

            if st.button(
                "Delete Complete Family",
                use_container_width=True
            ):

                if delete_confirmation.strip() != "DELETE":

                    st.warning("Type DELETE exactly.")

                else:

                    success, message = delete_family(
                        selected_family_id
                    )

                    if success:

                        st.session_state.pop(
                            "selected_family_id",
                            None
                        )

                        st.success(message)
                        st.rerun()

                    else:

                        st.error(message)


# =====================================
# ONTOLOGY
# =====================================

elif page == "Ontology":

    st.html(
        '<div class="section-heading">Knowledge Representation</div>'
    )

    st.info(
        "This ontology represents the currently selected family's data."
    )

    st.html(
        '<div class="ontology-heading">Ontology Classes</div>'
    )

    classes = list(ontology.classes())

    if classes:

        for cls in classes:

            safe_class_name = html.escape(str(cls.name))

            st.html(
                f"""
                <div class="ontology-item">
                    • {safe_class_name}
                </div>
                """
            )

    else:

        st.info("No ontology classes found.")

    st.divider()

    st.html(
        '<div class="ontology-heading">Family Individuals</div>'
    )

    individuals = list(ontology.individuals())

    if individuals:

        for individual in individuals:

            if individual.label:

                display_name = str(individual.label[0])

            else:

                display_name = str(individual.name)

            safe_display_name = html.escape(display_name)

            st.html(
                f"""
                <div class="ontology-item">
                    • {safe_display_name}
                </div>
                """
            )

        st.html(
            f"""
            <div class="ontology-count">
                Current family individuals: {len(individuals)}
            </div>
            """
        )

    else:

        st.info("No family individuals found.")


# =====================================
# FOOTER
# =====================================

st.divider()

st.html("""
<div class="footer">
    KinLogic — Intelligent Family Relationship Expert System
    <br>
    Python • Supabase • SWI-Prolog • OWL Ontology • Graphviz
</div>
""")
