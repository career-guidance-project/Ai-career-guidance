import streamlit as st
import sqlite3
import hashlib

# ========== PAGE CONFIGURATION ==========

st.set_page_config(
    page_title="AI-Based Smart Career Guidance and Skill Gap Analyser",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed"
)

DB = "career_fixed.db"

# ========== DATABASE ==========

def get_connection():
    return sqlite3.connect(DB)

def create_tables():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password_hash TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            name TEXT,
            email TEXT,
            qualification TEXT,
            skills TEXT,
            career_interest TEXT
        )
    """)

    conn.commit()
    conn.close()

create_tables()

# ========== SESSION ==========

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""

if "page" not in st.session_state:
    st.session_state.page = "Student Details"

# ========== ACCOUNT FUNCTIONS ==========

def login_user(username, password):
    conn = get_connection()
    cur = conn.cursor()

    hashed = hashlib.sha256(password.encode()).hexdigest()

    cur.execute(
        "SELECT username FROM users WHERE username=? AND password_hash=?",
        (username, hashed)
    )

    result = cur.fetchone()
    conn.close()
    return result is not None

def register_user(username, password):
    conn = get_connection()
    cur = conn.cursor()

    hashed = hashlib.sha256(password.encode()).hexdigest()

    try:
        cur.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, hashed)
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

# ========== STUDENT DATA ==========

def get_student():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT name, email, qualification, skills, career_interest
        FROM students
        WHERE username=?
        ORDER BY id DESC LIMIT 1
    """, (st.session_state.username,))

    data = cur.fetchone()
    conn.close()
    return data

# ========== CAREER SKILLS ==========

career_skills = {
    "Python Developer": ["Python", "SQL", "Problem Solving", "Git"],
    "Web Developer": ["HTML", "CSS", "JavaScript", "SQL"],
    "Data Analyst": ["Python", "SQL", "Excel", "Statistics"],
    "Java Developer": ["Java", "SQL", "OOP", "Problem Solving"],
    "Software Developer": ["Python", "SQL", "Communication", "Problem Solving"]
}

career_info = {
    "Python Developer": "Develop applications and software using Python.",
    "Web Developer": "Design and develop interactive websites.",
    "Data Analyst": "Analyse data and generate meaningful insights.",
    "Java Developer": "Build applications using Java programming.",
    "Software Developer": "Design, develop and maintain software."
}

# ========== DIFFERENT PAGE BACKGROUNDS ==========

backgrounds = {
    "Login": "linear-gradient(130deg,#10102f,#25245f,#563080)",
    "Student Details": "linear-gradient(130deg,#10213e,#24538a,#302b70)",
    "Career Guidance": "linear-gradient(130deg,#25134a,#56318a,#174477)",
    "Skill Gap Analysis": "linear-gradient(130deg,#102c45,#176b7c,#30275e)",
    "Skill Recommendation": "linear-gradient(130deg,#301447,#68418b,#183e70)",
    "Learning Roadmap": "linear-gradient(130deg,#111b42,#31558b,#51316d)"
}

def design(page):
    bg = backgrounds[page]

    st.markdown(f"""
    <style>
    .stApp {{
        background: {bg};
        color: white;
    }}

    [data-testid="stHeader"] {{
        background: transparent;
    }}

    .block-container {{
        max-width: 1200px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }}

    h1,h2,h3,h4,p,label {{
        color: white !important;
    }}

    .hero {{
        background: rgba(255,255,255,0.10);
        border: 1px solid rgba(255,255,255,0.22);
        border-radius: 24px;
        padding: 28px;
        margin-bottom: 22px;
    }}

    .glass {{
        background: rgba(255,255,255,0.10);
        border: 1px solid rgba(255,255,255,0.22);
        border-radius: 20px;
        padding: 24px;
        margin-bottom: 18px;
    }}

    .muted {{
        color: #e0ddff;
        font-size: 16px;
    }}

    .illustration {{
        font-size: 90px;
        text-align: center;
        padding: 15px;
    }}

    .stButton button,
    .stFormSubmitButton button {{
        background: linear-gradient(90deg,#6878ff,#a75cff);
        color: white;
        border: none;
        border-radius: 12px;
        font-weight: bold;
        min-height: 42px;
    }}

    .stButton button:hover,
    .stFormSubmitButton button:hover {{
        background: linear-gradient(90deg,#8790ff,#c17bff);
        color: white;
        border: none;
    }}

    [data-testid="stSidebar"] {{
        background: #171638;
    }}

    [data-testid="stSidebar"] * {{
        color: white;
    }}
    </style>
    """, unsafe_allow_html=True)

