import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
import re
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

DB = "students.db"
COURSES = ["CS", "EE", "ME", "CE", "IT"]

# ------------------ DATABASE ------------------ #
def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            roll_number TEXT UNIQUE NOT NULL,
            course TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

def run_query(query, params=()):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute(query, params)
    conn.commit()
    results = c.fetchall()
    conn.close()
    return results

# ------------------ VALIDATION ------------------ #
def validate_name(name):
    return bool(re.fullmatch(r"[A-Za-z ]{1,50}", name))

def validate_roll(roll):
    return bool(re.fullmatch(r"[A-Z]{2,3}\d{4}-\d{3}", roll))

def validate_course(course):
    return course in COURSES

# ------------------ CRUD FUNCTIONS ------------------ #
def add_student_window():
    win = tk.Toplevel(root)
    win.title("Add Student")
    win.resizable(False, False)

    tk.Label(win, text="Name").grid(row=0, column=0, pady=5, padx=5)
    tk.Label(win, text="Roll No").grid(row=1, column=0, pady=5, padx=5)
    tk.Label(win, text="Course").grid(row=2, column=0, pady=5, padx=5)

    name_var = tk.StringVar()
    roll_var = tk.StringVar()
    course_var = tk.StringVar()

    tk.Entry(win, textvariable=name_var, width=30).grid(row=0, column=1, pady=5)
    tk.Entry(win, textvariable=roll_var, width=30).grid(row=1, column=1, pady=5)
    course_dropdown = ttk.Combobox(win, textvariable=course_var, values=COURSES, state="readonly", width=28)
    course_dropdown.grid(row=2, column=1, pady=5)

    def save_student():
        name = name_var.get().strip()
        roll = roll_var.get().strip()
        course = course_var.get().strip()

        if not (name and roll and course):
            messagebox.showwarning("Validation", "All fields are required.")
            return
        if not validate_name(name):
            messagebox.showwarning("Validation", "Name must contain only letters and spaces (max 50).")
            return
        if not validate_roll(roll):
            messagebox.showwarning("Validation", "Roll number format invalid (e.g., CS2025-001).")
            return
        if not validate_course(course):
            messagebox.showwarning("Validation", "Please select a valid course.")
            return
        try:
            run_query("INSERT INTO students (name, roll_number, course) VALUES (?, ?, ?)", (name, roll, course))
            messagebox.showinfo("Success", "Student added successfully.")
            win.destroy()
            show_students()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Roll number must be unique.")

    tk.Button(win, text="Save", command=save_student, width=15).grid(row=3, column=0, columnspan=2, pady=10)

def edit_student_window():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Select", "Select a student to edit.")
        return
    item = tree.item(selected)
    sid, name, roll, course = item['values']

    win = tk.Toplevel(root)
    win.title("Edit Student")
    win.resizable(False, False)

    tk.Label(win, text="Name").grid(row=0, column=0, pady=5, padx=5)
    tk.Label(win, text="Roll No").grid(row=1, column=0, pady=5, padx=5)
    tk.Label(win, text="Course").grid(row=2, column=0, pady=5, padx=5)

    name_var = tk.StringVar(value=name)
    roll_var = tk.StringVar(value=roll)
    course_var = tk.StringVar(value=course)

    tk.Entry(win, textvariable=name_var, width=30).grid(row=0, column=1, pady=5)
    tk.Entry(win, textvariable=roll_var, width=30).grid(row=1, column=1, pady=5)
    course_dropdown = ttk.Combobox(win, textvariable=course_var, values=COURSES, state="readonly", width=28)
    course_dropdown.grid(row=2, column=1, pady=5)

    def save_edit():
        new_name = name_var.get().strip()
        new_roll = roll_var.get().strip()
        new_course = course_var.get().strip()

        if not (new_name and new_roll and new_course):
            messagebox.showwarning("Validation", "All fields are required.")
            return
        if not validate_name(new_name):
            messagebox.showwarning("Validation", "Name must contain only letters and spaces (max 50).")
            return
        if not validate_roll(new_roll):
            messagebox.showwarning("Validation", "Roll number format invalid (e.g., CS2025-001).")
            return
        if not validate_course(new_course):
            messagebox.showwarning("Validation", "Please select a valid course.")
            return
        try:
            run_query("UPDATE students SET name=?, roll_number=?, course=? WHERE id=?", (new_name, new_roll, new_course, sid))
            messagebox.showinfo("Updated", "Student updated successfully.")
            win.destroy()
            show_students()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Roll number must be unique.")

    tk.Button(win, text="Save", command=save_edit, width=15).grid(row=3, column=0, columnspan=2, pady=10)

def delete_student():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Select", "Select a student to delete.")
        return
    item = tree.item(selected)
    sid = item['values'][0]
    if messagebox.askyesno("Confirm", "Delete selected student?"):
        run_query("DELETE FROM students WHERE id=?", (sid,))
        show_students()

