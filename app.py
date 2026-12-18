import streamlit as st
import pandas as pd
import random

st.set_page_config(page_title="CSWIP 3.1 MCQ Practice", page_icon="🧑‍🏭", layout="centered")


st.markdown("""
<style>
/* Overall app background */
.stApp {
    background:
      radial-gradient(circle at 12% 8%, rgba(20, 184, 166, 0.20), transparent 28%),
      radial-gradient(circle at 88% 18%, rgba(59, 130, 246, 0.20), transparent 30%),
      linear-gradient(135deg, #071426 0%, #0b1f35 48%, #102b3b 100%);
    color: #f3f7fb;
}
[data-testid="stHeader"] {
    background: rgba(7, 20, 38, 0.65);
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #10283e 0%, #091827 100%);
    border-right: 1px solid rgba(148, 205, 220, 0.20);
}
[data-testid="stSidebar"] * {
    color: #edf7fb;
}
h1, h2, h3 {
    color: #f4fbff !important;
    letter-spacing: 0.2px;
}
p, label, [data-testid="stMarkdownContainer"] {
    color: #e2edf5;
}
div[data-testid="stMetric"] {
    background: rgba(16, 42, 63, 0.78);
    border: 1px solid rgba(125, 211, 224, 0.30);
    padding: 14px;
    border-radius: 14px;
}
div[data-testid="stAlert"] {
    border-radius: 12px;
}
.stButton > button, .stDownloadButton > button {
    border-radius: 11px;
    border: 1px solid rgba(94, 234, 212, 0.45);
    background: linear-gradient(90deg, #0f766e, #0e7490);
    color: white;
    font-weight: 700;
    min-height: 2.7rem;
}
.stButton > button:hover, .stDownloadButton > button:hover {
    border-color: #99f6e4;
    color: white;
    background: linear-gradient(90deg, #115e59, #155e75);
}
div[role="radiogroup"] > label {
    background: rgba(17, 48, 69, 0.78);
    border: 1px solid rgba(148, 205, 220, 0.22);
    border-radius: 10px;
    padding: 10px 12px;
    margin-bottom: 7px;
}
div[data-testid="stFileUploader"] {
    background: rgba(17, 48, 69, 0.55);
    border-radius: 12px;
    padding: 10px;
}
hr {
    border-color: rgba(148, 205, 220, 0.22);
}
</style>
""", unsafe_allow_html=True)


st.title("🧑‍🏭 CSWIP 3.1 – Welding Inspector Exam")
st.caption("Practice MCQs | Instant feedback | Marks | Upload your own questions")

REQUIRED = ["question", "option_a", "option_b", "option_c", "option_d", "correct_answer"]
SAMPLE_QUESTIONS = [
    {
        "question": "Which NDT method is commonly used to detect surface-breaking defects in non-porous materials?",
        "option_a": "Radiographic Testing (RT)",
        "option_b": "Liquid Penetrant Testing (PT)",
        "option_c": "Ultrasonic Testing (UT)",
        "option_d": "Visual Testing (VT)",
        "correct_answer": "B",
        "explanation": "PT can reveal surface-breaking discontinuities in clean, non-porous materials."
    },
    {
        "question": "What does WPS stand for?",
        "option_a": "Welding Procedure Specification",
        "option_b": "Weld Production Standard",
        "option_c": "Welder Performance Sheet",
        "option_d": "Welding Process System",
        "correct_answer": "A",
        "explanation": "A WPS gives the welding variables and instructions needed to make a weld."
    },
    {
        "question": "Which defect is typically associated with gas trapped in the weld metal?",
        "option_a": "Undercut",
        "option_b": "Porosity",
        "option_c": "Overlap",
        "option_d": "Misalignment",
        "correct_answer": "B",
        "explanation": "Porosity is formed by gas cavities trapped as the weld metal solidifies."
    },
    {
        "question": "What is the main purpose of a PQR?",
        "option_a": "To record welder attendance",
        "option_b": "To qualify and record a welding procedure test",
        "option_c": "To measure weld length",
        "option_d": "To approve material delivery",
        "correct_answer": "B",
        "explanation": "A Procedure Qualification Record documents the variables and test results of a procedure qualification."
    },
    {
        "question": "Which test is commonly used to assess the ductility of a welded joint?",
        "option_a": "Bend test",
        "option_b": "Hardness test only",
        "option_c": "Leak test only",
        "option_d": "Visual test only",
        "correct_answer": "A",
        "explanation": "Bend tests assess ductility and can reveal imperfections opened by bending."
    },
]

