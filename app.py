from flask import Flask, request, redirect, url_for, session, flash, render_template_string, get_flashed_messages
import sqlite3
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__, static_folder="assets")
app.secret_key = "change-this-to-a-long-private-secret"
DB_NAME = "career_guidance.db"


# ---------------- DATABASE ----------------
def get_db():
    connection = sqlite3.connect(DB_NAME)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with get_db() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL,
                education TEXT DEFAULT '',
                interests TEXT DEFAULT '',
                skills TEXT DEFAULT '',
                career TEXT DEFAULT '',
                goal TEXT DEFAULT ''
            )
        """)
        columns = {row["name"] for row in con.execute("PRAGMA table_info(users)")}
        for column in ("education", "interests", "skills", "career", "goal"):
            if column not in columns:
                con.execute(f"ALTER TABLE users ADD COLUMN {column} TEXT DEFAULT ''")


def get_user():
    user_id = session.get("user_id")

    if user_id is None:
        return None

    with get_db() as con:
        row = con.execute(
            "SELECT * FROM users WHERE id=?",
            (user_id,)
        ).fetchone()

    if row is None:
        return None

    user = dict(row)

    for field in ("education", "interests", "skills", "career", "goal"):
        user[field] = session.get("temp_" + field, "")

    return user

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please login to open your dashboard.")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


def progress_percentage(user):
    if user is None:
        return 0
    items = ("education", "career", "skills", "goal")
    completed = sum(bool((user[item] or "").strip()) for item in items)
    return completed * 25


# ---------------- SHARED DESIGN ----------------
LAYOUT = r"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{{ page_title }} | AI-Based Smart Career Guidance and Skill Gap Analyser</title>
<style>
:root {
  --background:#100d20; --panel:#1d1832; --panel2:#292143;
  --purple:#9670cf; --light-purple:#dfccff; --navy:#172b4d;
  --cyan:#8bd8e8; --white:#faf8ff; --muted:#c0b8d0; --border:#403653;
}
* { box-sizing:border-box; }
body {
  margin:0; min-height:100vh; color:var(--white);
  font-family:Segoe UI,Arial,sans-serif; font-size:16px;
  background:radial-gradient(ellipse at top right,#29204a 0%,#100d20 58%);
}
a { color:inherit; text-decoration:none; }
header {
  display:flex; justify-content:space-between; align-items:center; gap:18px;
  padding:18px 5%; background:#100d20ed; border-bottom:1px solid var(--border);
}
.brand { font-weight:800; color:var(--light-purple); font-size:16px; letter-spacing:.4px; }
nav { display:flex; gap:16px; flex-wrap:wrap; }
nav a { color:var(--muted); font-size:13px; }
nav a:hover { color:var(--cyan); }
main { width:min(1080px,92%); margin:36px auto 55px; }
h1 { font-size:clamp(34px,5vw,56px); line-height:1.12; margin:14px 0; }
h2 { font-size:28px; margin:8px 0 12px; }
h3 { color:var(--light-purple); margin:0 0 10px; }
p { color:var(--muted); line-height:1.7; }
.eyebrow { color:var(--cyan); font-size:12px; font-weight:800; letter-spacing:2px; text-transform:uppercase; }

.hero { display:grid; grid-template-columns:1.2fr .8fr; gap:28px; align-items:center; padding:34px 0; }

/* Career-themed animated illustration for the Landing Page */
.hero-art {
  min-height:285px;
  border-radius:25px;
  border:1px solid #5c4b7a;
  background:linear-gradient(145deg,#30224e,#172b4d);
  display:grid;
  place-items:center;
  position:relative;
  overflow:hidden;
}
.career-scene {
  width:240px;
  height:220px;
  position:relative;
  display:grid;
  place-items:center;
  animation:sceneFloat 4s ease-in-out infinite;
}
.career-orbit {
  position:absolute;
  width:210px;
  height:210px;
  border:1px solid #c5a9ff66;
  border-radius:50%;
  animation:orbitPulse 4s ease-in-out infinite;
}
.career-core {
  width:115px;
  height:100px;
  border-radius:22px;
  background:linear-gradient(145deg,#9670cf,#5c78b8);
  display:grid;
  place-items:center;
  font-size:58px;
  box-shadow:0 0 35px #9670cf88;
  z-index:2;
}
.career-label {
  position:absolute;
  padding:9px 13px;
  border:1px solid #8d78b7;
  border-radius:12px;
  background:#292143;
  color:#dfccff;
  font-size:12px;
  font-weight:700;
  animation:labelFloat 3s ease-in-out infinite;
  z-index:3;
}
.career-label.one { top:5px; left:0; }
.career-label.two { right:0; top:75px; animation-delay:1s; }
.career-label.three { bottom:0; left:25px; animation-delay:2s; }

@keyframes sceneFloat {
  0%,100% { transform:translateY(0); }
  50% { transform:translateY(-10px); }
}
@keyframes orbitPulse {
  0%,100% { transform:scale(1); opacity:.5; }
  50% { transform:scale(1.08); opacity:1; }
}
@keyframes labelFloat {
  0%,100% { transform:translateY(0); }
  50% { transform:translateY(-7px); }
}

/* Subtle animation shared by all pages */
.card,.step {
  animation:pageAppear .7s ease both;
}
@keyframes pageAppear {
  from { opacity:0; transform:translateY(12px); }
  to { opacity:1; transform:translateY(0); }
}
.btn {
  transition:transform .25s ease, box-shadow .25s ease;
}
.btn:hover {
  transform:translateY(-3px);
  box-shadow:0 7px 20px #9670cf55;
}
.bar span { transition:width .8s ease; }
@media (prefers-reduced-motion:reduce) {
  *,*::before,*::after {
    animation:none !important;
    transition:none !important;
  }
}

.card {
  background:linear-gradient(145deg,#292143,#19162d); border:1px solid var(--border);
  border-radius:20px; padding:24px; box-shadow:0 14px 38px #0003;
}
.grid { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:18px; }
.grid.three { grid-template-columns:repeat(3,minmax(0,1fr)); }
.tag {
  display:inline-block; margin:4px 5px 4px 0; padding:7px 12px; border-radius:30px;
  background:#382d54; border:1px solid #665287; color:var(--light-purple); font-size:12px;
}
label { display:block; margin:14px 0 7px; color:#eee5ff; font-weight:700; font-size:14px; }
input,textarea,select {
  width:100%; padding:13px 14px; border-radius:11px; border:1px solid #574b70;
  background:#100e20; color:white; font:inherit; outline:none;
}
textarea { min-height:100px; resize:vertical; }
input:focus,textarea:focus,select:focus { border-color:var(--purple); box-shadow:0 0 0 3px #9670cf22; }
.btn {
  display:inline-block; border:0; border-radius:12px; padding:12px 21px;
  background:linear-gradient(100deg,#9670cf,#5c78b8); color:white;
  font-size:14px; font-weight:750; cursor:pointer;
}
.btn.secondary { background:#292542; border:1px solid #62547e; color:var(--light-purple); }
.actions { display:flex; gap:11px; flex-wrap:wrap; margin-top:22px; }
.next-row { display:flex; justify-content:flex-end; margin-top:24px; }
.flash {
  padding:12px 15px; border-radius:10px; margin:12px 0;
  background:#34294d; border:1px solid #66518a; color:#fff;
}
.stat { font-size:42px; font-weight:800; color:var(--cyan); }
.bar { height:13px; background:#100e20; border-radius:20px; overflow:hidden; margin:14px 0; }
.bar span { display:block; height:100%; background:linear-gradient(90deg,#9670cf,#8bd8e8); }
.step { padding:17px; margin:11px 0; border-radius:14px; background:#17142a; border:1px solid var(--border); }
.small { font-size:12px; color:var(--muted); }
footer { text-align:center; border-top:1px solid var(--border); padding:22px; color:#9d94ae; font-size:12px; }
@media(max-width:760px) {
  header { align-items:flex-start; flex-direction:column; }
  .hero { grid-template-columns:1fr; padding-top:10px; }
  .grid,.grid.three { grid-template-columns:1fr; }
  main { margin-top:22px; }
}
/* DASHBOARD & TRACKER ANIMATIONS */
.dashboard-heading ~ .grid .card,
.tracker-heading ~ .grid .card,
.tracker-heading ~ .card {
    animation: premiumEntry .7s ease both;
}

.dashboard-heading ~ .grid .bar span,
.tracker-heading ~ .grid .bar span {
    transform: scaleX(0);
    transform-origin: left;
    animation: progressGlow 1.2s ease forwards;
    box-shadow: 0 0 12px #9670cf66;
}

.tracker-heading ~ .grid .step,
.tracker-heading ~ .card .step {
    animation: premiumEntry .6s ease both;
}

@keyframes premiumEntry {
    from { opacity: 0; transform: translateY(18px); }
    to { opacity: 1; transform: translateY(0); }
}

@keyframes progressGlow {
    to { transform: scaleX(1); }
}
.dashboard-heading ~ .grid .card:hover {
    transform: translateY(-8px) scale(1.02);
    border-color: #9670cf;
    box-shadow: 0 15px 35px #9670cf70;
    transition: all .3s ease;
}
</style>
</head>
<body class="{{ page_title|lower|replace(' ', '-') }}">
<header>
  <a class="brand" href="{{ url_for('landing') }}">✦ AI CAREER GUIDANCE</a>
  <nav>
  {% if logged_in %}
    <a href="{{ url_for('dashboard') }}">Dashboard</a>
    <a href="{{ url_for('profile') }}">My Profile</a>
    <a href="{{ url_for('career') }}">Career</a>
    <a href="{{ url_for('skill_gap') }}">Skill Gap</a>
    <a href="{{ url_for('recommendations') }}">Recommendations</a>
    <a href="{{ url_for('roadmap') }}">Roadmap</a>
    <a href="{{ url_for('tracker') }}">Progress</a>
    <a href="{{ url_for('logout') }}">Logout</a>
  {% else %}
    <a href="{{ url_for('register') }}">Registration</a>
    <a href="{{ url_for('login') }}">Login</a>
  {% endif %}
  </nav>
</header>
<main>
  {% with messages=get_flashed_messages() %}
    {% for message in messages %}<div class="flash">{{ message }}</div>{% endfor %}
  {% endwith %}
  {{ page_content|safe }}
</main>
<footer>AI-Based Smart Career Guidance and Skill Gap Analyser · Discover · Analyse · Grow</footer>
<script>
window.addEventListener("pageshow", function(event) {
    if (event.persisted) {
        window.location.reload();
    }
});
</script>
</body>
</html>
"""


