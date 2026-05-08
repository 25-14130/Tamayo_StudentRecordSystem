import tkinter as tk
from tkinter import font
from tkinter import ttk
from tkinter import messagebox
import json
import re

def format_id_entry(entry):
    if entry.get() == "Enter ID:":
        return

    value = entry.get().replace("-", "")
    value = ''.join(filter(str.isdigit, value))
    value = value[:7]

    if len(value) > 2:
        formatted = value[:2] + "-" + value[2:]
    else:
        formatted = value

    entry.delete(0, tk.END)
    entry.insert(0, formatted)

def format_grade_entry(entry):
    value = entry.get()

    new_value = ""
    dot_used = False

    for char in value:
        if char.isdigit():
            new_value += char
        elif char == "." and not dot_used:
            new_value += char
            dot_used = True

    new_value = new_value[:6]

    try:
        if float(new_value) > 5:
            return
    except:
        pass

    entry.delete(0, tk.END)
    entry.insert(0, new_value)

def validate_grade_range(grade_value):
    try:
        value = float(grade_value)
        return 1.00 <= value <= 5.00
    except:
        return False

# ===== LOAD DATA (PERMANENT STORAGE) =====
try:
    with open("students.json", "r") as file:
        students_data = json.load(file)
except:
    students_data = []

# Create main window
root = tk.Tk()
root.title("Student Record")
root.geometry("400x600")
root.configure(bg="#f5f5f5")

# Custom fonts
title_font = font.Font(family="Times New Roman", size=24, weight="bold")
button_font = font.Font(size=10, weight="bold")

# Title
title = tk.Label(root, text="Student Record", font=title_font, bg="#f5f5f5")
title.pack(pady=40)

# Button style
btn_style = {
    "width": 30,
    "height": 2,
    "bg": "#000000",
    "fg": "white",
    "bd": 0,
    "font": button_font,
    "activebackground": "#7e7e7e",
    "activeforeground": "white"
}

def add_placeholder(entry, text):
    entry.insert(0, text)
    entry.config(fg="gray")

    def on_focus_in(event):
        if entry.get() == text:
            entry.delete(0, tk.END)
            entry.config(fg="black")

    def on_focus_out(event):
        if entry.get() == "":
            entry.insert(0, text)
            entry.config(fg="gray")

    entry.bind("<FocusIn>", on_focus_in)
    entry.bind("<FocusOut>", on_focus_out)

