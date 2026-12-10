import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st




SOURCE_FILE = "StudentPerformanceFactors - StudentPerformanceFactors.csv"
UPDATED_FILE = "Updated_File.csv"
DATABASE_FILE = "student_performance.db"

st.set_page_config(
    page_title="Student Performance Application",
    
    layout="wide"
)


def load_and_preprocess(uploaded_file=None):
    if uploaded_file is not None:
        data = pd.read_csv(uploaded_file)
    else:
        if not Path(SOURCE_FILE).exists():
            return None
        data = pd.read_csv(SOURCE_FILE)

    data.columns = data.columns.str.strip()

    for column in data.select_dtypes(include="object").columns:
        data[column] = data[column].str.strip()

    required_columns = ["Exam_Score", "Hours_Studied"]
    missing_columns = [
        column for column in required_columns if column not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            "The CSV is missing required columns: "
            + ", ".join(missing_columns)
        )

  
    for column in data.columns:
        if data[column].isnull().sum() > 0:
            mode_values = data[column].mode()
            if not mode_values.empty:
                data[column] = data[column].fillna(mode_values[0])

    
    data["Exam_Score"] = pd.to_numeric(
        data["Exam_Score"], errors="coerce"
    )
    data["Hours_Studied"] = pd.to_numeric(
        data["Hours_Studied"], errors="coerce"
    )

   
    for column in ["Exam_Score", "Hours_Studied"]:
        if data[column].isnull().sum() > 0:
            mode_values = data[column].mode()
            if not mode_values.empty:
                data[column] = data[column].fillna(mode_values[0])
            else:
                data[column] = data[column].fillna(0)

    
    data["Score_Hours_Ratio"] = np.where(
        data["Hours_Studied"] > 0,
        data["Exam_Score"] / data["Hours_Studied"],
        np.nan
    )

    
    conditions = [
        data["Exam_Score"] >= 80,
        (data["Exam_Score"] >= 60) & (data["Exam_Score"] < 80),
        data["Exam_Score"] < 60
    ]

    categories = [
        "Excellent",
        "Good",
        "Needs Improvement"
    ]

    data["Performance_Category"] = np.select(
        conditions,
        categories,
        default="Unknown"
    )

    return data



def get_connection():
    return sqlite3.connect(DATABASE_FILE)


# These are the dataset columns used by the original Module 3.
# Age is included as a separate student field.
DATA_COLUMNS = [
    "Age",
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

COLUMN_TYPES = {
    "Age": "INTEGER",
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


def create_table():
    columns = ["student_id INTEGER PRIMARY KEY AUTOINCREMENT"]

    for column in DATA_COLUMNS:
        columns.append(column + " " + COLUMN_TYPES[column])

    query = (
        "CREATE TABLE IF NOT EXISTS students ("
        + ", ".join(columns)
        + ")"
    )

    with get_connection() as conn:
        conn.execute(query)


def insert_csv_records(data):
    # Import records only when the table is empty.
    with get_connection() as conn:
        count = conn.execute(
            "SELECT COUNT(*) FROM students"
        ).fetchone()[0]

        if count > 0:
            return 0

        # Add missing optional dataset columns as empty values.
        for column in DATA_COLUMNS:
            if column not in data.columns:
                data[column] = None

        records = []

        for row in data[DATA_COLUMNS].itertuples(
            index=False, name=None
        ):
            clean_row = tuple(
                None if pd.isna(value) else value
                for value in row
            )
            records.append(clean_row)

        placeholders = ", ".join(["?"] * len(DATA_COLUMNS))

        query = (
            "INSERT INTO students ("
            + ", ".join(DATA_COLUMNS)
            + ") VALUES ("
            + placeholders
            + ")"
        )

        conn.executemany(query, records)
        return len(records)


def get_students():
    with get_connection() as conn:
        return pd.read_sql_query(
            "SELECT * FROM students ORDER BY student_id",
            conn
        )


def get_student(student_id):
    with get_connection() as conn:
        cursor = conn.execute(
            "SELECT * FROM students WHERE student_id = ?",
            (int(student_id),)
        )

        record = cursor.fetchone()

        if record is None:
            return None

        columns = [
            description[0] for description in cursor.description
        ]

        return dict(zip(columns, record))


def get_category(score):
    if score >= 80:
        return "Excellent"
    elif score >= 60:
        return "Good"
    else:
        return "Needs Improvement"


def add_student(age, gender, hours, attendance, exam_score):
    ratio = exam_score / hours if hours > 0 else None
    category = get_category(exam_score)

    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO students
            (Age, Gender, Hours_Studied, Attendance,
             Exam_Score, Score_Hours_Ratio, Performance_Category)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                age, gender, hours, attendance,
                exam_score, ratio, category
            )
        )
        return cursor.lastrowid


