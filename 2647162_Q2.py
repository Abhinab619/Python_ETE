# Module2
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt



file_location = r"C:\Users\Abhinab\Desktop\2nd Sem\Python\ETE\Updated_File.csv"

df = pd.read_csv(file_location)


df.columns = df.columns.str.strip()


for column in df.select_dtypes(include="object").columns:
    df[column] = df[column].str.strip()



st.set_page_config(
    page_title="Student Performance Dashboard",
    layout="centered"
)

st.title("Student Performance Dashboard")
st.write("Interactive analysis of student academic performance.")

st.divider()




st.sidebar.header("Filter Students")

gender = st.sidebar.multiselect(
    "Select Gender",
    options=sorted(df["Gender"].dropna().unique()),
    default=sorted(df["Gender"].dropna().unique())
)

parental = st.sidebar.multiselect(
    "Parental Involvement",
    options=sorted(df["Parental_Involvement"].dropna().unique()),
    default=sorted(df["Parental_Involvement"].dropna().unique())
)

resources = st.sidebar.multiselect(
    "Access to Resources",
    options=sorted(df["Access_to_Resources"].dropna().unique()),
    default=sorted(df["Access_to_Resources"].dropna().unique())
)

motivation = st.sidebar.multiselect(
    "Motivation Level",
    options=sorted(df["Motivation_Level"].dropna().unique()),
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
        str(round(filtered_df["Hours_Studied"].mean(), 2)) + " hrs"
    )

    st.write("Total Students:", len(filtered_df))

else:
    st.warning("No students found for the selected filters.")


st.divider()


# --------------------------------------------------
# TASK 5: VISUALIZATIONS USING MATPLOTLIB
# --------------------------------------------------

if len(filtered_df) > 0:

    st.subheader("Student Performance Visualizations")




    st.write("### 1. Average Exam Score Based on Gender")

    gender_scores = filtered_df.groupby("Gender")["Exam_Score"].mean()

    fig1, ax1 = plt.subplots()

    gender_scores.plot(
        kind="bar",
        ax=ax1
    )

    ax1.set_xlabel("Gender")
    ax1.set_ylabel("Average Exam Score")
    ax1.set_title("Average Exam Score by Gender")
    ax1.tick_params(axis="x", rotation=0)

    st.pyplot(fig1)
    plt.close(fig1)




    st.write("### 2. Distribution of Performance Categories")

    category_counts = filtered_df["Performance_Category"].value_counts()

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




    st.write("### 3. Distribution of Student Exam Scores")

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



    st.write("### 4. Relationship Between Study Hours and Exam Scores")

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
        use_container_width = True,
        hide_index=True
    )


    st.divider()


    st.subheader("Download Filtered Student Records")

    csv_data = filtered_df.to_csv(index=False).encode("utf-8-sig")

    st.download_button(
        label="Download Filtered Data as CSV",
        data=csv_data,
        file_name="Filtered_Student_Performance.csv",
        mime="text/csv"
    )



    st.subheader("Filtered Student Records")

    st.dataframe(
        filtered_df,
        use_container_width=True
    )

else:
    st.info("Change the filters to view student statistics and visualizations.")
