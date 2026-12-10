# Module 3


import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import sqlite3




file_location = r"C:\Users\Abhinab\Desktop\2nd Sem\Python\ETE\Updated_File.csv"

db_location = r"C:\Users\Abhinab\Desktop\2nd Sem\Python\ETE\student_performance.db"


# Columns available in the original CSV

data_columns = [
    "Hours_Studied",
    "Attendance",
    "Parental_Involvement",
    "Access_to_Resources",
    "Extracurricular_Activities",
    "Sleep_Hours",
    "Previous_Scores",
    "Motivation_Level",
    "Internet_Access",
    "Tutoring_Sessions",
    "Family_Income",
    "Teacher_Quality",
    "School_Type",
    "Peer_Influence",
    "Physical_Activity",
    "Learning_Disabilities",
    "Parental_Education_Level",
    "Distance_from_Home",
    "Gender",
    "Exam_Score",
    "Score_Hours_Ratio",
    "Performance_Category"
]


# Create database connection

def get_connection():
    return sqlite3.connect(db_location)


# Create database table

def create_table():

    conn = get_connection()
    cursor = conn.cursor()

    columns = [
        "student_id INTEGER PRIMARY KEY AUTOINCREMENT",
        "Age INTEGER"
    ]

    column_types = {
        "Hours_Studied": "INTEGER",
        "Attendance": "REAL",
        "Parental_Involvement": "TEXT",
        "Access_to_Resources": "TEXT",
        "Extracurricular_Activities": "TEXT",
        "Sleep_Hours": "INTEGER",
        "Previous_Scores": "INTEGER",
        "Motivation_Level": "TEXT",
        "Internet_Access": "TEXT",
        "Tutoring_Sessions": "INTEGER",
        "Family_Income": "TEXT",
        "Teacher_Quality": "TEXT",
        "School_Type": "TEXT",
        "Peer_Influence": "TEXT",
        "Physical_Activity": "INTEGER",
        "Learning_Disabilities": "TEXT",
        "Parental_Education_Level": "TEXT",
        "Distance_from_Home": "TEXT",
        "Gender": "TEXT",
        "Exam_Score": "REAL",
        "Score_Hours_Ratio": "REAL",
        "Performance_Category": "TEXT"
    }

    for column in data_columns:
        columns.append(column + " " + column_types[column])

    query = (
        "CREATE TABLE IF NOT EXISTS students ("
        + ", ".join(columns)
        + ")"
    )

    cursor.execute(query)

    conn.commit()
    conn.close()



def insert_csv_records():

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM students")

    count = cursor.fetchone()[0]

    # Import only when the table is empty

    if count == 0:

        df = pd.read_csv(file_location)

        df.columns = df.columns.str.strip()

        for column in df.select_dtypes(include="object").columns:
            df[column] = df[column].str.strip()

        # Convert missing values to None

        records = []

        for row in df[data_columns].itertuples(index=False, name=None):

            clean_row = tuple(
                None if pd.isna(value) else value
                for value in row
            )

            records.append(clean_row)

        placeholders = ", ".join(["?"] * len(data_columns))

        query = (
            "INSERT INTO students ("
            + ", ".join(data_columns)
            + ") VALUES ("
            + placeholders
            + ")"
        )

        cursor.executemany(query, records)

        conn.commit()

    conn.close()


# Initialize database

create_table()
insert_csv_records()


# ==================================================
# TASK 3: HELPER FUNCTIONS
# ==================================================

def get_students():

    conn = get_connection()

    df = pd.read_sql_query(
        "SELECT * FROM students",
        conn
    )

    conn.close()

    return df


def get_student(student_id):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM students WHERE student_id = ?",
        (student_id,)
    )

    record = cursor.fetchone()

    columns = [description[0] for description in cursor.description]

    conn.close()

    if record is not None:
        return dict(zip(columns, record))

    return None


def get_category(score):

    if score >= 80:
        return "Excellent"

    elif score >= 60:
        return "Good"

    else:
        return "Needs Improvement"


# ==================================================
# TASK 4: STREAMLIT CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Student Performance Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("Student Performance Dashboard")

st.write(
    "Student Performance Analysis and SQLite Database Management"
)

st.success("SQLite database connected successfully!")


# ==================================================
# TASK 5: CREATE APPLICATION TABS
# ==================================================

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Dashboard",
    "Add Student",
    "View / Search",
    "Update Student",
    "Delete Student"
])


# ==================================================
# TAB 1: DASHBOARD (Q2)
# ==================================================