def show_page(title, template, **values):
    page_content = render_template_string(template, **values)
    return render_template_string(
        LAYOUT,
        page_title=title,
        page_content=page_content,
        logged_in=bool(session.get("user_id"))
    )


# ---------------- 1. LANDING PAGE ----------------
@app.route("/")
def landing():
    template = """
    <section class="hero">
      <div>
        <div class="eyebrow">Your future starts here</div>
        <h1>AI-Based Smart Career Guidance and Skill Gap Analyser</h1>
        <p>Explore career opportunities, understand the skills you need and create a clear path towards your goals.</p>
        <span class="tag">Career Discovery</span>
        <span class="tag">Skill Analysis</span>
        <span class="tag">Learning Roadmap</span>
        <div class="actions">
          <a class="btn" href="{{ url_for('register') }}">Get Started</a>
          <a class="btn secondary" href="{{ url_for('login') }}">Login</a>
        </div>
      </div>
      <div class="hero-art">
        <div class="career-scene">
          <div class="career-orbit"></div>
          <div class="career-core">💼</div>
          <div class="career-label one">CAREER</div>
          <div class="career-label two">SKILLS ↗️</div>
          <div class="career-label three">GROWTH</div>
        </div>
      </div>
    </section>
    <div class="grid three">
      <div class="card"><h3>01 · Discover</h3><p>Explore career paths that connect with your interests.</p></div>
      <div class="card"><h3>02 · Analyse</h3><p>Review skills related to your selected career.</p></div>
      <div class="card"><h3>03 · Grow</h3><p>Set a learning goal and monitor your progress.</p></div>
    </div>
    <div class="next-row"><a class="btn" href="{{ url_for('register') }}">Next</a></div>
    """
    return show_page("Home", template)


