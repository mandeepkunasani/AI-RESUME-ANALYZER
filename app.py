import streamlit as st
import PyPDF2
import matplotlib.pyplot as plt
from PIL import Image
import pytesseract
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as RLImage
from reportlab.lib.styles import getSampleStyleSheet

st.set_page_config(page_title="AI Resume Analyzer", layout="wide")

# ---------- SESSION ----------
if "users" not in st.session_state:
    st.session_state.users = {}
if "profiles" not in st.session_state:
    st.session_state.profiles = {}
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "current_user" not in st.session_state:
    st.session_state.current_user = None
if "chat" not in st.session_state:
    st.session_state.chat = []

# ---------- TEXT EXTRACTION ----------
def extract_text(file):
    if file.type == "application/pdf":
        reader = PyPDF2.PdfReader(file)
        text = ""
        for p in reader.pages:
            if p.extract_text():
                text += p.extract_text()
        return text
    elif file.type.startswith("image"):
        image = Image.open(file)
        return pytesseract.image_to_string(image)
    return ""

# ---------- AI AGENT ----------
class ResumeAgent:
    def __init__(self, text):
        self.text = text.lower()
        self.skills_db = ["python","java","sql","machine learning","html","css","javascript"]

    def perceive(self):
        self.skills = [s for s in self.skills_db if s in self.text]
        self.has_project = "project" in self.text
        self.has_exp = "experience" in self.text
        self.has_edu = "education" in self.text

    def evaluate(self):
        score = len(self.skills)*5
        if self.has_project: score += 20
        if self.has_exp: score += 20
        if self.has_edu: score += 15
        return min(score,100)

    def improve_resume(self):
        return 80

    def feedback(self, score):
        good, improve = [], []

        if score >= 60:
            if self.skills:
                good.append("Good technical skills")
            if self.has_project:
                good.append("Projects included")

        if score < 60:
            improve.append("Add strong projects")
            improve.append("Add more skills")
        elif score < 80:
            improve.append("Add achievements")
            improve.append("Improve formatting")

        return good, improve

# ---------- DONUT GRAPH ----------
def create_graph(score):
    fig, ax = plt.subplots()
    sizes = [score, 100-score]
    colors = ['#00C853', '#FF5252']

    ax.pie(sizes, colors=colors, startangle=90,
           wedgeprops={'width':0.4})

    ax.text(0,0,f"{score}%", ha='center', va='center', fontsize=20)
    return fig

# ---------- PDF REPORT ----------
def create_pdf(old_score, new_score, chart_path):
    doc = SimpleDocTemplate("report.pdf")
    styles = getSampleStyleSheet()

    content = []
    content.append(Paragraph("AI Resume Analyzer Report", styles['Title']))
    content.append(Spacer(1, 10))
    content.append(Paragraph(f"Old Score: {old_score}", styles['Normal']))
    content.append(Paragraph(f"Improved Score: {new_score}", styles['Normal']))
    content.append(Spacer(1, 10))
    content.append(RLImage(chart_path, width=300, height=300))

    doc.build(content)
    return "report.pdf"

# ---------- CHATBOT ----------
def chatbot(msg):
    msg = msg.lower()

    qa = {
        "how to make resume": "Start with personal info, skills, education, and projects.",
        "what to include": "Include skills, projects, education, contact details.",
        "best skills": "Python, SQL, Java, ML basics.",
        "projects important": "Yes, projects are very important.",
        "how many projects": "Add 2–3 strong projects.",
        "objective": "Short career goal statement.",
        "how to improve": "Add achievements and numbers.",
        "what is ats": "ATS filters resumes automatically.",
        "pass ats": "Use keywords and simple format.",
        "add hobbies": "Yes, but keep relevant.",
        "write skills": "List technical and soft skills.",
        "internship": "Internship improves resume.",
        "get internship": "Apply online and build projects.",
        "summary": "Short profile description.",
        "write projects": "Mention tools, problem, result.",
        "format": "Use clean and simple format.",
        "add photo": "Not required normally.",
        "stand out": "Add unique projects.",
        "mistakes": "Avoid spelling errors.",
        "recruiters see": "Skills, projects, clarity.",
        "education": "Mention college and CGPA.",
        "fresher resume": "Resume without experience.",
        "keywords": "Use job role keywords.",
        "templates": "Use simple templates.",
        "experience": "Mention role and impact.",
        "tools": "Use Word, Canva.",
        "achievements": "Add measurable results.",
        "strong resume": "Focus on skills + projects",
        "page length": "Keep it 1 page",
        "languages": "Mention programming languages",
        "certifications": "Add relevant certifications"
    }

    for key in qa:
        if key in msg:
            return qa[key]

    return "Ask any resume question 😊"