# ===== ADD STUDENT =====
def add_student():
    add_win = tk.Toplevel(root)
    add_win.title("Add Student")
    add_win.geometry("400x600")
    add_win.configure(bg="#f5f5f5")

    tk.Label(add_win, text="ADD STUDENT", font=("Times New Roman", 22, "bold"), bg="#f5f5f5").pack(pady=15)

    # ===== NAME =====
    tk.Label(add_win, text="NAME:", bg="#f5f5f5").pack(anchor="w", padx=40)
    name_entry = tk.Entry(add_win, width=35)
    name_entry.pack(pady=5)
    add_placeholder(name_entry, "Enter Name")

    # ===== ID =====
    tk.Label(add_win, text="ID:", bg="#f5f5f5").pack(anchor="w", padx=40)
    id_entry = tk.Entry(add_win, width=35)
    id_entry.pack(pady=5)
    add_placeholder(id_entry, "Enter ID")

    id_entry.bind("<KeyRelease>", lambda e: format_id_entry(id_entry))

    # ===== PROGRAM =====
    tk.Label(add_win, text="PROGRAM:", bg="#f5f5f5").pack(anchor="w", padx=40)
    prog_entry = tk.Entry(add_win, width=35)
    prog_entry.pack(pady=5)
    add_placeholder(prog_entry, "Enter Program")

    # ===== TABLE LABEL =====
    tk.Label(add_win, text="ADD GRADES PER SUBJECT", font=("Times New Roman", 12, "bold"), bg="#f5f5f5").pack(pady=8)

    columns = ("Subject", "Grades")

    # ===== TABLE =====
    frame = tk.Frame(add_win)
    frame.pack(fill="both", expand=True, padx=10)

    table = ttk.Treeview(frame, columns=columns, show="headings", height=6)
    scrollbar = tk.Scrollbar(frame, orient="vertical", command=table.yview)

    table.configure(yscrollcommand=scrollbar.set)

    table.heading("Subject", text="SUBJECT")
    table.heading("Grades", text="GRADES")

    table.column("Subject", width=200)
    table.column("Grades", width=100)

    table.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # ===== SUBJECT & GRADE INPUT =====
    tk.Label(add_win, text="SUBJECT:", bg="#f5f5f5").pack(anchor="w", padx=40)
    subject_entry = tk.Entry(add_win, width=25)
    subject_entry.pack(pady=(2, 5))
    add_placeholder(subject_entry, "Enter Subject")

    tk.Label(add_win, text="GRADE:", bg="#f5f5f5").pack(anchor="w", padx=40)
    grade_entry = tk.Entry(add_win, width=10)
    grade_entry.pack(pady=(2, 5))
    add_placeholder(grade_entry, "Enter Grade")

    grade_entry.bind("<KeyRelease>", lambda e: format_grade_entry(grade_entry))

    # ===== ADD TABLE FUNCTION =====
    def add_table():
        subject = subject_entry.get()
        grade = grade_entry.get()

        if not subject or not grade:
            messagebox.showerror("Missing Input", "Enter subject and grade")
            return

        if not grade.replace(".", "").isdigit():
            messagebox.showerror("Invalid Grade", "Numbers only")
            return

        if not validate_grade_range(grade):
            messagebox.showerror("Invalid Grade", "Grade must be 1.00 - 5.00")
            return

        table.insert("", "end", values=(subject, f"{float(grade):.2f}"))

        subject_entry.delete(0, tk.END)
        grade_entry.delete(0, tk.END)

    tk.Button(add_win, text="ADD TABLE", width=15, bg="#d9d9d9", command=add_table).pack(pady=8)

    # ===== SAVE FUNCTION =====
    def save_student():
        name = name_entry.get()
        student_id = id_entry.get()
        program = prog_entry.get()

        pattern = r'^\d{2}-\d{5}$'
        if not re.match(pattern, student_id):
            messagebox.showerror("Invalid ID", "Format must be 25-14130")
            return

        grades = []
        subjects = []

        for row in table.get_children():
            subject, grade = table.item(row)["values"]
            subjects.append(subject)
            grades.append(float(grade))

        if not (name and student_id and program and grades):
            messagebox.showerror("Missing Data", "Complete all fields")
            return

        students_data.append({
            "id": student_id,
            "name": name,
            "program": program,
            "subjects": subjects,
            "grades": grades
        })

        with open("students.json", "w") as file:
            json.dump(students_data, file, indent=4)

        messagebox.showinfo("Success", "Student Saved")
        add_win.destroy()

    # ===== SAVE / BACK BUTTONS (FIXED LAYOUT) =====
    btn_frame = tk.Frame(add_win, bg="#f5f5f5")
    btn_frame.pack(pady=15)

    tk.Button(
        btn_frame,
        text="SAVE",
        width=12,
        height=2,
        bg="#7e7e7e",
        fg="white",
        command=save_student
    ).pack(side="left", padx=20)

    tk.Button(
        btn_frame,
        text="BACK",
        width=12,
        height=2,
        bg="#7e7e7e",
        fg="white",
        command=add_win.destroy
    ).pack(side="right", padx=20)