# ---------------- 2. REGISTRATION ----------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or len(password) < 6:
            flash("Please enter all details. Password must be at least 6 characters.")
        else:
            try:
                with get_db() as con:
                    con.execute(
                        "INSERT INTO users(name,email,password) VALUES(?,?,?)",
                        (name, email, generate_password_hash(password))
                    )
                session.clear()
                flash("Registration successful. Now login with your email and password.")
                return redirect(url_for("login"))
            except sqlite3.IntegrityError:
                flash("This email is already registered. Please login.")
                return redirect(url_for("login"))

    template = """
    <div class="card" style="max-width:580px;margin:auto">
      <div class="eyebrow">Create your account first</div>
      <h2>Registration</h2>
      <form method="post" action="{{ url_for('register') }}">
        <label>Full name</label><input name="name" required>
        <label>Email address</label><input type="email" name="email" required>
        <label>Password (minimum 6 characters)</label><input type="password" name="password" minlength="6" required>
        <div class="actions"><button class="btn" type="submit">Register</button>
        <a class="btn secondary" href="{{ url_for('login') }}">Already registered? Login</a></div>
      </form>
      <div class="next-row"><a class="btn" href="{{ url_for('login') }}">Next</a></div>
    </div>
    """
    return show_page("Registration", template)


# ---------------- 3. LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        with get_db() as con:
            user = con.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()

        if user and check_password_hash(user["password"], password):
            session.clear()
            session["user_id"] = user["id"]
            flash("Login successful. Welcome to your dashboard.")
            return redirect(url_for("dashboard"))

        flash("Email or password is incorrect. If you are new, register first.")

    template = """
    <div class="card" style="max-width:540px;margin:auto">
      <div class="eyebrow">Login after registration</div><h2>Login</h2>
      <form method="post" action="{{ url_for('login') }}">
        <label>Email address</label><input type="email" name="email" required>
        <label>Password</label><input type="password" name="password" required>
        <div class="actions"><button class="btn" type="submit">Login</button>
        <a class="btn secondary" href="{{ url_for('register') }}">New user? Register</a></div>
      </form>
    </div>
    """
    return show_page("Login", template)
