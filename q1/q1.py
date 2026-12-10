import pandas as pd
import numpy as np

df = pd.read_csv("StudentPerformanceFactors.csv")

print("First 10 Student Records:")
print(df.head(10))

print("\nMissing Values:")
print(df.isnull().sum())

for col in df.columns:
    if df[col].isnull().any():
        if pd.api.types.is_numeric_dtype(df[col]):
            df[col] = df[col].fillna(df[col].median())
        else:
            df[col] = df[col].fillna(df[col].mode()[0])

print("\nMissing Values After Handling:")
print(df.isnull().sum())

exam_scores = df["Exam_Score"].to_numpy()

print("\nNumpy Calculations:")
print("Mean:", np.mean(exam_scores))
print("Median:", np.median(exam_scores))
print("Standard Deviation:", np.std(exam_scores))
hours = df["Hours_Studied"].to_numpy()
print("\nHours Studied:")
print("Minimum:", np.min(hours))
print("Maximum:", np.max(hours))

count = np.sum(exam_scores > 80)
print("\nStudents scoring above 80:", count)
df["Study_Efficiency"] = df["Exam_Score"] / df["Hours_Studied"].replace(0, np.nan)
df["Performance_Category"] = np.where(
    df["Exam_Score"] >= 80, "Excellent",
    np.where(df["Exam_Score"] >= 60, "Good", "Needs Improvement")
)

print("after adding 2 columns")

print("\nUpdated Dataset:")
print(df.head())
print(df.tail())

df.to_csv("Updated_StudentPerformanceFactors.csv", index=False)
print("\nUpdated dataset saved successfully!")