# ===== COMPUTE AVERAGE =====
def compute_average():
    comp_win = tk.Toplevel(root)
    comp_win.title("Compute Average")
    comp_win.geometry("400x600")
    comp_win.configure(bg="#f5f5f5")

    tk.Label(comp_win, text="COMPUTE AVERAGE", font=("Times New Roman", 18, "bold"), bg="#f5f5f5").pack(pady=10)

    columns = ("ID", "Name", "Program", "Average")

    # ===== TABLE 1 WITH SCROLL =====
    frame1 = tk.Frame(comp_win)
    frame1.pack(fill="both", expand=True)

    table1 = ttk.Treeview(frame1, columns=columns, show="headings", height=6, selectmode="extended")
    scroll1 = tk.Scrollbar(frame1, orient="vertical", command=table1.yview)

    table1.configure(yscroll=scroll1.set)

    for col in columns:
        table1.heading(col, text=col)
        table1.column(col, width=90)

    table1.pack(side="left", fill="both", expand=True)
    scroll1.pack(side="right", fill="y")

    for student in students_data:
        table1.insert("", "end", values=(student["id"], student["name"], student["program"], "---"))

    # ===== BOTTOM =====
    tk.Frame(comp_win, height=2, bg="black").pack(fill="x", padx=20, pady=5)

    tk.Label(comp_win, text="COMPUTED AVERAGE", font=("Times New Roman", 14, "bold"), bg="#f5f5f5").pack(pady=5)

    # ===== TABLE 2 WITH SCROLL =====
    frame2 = tk.Frame(comp_win)
    frame2.pack(fill="both", expand=True)

    table2 = ttk.Treeview(frame2, columns=columns, show="headings", height=3)
    scroll2 = tk.Scrollbar(frame2, orient="vertical", command=table2.yview)

    table2.configure(yscroll=scroll2.set)

    for col in columns:
        table2.heading(col, text=col)
        table2.column(col, width=90)

    table2.pack(side="left", fill="both", expand=True)
    scroll2.pack(side="right", fill="y")

    def compute_selected():
        selected_items = table1.selection()

        if not selected_items:
            messagebox.showwarning("No Selection", "Select at least one student")
            return

        table2.delete(*table2.get_children())

        for item in selected_items:
            values = table1.item(item, "values")
            selected_id = values[0]

            for student in students_data:
                if student["id"] == selected_id:
                    grades = student["grades"]

                    if not grades:
                        continue

                    avg = sum(grades) / len(grades)

                    table2.insert("", "end", values=(
                        student["id"],
                        student["name"],
                        student["program"],
                        f"{avg:.2f}"
                    ))
                    break

    tk.Button(comp_win, text="COMPUTE SELECTED", width=20, height=2, bg="#7e7e7e", fg="white", command=compute_selected).pack(pady=10)

    tk.Button(comp_win, text="HOME", width=10, height=2, bg="#7e7e7e", fg="white", command=comp_win.destroy).pack(pady=10)