with tab1:

    df = get_students()

    st.sidebar.header("Student Filters")

    gender = st.sidebar.multiselect(
        "Gender",
        sorted(df["Gender"].dropna().unique()),
        default=sorted(df["Gender"].dropna().unique())
    )

    parental = st.sidebar.multiselect(
        "Parental Involvement",
        sorted(df["Parental_Involvement"].dropna().unique()),
        default=sorted(df["Parental_Involvement"].dropna().unique())
    )

    resources = st.sidebar.multiselect(
        "Access to Resources",
        sorted(df["Access_to_Resources"].dropna().unique()),
        default=sorted(df["Access_to_Resources"].dropna().unique())
    )

    motivation = st.sidebar.multiselect(
        "Motivation Level",
        sorted(df["Motivation_Level"].dropna().unique()),
        default=sorted(df["Motivation_Level"].dropna().unique())
    )

    # Apply filters

    filtered_df = df[
        (df["Gender"].isin(gender)) &
        (df["Parental_Involvement"].isin(parental)) &
        (df["Access_to_Resources"].isin(resources)) &
        (df["Motivation_Level"].isin(motivation))
    ]

    st.subheader("Overall Student Statistics")

    if len(filtered_df) > 0:

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Average Exam Score",
            round(filtered_df["Exam_Score"].mean(), 2)
        )

        col2.metric(
            "Average Attendance",
            str(round(filtered_df["Attendance"].mean(), 2)) + "%"
        )

        col3.metric(
            "Average Study Hours",
            str(round(filtered_df["Hours_Studied"].mean(), 2))
        )

        st.write("Total Students:", len(filtered_df))

        st.divider()

        # ------------------------------------------
        # BAR CHART
        # ------------------------------------------

        st.subheader("1. Average Exam Score Based on Gender")

        gender_scores = filtered_df.groupby(
            "Gender"
        )["Exam_Score"].mean()

        fig1, ax1 = plt.subplots()

        gender_scores.plot(kind="bar", ax=ax1)

        ax1.set_xlabel("Gender")
        ax1.set_ylabel("Average Exam Score")
        ax1.set_title("Average Exam Score by Gender")

        st.pyplot(fig1)
        plt.close(fig1)

        # ------------------------------------------
        # PIE CHART
        # ------------------------------------------

        st.subheader("2. Performance Category Distribution")

        category_counts = filtered_df[
            "Performance_Category"
        ].value_counts()

        fig2, ax2 = plt.subplots(figsize=(8, 6))

        ax2.pie(
            category_counts,
            labels=None,
            autopct="%1.1f%%",
            startangle=90,
            pctdistance=0.75
        )

        ax2.legend(
            category_counts.index,
            title="Performance Categories",
            loc="center left",
            bbox_to_anchor=(1, 0.5)
        )

        ax2.set_title("Student Performance Categories")
        ax2.axis("equal")

        plt.tight_layout()

        st.pyplot(fig2)
        plt.close(fig2)

        # ------------------------------------------
        # HISTOGRAM
        # ------------------------------------------

        st.subheader("3. Distribution of Exam Scores")

        fig3, ax3 = plt.subplots()

        ax3.hist(
            filtered_df["Exam_Score"],
            bins=10,
            edgecolor="black"
        )

        ax3.set_xlabel("Exam Score")
        ax3.set_ylabel("Number of Students")
        ax3.set_title("Exam Score Distribution")

        st.pyplot(fig3)
        plt.close(fig3)

        # ------------------------------------------
        # SCATTER PLOT
        # ------------------------------------------

        st.subheader("4. Study Hours vs Exam Score")

        fig4, ax4 = plt.subplots()

        ax4.scatter(
            filtered_df["Hours_Studied"],
            filtered_df["Exam_Score"],
            alpha=0.5
        )

        ax4.set_xlabel("Hours Studied")
        ax4.set_ylabel("Exam Score")
        ax4.set_title("Study Hours vs Exam Scores")

        st.pyplot(fig4)
        plt.close(fig4)

        # ------------------------------------------
        # COMPARATIVE TABLE
        # ------------------------------------------

        st.subheader("Average Score by Parental Involvement")

        summary = filtered_df.groupby(
            "Parental_Involvement"
        )["Exam_Score"].mean().reset_index()

        summary.columns = [
            "Parental Involvement",
            "Average Exam Score"
        ]

        summary["Average Exam Score"] = summary[
            "Average Exam Score"
        ].round(2)

        st.dataframe(summary, use_container_width=True)

        # ------------------------------------------
        # DOWNLOAD CSV
        # ------------------------------------------

        st.subheader("Download Filtered Records")

        csv_data = filtered_df.to_csv(
            index=False
        ).encode("utf-8-sig")

        st.download_button(
            "Download CSV",
            data=csv_data,
            file_name="Filtered_Student_Performance.csv",
            mime="text/csv"
        )

    else:

        st.warning("No records found for selected filters.")


# ==================================================
# TAB 2: CREATE - ADD NEW STUDENT
# ==================================================