def normalize_questions(df):
    df = df.copy()
    df.columns = [str(c).strip().lower() for c in df.columns]
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError("Missing columns: " + ", ".join(missing))
    if "explanation" not in df.columns:
        df["explanation"] = ""
    df = df.fillna("")
    result = []
    for _, row in df.iterrows():
        answer = str(row["correct_answer"]).strip().upper()
        if answer not in ["A", "B", "C", "D"]:
            continue
        q = {key: str(row.get(key, "")).strip() for key in REQUIRED}
        q["correct_answer"] = answer
        q["explanation"] = str(row.get("explanation", "")).strip()
        if q["question"] and all(q[f"option_{x.lower()}"] for x in "ABCD"):
            result.append(q)
    return result

if "questions" not in st.session_state:
    st.session_state.questions = SAMPLE_QUESTIONS.copy()
if "quiz_questions" not in st.session_state:
    st.session_state.quiz_questions = []
if "current" not in st.session_state:
    st.session_state.current = 0
if "score" not in st.session_state:
    st.session_state.score = 0
if "answered" not in st.session_state:
    st.session_state.answered = {}
if "started" not in st.session_state:
    st.session_state.started = False
if "finished" not in st.session_state:
    st.session_state.finished = False

with st.sidebar:
    st.header("📚 Question Bank")
    st.write(f"Available questions: **{len(st.session_state.questions)}**")
    st.markdown("---")
    st.subheader("Upload questions")
    uploaded = st.file_uploader("Upload a CSV file", type=["csv"])
    if uploaded is not None:
        try:
            incoming = normalize_questions(pd.read_csv(uploaded))
            if incoming:
                if st.button("Add uploaded questions"):
                    st.session_state.questions.extend(incoming)
                    st.success(f"{len(incoming)} questions added.")
                    st.rerun()
            else:
                st.warning("No valid questions found. Check the correct_answer column (A/B/C/D).")
        except Exception as e:
            st.error(f"Could not read file: {e}")
    st.caption("CSV columns: question, option_a, option_b, option_c, option_d, correct_answer, explanation")

    with st.expander("➕ Add a question manually"):
        with st.form("add_question_form"):
            new_q = st.text_area("Question")
            oa = st.text_input("Option A")
            ob = st.text_input("Option B")
            oc = st.text_input("Option C")
            od = st.text_input("Option D")
            correct = st.selectbox("Correct answer", ["A", "B", "C", "D"])
            explanation = st.text_area("Explanation (optional)")
            submitted = st.form_submit_button("Save question")
            if submitted:
                if new_q.strip() and all([oa.strip(), ob.strip(), oc.strip(), od.strip()]):
                    st.session_state.questions.append({
                        "question": new_q.strip(), "option_a": oa.strip(),
                        "option_b": ob.strip(), "option_c": oc.strip(),
                        "option_d": od.strip(), "correct_answer": correct,
                        "explanation": explanation.strip()
                    })
                    st.success("Question added to this session's question bank.")
                    st.rerun()
                else:
                    st.error("Please enter the question and all four options.")

    st.markdown("---")
    st.subheader("CSV template")
    template = pd.DataFrame([{
        "question": "What does WPS stand for?",
        "option_a": "Welding Procedure Specification",
        "option_b": "Weld Production Standard",
        "option_c": "Welder Performance Sheet",
        "option_d": "Welding Process System",
        "correct_answer": "A",
        "explanation": "WPS means Welding Procedure Specification."
    }])
    st.download_button("⬇️ Download CSV template", template.to_csv(index=False).encode("utf-8"), "cswip_questions_template.csv", "text/csv")