def update_student(student_id, age, gender, hours, attendance, exam_score):
    ratio = exam_score / hours if hours > 0 else None
    category = get_category(exam_score)

    with get_connection() as conn:
        conn.execute(
            """
            UPDATE students
            SET Age = ?,
                Gender = ?,
                Hours_Studied = ?,
                Attendance = ?,
                Exam_Score = ?,
                Score_Hours_Ratio = ?,
                Performance_Category = ?
            WHERE student_id = ?
            """,
            (
                age, gender, hours, attendance,
                exam_score, ratio, category, int(student_id)
            )
        )


def delete_student(student_id):
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM students WHERE student_id = ?",
            (int(student_id),)
        )



st.title("Student Performance Analysis and Management")
st.caption(
    "Integrated application: Data Preprocessing, Dashboard and SQLite CRUD"
)

uploaded_file = st.sidebar.file_uploader(
    "Upload the original student CSV (optional)",
    type=["csv"]
)

try:
    df = load_and_preprocess(uploaded_file)

    if df is None:
        st.error(
            "Dataset not found. Keep "
            + SOURCE_FILE
            + " in the same folder as this Python file, "
              "or upload the CSV using the sidebar."
        )
        st.stop()

    # Save the preprocessed dataset for use by the other modules.
    df.to_csv(UPDATED_FILE, index=False)

except Exception as error:
    st.error("Could not load or preprocess the dataset: " + str(error))
    st.stop()

create_table()
inserted_count = insert_csv_records(df)




module1, module2, module3 = st.tabs([
    "Module 1: Preprocessing",
    "Module 2: Dashboard",
    "Module 3: SQLite Database"
])




with module1:
    st.header("Module 1: Data Preprocessing and NumPy Analysis")

    st.subheader("First 10 Rows")
    st.dataframe(df.head(10), use_container_width=True)

    st.subheader("Statistical Description")
    st.dataframe(df.describe(), use_container_width=True)

    col1, col2 = st.columns(2)
    col1.metric("Number of Rows", df.shape[0])
    col2.metric("Number of Columns", df.shape[1])

    st.subheader("Missing Values")
    missing_data = df.isnull().sum().reset_index()
    missing_data.columns = ["Column", "Missing Values"]
    st.dataframe(missing_data, use_container_width=True)

    st.write("Missing values are handled using the mode of each column.")

    exam_scores = df["Exam_Score"].to_numpy()
    hours_studied = df["Hours_Studied"].to_numpy()

    st.subheader("Exam Score Analysis")

    col1, col2, col3 = st.columns(3)
    col1.metric("Mean", round(np.mean(exam_scores), 2))
    col2.metric("Median", round(np.median(exam_scores), 2))
    col3.metric("Standard Deviation", round(np.std(exam_scores), 2))

    st.subheader("Hours Studied Analysis")

    col1, col2 = st.columns(2)
    col1.metric("Minimum Hours", round(np.min(hours_studied), 2))
    col2.metric("Maximum Hours", round(np.max(hours_studied), 2))

    above_80 = np.sum(exam_scores > 80)
    st.metric("Students Scoring Above 80", int(above_80))

    st.subheader("New Columns")
    st.write("1. Score_Hours_Ratio = Exam_Score / Hours_Studied")
    st.write(
        "2. Performance_Category: Excellent (80 or above), "
        "Good (60–79), Needs Improvement (below 60)"
    )
    st.dataframe(
        df[[
            "Exam_Score", "Hours_Studied",
            "Score_Hours_Ratio", "Performance_Category"
        ]].head(10),
        use_container_width=True
    )

    st.success("Preprocessed dataset saved as " + UPDATED_FILE)

    csv_data = df.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "Download Updated CSV",
        data=csv_data,
        file_name=UPDATED_FILE,
        mime="text/csv"
    )