#-----------------4.DASHBOARD--------------------
@app.route("/dashboard")
@login_required
def dashboard():
    user = get_user()
    progress = progress_percentage(user)

    skills = [
        s.strip() for s in (user["skills"] or "").split(",")
        if s.strip()
    ]

    skill_count = len(skills)

    career_skills = {
        "Web Developer": ["HTML", "CSS", "JavaScript", "Responsive Design", "Git"],
        "Python Developer": ["Python", "SQL", "Problem Solving", "APIs", "Git"],
        "Backend Developer": ["Python", "Java", "SQL", "APIs", "Database Design"],
        "Data Analyst": ["Excel", "SQL", "Python", "Statistics", "Data Visualisation"],
        "Software Tester": ["Manual Testing", "Test Cases", "Bug Reporting", "SQL", "Automation Basics"],
        "Java Developer": ["Java", "OOP", "SQL", "Data Structures", "Git"]
    }

    required = career_skills.get(user["career"], [])
    known = {s.lower() for s in skills}
    learned_count = sum(1 for s in required if s.lower() in known)
    pending_count = len(required) - learned_count

    template = """
    <style>
    .dashboard-animated .dash-card {
        opacity: 0;
        animation: dashCardShow .8s ease forwards;
        border: 1px solid #403653;
        transition: box-shadow .3s ease, border-color .3s ease;
    }

    .dashboard-animated .dash-card:nth-child(2) {
        animation-delay: .15s;
    }

    .dashboard-animated .dash-card:nth-child(3) {
        animation-delay: .30s;
    }

    .dashboard-animated .dash-card:hover {
        border-color: #9670cf;
        box-shadow: 0 12px 30px #9670cf55;
    }

    .dashboard-animated .dash-stat {
        animation: dashNumberShow .9s ease both;
        animation-delay: .35s;
    }

    .dashboard-animated .bar span {
        display: block;
        transform: scaleX(0);
        transform-origin: left;
        animation: dashBarFill 1.5s .5s ease forwards;
        box-shadow: 0 0 14px #9670cf99;
    }

    .dashboard-animated .dash-heading {
        animation: dashHeadingShow .8s ease both;
    }

    .career-animation-area {
        display: flex;
        justify-content: center;
        align-items: center;
        width: 100%;
        margin: 15px auto 22px;
    }

    .career-animation-image {
        display: block;
        width: 100%;
        max-width: 508px;
        height: auto;
        border-radius: 14px;
    }

    @keyframes dashCardShow {
        from {opacity:0;transform:translateY(35px);}
        to {opacity:1;transform:translateY(0);}
    }

    @keyframes dashNumberShow {
        from {opacity:0;transform:scale(.7);}
        to {opacity:1;transform:scale(1);}
    }

    @keyframes dashBarFill {
        to {transform:scaleX(1);}
    }

    @keyframes dashHeadingShow {
        from {opacity:0;transform:translateY(-15px);}
        to {opacity:1;transform:translateY(0);}
    }

    @media (max-width: 600px) {
        .career-animation-image {
            max-width: 100%;
        }
    }

    @media (prefers-reduced-motion: reduce) {
        .dashboard-animated * {
            animation:none !important;
            opacity:1 !important;
            transform:none !important;
        }
    }
    </style>

    <div class="dashboard-animated">
      <div class="eyebrow dash-heading">Your personal workspace</div>
      <h2 class="dash-heading">Welcome, {{ user['name'] }}!</h2>
      <p>Your career journey at a glance.</p>
      {% if request.args.get('show_animation') == '1' %}
<div class="career-animation-area">
    <video class="career-animation-image" autoplay muted loop playsinline controls>
        <source src="{{ url_for('static', filename='career_steps.mp4') }}" type="video/mp4">
    </video>
</div>
{% endif %}
      
      <div class="grid three">
        <div class="card dash-card">
          <h3>Profile Progress</h3>
          <div class="dash-stat">{{ progress }}%</div>
        </div>
        <div class="card dash-card">
          <h3>Current Skills</h3>
          <div class="dash-stat">{{ skill_count }}</div>
        </div>
        <div class="card dash-card">
          <h3>Selected Career</h3>
          <div class="dash-stat">{{ user['career'] }}</div>
        </div>
      </div>

      <div class="grid" style="margin-top:18px">
        <div class="card">
          <h3>Skills Already Known</h3>
          <div class="dash-stat">{{ learned_count }}</div>
        </div>
        <div class="card">
          <h3>Skills To Learn</h3>
          <div class="dash-stat">{{ pending_count }}</div>
        </div>
      </div>

      <div class="grid three" style="margin-top:18px">
        <div class="card">
          <h3>My Profile</h3>
          <p>View and update your details.</p>
          <a class="btn" href="{{ url_for('profile') }}">My Profile</a>
        </div>
        <div class="card">
          <h3>Skill Gap Analysis</h3>
          <p>Check the skills you need to learn.</p>
          <a class="btn" href="{{ url_for('skill_gap') }}">Skill Gap Analysis</a>
        </div>
        <div class="card">
          <h3>Career Progress Tracker</h3>
          <p>Track your career preparation.</p>
          <a class="btn" href="{{ url_for('tracker') }}">Career Progress Tracker</a>
        </div>
      </div>

      <div class="next-row">
        <a class="btn" href="{{ url_for('profile') }}">Next</a>
      </div>
    </div>
    """

    return show_page(
        "Dashboard",
        template,
        user=user,
        progress=progress,
        skill_count=skill_count,
        learned_count=learned_count,
        pending_count=pending_count
    )
