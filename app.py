
import streamlit as st
import sqlite3
import os
from io import BytesIO
from datetime import datetime

# Optional file readers
from pypdf import PdfReader
from docx import Document

# =========================================================
# APP CONFIG
# =========================================================

st.set_page_config(
    page_title="My Learning Course",
    page_icon="📚",
    layout="wide"
)

DB_NAME = "my_learning_course.db"

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #071525, #102b49);
    color: white;
}
h1, h2, h3, h4, p, label {
    color: white;
}
div.stButton > button {
    border-radius: 10px;
    font-weight: bold;
    min-height: 40px;
}
div[data-testid="stMetric"] {
    background: #173958;
    border-radius: 12px;
    padding: 12px;
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# DATABASE
# =========================================================

def get_connection():
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_database():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS topics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT DEFAULT 'General',
            description TEXT DEFAULT '',
            code TEXT DEFAULT '',
            status TEXT DEFAULT 'Not Started',
            created_at TEXT
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            content TEXT DEFAULT '',
            file_name TEXT DEFAULT '',
            created_at TEXT,
            FOREIGN KEY(topic_id) REFERENCES topics(id)
                ON DELETE CASCADE
        )
    """)

    conn.commit()
    conn.close()


initialize_database()


# =========================================================
# DATABASE FUNCTIONS
# =========================================================

def all_topics():
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM topics ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return rows


def get_topic(topic_id):
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM topics WHERE id=?",
        (topic_id,)
    ).fetchone()
    conn.close()
    return row


def create_topic(title, category, description):
    conn = get_connection()
    conn.execute("""
        INSERT INTO topics
        (title, category, description, created_at)
        VALUES (?, ?, ?, ?)
    """, (
        title.strip(),
        category,
        description,
        datetime.now().strftime("%d-%m-%Y %H:%M")
    ))
    conn.commit()
    conn.close()


def update_topic(topic_id, title, category, description, code, status):
    conn = get_connection()
    conn.execute("""
        UPDATE topics
        SET title=?, category=?, description=?,
            code=?, status=?
        WHERE id=?
    """, (
        title,
        category,
        description,
        code,
        status,
        topic_id
    ))
    conn.commit()
    conn.close()


def delete_topic(topic_id):
    conn = get_connection()
    conn.execute("DELETE FROM topics WHERE id=?", (topic_id,))
    conn.commit()
    conn.close()


def save_note(topic_id, title, content, file_name=""):
    conn = get_connection()
    conn.execute("""
        INSERT INTO notes
        (topic_id, title, content, file_name, created_at)
        VALUES (?, ?, ?, ?, ?)
    """, (
        topic_id,
        title,
        content,
        file_name,
        datetime.now().strftime("%d-%m-%Y %H:%M")
    ))
    conn.commit()
    conn.close()


def get_notes(topic_id=None):
    conn = get_connection()

    if topic_id is None:
        rows = conn.execute("""
            SELECT notes.*, topics.title AS topic_title
            FROM notes
            JOIN topics ON notes.topic_id = topics.id
            ORDER BY notes.id DESC
        """).fetchall()
    else:
        rows = conn.execute("""
            SELECT * FROM notes
            WHERE topic_id=?
            ORDER BY id DESC
        """, (topic_id,)).fetchall()

    conn.close()
    return rows


def delete_note(note_id):
    conn = get_connection()
    conn.execute("DELETE FROM notes WHERE id=?", (note_id,))
    conn.commit()
    conn.close()


# =========================================================
# FILE READER
# =========================================================

def read_uploaded_file(uploaded_file):
    name = uploaded_file.name.lower()
    raw = uploaded_file.getvalue()

    if name.endswith((".txt", ".md", ".py", ".csv")):
        return raw.decode("utf-8", errors="replace")

    if name.endswith(".pdf"):
        reader = PdfReader(BytesIO(raw))
        pages = []

        for page in reader.pages:
            pages.append(page.extract_text() or "")

        return "\n\n".join(pages)

    if name.endswith(".docx"):
        document = Document(BytesIO(raw))
        return "\n".join(p.text for p in document.paragraphs)

    raise ValueError("Unsupported file type.")


# =========================================================
# AI ASSISTANT
# =========================================================

def ask_ai(api_key, model, instructions, question):
    if not api_key:
        raise ValueError("Enter your AI API key in the sidebar first.")

    from openai import OpenAI

    client = OpenAI(api_key=api_key)

    response = client.responses.create(
        model=model,
        instructions=instructions,
        input=question
    )

    return response.output_text


# =========================================================
# SESSION STATE
# =========================================================

if "ai_result" not in st.session_state:
    st.session_state.ai_result = ""

if "ai_topic_id" not in st.session_state:
    st.session_state.ai_topic_id = None


# =========================================================
# SIDEBAR
# =========================================================

st.sidebar.title("📚 MY LEARNING COURSE")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "My Topics",
        "My Notes",
        "My Codes",
        "AI Study Assistant",
        "All Saved Data"
    ]
)

st.sidebar.divider()

st.sidebar.subheader("🤖 AI Settings")

# Use Streamlit secrets in deployment, or enter key here.
saved_key = ""
try:
    saved_key = st.secrets.get("OPENAI_API_KEY", "")
except Exception:
    pass

api_key = st.sidebar.text_input(
    "OpenAI API Key",
    value=saved_key,
    type="password",
    help="Optional. Your key is used for AI requests and is not saved in this database."
)

ai_model = st.sidebar.text_input(
    "AI Model",
    value="gpt-6.2-astra"
)

st.sidebar.caption(
    "AI features require an API key and may incur API charges."
)

st.sidebar.divider()
st.sidebar.caption("Your study data is stored in SQLite.")


# =========================================================
# DASHBOARD
# =========================================================

if page == "Dashboard":
    st.title("📚 My Learning Dashboard")
    st.write("Your personal course, notes and coding library.")

    topics = all_topics()
    notes = get_notes()

    total_topics = len(topics)
    completed = sum(1 for t in topics if t["status"] == "Completed")
    learning = sum(1 for t in topics if t["status"] == "Learning")
    total_notes = len(notes)

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Topics", total_topics)
    col2.metric("Completed", completed)
    col3.metric("Learning", learning)
    col4.metric("Saved Notes", total_notes)

    if total_topics:
        progress = completed / total_topics
        st.subheader("📈 Course Progress")
        st.progress(progress)
        st.write(f"{progress * 100:.1f}% completed")
    else:
        st.info("Start by adding your first learning topic.")

    st.divider()

    st.subheader("📖 Your Recent Topics")

    if topics:
        for topic in topics[:6]:
            with st.container(border=True):
                c1, c2 = st.columns([3, 1])

                with c1:
                    st.write(f"**{topic['title']}**")
                    st.caption(
                        f"{topic['category']} • {topic['status']}"
                    )

                with c2:
                    st.write(topic["created_at"])
    else:
        st.write("No topics saved yet.")

    st.divider()

    st.subheader("⚡ Quick Start")

    st.markdown("""
    1. Open **My Topics** and add a topic.
    2. Open **My Notes** to write or upload your notes.
    3. Open **My Codes** to save Python programs.
    4. Use **AI Study Assistant** to understand and practise.
    """)


# =========================================================
# MY TOPICS
# =========================================================

elif page == "My Topics":
    st.title("📘 My Learning Topics")

    with st.expander("➕ Add New Topic", expanded=True):
        with st.form("add_topic_form"):
            title = st.text_input(
                "Topic Name",
                placeholder="Example: Python Lists"
            )

            category = st.selectbox(
                "Course Category",
                [
                    "Python",
                    "SQL",
                    "Linux",
                    "Operating System",
                    "Cloud / AWS",
                    "Interview Preparation",
                    "Communication",
                    "Other"
                ]
            )

            description = st.text_area(
                "What did you learn?",
                placeholder="Write a short explanation..."
            )

            submitted = st.form_submit_button(
                "Save Topic",
                type="primary"
            )

            if submitted:
                if title.strip():
                    create_topic(title, category, description)
                    st.success("Topic saved successfully!")
                    st.rerun()
                else:
                    st.error("Please enter a topic name.")

    st.divider()
    st.subheader("Your Topics")

    topics = all_topics()

    if not topics:
        st.info("Add your first topic above.")
    else:
        topic_options = {
            f"{t['title']} (ID {t['id']})": t["id"]
            for t in topics
        }

        selected_label = st.selectbox(
            "Select topic to view or edit",
            list(topic_options.keys())
        )

        selected_id = topic_options[selected_label]
        topic = get_topic(selected_id)

        with st.form("edit_topic_form"):
            new_title = st.text_input(
                "Topic Name",
                value=topic["title"]
            )

            categories = [
                "Python",
                "SQL",
                "Linux",
                "Operating System",
                "Cloud / AWS",
                "Interview Preparation",
                "Communication",
                "Other"
            ]

            category_index = (
                categories.index(topic["category"])
                if topic["category"] in categories
                else len(categories) - 1
            )

            new_category = st.selectbox(
                "Category",
                categories,
                index=category_index
            )

            new_description = st.text_area(
                "Topic Explanation",
                value=topic["description"] or "",
                height=130
            )

            new_status = st.selectbox(
                "Learning Status",
                ["Not Started", "Learning", "Completed"],
                index=[
                    "Not Started",
                    "Learning",
                    "Completed"
                ].index(topic["status"])
            )

            new_code = st.text_area(
                "Complete Code for This Topic",
                value=topic["code"] or "",
                height=220
            )

            save_changes = st.form_submit_button(
                "💾 Update Topic",
                type="primary"
            )

            if save_changes:
                if new_title.strip():
                    update_topic(
                        selected_id,
                        new_title,
                        new_category,
                        new_description,
                        new_code,
                        new_status
                    )
                    st.success("Topic updated!")
                    st.rerun()
                else:
                    st.error("Topic name cannot be empty.")

        st.divider()

        with st.expander("🗑️ Delete This Topic"):
            st.warning(
                "Deleting a topic also deletes all notes saved under it."
            )

            confirm = st.checkbox(
                "I understand and want to delete this topic.",
                key=f"confirm_topic_{selected_id}"
            )

            if st.button("Delete Topic", key=f"delete_topic_{selected_id}"):
                if confirm:
                    delete_topic(selected_id)
                    st.success("Topic deleted.")
                    st.rerun()
                else:
                    st.error("Please confirm before deleting.")


# =========================================================
# MY NOTES
# =========================================================

elif page == "My Notes":
    st.title("📝 My Notes")
    st.write("Write notes or upload your learning documents.")

    topics = all_topics()

    if not topics:
        st.warning("First create a topic in My Topics.")
        st.stop()

    topic_map = {
        f"{t['title']} (ID {t['id']})": t["id"]
        for t in topics
    }

    selected = st.selectbox(
        "Choose Topic",
        list(topic_map.keys())
    )

    topic_id = topic_map[selected]

    st.subheader("Write a New Note")

    with st.form("new_note_form"):
        note_title = st.text_input(
            "Note Title",
            placeholder="Example: Python List Methods"
        )

        note_content = st.text_area(
            "Write Your Notes",
            height=250,
            placeholder="""
