
import streamlit as st
import pandas as pd
import sqlite3
import os

from pathlib import Path

st.set_page_config(page_title="End Trimester Exam", page_icon="🎓", layout="wide")

BASE_DIR = Path(__file__).parent
DB_NAME = str(BASE_DIR / "student_performance.db")

def get_connection():
    return sqlite3.connect(DB_NAME)

def create_table():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            Student_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Gender TEXT,
            Age INTEGER,
            Hours_Studied INTEGER,
            Attendance INTEGER,
            Parental_Involvement TEXT,
            Access_to_Resources TEXT,
            Extracurricular_Activities TEXT,
            Sleep_Hours INTEGER,
            Previous_Scores INTEGER,
            Motivation_Level TEXT,
            Internet_Access TEXT,
            Tutoring_Sessions INTEGER,
            Family_Income TEXT,
            Teacher_Quality TEXT,
            School_Type TEXT,
            Peer_Influence TEXT,
            Physical_Activity INTEGER,
            Learning_Disabilities TEXT,
            Parental_Education_Level TEXT,
            Distance_from_Home TEXT,
            Exam_Score INTEGER
        )
    """)

    conn.commit()
    conn.close()

def insert_csv_data():
    conn = get_connection()

    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM students")
    count = cursor.fetchone()[0]

    if count == 0:
        file_path = str(BASE_DIR / "StudentPerformanceFactors.csv")
        if os.path.exists(file_path):
            df = pd.read_csv(file_path)

            columns = [
                "Gender", "Hours_Studied", "Attendance",
                "Parental_Involvement", "Access_to_Resources",
                "Extracurricular_Activities", "Sleep_Hours",
                "Previous_Scores", "Motivation_Level",
                "Internet_Access", "Tutoring_Sessions",
                "Family_Income", "Teacher_Quality", "School_Type",
                "Peer_Influence", "Physical_Activity",
                "Learning_Disabilities", "Parental_Education_Level",
                "Distance_from_Home", "Exam_Score"
            ]

            placeholders = ", ".join(["?"] * len(columns))
            column_names = ", ".join(columns)

            query = f"""
                INSERT INTO students ({column_names})
                VALUES ({placeholders})
            """

            records = [
                tuple(None if pd.isna(value) else value for value in row)
                for row in df[columns].itertuples(index=False, name=None)
            ]

            cursor.executemany(query, records)
            conn.commit()

    conn.close()

def get_all_students():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM students", conn)
    conn.close()
    return df

def add_student(gender, age, hours, attendance, exam_score):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO students
        (Gender, Age, Hours_Studied, Attendance, Exam_Score)
        VALUES (?, ?, ?, ?, ?)
    """, (gender, age, hours, attendance, exam_score))

    conn.commit()
    conn.close()

def update_student(student_id, gender, age, hours, attendance, exam_score):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE students
        SET Gender = ?, Age = ?, Hours_Studied = ?,
            Attendance = ?, Exam_Score = ?
        WHERE Student_ID = ?
    """, (gender, age, hours, attendance, exam_score, student_id))

    updated = cursor.rowcount

    conn.commit()
    conn.close()
    return updated

def delete_student(student_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM students WHERE Student_ID = ?",
        (student_id,)
    )

    deleted = cursor.rowcount

    conn.commit()
    conn.close()
    return deleted

def search_student(student_id):
    conn = get_connection()

    df = pd.read_sql_query(
        "SELECT * FROM students WHERE Student_ID = ?",
        conn,
        params=(student_id,)
    )

    conn.close()
    return df

create_table()
insert_csv_data()

st.title("🎓 Student Performance Management System")
st.title("ETE Python Programming MCA 411-2")
st.write("Submitted By Deore Arnav Ravindra - 2647119")
st.divider()

students = get_all_students()

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Create Student",
    "View Students",
    "Update Student",
    "Delete Student",
    "Search Student"
])

with tab1:
    st.subheader("Add New Student")

    with st.form("add_student_form"):
        gender = st.selectbox("Gender", ["Male", "Female"])
        age = st.number_input("Age", min_value=1, max_value=100, value=18)
        hours = st.number_input("Hours Studied", min_value=0, max_value=24, value=5)
        attendance = st.number_input("Attendance (%)", min_value=0, max_value=100, value=80)
        exam_score = st.number_input("Exam Score", min_value=0, max_value=100, value=70)

        submit = st.form_submit_button("Add Student")

        if submit:
            add_student(gender, age, hours, attendance, exam_score)
            st.success("Student added successfully!")
            st.rerun()

with tab2:
    st.subheader("All Student Records")

    students = get_all_students()

    st.dataframe(students, use_container_width=True)

    csv = students.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Student Records",
        csv,
        "student_records.csv",
        "text/csv"
    )

with tab3:
    st.subheader("Update Student Details")

    student_id = st.number_input(
        "Enter Student ID",
        min_value=1,
        step=1,
        key="update_id"
    )

    if st.button("Retrieve Student", key="retrieve_update"):
        result = search_student(student_id)

        if not result.empty:
            st.session_state["update_record"] = result.iloc[0].to_dict()
        else:
            st.session_state.pop("update_record", None)
            st.error("Student ID not found!")

    if "update_record" in st.session_state:
        record = st.session_state["update_record"]

        with st.form("update_student_form"):
            gender = st.selectbox(
                "Gender",
                ["Male", "Female"],
                index=["Male", "Female"].index(record["Gender"]),
                key="update_gender"
            )

            age = st.number_input(
                "Age",
                min_value=1,
                max_value=100,
                value=int(record["Age"]) if pd.notna(record["Age"]) else 18
            )

            hours = st.number_input(
                "Hours Studied",
                min_value=0,
                max_value=24,
                value=int(record["Hours_Studied"])
            )

            attendance = st.number_input(
                "Attendance",
                min_value=0,
                max_value=100,
                value=int(record["Attendance"])
            )

            exam_score = st.number_input(
                "Exam Score",
                min_value=0,
                max_value=100,
                value=int(record["Exam_Score"])
            )

            update = st.form_submit_button("Update Student")

            if update:
                result = update_student(
                    student_id, gender, age, hours,
                    attendance, exam_score
                )

                if result:
                    st.success("Student updated successfully!")
                    st.session_state.pop("update_record", None)
                    st.rerun()
                else:
                    st.error("Student ID not found!")

with tab4:
    st.subheader("Delete Student Record")

    delete_id = st.number_input(
        "Enter Student ID to Delete",
        min_value=1,
        step=1,
        key="delete_id"
    )

    confirm = st.checkbox("I confirm that I want to delete this record")

    if st.button("Delete Student"):
        if confirm:
            result = delete_student(delete_id)

            if result:
                st.success("Student deleted successfully!")
                st.rerun()
            else:
                st.error("Student ID not found!")
        else:
            st.warning("Please confirm before deleting.")

with tab5:
    st.subheader("Search Student by ID")

    search_id = st.number_input(
        "Enter Student ID",
        min_value=1,
        step=1,
        key="search_id"
    )

    if st.button("Search Student"):
        result = search_student(search_id)

        if not result.empty:
            st.success("Student record found!")
            st.dataframe(result, use_container_width=True)
        else:
            st.error("No student found with this ID.")

st.divider()

st.subheader("Updated Student Database")
st.dataframe(get_all_students(), use_container_width=True)

st.caption("Student Management System | SQLite + Streamlit + Pandas")
