# main.py
import sqlite3
import tkinter as tk
from tkinter import messagebox, simpledialog

DB = "students.db"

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

def add_student():
    name = entry_name.get().strip()
    roll = entry_roll.get().strip()
    course = entry_course.get().strip()
    if not (name and roll and course):
        messagebox.showwarning("Validation", "All fields are required.")
        return
    try:
        run_query("INSERT INTO students (name, roll_number, course) VALUES (?, ?, ?)", (name, roll, course))
        messagebox.showinfo("Success", "Student added.")
        clear_entries()
        show_students()
    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "Roll number must be unique.")

def show_students(rows=None):
    listbox.delete(0, tk.END)
    if rows is None:
        rows = run_query("SELECT id, name, roll_number, course FROM students ORDER BY id")
    for r in rows:
        listbox.insert(tk.END, f"{r[0]} | {r[1]} | {r[2]} | {r[3]}")

def clear_entries():
    entry_name.delete(0, tk.END)
    entry_roll.delete(0, tk.END)
    entry_course.delete(0, tk.END)

def delete_selected():
    sel = listbox.curselection()
    if not sel:
        messagebox.showwarning("Select", "Select a student to delete.")
        return
    item = listbox.get(sel[0])
    sid = item.split("|")[0].strip()
    if messagebox.askyesno("Confirm", "Delete selected student?"):
        run_query("DELETE FROM students WHERE id = ?", (sid,))
        show_students()

def edit_selected():
    sel = listbox.curselection()
    if not sel:
        messagebox.showwarning("Select", "Select a student to edit.")
        return
    item = listbox.get(sel[0])
    sid, name, roll, course = [x.strip() for x in item.split("|")]
    # Ask for new values (you can make a better form; this is simple)
    new_name = simpledialog.askstring("Edit", "Name:", initialvalue=name)
    if new_name is None: return
    new_roll = simpledialog.askstring("Edit", "Roll Number:", initialvalue=roll)
    if new_roll is None: return
    new_course = simpledialog.askstring("Edit", "Course:", initialvalue=course)
    if new_course is None: return
    try:
        run_query("UPDATE students SET name=?, roll_number=?, course=? WHERE id=?", (new_name.strip(), new_roll.strip(), new_course.strip(), sid))
        messagebox.showinfo("Updated", "Student updated.")
        show_students()
    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "Roll number must be unique.")

def search_students():
    term = entry_search.get().strip()
    if not term:
        show_students()
        return
    q = "%"+term+"%"
    rows = run_query("SELECT id, name, roll_number, course FROM students WHERE name LIKE ? OR roll_number LIKE ? ORDER BY id", (q, q))
    show_students(rows)

# GUI
init_db()
root = tk.Tk()
root.title("Student Record Management")

frame = tk.Frame(root)
frame.pack(padx=10, pady=10)

tk.Label(frame, text="Name").grid(row=0, column=0, sticky="w")
tk.Label(frame, text="Roll No").grid(row=1, column=0, sticky="w")
tk.Label(frame, text="Course").grid(row=2, column=0, sticky="w")

entry_name = tk.Entry(frame, width=30); entry_name.grid(row=0, column=1, pady=2)
entry_roll = tk.Entry(frame, width=30); entry_roll.grid(row=1, column=1, pady=2)
entry_course = tk.Entry(frame, width=30); entry_course.grid(row=2, column=1, pady=2)

btn_frame = tk.Frame(frame)
btn_frame.grid(row=3, column=0, columnspan=2, pady=6)

tk.Button(btn_frame, text="Add Student", command=add_student).grid(row=0, column=0, padx=4)
tk.Button(btn_frame, text="Edit Selected", command=edit_selected).grid(row=0, column=1, padx=4)
tk.Button(btn_frame, text="Delete Selected", command=delete_selected).grid(row=0, column=2, padx=4)
tk.Button(btn_frame, text="Refresh", command=show_students).grid(row=0, column=3, padx=4)

# Search
search_frame = tk.Frame(root)
search_frame.pack(padx=10, pady=(0,10), fill="x")
entry_search = tk.Entry(search_frame, width=40)
entry_search.pack(side="left", padx=(0,6))
tk.Button(search_frame, text="Search", command=search_students).pack(side="left")
tk.Button(search_frame, text="Clear Search", command=lambda: (entry_search.delete(0, tk.END), show_students())).pack(side="left", padx=6)

# Listbox
listbox = tk.Listbox(root, width=80, height=12)
listbox.pack(padx=10, pady=(0,10))

show_students()
root.mainloop()
