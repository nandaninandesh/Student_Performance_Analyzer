import os
import random
import pandas as pd

cols = ["Name", "Python", "Maths", "DBMS", "DSA"]
if os.path.exists("student_data.csv"):
    df = pd.read_csv("student_data.csv")
else:
    df = pd.DataFrame(columns=cols)

new = []
for i in range(len(df) + 1, 61):
    row = {"Name": f"Student{i}"}
    for sub in cols[1:]:
        row[sub] = random.randint(35, 100)
    new.append(row)

df = pd.concat([df, pd.DataFrame(new)], ignore_index=True)
df.to_csv("student_data.csv", index=False)
print("Total students:", len(df))