# ---------- AUTH ----------
if not st.session_state.logged_in:

    st.title("🚀 AI Resume Analyzer")

    option = st.radio("Choose Option", ["Sign In","Sign Up"])

    if option == "Sign Up":
        name = st.text_input("Name")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")

        if st.button("Register"):
            st.session_state.users[email] = password
            st.session_state.profiles[email] = {"name": name}
            st.success("Account created!")

    if option == "Sign In":
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            if email in st.session_state.users and st.session_state.users[email] == password:
                st.session_state.logged_in = True
                st.session_state.current_user = email
                st.rerun()
            else:
                st.error("Invalid login")

# ---------- MAIN ----------
else:

    st.sidebar.title("Menu")
    menu = st.sidebar.radio("Go to", ["Dashboard","Analyze","Chatbot","Compare","Profile"])

    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()

    user = st.session_state.current_user

    # DASHBOARD
    if menu == "Dashboard":
        name = st.session_state.profiles[user]["name"]
        st.title("📊 Dashboard")
        st.markdown(f"## 👋 Welcome, {name}")
        st.write("Improve your resume 🚀")

    # ANALYZE
    if menu == "Analyze":
        st.title("📄 Resume Analyzer")

        file = st.file_uploader("Upload Resume", type=["pdf","png","jpg"])

        if file:
            text = extract_text(file)

            agent = ResumeAgent(text)
            agent.perceive()

            old_score = agent.evaluate()

            if old_score < 50:
                st.error(f"Old Score: {old_score}")

                new_score = agent.improve_resume()
                st.success(f"Improved Score: {new_score}")

                fig = create_graph(new_score)
                st.pyplot(fig)
                fig.savefig("chart.png")

                # 🔥 FEEDBACK
                good, improve = agent.feedback(new_score)

            else:
                st.success(f"Score: {old_score}")

                fig = create_graph(old_score)
                st.pyplot(fig)
                fig.savefig("chart.png")

                # 🔥 FEEDBACK
                good, improve = agent.feedback(old_score)

            # 🔥 DISPLAY FEEDBACK
            if good:
                st.subheader("✅ Good Points")
                for g in good:
                    st.write("-", g)

            if improve:
                st.subheader("⚠️ Needs Improvement")
                for i in improve:
                    st.write("-", i)

            pdf = create_pdf(old_score, new_score if old_score < 50 else old_score, "chart.png")

            with open(pdf, "rb") as f:
                st.download_button("Download Report", f, file_name="report.pdf")

    # CHATBOT
    if menu == "Chatbot":
        st.title("🤖 Resume Assistant")

        for msg in st.session_state.chat:
            st.write(msg)

        user_input = st.text_input("Ask resume questions")

        if st.button("Send"):
            reply = chatbot(user_input)
            st.session_state.chat.append("You: " + user_input)
            st.session_state.chat.append("Bot: " + reply)
            st.rerun()

    # COMPARE
    if menu == "Compare":
        st.title("⚖️ Compare Resumes")

        f1 = st.file_uploader("Old Resume", type=["pdf","png","jpg"])
        f2 = st.file_uploader("New Resume", type=["pdf","png","jpg"])

        if f1 and f2:
            t1 = extract_text(f1)
            t2 = extract_text(f2)

            a1 = ResumeAgent(t1); a1.perceive()
            a2 = ResumeAgent(t2); a2.perceive()

            s1 = a1.evaluate()
            s2 = a2.evaluate()

            st.write("Old:", s1)
            st.write("New:", s2)

            if s2 > s1:
                st.success("Improved 🔥")
            else:
                st.warning("Needs improvement")

    # PROFILE
    if menu == "Profile":
        st.title("👤 Profile")

        profile = st.session_state.profiles[user]

        name = st.text_input("Name", value=profile.get("name",""))
        age = st.text_input("Age", value=profile.get("age",""))
        role = st.text_input("Role", value=profile.get("role",""))
        phone = st.text_input("Phone", value=profile.get("phone",""))

        if st.button("Save Profile"):
            st.session_state.profiles[user] = {
                "name": name,
                "age": age,
                "role": role,
                "phone": phone
            }
            st.success("Profile Updated Successfully!")