st.markdown("### 📝 Start your practice test")
col1, col2 = st.columns(2)
with col1:
    count = st.number_input("Number of questions", min_value=1, max_value=max(1, len(st.session_state.questions)), value=min(5, len(st.session_state.questions)), step=1)
with col2:
    shuffle = st.checkbox("Shuffle questions", value=True)

if not st.session_state.started:
    st.info("Each correct answer earns 1 mark. Wrong answers earn 0 marks.")
    if st.button("🚀 Start Exam", type="primary", use_container_width=True):
        pool = st.session_state.questions.copy()
        if shuffle:
            random.shuffle(pool)
        st.session_state.quiz_questions = pool[:int(count)]
        st.session_state.current = 0
        st.session_state.score = 0
        st.session_state.answered = {}
        st.session_state.finished = False
        st.session_state.started = True
        st.rerun()

if st.session_state.started and not st.session_state.finished:
    total = len(st.session_state.quiz_questions)
    idx = st.session_state.current
    if idx >= total:
        st.session_state.finished = True
        st.rerun()

    q = st.session_state.quiz_questions[idx]
    st.progress((idx + 1) / total, text=f"Question {idx + 1} of {total}")
    st.subheader(q["question"])
    selected = st.radio(
        "Select one answer:",
        ["A", "B", "C", "D"],
        format_func=lambda x: f"{x}. {q['option_' + x.lower()]}",
        key=f"answer_{idx}",
        disabled=idx in st.session_state.answered
    )

    if idx not in st.session_state.answered:
        if st.button("Submit Answer", type="primary", use_container_width=True):
            is_correct = selected == q["correct_answer"]
            st.session_state.answered[idx] = {"selected": selected, "correct": is_correct}
            if is_correct:
                st.session_state.score += 1
            st.rerun()
    else:
        result = st.session_state.answered[idx]
        if result["correct"]:
            st.success("✅ Correct! You earned 1 mark.")
        else:
            st.error(f"❌ Wrong answer. Correct answer: {q['correct_answer']}. {q['option_' + q['correct_answer'].lower()]}")
        if q.get("explanation"):
            st.info("Explanation: " + q["explanation"])
        if st.button("Next Question ➜", type="primary", use_container_width=True):
            st.session_state.current += 1
            if st.session_state.current >= total:
                st.session_state.finished = True
            st.rerun()

if st.session_state.started and st.session_state.finished:
    total = len(st.session_state.quiz_questions)
    score = st.session_state.score
    percentage = round((score / total) * 100) if total else 0
    st.balloons()
    st.header("🏁 Exam Result")
    a, b, c = st.columns(3)
    a.metric("Total Marks", f"{score}/{total}")
    b.metric("Percentage", f"{percentage}%")
    c.metric("Correct", f"{score}")
    wrong = total - score
    st.write(f"**Wrong answers:** {wrong}")
    if percentage >= 70:
        st.success("PASS – Good work! Keep practising.")
    else:
        st.warning("NEEDS MORE PRACTICE – Review the explanations and try again.")
    if st.button("🔄 Start New Test", type="primary", use_container_width=True):
        st.session_state.started = False
        st.session_state.finished = False
        st.session_state.quiz_questions = []
        st.session_state.answered = {}
        st.session_state.current = 0
        st.session_state.score = 0
        st.rerun()

st.markdown("---")
st.caption("Study aid only. These are practice questions, not official CSWIP examination questions. Always verify technical answers against the applicable course material and standards.")
