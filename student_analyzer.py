import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

FILE = "student_data.csv"
SUBJECTS = ["Python", "Maths", "DBMS", "DSA"]
PASS_MARKS = 50


def save_data(df):
    try:
        df.to_csv(FILE, index=False)
        print("Data saved.")
    except PermissionError:
        print("Could not save. Close the CSV file and try again.")


def load_data():
    # use old records if the file is there and not empty
    if os.path.exists(FILE) and os.path.getsize(FILE) > 0:
        df = pd.read_csv(FILE)
        df = df.reindex(columns=["Name"] + SUBJECTS)
        df["Name"] = df["Name"].fillna("").astype(str)

        for sub in SUBJECTS:
            df[sub] = pd.to_numeric(df[sub], errors="coerce")
            wrong = df[sub].isna() | (df[sub] < 0) | (df[sub] > 100)
            if wrong.any():
                print("Warning: wrong or missing marks in", sub, "taken as 0")
                df.loc[wrong, sub] = 0
            df[sub] = df[sub].astype(float)
    else:
        # sample data for the first run
        df = pd.DataFrame({
            "Name": ["Madhu", "Navya", "Nandani", "Pooja", "Priti"],
            "Python": [85, 70, 95, 45, 80],
            "Maths": [90, 65, 92, 55, 75],
            "DBMS": [78, 80, 90, 60, 85],
            "DSA": [88, 72, 96, 50, 82]
        })
        df[SUBJECTS] = df[SUBJECTS].astype(float)
        save_data(df)

    return df


def get_marks(sub):
    while True:
        try:
            m = float(input(sub + " marks: "))
            if 0 <= m <= 100:
                return m
            print("Enter marks from 0 to 100")
        except ValueError:
            print("Enter a number")


# returns row number of student, or None
def find_student(df, name):
    for i in df.index:
        if df.loc[i, "Name"].lower() == name.lower():
            return i
    return None


def add_student(df):
    name = input("Enter name: ").strip()
    if name == "":
        print("Name can't be empty")
        return df
    if find_student(df, name) is not None:
        print("Student already exists")
        return df

    row = {"Name": name}
    for sub in SUBJECTS:
        row[sub] = get_marks(sub)

    df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
    save_data(df)
    return df


def view_students(df):
    if df.empty:
        print("No records")
    else:
        print(df.to_string(index=False))


def search_student(df):
    i = find_student(df, input("Enter name: ").strip())
    if i is None:
        print("Student not found")
        return

    print("Name:", df.loc[i, "Name"])
    for sub in SUBJECTS:
        print(sub, ":", df.loc[i, sub])


def update_marks(df):
    i = find_student(df, input("Enter name: ").strip())
    if i is None:
        print("Student not found")
        return

    for n, sub in enumerate(SUBJECTS, 1):
        print(n, sub)

    ch = input("Which subject: ").strip()
    if ch not in ["1", "2", "3", "4"]:
        print("Wrong choice")
        return

    sub = SUBJECTS[int(ch) - 1]
    print("Old marks:", df.loc[i, sub])
    df.loc[i, sub] = get_marks(sub)
    save_data(df)


def delete_student(df):
    i = find_student(df, input("Enter name: ").strip())
    if i is None:
        print("Student not found")
        return df

    if input("Delete? (yes/no): ").strip().lower() == "yes":
        df = df.drop(i).reset_index(drop=True)
        save_data(df)
    return df


def report(df):
    if df.empty:
        print("No records")
        return

    names = df["Name"].to_numpy()
    marks = df[SUBJECTS].to_numpy(dtype=float)

    # axis=1 means per student, axis=0 means per subject
    total = marks.sum(axis=1)
    avg = marks.mean(axis=1)
    passed = (marks >= PASS_MARKS).all(axis=1)

    result = pd.DataFrame({
        "Name": names,
        "Total": total,
        "Average": avg.round(2),
        "Result": np.where(passed, "PASS", "FAIL")
    })
    print("\nResults")
    print(result.to_string(index=False))

    print("\nRanking")
    for i in np.argsort(-total, kind="stable"):
        rank = np.sum(total > total[i]) + 1   # same total gets same rank
        print(rank, names[i], total[i])

    print("\nSubject toppers and averages")
    for j, sub in enumerate(SUBJECTS):
        best = marks[:, j].max()
        toppers = ", ".join(names[marks[:, j] == best])
        print(sub, "-", toppers, best, "| average:", round(marks[:, j].mean(), 2))

    print("\nClass average:", round(marks.mean(), 2))
    print("Highest:", marks.max())
    print("Lowest:", marks.min())
    print("Median:", np.median(marks))
    print("Std deviation:", round(marks.std(), 2))
    print("Passed:", passed.sum())
    print("Failed:", len(names) - passed.sum())


def bar_graph(x, y, title, ylabel):
    plt.figure(figsize=(8, 5))
    plt.bar(x, y)
    plt.title(title)
    plt.ylabel(ylabel)
    plt.tight_layout()
    plt.show()


def graphs(df):
    if df.empty:
        print("No records")
        return

    while True:
        print("\n1. Student-wise Total Marks 2. Subject-wise Average  3. Individual Student Performance 4. Back")
        ch = input("Choice: ").strip()

        if ch == "1":
            top = df.assign(Total=df[SUBJECTS].sum(axis=1)).nlargest(10, "Total")
            bar_graph(top["Name"], top["Total"],
                      "Top 10 students by total marks", "Total")
        elif ch == "2":
            bar_graph(SUBJECTS, df[SUBJECTS].mean(),
                      "Subject wise average", "Average")
        elif ch == "3":
            i = find_student(df, input("Enter name: ").strip())
            if i is None:
                print("Student not found")
            else:
                bar_graph(SUBJECTS, df.loc[i, SUBJECTS].astype(float),
                          df.loc[i, "Name"] + "'s marks", "Marks")
        elif ch == "4":
            break
        else:
            print("Wrong choice")


def main():
    df = load_data()

    while True:
        print("\n----- Student Performance System -----")
        print("1. Add student")
        print("2. View all")
        print("3. Search")
        print("4. Update marks")
        print("5. Delete")
        print("6. Report")
        print("7. Graphs")
        print("8. Exit")
        ch = input("Enter choice: ").strip()

        if ch == "1":
            df = add_student(df)
        elif ch == "2":
            view_students(df)
        elif ch == "3":
            search_student(df)
        elif ch == "4":
            update_marks(df)
        elif ch == "5":
            df = delete_student(df)
        elif ch == "6":
            report(df)
        elif ch == "7":
            graphs(df)
        elif ch == "8":
            print("Thank you")
            break
        else:
            print("Wrong choice")


if __name__ == "__main__":
    main()