# ---------------- 5. MY PROFILE ----------------
@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    if request.method == "POST":
        session["temp_education"] = request.form.get("education", "").strip()
        session["temp_interests"] = request.form.get("interests", "").strip()
        session["temp_skills"] = request.form.get("skills", "").strip()

        flash("Profile saved successfully.")
        return redirect(url_for("profile"))

    user = get_user()
    template = """
    <div class="eyebrow">Know your strengths</div><h2>My Profile</h2>
    <p>Enter your education, career interests and the skills you already know.</p>
    <div class="card"><form method="post" action="{{ url_for('profile') }}">
      <label>Education</label><input name="education" value="{{ user['education'] or '' }}" placeholder="Example: B.Sc Computer Science" required>
      <label>Career interests</label><textarea name="interests" placeholder="Example: Web development, Python, Data Analytics" required>{{ user['interests'] or '' }}</textarea>
      <label>Current skills</label><textarea name="skills" placeholder="Example: Python, HTML, CSS, SQL" required>{{ user['skills'] or '' }}</textarea>
      <div class="actions"><button class="btn" type="submit">Save Profile</button></div>
    </form></div>
    <div class="next-row"><a class="btn" href="{{ url_for('career') }}">Next</a></div>
    """
    return show_page("My Profile", template, user=user)