# ------------------ DISPLAY ------------------ #
def show_students(search=None):
    for row in tree.get_children():
        tree.delete(row)
    if search:
        q = f"%{search}%"
        rows = run_query("SELECT id, name, roll_number, course FROM students WHERE name LIKE ? OR roll_number LIKE ?", (q, q))
    else:
        rows = run_query("SELECT id, name, roll_number, course FROM students")
    for i, r in enumerate(rows):
        tag = 'evenrow' if i % 2 == 0 else 'oddrow'
        tree.insert("", "end", values=r, tags=(tag,))
    status_var.set(f"Total Students: {len(rows)}")

def search_students():
    term = entry_search.get().strip()
    if term:
        show_students(term)
    else:
        show_students()

# ------------------ CSV ------------------ #
def export_csv():
    file = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files","*.csv")])
    if file:
        rows = run_query("SELECT name, roll_number, course FROM students")
        with open(file, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Name", "Roll No", "Course"])
            writer.writerows(rows)
        messagebox.showinfo("Exported", "Data exported successfully.")

def import_csv():
    file = filedialog.askopenfilename(filetypes=[("CSV files","*.csv")])
    if file:
        with open(file, newline="") as f:
            reader = csv.DictReader(f)
            count = 0
            for row in reader:
                try:
                    run_query("INSERT INTO students (name, roll_number, course) VALUES (?, ?, ?)", (row["Name"], row["Roll No"], row["Course"]))
                    count += 1
                except:
                    continue
        messagebox.showinfo("Imported", f"{count} records imported successfully.")
        show_students()

# ------------------ PRINT / REPORT ------------------ #
def print_report():
    file = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF files","*.pdf")])
    if file:
        rows = run_query("SELECT name, roll_number, course FROM students")
        c = canvas.Canvas(file, pagesize=letter)
        width, height = letter
        c.setFont("Helvetica-Bold", 16)
        c.drawString(200, height-50, "Student Report")
        c.setFont("Helvetica", 12)
        y = height - 80
        c.drawString(50, y, "Name")
        c.drawString(250, y, "Roll No")
        c.drawString(400, y, "Course")
        y -= 20
        c.line(50, y, 550, y)
        y -= 20
        for r in rows:
            c.drawString(50, y, r[0])
            c.drawString(250, y, r[1])
            c.drawString(400, y, r[2])
            y -= 20
            if y < 50:
                c.showPage()
                y = height - 50
        c.save()
        messagebox.showinfo("Report", f"Report saved as {file}")

# ------------------ GUI ------------------ #
init_db()
root = tk.Tk()
root.title("Student Record Management System")
root.geometry("800x550")

# Style Treeview
style = ttk.Style()
style.theme_use("clam")
style.configure("Treeview.Heading", font=("Helvetica", 10, "bold"))
style.configure("Treeview", rowheight=25)
style.map('Treeview', background=[('selected', '#347083')])

# Search Frame
search_frame = tk.Frame(root)
search_frame.pack(pady=10)
entry_search = tk.Entry(search_frame, width=40)
entry_search.pack(side="left", padx=(0,5))
tk.Button(search_frame, text="Search", width=12, command=search_students).pack(side="left")
tk.Button(search_frame, text="Clear", width=12, command=lambda: (entry_search.delete(0, tk.END), show_students())).pack(side="left", padx=5)

# Buttons Frame
btn_frame = tk.Frame(root)
btn_frame.pack(pady=10)
tk.Button(btn_frame, text="Add Student", width=15, command=add_student_window).grid(row=0, column=0, padx=5)
tk.Button(btn_frame, text="Edit Selected", width=15, command=edit_student_window).grid(row=0, column=1, padx=5)
tk.Button(btn_frame, text="Delete Selected", width=15, command=delete_student).grid(row=0, column=2, padx=5)
tk.Button(btn_frame, text="Export CSV", width=15, command=export_csv).grid(row=1, column=0, padx=5, pady=5)
tk.Button(btn_frame, text="Import CSV", width=15, command=import_csv).grid(row=1, column=1, padx=5, pady=5)
tk.Button(btn_frame, text="Print Report", width=15, command=print_report).grid(row=1, column=2, padx=5, pady=5)
tk.Button(btn_frame, text="Refresh", width=15, command=show_students).grid(row=2, column=1, pady=5)

# Treeview (Table)
columns = ("ID", "Name", "Roll No", "Course")
tree = ttk.Treeview(root, columns=columns, show="headings")
for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=180)
tree.pack(fill="both", expand=True, padx=10, pady=10)
tree.tag_configure('oddrow', background="lightblue")
tree.tag_configure('evenrow', background="white")
scroll = ttk.Scrollbar(tree, orient="vertical", command=tree.yview)
tree.configure(yscrollcommand=scroll.set)
scroll.pack(side="right", fill="y")

# Status Bar
status_var = tk.StringVar()
status_label = tk.Label(root, textvariable=status_var, relief=tk.SUNKEN, anchor="w")
status_label.pack(fill="x")

show_students()
root.mainloop()