# ========== LOGIN AND REGISTER SCREEN ==========

if not st.session_state.logged_in:

    design("Login")

    st.markdown("""
    <div class="hero">
        <h1>🎓 AI-Based Smart Career Guidance & Skill Gap Analyzer</h1>
        <p class="muted">
        Discover your strengths. Explore careers.
        Build your future with the right skills.
        </p>
    </div>
    """, unsafe_allow_html=True)

    left, right = st.columns([1.15, 1])

    with left:
        st.markdown("""
        <div class="glass">
            <div class="illustration">👩🏻‍🎓</div>
            <h1>Build Your Future</h1>
            <p class="muted">
            Your career journey begins here.
            Find the right direction and develop
            the skills needed for your future.
            </p>
            <h3>✨ Explore Your Opportunities</h3>
            <p class="muted">🎯 Career Guidance</p>
            <p class="muted">📊 Skill Gap Analysis</p>
            <p class="muted">💡 Skill Recommendations</p>
            <p class="muted">🚀 Learning Roadmap</p>
        </div>
        """, unsafe_allow_html=True)

    with right:
        st.markdown("""
        <div class="glass">
            <h2>Welcome Back 👋</h2>
            <p class="muted">Login to continue your journey.</p>
        </div>
        """, unsafe_allow_html=True)

        tab1, tab2 = st.tabs(["Login", "Register"])

        with tab1:
            with st.form("login_form"):
                username = st.text_input("Username")
                password = st.text_input("Password", type="password")
                login_button = st.form_submit_button("Login")

            if login_button:
                if login_user(username, password):
                    st.session_state.logged_in = True
                    st.session_state.username = username
                    st.session_state.page = "Student Details"
                    st.rerun()
                else:
                    st.error("Invalid username or password.")

        with tab2:
            with st.form("register_form"):
                new_username = st.text_input("Create Username")
                new_password = st.text_input("Create Password", type="password")
                confirm_password = st.text_input("Confirm Password", type="password")
                register_button = st.form_submit_button("Create Account")

            if register_button:
                if not new_username or not new_password:
                    st.warning("Please fill all fields.")
                elif new_password != confirm_password:
                    st.error("Passwords do not match.")
                elif register_user(new_username, new_password):
                    st.success("Account created! Now login.")
                else:
                    st.error("Username already exists.")

# ========== LOGGED-IN APPLICATION ==========