# ---------------- 6. CAREER GUIDANCE ----------------
@app.route("/career", methods=["GET", "POST"])
@login_required
def career():
    if request.method == "POST":
        session["temp_career"] = request.form.get("career", "").strip()
        flash("Career choice saved.")
        return redirect(url_for("career"))

    user = get_user()
    template = """
    <div class="eyebrow">Find your direction</div><h2>Career Guidance</h2>
    <p>Explore these career areas and select the one you want to work towards.</p>
    <div class="grid">
      <div class="card"><h3>Web Developer</h3><p>Creates websites and web applications.</p></div>
      <div class="card"><h3>Python Developer</h3><p>Builds applications and backend services using Python.</p></div>
      <div class="card"><h3>Data Analyst</h3><p>Works with data, SQL, spreadsheets and reports.</p></div>
      <div class="card"><h3>Software Tester</h3><p>Tests software and reports defects.</p></div>
    </div>
    <div class="card" style="margin-top:18px"><form method="post" action="{{ url_for('career') }}">
      <label>Select your career</label>
      <select name="career" required>
        <option value="">Choose a career</option>
        {% for item in ['Web Developer','Python Developer','Data Analyst','Software Tester','Java Developer','Backend Developer'] %}
        <option value="{{ item }}" {% if user['career']==item %}selected{% endif %}>{{ item }}</option>
        {% endfor %}
      </select>
      <div class="actions"><button class="btn" type="submit">Save Career</button></div>
    </form></div>
    <div class="next-row"><a class="btn" href="{{ url_for('skill_gap') }}">Next</a></div>
    """
    return show_page("Career Guidance", template, user=user)