with module2:
    st.header("Module 2: Student Performance Dashboard")
    st.write("Interactive analysis of student academic performance.")

    # Use database records so additions, updates and deletions
    # are reflected in the dashboard.
    dashboard_df = get_students()

    if dashboard_df.empty:
        st.warning("No student records are available.")
    else:
        st.sidebar.header("Dashboard Filters")

        gender_options = sorted(
            dashboard_df["Gender"].dropna().unique().tolist()
        )
        parental_options = sorted(
            dashboard_df["Parental_Involvement"].dropna().unique().tolist()
        )
        resource_options = sorted(
            dashboard_df["Access_to_Resources"].dropna().unique().tolist()
        )
        motivation_options = sorted(
            dashboard_df["Motivation_Level"].dropna().unique().tolist()
        )

        gender = st.sidebar.multiselect(
            "Select Gender",
            options=gender_options,
            default=gender_options,
            key="dashboard_gender"
        )

        parental = st.sidebar.multiselect(
            "Parental Involvement",
            options=parental_options,
            default=parental_options,
            key="dashboard_parental"
        )

        resources = st.sidebar.multiselect(
            "Access to Resources",
            options=resource_options,
            default=resource_options,
            key="dashboard_resources"
        )

        motivation = st.sidebar.multiselect(
            "Motivation Level",
            options=motivation_options,
            default=motivation_options,
            key="dashboard_motivation"
        )

        filtered_df = dashboard_df[
            (dashboard_df["Gender"].isin(gender))
            & (dashboard_df["Parental_Involvement"].isin(parental))
            & (dashboard_df["Access_to_Resources"].isin(resources))
            & (dashboard_df["Motivation_Level"].isin(motivation))
        ]

        st.subheader("Overall Student Statistics")

        if not filtered_df.empty:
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
                str(round(filtered_df["Hours_Studied"].mean(), 2)) + " hrs"
            )

            st.write("Total Students:", len(filtered_df))
            st.divider()

            st.subheader("1. Average Exam Score Based on Gender")
            gender_scores = filtered_df.groupby("Gender")[
                "Exam_Score"
            ].mean()

            fig1, ax1 = plt.subplots()
            gender_scores.plot(kind="bar", ax=ax1)
            ax1.set_xlabel("Gender")
            ax1.set_ylabel("Average Exam Score")
            ax1.set_title("Average Exam Score by Gender")
            ax1.tick_params(axis="x", rotation=0)
            st.pyplot(fig1)
            plt.close(fig1)

            st.subheader("2. Distribution of Performance Categories")
            category_counts = filtered_df[
                "Performance_Category"
            ].value_counts()

            fig2, ax2 = plt.subplots(figsize=(8, 6))
            ax2.pie(
                category_counts,
                labels=None,
                autopct="%1.1f%%",
                startangle=90,
                pctdistance=0.75,
                wedgeprops={"edgecolor": "white"}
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

            st.subheader("3. Distribution of Student Exam Scores")
            fig3, ax3 = plt.subplots()
            ax3.hist(
                filtered_df["Exam_Score"],
                bins=10,
                edgecolor="black"
            )
            ax3.set_xlabel("Exam Score")
            ax3.set_ylabel("Number of Students")
            ax3.set_title("Distribution of Exam Scores")
            st.pyplot(fig3)
            plt.close(fig3)

            st.subheader("4. Relationship Between Study Hours and Exam Scores")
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

            st.divider()
            st.subheader("Average Exam Score by Parental Involvement")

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

            st.dataframe(
                summary,
                use_container_width=True,
                hide_index=True
            )

            st.subheader("Download Filtered Student Records")
            csv_data = filtered_df.to_csv(
                index=False
            ).encode("utf-8-sig")

            st.download_button(
                "Download Filtered Data as CSV",
                data=csv_data,
                file_name="Filtered_Student_Performance.csv",
                mime="text/csv"
            )

            st.subheader("Filtered Student Records")
            st.dataframe(
                filtered_df,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.warning("No students found for the selected filters.")




with module3:
    st.header("Module 3: SQLite Database Management")
    st.write("Create, read, update and delete student records.")

    st.success("SQLite database connected successfully.")
    st.caption("Database file: " + DATABASE_FILE)

    add_tab, view_tab, update_tab, delete_tab = st.tabs([
        "Add Student",
        "View / Search",
        "Update Student",
        "Delete Student"
    ])

    # --------------------------------------------------------
    # CREATE: ADD STUDENT
    # --------------------------------------------------------

    with add_tab:
        st.subheader("Add New Student Record")

        with st.form("add_student_form"):
            gender_value = st.selectbox(
                "Gender",
                ["Male", "Female", "Other"]
            )

            age_value = st.number_input(
                "Age",
                min_value=1,
                max_value=100,
                value=18
            )

            hours_value = st.number_input(
                "Hours Studied",
                min_value=0,
                max_value=100,
                value=5
            )

            attendance_value = st.number_input(
                "Attendance (%)",
                min_value=0.0,
                max_value=100.0,
                value=80.0
            )

            score_value = st.number_input(
                "Exam Score",
                min_value=0.0,
                max_value=100.0,
                value=70.0
            )

            add_submit = st.form_submit_button("Add Student")

            if add_submit:
                new_id = add_student(
                    age_value,
                    gender_value,
                    hours_value,
                    attendance_value,
                    score_value
                )

                st.success(
                    "Student added successfully! Student ID: "
                    + str(new_id)
                )


    with view_tab:
        st.subheader("Student Records from SQLite")

        records_df = get_students()
        st.write("Total Records:", len(records_df))

        st.dataframe(
            records_df,
            use_container_width=True,
            hide_index=True
        )

        st.divider()
        st.subheader("Search Student Using Student ID")

        search_id = st.number_input(
            "Enter Student ID",
            min_value=1,
            step=1,
            value=1,
            key="search_id"
        )

        if st.button("Search Student", key="search_button"):
            student = get_student(search_id)

            if student is not None:
                st.success("Student Record Found!")
                st.dataframe(
                    pd.DataFrame([student]),
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.error("Student ID not found!")


    with update_tab:
        st.subheader("Update Student Details")

        update_id = st.number_input(
            "Enter Student ID to Update",
            min_value=1,
            step=1,
            value=1,
            key="update_id"
        )

        student = get_student(update_id)

        if student is not None:
            st.write("Current Student Details")
            st.dataframe(
                pd.DataFrame([student]),
                use_container_width=True,
                hide_index=True
            )

            gender_options = ["Male", "Female", "Other"]
            current_gender = student["Gender"]

            if current_gender not in gender_options:
                gender_options.append(current_gender)

            with st.form("update_student_form"):
                updated_gender = st.selectbox(
                    "Gender",
                    gender_options,
                    index=gender_options.index(current_gender)
                )

                updated_age = st.number_input(
                    "Age",
                    min_value=1,
                    max_value=100,
                    value=int(student["Age"] or 18)
                )

                updated_hours = st.number_input(
                    "Hours Studied",
                    min_value=0,
                    max_value=100,
                    value=int(student["Hours_Studied"] or 0)
                )

                updated_attendance = st.number_input(
                    "Attendance (%)",
                    min_value=0.0,
                    max_value=100.0,
                    value=float(student["Attendance"] or 0)
                )

                updated_score = st.number_input(
                    "Exam Score",
                    min_value=0.0,
                    max_value=100.0,
                    value=float(student["Exam_Score"] or 0)
                )

                update_submit = st.form_submit_button("Update Student")

                if update_submit:
                    update_student(
                        update_id,
                        updated_age,
                        updated_gender,
                        updated_hours,
                        updated_attendance,
                        updated_score
                    )

                    st.success("Student record updated successfully!")
                    st.rerun()
        else:
            st.warning("Enter a valid Student ID to update.")



    with delete_tab:
        st.subheader("Delete Student Record")

        delete_id = st.number_input(
            "Enter Student ID to Delete",
            min_value=1,
            step=1,
            value=1,
            key="delete_id"
        )

        student = get_student(delete_id)

        if student is not None:
            st.write("Student Record")
            st.dataframe(
                pd.DataFrame([student]),
                use_container_width=True,
                hide_index=True
            )

            confirm_delete = st.checkbox(
                "I confirm that I want to delete this student.",
                key="confirm_delete"
            )

            if st.button("Delete Student", type="primary"):
                if confirm_delete:
                    delete_student(delete_id)
                    st.success("Student deleted successfully!")
                    st.rerun()
                else:
                    st.warning("Please confirm before deleting.")
        else:
            st.warning("Student ID not found.")
