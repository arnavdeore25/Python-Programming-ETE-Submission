
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from pathlib import Path

st.set_page_config(
    page_title="End Trimester Exam",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 Student Performance Dashboard")
st.title("ETE Python Programming MCA 411-2")
st.write("Submitted By Deore Arnav Ravindra - 2647119")

st.divider()

BASE_DIR = Path(__file__).parent
df = pd.read_csv(BASE_DIR / "StudentPerformanceFactors.csv")

for col in df.columns:
    if df[col].isnull().any():
        if pd.api.types.is_numeric_dtype(df[col]):
            df[col] = df[col].fillna(df[col].median())
        else:
            df[col] = df[col].fillna(df[col].mode()[0])

df["Performance_Category"] = np.where(
    df["Exam_Score"] >= 80, "Excellent",
    np.where(df["Exam_Score"] >= 60, "Good", "Needs Improvement")
)

st.sidebar.header("Filter Students")

gender = st.sidebar.multiselect(
    "Select Gender",
    sorted(df["Gender"].unique()),
    default=[]
)

parental = st.sidebar.multiselect(
    "Parental Involvement",
    sorted(df["Parental_Involvement"].unique()),
    default=[]
)

resources = st.sidebar.multiselect(
    "Access to Resources",
    sorted(df["Access_to_Resources"].unique()),
    default=[]
)

motivation = st.sidebar.multiselect(
    "Motivation Level",
    sorted(df["Motivation_Level"].unique()),
    default=[]
)

filter_selected = any([
    gender,
    parental,
    resources,
    motivation
])

if not filter_selected:

    st.info("Please select at least one filter from the sidebar to view the student performance dashboard.")

else:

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

    else:

        st.subheader("Overall Student Statistics")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Students", len(filtered_df))
        col2.metric("Average Exam Score", round(filtered_df["Exam_Score"].mean(), 2))
        col3.metric("Average Attendance", str(round(filtered_df["Attendance"].mean(), 2)) + "%")
        col4.metric("Average Study Hours", round(filtered_df["Hours_Studied"].mean(), 2))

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
            st.pyplot(fig, use_container_width=True)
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
                [
                    f"{category} ({count}, {count/total*100:.1f}%)"
                    for category, count in category_counts.items()
                ],
                loc="lower center",
                bbox_to_anchor=(0.5, -0.12),
                ncol=2,
                fontsize=8
            )

            fig.tight_layout()
            st.pyplot(fig, use_container_width=True)
            plt.close(fig)

        col3, col4 = st.columns(2)

        with col3:
            st.write("**3. Distribution of Exam Scores**")

            fig, ax = plt.subplots(figsize=(6, 4))

            ax.hist(
                filtered_df["Exam_Score"],
                bins=15,
                edgecolor="black"
            )

            ax.set_xlabel("Exam Score")
            ax.set_ylabel("Number of Students")
            ax.set_title("Exam Score Distribution")

            fig.tight_layout()
            st.pyplot(fig, use_container_width=True)
            plt.close(fig)

        with col4:
            st.write("**4. Study Hours vs Exam Scores**")

            fig, ax = plt.subplots(figsize=(6, 4))

            ax.scatter(
                filtered_df["Hours_Studied"],
                filtered_df["Exam_Score"],
                alpha=0.5
            )

            ax.set_xlabel("Hours Studied")
            ax.set_ylabel("Exam Score")
            ax.set_title("Study Hours vs Exam Scores")

            fig.tight_layout()
            st.pyplot(fig, use_container_width=True)
            plt.close(fig)

        st.divider()

        st.subheader("Parental Involvement vs Average Exam Score")

        summary = filtered_df.groupby("Parental_Involvement")[
            "Exam_Score"
        ].mean().reset_index()

        summary.columns = [
            "Parental Involvement",
            "Average Exam Score"
        ]

        summary["Average Exam Score"] = summary[
            "Average Exam Score"
        ].round(2)

        st.dataframe(
            summary,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.subheader("Filtered Student Records")

        st.dataframe(
            filtered_df,
            use_container_width=True,
            hide_index=True
        )

        csv = filtered_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="📥 Download Filtered Student Records",
            data=csv,
            file_name="filtered_student_records.csv",
            mime="text/csv"
        )

st.caption("Student Performance Analysis | Developed using Streamlit, Pandas, NumPy and Matplotlib")