# ---------------- 7. SKILL GAP ANALYSIS ----------------
@app.route("/skill-gap")
@login_required
def skill_gap():
    user = get_user()
    career_skills = {
        "Web Developer": "HTML, CSS, JavaScript, Responsive Design, Git",
        "Python Developer": "Python, Problem Solving, SQL, APIs, Git",
        "Backend Developer": "Python or Java, SQL, APIs, Database Design, Git",
        "Data Analyst": "Excel, SQL, Python, Data Visualisation, Statistics",
        "Software Tester": "Manual Testing, Test Cases, Bug Reporting, SQL, Automation Basics",
        "Java Developer": "Java, OOP, SQL, Data Structures, Git"
    }
    suggested = career_skills.get(user["career"], "Select a career to view related skills.")
    template = """
    <div class="eyebrow">Understand the skills you need</div><h2>Skill Gap Analysis</h2>
    <div class="grid">
      <div class="card"><h3>Your Current Skills</h3><p>{{ user['skills'] or 'Add your skills in My Profile.' }}</p></div>
      <div class="card"><h3>Your Selected Career</h3><p>{{ user['career'] or 'Choose a career in Career Guidance.' }}</p></div>
    </div>
    <div class="card" style="margin-top:18px"><h3>Skills commonly useful for this career</h3>
      <p>{{ suggested }}</p>
      <p class="small">These are general suggestions, not an automatic test of your skill level.</p>
    </div>
    <div class="next-row"><a class="btn" href="{{ url_for('recommendations') }}">Next</a></div>
    """
    return show_page("Skill Gap Analysis", template, user=user, suggested=suggested)


# ---------------- 8. SKILL RECOMMENDATIONS ----------------

@app.route("/recommendations")
@login_required
def recommendations():

    user = get_user()

    career_skills = {
        "Web Developer": ["HTML", "CSS", "JavaScript", "Responsive Design", "Git"],
        "Python Developer": ["Python", "SQL", "Problem Solving", "APIs", "Git"],
        "Backend Developer": ["Python", "Java", "SQL", "APIs", "Database Design"],
        "Data Analyst": ["Excel", "SQL", "Python", "Statistics", "Data Visualisation"],
        "Software Tester": ["Manual Testing", "Test Cases", "Bug Reporting", "SQL", "Automation Basics"],
        "Java Developer": ["Java", "OOP", "SQL", "Data Structures", "Git"]
    }

    selected_career = user["career"] or ""
    required_skills = career_skills.get(selected_career, [])

    current_skills = [
        skill.strip().lower()
        for skill in (user["skills"] or "").split(",")
        if skill.strip()
    ]

    learned = []
    recommended = []

    for skill in required_skills:
        if skill.lower() in current_skills:
            learned.append(skill)
        else:
            recommended.append(skill)

    template = """
    <div class="eyebrow">Improve your career skills</div>
    <h2>Skill Recommendations</h2>

    <div class="card">
        <h3>Your Selected Career</h3>
        <p>{{ career or 'Please select your career first.' }}</p>
    </div>

    <div class="grid" style="margin-top:18px">

        <div class="card">
            <h3>Skills You Already Know</h3>
            {% for skill in learned %}
                <span class="tag">✓ {{ skill }}</span>
            {% else %}
                <p>No matching skills found in your profile.</p>
            {% endfor %}
        </div>

        <div class="card">
            <h3>Recommended Skills to Learn</h3>
            {% for skill in recommended %}
                <span class="tag">+ {{ skill }}</span>
            {% else %}
                <p>You have all the listed skills!</p>
            {% endfor %}
        </div>

    </div>

    <div class="next-row">
        <a class="btn" href="{{ url_for('roadmap') }}">Next</a>
    </div>
    """

    return show_page(
        "Skill Recommendations",
        template,
        career=selected_career,
        learned=learned,
        recommended=recommended
    )
# ---------------- 9. LEARNING ROADMAP ----------------
@app.route("/roadmap", methods=["GET", "POST"])
@login_required
def roadmap():
    if request.method == "POST":
        session["temp_goal"] = request.form.get("goal", "").strip()
        flash("Goal saved.")
        return redirect(url_for("roadmap"))

    user = get_user()
    template = """
    <div class="eyebrow">Make a practical plan</div><h2>Learning Roadmap</h2>
    <div class="step"><h3>Step 1 · Foundation</h3><p>Revise basic concepts and practise simple exercises.</p></div>
    <div class="step"><h3>Step 2 · Core Skills</h3><p>Learn the important skills and tools for your selected career.</p></div>
    <div class="step"><h3>Step 3 · Practical Project</h3><p>Apply your learning by building a small project.</p></div>
    <div class="step"><h3>Step 4 · Career Preparation</h3><p>Prepare your resume and practise explaining your project.</p></div>
    <div class="card"><form method="post" action="{{ url_for('roadmap') }}">
      <label>Your learning goal</label>
      <input name="goal" value="{{ user['goal'] or '' }}" placeholder="Example: Complete Python basics" required>
      <div class="actions"><button class="btn" type="submit">Save Goal</button></div>
    </form></div>
    <div class="next-row"><a class="btn" href="{{ url_for('tracker') }}">Next</a></div>
    """
    return show_page("Learning Roadmap", template, user=user)