Write what you learned here.

Example:
A list is a collection of items.
A list is mutable.
We use square brackets [].
"""
        )

        save = st.form_submit_button(
            "💾 Save Note",
            type="primary"
        )

        if save:
            if note_title.strip() and note_content.strip():
                save_note(
                    topic_id,
                    note_title,
                    note_content
                )
                st.success("Your note has been saved!")
                st.rerun()
            else:
                st.error("Enter a note title and content.")

    st.divider()

    st.subheader("📂 Upload Existing Notes")

    uploaded = st.file_uploader(
        "Upload PDF, DOCX, TXT, MD or PY",
        type=["pdf", "docx", "txt", "md", "py"]
    )

    if uploaded:
        st.write(f"Selected: **{uploaded.name}**")

        if st.button("Import and Save File"):
            try:
                extracted = read_uploaded_file(uploaded)

                if not extracted.strip():
                    st.warning(
                        "No text was extracted. "
                        "Scanned PDFs may need OCR first."
                    )
                else:
                    save_note(
                        topic_id,
                        uploaded.name,
                        extracted,
                        uploaded.name
                    )
                    st.success("File imported and saved!")
                    st.rerun()

            except Exception as e:
                st.error(f"Could not read file: {e}")

    st.divider()

    st.subheader("📚 Saved Notes")

    notes = get_notes(topic_id)

    if not notes:
        st.info("No notes saved under this topic.")
    else:
        for note in notes:
            with st.expander(
                f"📄 {note['title']} — {note['created_at']}"
            ):
                if note["file_name"]:
                    st.caption(
                        f"Uploaded file: {note['file_name']}"
                    )

                st.text_area(
                    "Saved content",
                    value=note["content"],
                    height=180,
                    disabled=True,
                    key=f"note_content_{note['id']}"
                )

                if st.button(
                    "Delete Note",
                    key=f"delete_note_{note['id']}"
                ):
                    delete_note(note["id"])
                    st.success("Note deleted.")
                    st.rerun()


# =========================================================
# MY CODES
# =========================================================

elif page == "My Codes":
    st.title("💻 My Code Library")
    st.write("Save complete programs topic by topic.")

    topics = all_topics()

    if not topics:
        st.warning("Create a topic first.")
        st.stop()

    topic_map = {
        f"{t['title']} (ID {t['id']})": t["id"]
        for t in topics
    }

    selected = st.selectbox(
        "Choose a Topic",
        list(topic_map.keys())
    )

    topic_id = topic_map[selected]
    topic = get_topic(topic_id)

    st.subheader("Edit Complete Code")

    with st.form("code_form"):
        code = st.text_area(
            "Python Code",
            value=topic["code"] or "",
            height=380,
            placeholder="""# Example: Python program

