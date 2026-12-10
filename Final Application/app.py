import os
import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

# ---------------------------------------------------------------------------
# Page setup and shared paths
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="End Trimester Exam",
    page_icon="🎓",
    layout="wide"
)

BASE_DIR = Path(__file__).parent
CSV_PATH = str(BASE_DIR / "StudentPerformanceFactors.csv")
DB_NAME = str(BASE_DIR / "student_performance.db")


@st.cache_data
def load_raw_data():
    return pd.read_csv(CSV_PATH)


def handle_missing_values(data):
    data = data.copy()
    for col in data.columns:
        if data[col].isnull().any():
            if pd.api.types.is_numeric_dtype(data[col]):
                data[col] = data[col].fillna(data[col].median())
            else:
                data[col] = data[col].fillna(data[col].mode()[0])
    return data


def add_performance_category(data):
    data["Performance_Category"] = np.where(
        data["Exam_Score"] >= 80, "Excellent",
        np.where(data["Exam_Score"] >= 60, "Good", "Needs Improvement")
    )
    return data


# ===========================================================================
# MODULE 1 - Data cleaning and NumPy analysis
# ===========================================================================
def module_1():
    st.header("Module 1: Data Cleaning and NumPy Analysis")

    df = load_raw_data().copy()

    st.subheader("First 10 Student Records")
    st.dataframe(df.head(10), width="stretch", hide_index=True)

    st.subheader("Missing Values")
    missing_before = df.isnull().sum().rename("Missing Values")
    st.dataframe(missing_before.to_frame(), width="stretch")

    df = handle_missing_values(df)

    st.subheader("Missing Values After Handling")
    missing_after = df.isnull().sum().rename("Missing Values")
    st.dataframe(missing_after.to_frame(), width="stretch")

    st.divider()

    st.subheader("NumPy Calculations")
    exam_scores = df["Exam_Score"].to_numpy()

    c1, c2, c3 = st.columns(3)
    c1.metric("Mean Exam Score", round(float(np.mean(exam_scores)), 2))
    c2.metric("Median Exam Score", round(float(np.median(exam_scores)), 2))
    c3.metric("Standard Deviation", round(float(np.std(exam_scores)), 2))

    hours = df["Hours_Studied"].to_numpy()
    c4, c5, c6 = st.columns(3)
    c4.metric("Minimum Hours Studied", int(np.min(hours)))
    c5.metric("Maximum Hours Studied", int(np.max(hours)))
    c6.metric("Students Scoring Above 80", int(np.sum(exam_scores > 80)))

    st.divider()

    st.subheader("Updated Dataset (2 new columns added)")
    df["Study_Efficiency"] = df["Exam_Score"] / df["Hours_Studied"].replace(0, np.nan)
    df = add_performance_category(df)

    st.write("**First 5 records**")
    st.dataframe(df.head(), width="stretch", hide_index=True)
    st.write("**Last 5 records**")
    st.dataframe(df.tail(), width="stretch", hide_index=True)

    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "📥 Download Updated_StudentPerformanceFactors.csv",
        csv,
        "Updated_StudentPerformanceFactors.csv",
        "text/csv",
        key="m1_download"
    )

    st.caption("Module 1 | Pandas + NumPy")