# ===== DISPLAY REMARKS =====
def display_remarks():
    remarks_win = tk.Toplevel(root)
    remarks_win.title("Display Remarks")
    remarks_win.geometry("700x500")
    remarks_win.configure(bg="#f5f5f5")

    # ===== TITLE =====
    tk.Label(
        remarks_win,
        text="DISPLAY REMARKS (PASS/FAIL)",
        font=("Times New Roman", 18, "bold"),
        bg="#f5f5f5"
    ).pack(pady=10)

    # ===== SEARCH BAR =====
    search_frame = tk.Frame(remarks_win, bg="#f5f5f5")
    search_frame.pack(pady=10)

    tk.Label(search_frame, text="ENTER ID:", bg="#f5f5f5").pack(side="left")

    id_entry = tk.Entry(search_frame, width=20)
    id_entry.pack(side="left", padx=10)

    id_entry.bind("<KeyRelease>", lambda e: format_id_entry(id_entry))

    # ===== TABLE =====
    columns = ("ID", "NAME", "PROGRAM", "AVERAGE", "REMARKS")

    table = ttk.Treeview(remarks_win, columns=columns, show="headings", height=5)

    table.tag_configure("pass", background="#c8f7c5")  # green
    table.tag_configure("fail", background="#f7c5c5")  # red
    table.tag_configure("notfound", background="#ffb3b3")

    for col in columns:
        table.heading(col, text=col)
        table.column(col, width=120)

    table.pack(pady=20)

    # ===== FUNCTION =====
    def find_student():
        student_id = id_entry.get().strip()

        table.delete(*table.get_children())

        for student in students_data:
            if str(student["id"]) == student_id:

                grades = student.get("grades", [])
                if not grades:
                    return

                avg = sum(grades) / len(grades)

                # AUTO DETECT SYSTEM
                if avg <= 5:
                    remark = "PASS" if avg <= 3.0 else "FAIL"
                else:
                    remark = "PASS" if avg >= 75 else "FAIL"

                tag = "pass" if remark == "PASS" else "fail"

                table.insert("", "end", values=(
                    student["id"],
                    student["name"],
                    student["program"],
                    f"{avg:.2f}",
                    remark
                ), tags=(tag,))

                return

        table.insert("", "end", values=(
            "NOT FOUND", "", "", "", ""
        ), tags=("notfound",))

    # ===== BUTTON =====
    tk.Button(
        remarks_win,
        text="SEARCH",
        width=15,
        bg="#7e7e7e",
        fg="white",
        command=find_student
    ).pack(pady=10)

    # ENTER KEY
    id_entry.bind("<Return>", lambda e: find_student())

    tk.Button(
        remarks_win,
        text="HOME",
        width=10,
        bg="#7e7e7e",
        fg="white",
        command=remarks_win.destroy
    ).pack(pady=10)