numbers = [10, 20, 30]

for number in numbers:
    print(number)
"""
        )

        save_code = st.form_submit_button(
            "💾 Save Code",
            type="primary"
        )

        if save_code:
            update_topic(
                topic_id,
                topic["title"],
                topic["category"],
                topic["description"],
                code,
                topic["status"]
            )
            st.success("Code saved successfully!")
            st.rerun()

    if topic["code"]:
        st.subheader("Code Preview")
        st.code(topic["code"], language="python")

        st.download_button(
            "⬇️ Download Python Code",
            data=topic["code"],
            file_name=f"{topic['title'].replace(' ', '_')}.py",
            mime="text/x-python"
        )

    st.divider()
    st.subheader("Other Notes for This Topic")

    notes = get_notes(topic_id)

    for note in notes:
        st.write(f"📄 {note['title']}")


# =========================================================
# AI STUDY ASSISTANT
# =========================================================

elif page == "AI Study Assistant":
    st.title("🤖 AI Study Assistant")

    st.write(
        "Ask AI to explain your saved notes, correct your code "
        "or prepare interview questions."
    )

    topics = all_topics()

    if not topics:
        st.warning("Create a topic and save notes first.")
        st.stop()

    topic_map = {
        f"{t['title']} (ID {t['id']})": t["id"]
        for t in topics
    }

    selected = st.selectbox(
        "Select learning topic",
        list(topic_map.keys())
    )

    topic_id = topic_map[selected]
    topic = get_topic(topic_id)
    notes = get_notes(topic_id)

    saved_notes = "\n\n".join(
        f"NOTE: {n['title']}\n{n['content']}"
        for n in notes
    )

    context = f"""