# ===========================================================================
# MODULE 2 - Student performance dashboard
# ===========================================================================
def module_2():
    st.header("Module 2: Student Performance Dashboard")

    df = handle_missing_values(load_raw_data())
    df = add_performance_category(df)

    st.sidebar.divider()
    st.sidebar.header("Filter Students")

    gender = st.sidebar.multiselect(
        "Select Gender", sorted(df["Gender"].unique()), default=[], key="m2_gender"
    )
    parental = st.sidebar.multiselect(
        "Parental Involvement", sorted(df["Parental_Involvement"].unique()),
        default=[], key="m2_parental"
    )
    resources = st.sidebar.multiselect(
        "Access to Resources", sorted(df["Access_to_Resources"].unique()),
        default=[], key="m2_resources"
    )
    motivation = st.sidebar.multiselect(
        "Motivation Level", sorted(df["Motivation_Level"].unique()),
        default=[], key="m2_motivation"
    )

    if not any([gender, parental, resources, motivation]):
        st.info("Please select at least one filter from the sidebar to view the student performance dashboard.")
        return

    filtered_df = df.copy()
    if gender:
        filtered_df = filtered_df[filtered_df["Gender"].isin(gender)]
    if parental:
        filtered_df = filtered_df[filtered_df["Parental_Involvement"].isin(parental)]
    if resources:
        filtered_df = filtered_df[filtered_df["Access_to_Resources"].isin(resources)]
    if motivation:
        filtered_df = filtered_df[filtered_df["Motivation_Level"].isin(motivation)]

    if filtered_df.empty:
        st.warning("No student records found. Please change your filters.")
        return

    st.subheader("Overall Student Statistics")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Students", len(filtered_df))
    c2.metric("Average Exam Score", round(filtered_df["Exam_Score"].mean(), 2))
    c3.metric("Average Attendance", str(round(filtered_df["Attendance"].mean(), 2)) + "%")
    c4.metric("Average Study Hours", round(filtered_df["Hours_Studied"].mean(), 2))

    st.divider()
    st.subheader("Student Performance Visualizations")

    col1, col2 = st.columns(2)

    with col1:
        st.write("**1. Average Exam Score Based on Gender**")
        gender_scores = filtered_df.groupby("Gender")["Exam_Score"].mean()
        fig, ax = plt.subplots(figsize=(6, 4))
        gender_scores.plot(kind="bar", ax=ax)
        ax.set_xlabel("Gender")
        ax.set_ylabel("Average Exam Score")
        ax.set_title("Exam Score by Gender")
        ax.tick_params(axis="x", rotation=0)
        fig.tight_layout()
        st.pyplot(fig, width="stretch")
        plt.close(fig)

    with col2:
        st.write("**2. Performance Category Distribution**")
        category_counts = filtered_df["Performance_Category"].value_counts()
        total = category_counts.sum()
        fig, ax = plt.subplots(figsize=(6, 4))
        wedges, texts, autotexts = ax.pie(
            category_counts,
            autopct=lambda p: f"{p:.1f}%" if p >= 5 else "",
            startangle=90,
            pctdistance=0.65
        )
        ax.set_title("Student Performance Categories")
        ax.legend(
            wedges,
            [f"{category} ({count}, {count / total * 100:.1f}%)"
             for category, count in category_counts.items()],
            loc="lower center",
            bbox_to_anchor=(0.5, -0.12),
            ncol=2,
            fontsize=8
        )
        fig.tight_layout()
        st.pyplot(fig, width="stretch")
        plt.close(fig)

    col3, col4 = st.columns(2)

    with col3:
        st.write("**3. Distribution of Exam Scores**")
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.hist(filtered_df["Exam_Score"], bins=15, edgecolor="black")
        ax.set_xlabel("Exam Score")
        ax.set_ylabel("Number of Students")
        ax.set_title("Exam Score Distribution")
        fig.tight_layout()
        st.pyplot(fig, width="stretch")
        plt.close(fig)

    with col4:
        st.write("**4. Study Hours vs Exam Scores**")
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.scatter(filtered_df["Hours_Studied"], filtered_df["Exam_Score"], alpha=0.5)
        ax.set_xlabel("Hours Studied")
        ax.set_ylabel("Exam Score")
        ax.set_title("Study Hours vs Exam Scores")
        fig.tight_layout()
        st.pyplot(fig, width="stretch")
        plt.close(fig)

    st.divider()
    st.subheader("Parental Involvement vs Average Exam Score")
    summary = filtered_df.groupby("Parental_Involvement")["Exam_Score"].mean().reset_index()
    summary.columns = ["Parental Involvement", "Average Exam Score"]
    summary["Average Exam Score"] = summary["Average Exam Score"].round(2)
    st.dataframe(summary, width="stretch", hide_index=True)

    st.divider()
    st.subheader("Filtered Student Records")
    st.dataframe(filtered_df, width="stretch", hide_index=True)

    csv = filtered_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="📥 Download Filtered Student Records",
        data=csv,
        file_name="filtered_student_records.csv",
        mime="text/csv",
        key="m2_download"
    )

    st.caption("Module 2 | Streamlit, Pandas, NumPy and Matplotlib")


