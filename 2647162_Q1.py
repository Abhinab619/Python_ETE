# Module 1
import pandas as pd
import numpy as np

file_location = "StudentPerformanceFactors - StudentPerformanceFactors.csv"



df = pd.read_csv(file_location)

print("First 10 rows:")
print(df.head(10))


#



print("\nStatistical Description:")
print(df.describe())

print("\nDataset Shape:")
print(df.shape)



print("\nMissing Values Before Handling:")
print(df.isnull().sum())


for column in df.columns:
    if df[column].isnull().sum() > 0:
        df[column] = df[column].fillna(df[column].mode()[0])

print("\nMissing Values After Handling:")
print(df.isnull().sum())


examScores = df["Exam_Score"].to_numpy()
hoursStudied = df["Hours_Studied"].to_numpy()



print("\nExam Score Analysis:")

print("Mean:", np.mean(examScores))
print("Median:", np.median(examScores))
print("Standard Deviation:", np.std(examScores))



print("\nHours Studied Analysis:")

print("Minimum Hours:", np.min(hoursStudied))
print("Maximum Hours:", np.max(hoursStudied))



above80 = np.sum(examScores > 80)

print("\nNumber of students scoring above 80:", above80)


# Task 5: Create Two New Columns

# Column 1: Ratio of Exam Score to Hours Studied

df["Score_Hours_Ratio"] = df["Exam_Score"] / df["Hours_Studied"]


# Column 2: Performance Category

conditions = [
    df["Exam_Score"] >= 80,
    (df["Exam_Score"] >= 60) & (df["Exam_Score"] < 80),
    df["Exam_Score"] < 60
]

categories = [
    "Excellent",
    "Good",
    "Needs Improvement"
]

df["Performance_Category"] = np.select(
    conditions,
    categories,
    default="Unknown"
)

print(df.head(10))

df.to_csv("Updated_File.csv", index=False)