TOPIC: {topic['title']}
CATEGORY: {topic['category']}

DESCRIPTION:
{topic['description']}

SAVED CODE:
{topic['code']}

SAVED NOTES:
{saved_notes}
"""

    st.subheader("Choose AI Task")

    task = st.selectbox(
        "What should AI do?",
        [
            "Explain my notes in simple English",
            "Explain my code line by line",
            "Correct my Python code",
            "Prepare interview questions and answers",
            "Create a practice quiz",
            "Make revision notes",
            "Find mistakes in my understanding",
            "Answer my own question"
        ]
    )

    question = st.text_area(
        "Your question (optional)",
        height=100,
        placeholder="Example: Why do we use enumerate()?"
    )

    instructions = """
You are a friendly beginner-level programming tutor.

Rules:
- Use simple English.
- Explain step by step.
- Use the learner's saved notes and code as the main context.
- Do not invent code that the learner did not provide.
- Correct mistakes clearly and politely.
- Give complete working Python examples when useful.
- Include expected output for code examples.
- For interview preparation, provide a ready-to-speak answer.
- If the notes do not contain enough information, say so.
"""

    if st.button("✨ Ask AI", type="primary"):
        if not api_key:
            st.error(
                "Enter your OpenAI API key in the sidebar to use AI."
            )
        else:
            if task == "Explain my notes in simple English":
                request = "Explain these saved notes in simple English."

            elif task == "Explain my code line by line":
                request = "Explain the saved code line by line."

            elif task == "Correct my Python code":
                request = (
                    "Check the saved Python code. Correct mistakes "
                    "and provide the complete corrected code."
                )

            elif task == "Prepare interview questions and answers":
                request = (
                    "Create beginner-level interview questions "
                    "and complete ready-to-speak answers from this topic."
                )

            elif task == "Create a practice quiz":
                request = (
                    "Create 10 beginner-level practice questions. "
                    "Put answers separately after the questions."
                )

            elif task == "Make revision notes":
                request = (
                    "Create complete revision notes with definitions, "
                    "rules, examples, outputs and common mistakes."
                )

            elif task == "Find mistakes in my understanding":
                request = (
                    "Check my notes for incorrect or confusing concepts. "
                    "Explain each correction."
                )

            else:
                request = question

            if question.strip() and task != "Answer my own question":
                request += "\n\nMy additional question:\n" + question

            if not request.strip():
                st.error("Please enter a question.")
            else:
                with st.spinner("AI is studying your notes..."):
                    try:
                        result = ask_ai(
                            api_key,
                            ai_model,
                            instructions,
                            context + "\n\nTASK:\n" + request
                        )

                        st.session_state.ai_result = result
                        st.session_state.ai_topic_id = topic_id

                    except Exception as e:
                        st.error(f"AI request failed: {e}")

    if st.session_state.ai_result:
        st.divider()
        st.subheader("🤖 AI Answer")

        st.markdown(st.session_state.ai_result)

        st.download_button(
            "⬇️ Download AI Answer",
            data=st.session_state.ai_result,
            file_name="ai_study_answer.txt",
            mime="text/plain"
        )

        with st.expander("💾 Save AI Answer to My Notes"):
            ai_note_title = st.text_input(
                "New Note Title",
                value=f"AI - {topic['title']}",
                key="ai_save_title"
            )

            if st.button("Save AI Answer"):
                save_note(
                    st.session_state.ai_topic_id,
                    ai_note_title,
                    st.session_state.ai_result
                )
                st.success("AI answer saved to your notes!")
                st.rerun()


# =========================================================
# ALL SAVED DATA
# =========================================================

elif page == "All Saved Data":
    st.title("🗂️ All My Saved Data")

    search = st.text_input(
        "🔍 Search topics and notes",
        placeholder="Search Python, list, loops, dictionary..."
    )

    topics = all_topics()
    notes = get_notes()

    matching_topics = [
        t for t in topics
        if search.lower() in (
            t["title"] + " " +
            t["category"] + " " +
            t["description"] + " " +
            (t["code"] or "")
        ).lower()
    ]

    matching_notes = [
        n for n in notes
        if search.lower() in (
            n["title"] + " " + n["content"]
        ).lower()
    ]

    st.subheader("Topics")

    if matching_topics:
        st.dataframe(
            [
                {
                    "Topic": t["title"],
                    "Category": t["category"],
                    "Status": t["status"],
                    "Created": t["created_at"]
                }
                for t in matching_topics
            ],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No matching topics.")

    st.divider()
    st.subheader("Notes")

    if matching_notes:
        st.dataframe(
            [
                {
                    "Note": n["title"],
                    "Topic": n["topic_title"],
                    "File": n["file_name"],
                    "Created": n["created_at"]
                }
                for n in matching_notes
            ],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No matching notes.")

    st.divider()

    st.subheader("📦 Backup Your Database")

    if os.path.exists(DB_NAME):
        with open(DB_NAME, "rb") as file:
            st.download_button(
                "⬇️ Download Full Database Backup",
                data=file.read(),
                file_name="my_learning_course_backup.db",
                mime="application/octet-stream"
            )

# =========================================================
# FOOTER
# =========================================================

st.sidebar.divider()
st.sidebar.caption("📚 My Learning Course")
st.sidebar.caption("Your personal study notebook")