# ===========================================================================
# MODULE 3 - Student management system (SQLite CRUD)
# ===========================================================================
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

    if count == 0 and os.path.exists(CSV_PATH):
        df = pd.read_csv(CSV_PATH)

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
        query = f"INSERT INTO students ({column_names}) VALUES ({placeholders})"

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
    cursor.execute("DELETE FROM students WHERE Student_ID = ?", (student_id,))
    deleted = cursor.rowcount
    conn.commit()
    conn.close()
    return deleted


def search_student(student_id):
    conn = get_connection()
    df = pd.read_sql_query(
        "SELECT * FROM students WHERE Student_ID = ?",
        conn,
        params=(int(student_id),)
    )
    conn.close()
    return df


def module_3():
    st.header("Module 3: Student Performance Management System")

    create_table()
    insert_csv_data()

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
            gender = st.selectbox("Gender", ["Male", "Female"], key="add_gender")
            age = st.number_input("Age", min_value=1, max_value=100, value=18, key="add_age")
            hours = st.number_input("Hours Studied", min_value=0, max_value=24, value=5, key="add_hours")
            attendance = st.number_input("Attendance (%)", min_value=0, max_value=100, value=80, key="add_attendance")
            exam_score = st.number_input("Exam Score", min_value=0, max_value=100, value=70, key="add_score")
            submit = st.form_submit_button("Add Student")

            if submit:
                add_student(gender, age, hours, attendance, exam_score)
                st.success("Student added successfully!")
                st.rerun()

    with tab2:
        st.subheader("All Student Records")
        students = get_all_students()
        st.dataframe(students, width="stretch")
        csv = students.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download Student Records", csv, "student_records.csv", "text/csv",
            key="m3_download"
        )

    with tab3:
        st.subheader("Update Student Details")
        student_id = st.number_input(
            "Enter Student ID", min_value=1, step=1, key="update_id"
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
            genders = ["Male", "Female"]

            with st.form("update_student_form"):
                gender = st.selectbox(
                    "Gender", genders,
                    index=genders.index(record["Gender"]) if record["Gender"] in genders else 0,
                    key="update_gender"
                )
                age = st.number_input(
                    "Age", min_value=1, max_value=100,
                    value=int(record["Age"]) if pd.notna(record["Age"]) else 18,
                    key="update_age"
                )
                hours = st.number_input(
                    "Hours Studied", min_value=0, max_value=24,
                    value=int(record["Hours_Studied"]), key="update_hours"
                )
                attendance = st.number_input(
                    "Attendance", min_value=0, max_value=100,
                    value=int(record["Attendance"]), key="update_attendance"
                )
                exam_score = st.number_input(
                    "Exam Score", min_value=0, max_value=100,
                    value=int(record["Exam_Score"]), key="update_score"
                )
                update = st.form_submit_button("Update Student")

                if update:
                    result = update_student(
                        int(student_id), gender, age, hours, attendance, exam_score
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
            "Enter Student ID to Delete", min_value=1, step=1, key="delete_id"
        )
        confirm = st.checkbox(
            "I confirm that I want to delete this record", key="delete_confirm"
        )

        if st.button("Delete Student", key="delete_btn"):
            if confirm:
                result = delete_student(int(delete_id))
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
            "Enter Student ID", min_value=1, step=1, key="search_id"
        )

        if st.button("Search Student", key="search_btn"):
            result = search_student(search_id)
            if not result.empty:
                st.success("Student record found!")
                st.dataframe(result, width="stretch")
            else:
                st.error("No student found with this ID.")

    st.divider()
    st.subheader("Updated Student Database")
    st.dataframe(get_all_students(), width="stretch")

    st.caption("Module 3 | SQLite + Streamlit + Pandas")


# ===========================================================================
# Main page: header + navigation
# ===========================================================================
st.title("🎓 Student Performance Analysis System")
st.title("ETE Python Programming MCA 411-2")
st.write("Submitted By Deore Arnav Ravindra - 2647119")

st.sidebar.title("Navigation")
page = st.sidebar.radio(
    "Select Module",
    [
        "Module 1: Data Cleaning & NumPy",
        "Module 2: Dashboard",
        "Module 3: Student Management (CRUD)",
    ],
    key="page_select"
)

st.divider()

if page.startswith("Module 1"):
    module_1()
elif page.startswith("Module 2"):
    module_2()
else:
    module_3()