# ===== SEARCH & UPDATE STUDENT =====
def search_update():
    update_win = tk.Toplevel(root)
    update_win.title("Search & Update Student")
    update_win.geometry("400x600")
    update_win.configure(bg="#f5f5f5")

    # ===== TITLE =====
    tk.Label(
        update_win,
        text="SEARCH & UPDATE STUDENT",
        font=("Times New Roman", 18, "bold"),
        bg="#f5f5f5"
    ).pack(pady=10)

    # ===== SEARCH FRAME =====
    search_frame = tk.Frame(update_win, bg="#f5f5f5")
    search_frame.pack(pady=5, padx=20, fill="x")

    id_entry = tk.Entry(search_frame, font=("Arial", 14))
    id_entry.pack(side="left", fill="x", expand=True)

    id_entry.bind("<KeyRelease>", lambda e: format_id_entry(id_entry))
    add_placeholder(id_entry, "Enter ID")

    tk.Button(
        search_frame,
        text="🔍",
        font=("Arial", 12),
        command=lambda: search_student()
    ).pack(side="right")

    # ===== INFO BOX =====
    info_frame = tk.Frame(update_win, bg="#f5f5f5", bd=1, relief="solid")
    info_frame.pack(pady=5, padx=20, fill="x")

    info_label = tk.Label(
        info_frame,
        text="NAME: ---\nPROGRAM: ---",
        font=("Times New Roman", 12),
        bg="#f5f5f5",
        justify="left",
        anchor="w"
    )
    info_label.pack(anchor="w", padx=10, pady=10)

    # ===== TABLE FRAME =====
    table_frame = tk.Frame(update_win, bg="#f5f5f5")
    table_frame.pack(pady=5, padx=20, fill="both")

    columns = ("SUBJECT", "GRADE")

    table = ttk.Treeview(table_frame, columns=columns, show="headings", height=8)
    scroll = tk.Scrollbar(table_frame, orient="vertical", command=table.yview)
    table.configure(yscrollcommand=scroll.set)

    for col in columns:
        table.heading(col, text=col)

    table.column("SUBJECT", width=200)
    table.column("GRADE", width=100)

    table.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")

    # ===== CURRENT STUDENT =====
    current_student = {"data": None}

    # ===== INPUT FRAME =====
    add_frame = tk.Frame(update_win, bg="#f5f5f5")
    add_frame.pack(pady=5)

    tk.Label(add_frame, text="SUBJECT:", bg="#f5f5f5").grid(row=0, column=0)
    new_subject_entry = tk.Entry(add_frame, width=20)
    new_subject_entry.grid(row=0, column=1, padx=5)
    add_placeholder(new_subject_entry, "Enter Subject")

    tk.Label(add_frame, text="GRADE:", bg="#f5f5f5").grid(row=1, column=0)
    new_grade_entry = tk.Entry(add_frame, width=10)
    new_grade_entry.grid(row=1, column=1, padx=5)
    add_placeholder(new_grade_entry, "Enter Grade")

    new_grade_entry.bind("<KeyRelease>", lambda e: format_grade_entry(new_grade_entry))

    # ===== FUNCTIONS =====
    def add_subject_grade():
        student = current_student["data"]

        if not student:
            messagebox.showerror("Error", "Search a student first")
            return

        subject = new_subject_entry.get()
        grade = new_grade_entry.get()

        if not subject or not grade:
            messagebox.showerror("Error", "Fill all fields")
            return

        if not grade.replace(".", "").isdigit():
            messagebox.showerror("Invalid Grade", "Numbers only")
            return

        grade_float = float(grade)

        if grade_float < 1.00 or grade_float > 5.00:
            messagebox.showerror("Invalid Grade", "Grade must be 1.00–5.00")
            return

        table.insert("", "end", values=(subject, f"{grade_float:.2f}"))

        student["subjects"].append(subject)
        student["grades"].append(grade_float)

        new_subject_entry.delete(0, tk.END)
        new_grade_entry.delete(0, tk.END)

    def search_student():
        student_id = id_entry.get().strip()
        table.delete(*table.get_children())

        for student in students_data:
            if str(student["id"]) == student_id:
                current_student["data"] = student

                info_label.config(
                    text=f"NAME: {student['name']}\nPROGRAM: {student['program']}"
                )

                for sub, grade in zip(student["subjects"], student["grades"]):
                    table.insert("", "end", values=(sub, grade))
                return

        info_label.config(text="NAME: NOT FOUND\nPROGRAM: ---")

    def edit_grade(event):
        selected = table.focus()
        if not selected:
            return

        values = table.item(selected, "values")

        edit_win = tk.Toplevel(update_win)
        edit_win.title("Edit Grade")
        edit_win.geometry("300x150")

        tk.Label(edit_win, text=f"Update {values[0]}").pack(pady=10)

        grade_entry = tk.Entry(edit_win)
        grade_entry.insert(0, values[1])
        grade_entry.pack()

        def save_edit():
            new_grade = grade_entry.get()

            if not new_grade.replace(".", "").isdigit():
                return

            table.item(selected, values=(values[0], f"{float(new_grade):.2f}"))
            edit_win.destroy()

        tk.Button(edit_win, text="SAVE", command=save_edit).pack(pady=10)

    table.bind("<Double-1>", edit_grade)

        # ===== SAVE UPDATE FUNCTION =====
    def save_updates():

        student = current_student["data"]

        if not student:
            messagebox.showerror("Error", "Search a student first")
            return

        updated_subjects = []
        updated_grades = []

        for row in table.get_children():
            subject, grade = table.item(row)["values"]

            updated_subjects.append(subject)
            updated_grades.append(float(grade))

        student["subjects"] = updated_subjects
        student["grades"] = updated_grades

        with open("students.json", "w") as file:
            json.dump(students_data, file, indent=4)

        messagebox.showinfo("Success", "Updated Successfully")

    # ===== BUTTONS =====
    btn_frame = tk.Frame(update_win, bg="#f5f5f5")
    btn_frame.pack(side="bottom", fill="x", pady=20)

    # 3 columns para may left, center, right control
    btn_frame.columnconfigure(0, weight=1)
    btn_frame.columnconfigure(1, weight=1)
    btn_frame.columnconfigure(2, weight=1)

    # ===== ADD SUBJECT =====
    tk.Button(
        btn_frame,
        text="ADD SUBJECT",
        width=15,
        height=2,
        bg="#7e7e7e",
        fg="white",
        command=add_subject_grade
    ).grid(row=0, column=1, pady=5)

    # ===== UPDATE =====
    tk.Button(
        btn_frame,
        text="UPDATE",
        width=12,
        height=2,
        bg="#7e7e7e",
        fg="white",
        command=save_updates
    ).grid(row=1, column=0, pady=5)

    # ===== BACK =====
    tk.Button(
        btn_frame,
        text="BACK",
        width=12,
        height=2,
        bg="#7e7e7e",
        fg="white",
        command=update_win.destroy
    ).grid(row=1, column=2, pady=5)