# ---------------- 10. CAREER PROGRESS TRACKER ----------------
@app.route("/tracker")
@login_required
def tracker():
    user = get_user()
    progress = progress_percentage(user)

    career_skills = {
        "Web Developer": ["HTML", "CSS", "JavaScript", "Responsive Design", "Git"],
        "Python Developer": ["Python", "SQL", "Problem Solving", "APIs", "Git"],
        "Backend Developer": ["Python", "Java", "SQL", "APIs", "Database Design"],
        "Data Analyst": ["Excel", "SQL", "Python", "Statistics", "Data Visualisation"],
        "Software Tester": ["Manual Testing", "Test Cases", "Bug Reporting", "SQL", "Automation Basics"],
        "Java Developer": ["Java", "OOP", "SQL", "Data Structures", "Git"]
    }

    current = {
        s.strip().lower()
        for s in (user["skills"] or "").split(",")
        if s.strip()
    }

    required = career_skills.get(user["career"], [])
    learned = [s for s in required if s.lower() in current]
    pending = [s for s in required if s.lower() not in current]

    skill_progress = round(len(learned) / len(required) * 100) if required else 0

    tasks = [
        ("Education added", bool((user["education"] or "").strip())),
        ("Career selected", bool((user["career"] or "").strip())),
        ("Current skills added", bool((user["skills"] or "").strip())),
        ("Learning goal saved", bool((user["goal"] or "").strip()))
    ]

    template = """
    <div class="eyebrow">Track your journey</div>
    <h2>Career Progress Tracker</h2>

    <div class="grid">
      <div class="card">
        <h3>Overall Profile Progress</h3>
        <div class="stat">{{ progress }}%</div>
        <div class="bar"><span style="width:{{ progress }}%"></span></div>
      </div>

      <div class="card">
        <h3>Career Skill Progress</h3>
        <div class="stat">{{ skill_progress }}%</div>
        <div class="bar"><span style="width:{{ skill_progress }}%"></span></div>
        <p>{{ career or 'Select a career first' }}</p>
      </div>
    </div>

    <div class="grid" style="margin-top:18px">
      <div class="card">
        <h3>Skills You Know</h3>
        {% for skill in learned %}
          <div class="step">✓ {{ skill }}</div>
        {% else %}
          <p>No matching skills yet.</p>
        {% endfor %}
      </div>

      <div class="card">
        <h3>Skills To Learn</h3>
        {% for skill in pending %}
          <div class="step">○ {{ skill }}</div>
        {% else %}
          <p>All listed skills are covered!</p>
        {% endfor %}
      </div>
    </div>

    <div class="card" style="margin-top:18px">
      <h3>Profile Completion Status</h3>
      {% for label, done in tasks %}
        <div class="step">
          {{ '✓' if done else '○' }} &nbsp; {{ label }}
          <span style="float:right">
            {{ 'Completed' if done else 'Pending' }}
          </span>
        </div>
      {% endfor %}
    </div>

    <div class="next-row">
    </div>
    <a class="btn" href="{{ url_for('dashboard', show_animation=1) }}">Back to Dashboard</a>
    """

    return show_page(
        "Career Progress Tracker",
        template,
        progress=progress,
        skill_progress=skill_progress,
        learned=learned,
        pending=pending,
        tasks=tasks,
        career=user["career"]
    )
# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.")
    return redirect(url_for("landing"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