with tab2:

    st.subheader("Add New Student Record")

    with st.form("add_student_form"):

        gender = st.selectbox(
            "Gender",
            ["Male", "Female", "Other"]
        )

        age = st.number_input(
            "Age",
            min_value=1,
            max_value=100,
            value=18
        )

        hours = st.number_input(
            "Hours Studied",
            min_value=0,
            max_value=100,
            value=5
        )

        attendance = st.number_input(
            "Attendance (%)",
            min_value=0.0,
            max_value=100.0,
            value=80.0
        )

        exam_score = st.number_input(
            "Exam Score",
            min_value=0.0,
            max_value=100.0,
            value=70.0
        )

        submit = st.form_submit_button("Add Student")

        if submit:

            ratio = None

            if hours > 0:
                ratio = exam_score / hours

            category = get_category(exam_score)

            conn = get_connection()

            cursor = conn.cursor()

            cursor.execute(
                """
                INSERT INTO students
                (Age, Gender, Hours_Studied, Attendance,
                 Exam_Score, Score_Hours_Ratio, Performance_Category)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    age,
                    gender,
                    hours,
                    attendance,
                    exam_score,
                    ratio,
                    category
                )
            )

            conn.commit()

            new_id = cursor.lastrowid

            conn.close()

            st.success(
                "Student added successfully! Student ID: "
                + str(new_id)
            )


# ==================================================
# TAB 3: READ AND SEARCH STUDENT
# ==================================================

with tab3:

    st.subheader("Student Records from SQLite")

    df = get_students()

    st.write("Total Records:", len(df))

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    st.subheader("Search Student Using Student ID")

    search_id = st.number_input(
        "Enter Student ID",
        min_value=1,
        step=1,
        key="search_id"
    )

    if st.button("Search Student"):

        student = get_student(search_id)

        if student is not None:

            st.success("Student Record Found!")

            student_df = pd.DataFrame([student])

            st.dataframe(
                student_df,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.error("Student ID not found!")


# ==================================================
# TAB 4: UPDATE STUDENT
# ==================================================

with tab4:

    st.subheader("Update Student Details")

    update_id = st.number_input(
        "Enter Student ID to Update",
        min_value=1,
        step=1,
        key="update_id"
    )

    student = get_student(update_id)

    if student is not None:

        st.write("Current Student Details")

        st.dataframe(
            pd.DataFrame([student]),
            use_container_width=True
        )

        with st.form("update_student_form"):

            gender_options = ["Male", "Female", "Other"]

            current_gender = student["Gender"]

            if current_gender not in gender_options:
                gender_options.append(current_gender)

            gender = st.selectbox(
                "Gender",
                gender_options,
                index=gender_options.index(current_gender)
            )

            age = st.number_input(
                "Age",
                min_value=1,
                max_value=100,
                value=student["Age"] if student["Age"] is not None else 18
            )

            hours = st.number_input(
                "Hours Studied",
                min_value=0,
                max_value=100,
                value=student["Hours_Studied"]
            )

            attendance = st.number_input(
                "Attendance",
                min_value=0.0,
                max_value=100.0,
                value=float(student["Attendance"])
            )

            exam_score = st.number_input(
                "Exam Score",
                min_value=0.0,
                max_value=100.0,
                value=float(student["Exam_Score"])
            )

            update = st.form_submit_button("Update Student")

            if update:

                ratio = None

                if hours > 0:
                    ratio = exam_score / hours

                category = get_category(exam_score)

                conn = get_connection()

                cursor = conn.cursor()

                cursor.execute(
                    """
                    UPDATE students
                    SET Gender = ?,
                        Age = ?,
                        Hours_Studied = ?,
                        Attendance = ?,
                        Exam_Score = ?,
                        Score_Hours_Ratio = ?,
                        Performance_Category = ?
                    WHERE student_id = ?
                    """,
                    (
                        gender,
                        age,
                        hours,
                        attendance,
                        exam_score,
                        ratio,
                        category,
                        update_id
                    )
                )

                conn.commit()

                conn.close()

                st.success("Student record updated successfully!")

                st.rerun()

    else:

        st.warning("Enter a valid Student ID to update.")


# ==================================================
# TAB 5: DELETE STUDENT
# ==================================================

with tab5:

    st.subheader("Delete Student Record")

    delete_id = st.number_input(
        "Enter Student ID to Delete",
        min_value=1,
        step=1,
        key="delete_id"
    )

    student = get_student(delete_id)

    if student is not None:

        st.write("Student Record")

        st.dataframe(
            pd.DataFrame([student]),
            use_container_width=True
        )

        confirm = st.checkbox(
            "I confirm that I want to delete this student."
        )

        if st.button("Delete Student", type="primary"):

            if confirm:

                conn = get_connection()

                cursor = conn.cursor()

                cursor.execute(
                    "DELETE FROM students WHERE student_id = ?",
                    (delete_id,)
                )

                conn.commit()

                conn.close()

                st.success("Student deleted successfully!")

                st.rerun()

            else:

                st.warning("Please confirm before deleting.")

    else:

        st.warning("Student ID not found.")