# ===== DELETE STUDENT =====
def delete_student():
    del_win = tk.Toplevel(root)
    del_win.title("Delete Student")
    del_win.geometry("400x600")
    del_win.configure(bg="#f5f5f5")

    # ===== TITLE =====
    tk.Label(
        del_win,
        text="DELETE STUDENT",
        font=("Times New Roman", 22, "bold"),
        bg="#f5f5f5"
    ).pack(pady=20)

    # ===== SEARCH BAR =====
    search_frame = tk.Frame(del_win, bg="#f5f5f5")
    search_frame.pack(pady=10, padx=20, fill="x")

    id_entry = tk.Entry(search_frame, font=("Arial", 14))
    add_placeholder(id_entry, "Enter ID")
    id_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))

    id_entry.bind("<KeyRelease>", lambda e: format_id_entry(id_entry))

    tk.Button(
        search_frame,
        text="🔍",
        font=("Arial", 14),
        command=lambda: search_student()
    ).pack(side="right")

    # ===== STUDENT INFO BOX =====
    info_label = tk.Label(
        del_win,
        text="NAME: ---\nPROGRAM: ---",
        font=("Times New Roman", 12),
        bg="#f5f5f5",
        justify="left",
        bd=1,
        relief="solid",
        padx=10,
        pady=10,
        width=35,
        anchor="w"
    )
    info_label.pack(pady=15, padx=20)

    selected_student = {"data": None}

    # ===== SEARCH FUNCTION =====
    def search_student():
        student_id = id_entry.get().strip()

        for student in students_data:
            if str(student["id"]) == student_id:
                selected_student["data"] = student
                info_label.config(
                    text=f"NAME: {student['name']}\nPROGRAM: {student['program']}"
                )
                return

        selected_student["data"] = None
        info_label.config(text="NAME: NOT FOUND\nPROGRAM: ---")

    # ===== DELETE FUNCTION =====
    def delete_data():
        if not selected_student["data"]:
            print("No student selected")
            return

        students_data.remove(selected_student["data"])

        with open("students.json", "w") as file:
            json.dump(students_data, file, indent=4)

        info_label.config(text="✓ Student deleted")
        selected_student["data"] = None

    # ===== DELETE BUTTON =====
    tk.Button(
        del_win,
        text="DELETE",
        width=15,
        height=2,
        bg="#7e7e7e",
        fg="white",
        command=delete_data
    ).pack(pady=10)

    # ENTER KEY SEARCH
    id_entry.bind("<Return>", lambda e: search_student())

    # ===== HOME BUTTON =====
    tk.Button(
        del_win,
        text="HOME",
        width=10,
        height=2,
        bg="#7e7e7e",
        fg="white",
        command=del_win.destroy
    ).pack(pady=20)

# Buttons
tk.Button(root, text="ADD STUDENT", command=add_student, **btn_style).pack(pady=10)
tk.Button(root, text="COMPUTE AVERAGE", command=compute_average, **btn_style).pack(pady=10)
tk.Button(root, text="DISPLAY REMARKS (PASS/FAIL)", command=display_remarks, **btn_style).pack(pady=10)
tk.Button(root, text="SEARCH & UPDATE STUDENT", command=search_update, **btn_style).pack(pady=10)
tk.Button(root, text="DELETE STUDENT", command=delete_student, **btn_style).pack(pady=10)

root.mainloop()