else:

    with st.sidebar:
        st.markdown("# 🎓 Career Navigator")
        st.write("Welcome, " + st.session_state.username)

        pages = [
            "Student Details",
            "Career Guidance",
            "Skill Gap Analysis",
            "Skill Recommendation",
            "Learning Roadmap"
        ]

        selected = st.radio(
            "Navigate to",
            pages,
            index=pages.index(st.session_state.page)
        )

        st.session_state.page = selected

        st.divider()

        if st.button("Logout"):
            st.session_state.logged_in = False
            st.session_state.username = ""
            st.session_state.page = "Student Details"
            st.rerun()

    page = st.session_state.page
    design(page)

    # ========== STUDENT DETAILS ==========

    if page == "Student Details":

        st.markdown("""
        <div class="hero">
            <h1>👩🏻‍🎓 Student Details</h1>
            <p class="muted">
            Tell us about yourself to discover your career path.
            </p>
        </div>
        """, unsafe_allow_html=True)

        with st.form("student_form"):
            name = st.text_input("Full Name")
            email = st.text_input("Email Address")

            qualification = st.selectbox(
                "Qualification",
                ["B.Sc Computer Science", "BCA", "B.Tech",
                 "B.E", "M.Sc Computer Science", "Other"]
            )

            skills = st.text_area(
                "Your Current Skills",
                placeholder="Example: Python, HTML, SQL"
            )

            interest = st.selectbox(
                "Interested Career",
                list(career_skills.keys())
            )

            save = st.form_submit_button("Save Details & Continue")

        if save:
            if not name.strip() or not email.strip():
                st.warning("Please enter your name and email.")
            else:
                conn = get_connection()
                cur = conn.cursor()

                cur.execute("""
                    INSERT INTO students
                    (username,name,email,qualification,skills,career_interest)
                    VALUES (?,?,?,?,?,?)
                """, (
                    st.session_state.username,
                    name,
                    email,
                    qualification,
                    skills,
                    interest
                ))

                conn.commit()
                conn.close()

                st.success("Student details saved!")
                st.session_state.page = "Career Guidance"
                st.rerun()

    # ========== CAREER GUIDANCE ==========

    elif page == "Career Guidance":

        st.markdown("""
        <div class="hero">
            <h1>🎯 Career Guidance</h1>
            <p class="muted">Explore your career direction.</p>
        </div>
        """, unsafe_allow_html=True)

        student = get_student()

        if student:
            name, email, qualification, skills, interest = student

            st.markdown(f"""
            <div class="glass">
                <h2>Hello, {name} 👋</h2>
                <p class="muted">Your selected career interest</p>
                <h2>🚀 {interest}</h2>
                <p class="muted">{career_info[interest]}</p>
            </div>
            """, unsafe_allow_html=True)

            if st.button("Continue to Skill Gap Analysis"):
                st.session_state.page = "Skill Gap Analysis"
                st.rerun()
        else:
            st.warning("Please complete Student Details first.")

    # ========== SKILL GAP ANALYSIS ==========

    elif page == "Skill Gap Analysis":

        st.markdown("""
        <div class="hero">
            <h1>📊 Skill Gap Analysis</h1>
            <p class="muted">
            Compare your current skills with required career skills.
            </p>
        </div>
        """, unsafe_allow_html=True)

        student = get_student()

        if student:
            name, email, qualification, skills, interest = student

            required = career_skills[interest]
            existing = [
                s.strip().lower()
                for s in skills.split(",") if s.strip()
            ]

            missing = [
                s for s in required if s.lower() not in existing
            ]

            col1, col2 = st.columns(2)

            with col1:
                with st.container(border=True):
                    st.subheader("✅ Your Current Skills")
                    if existing:
                        for skill in existing:
                            st.write("• " + skill.title())
                    else:
                        st.write("No skills entered.")

            with col2:
                with st.container(border=True):
                    st.subheader("🎯 Required Skills")
                    for skill in required:
                        st.write("• " + skill)

            with st.container(border=True):
                st.subheader("⚠️ Skills to Improve")

                if missing:
                    for skill in missing:
                        st.write("🔹 " + skill)
                else:
                    st.success("You have all the listed required skills!")
            if st.button("Continue to Skill Recommendation"):
                st.session_state.page = "Skill Recommendation"
                st.rerun()
        else:
            st.warning("Please complete Student Details first.")

    # ========== SKILL RECOMMENDATION ==========

    elif page == "Skill Recommendation":

        st.markdown("""
        <div class="hero">
            <h1>💡 Skill Recommendation</h1>
            <p class="muted">
            Discover the skills you should learn next.
            </p>
        </div>
        """, unsafe_allow_html=True)

        student = get_student()

        if student:
            name, email, qualification, skills, interest = student

            required = career_skills[interest]
            existing = [
                s.strip().lower()
                for s in skills.split(",") if s.strip()
            ]

            missing = [
                s for s in required if s.lower() not in existing
            ]

            with st.container(border=True):
                st.subheader("Recommended Skills")

                if missing:
                    for i, skill in enumerate(missing, 1):
                        st.write(f"{i}. {skill}")
                else:
                    st.success("You have all the listed required skills!")

            st.info("Practise these skills to prepare for your career.")

            if st.button("Continue to Learning Roadmap"):
                st.session_state.page = "Learning Roadmap"
                st.rerun()

        else:
            st.warning("Please complete Student Details first.")
    # ========== LEARNING ROADMAP ==========

    elif page == "Learning Roadmap":

        st.markdown("""
        <div class="hero">
            <h1>🚀 Learning Roadmap</h1>
            <p class="muted">
            Follow this four-week learning plan.
            </p>
        </div>
        """, unsafe_allow_html=True)

        roadmap = [
            ("WEEK 01", "📚 Learn the Basics",
             "Understand the fundamentals of your selected skills."),
            ("WEEK 02", "💻 Practise Concepts",
             "Study important concepts and solve practice questions."),
            ("WEEK 03", "🧩 Build Small Programs",
             "Apply your knowledge through practical programs."),
            ("WEEK 04", "🏆 Create a Mini Project",
             "Build a mini project and review what you learned.")
        ]

        for week, heading, description in roadmap:
            st.markdown(f"""
            <div class="glass">
                <h3>{week} — {heading}</h3>
                <p class="muted">{description}</p>
            </div>
            """, unsafe_allow_html=True)

        st.success("Your learning roadmap is ready!")

        if st.button("Finish"):
            st.balloons()
            st.success("Congratulations! Keep learning and growing.")