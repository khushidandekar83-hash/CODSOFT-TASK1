import tkinter as tk
from tkinter import messagebox
import sqlite3
from pathlib import Path

# Keep the database beside this Python file.
DB_PATH = Path(__file__).with_name("listOfTasks.db")

connection = sqlite3.connect(DB_PATH)
cursor = connection.cursor()

# Create the table for new installations.
cursor.execute("""
    CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL
    )
""")

# Upgrade an older database created by the first version of this task.
columns = [row[1] for row in cursor.execute("PRAGMA table_info(tasks)")]
if "id" not in columns:
    cursor.execute("ALTER TABLE tasks ADD COLUMN id INTEGER")
    cursor.execute("UPDATE tasks SET id = rowid WHERE id IS NULL")
connection.commit()

def load_tasks():
    task_list.delete(0, tk.END)
    task_ids.clear()
    for task_id, title in cursor.execute(
        "SELECT id, title FROM tasks ORDER BY id"
    ).fetchall():
        task_ids.append(task_id)
        task_list.insert(tk.END, title)

def add_task():
    title = task_entry.get().strip()
    if not title:
        messagebox.showinfo("Empty task", "Please enter a task title.")
        return

    cursor.execute("INSERT INTO tasks (title) VALUES (?)", (title,))
    connection.commit()
    task_entry.delete(0, tk.END)
    load_tasks()
    task_entry.focus()

def remove_task():
    selection = task_list.curselection()
    if not selection:
        messagebox.showinfo("No selection", "Please select a task to remove.")
        return

    task_id = task_ids[selection[0]]
    cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    connection.commit()
    load_tasks()

def delete_all_tasks():
    if not cursor.execute("SELECT 1 FROM tasks LIMIT 1").fetchone():
        messagebox.showinfo("Empty list", "There are no tasks to delete.")
        return

    if messagebox.askyesno("Delete all", "Are you sure you want to delete all tasks?"):
        cursor.execute("DELETE FROM tasks")
        connection.commit()
        load_tasks()

def close_app():
    connection.commit()
    cursor.close()
    connection.close()
    window.destroy()

window = tk.Tk()
window.title("CodSoft Task 1 - To-Do List")
window.geometry("665x420")
window.resizable(False, False)
window.configure(bg="#B5E5CF")

task_ids = []

frame = tk.Frame(window, bg="#8EE5EE", padx=18, pady=18)
frame.pack(fill="both", expand=True, padx=12, pady=12)

heading = tk.Label(
    frame,
    text="TO-DO LIST\nEnter the task title:",
    font=("Arial", 14, "bold"),
    bg="#8EE5EE",
    fg="#176B55"
)
heading.grid(row=0, column=0, sticky="w", pady=(0, 14))

task_entry = tk.Entry(frame, font=("Arial", 14), width=35)
task_entry.grid(row=0, column=1, columnspan=2, sticky="ew", padx=(10, 0), pady=(0, 14))

add_button = tk.Button(frame, text="Add", width=14, bg="#D4AC0D", font=("Arial", 12, "bold"), command=add_task)
add_button.grid(row=1, column=0, padx=5, pady=5)

remove_button = tk.Button(frame, text="Remove Selected", width=17, bg="#D4AC0D", font=("Arial", 12, "bold"), command=remove_task)
remove_button.grid(row=1, column=1, padx=5, pady=5)

delete_all_button = tk.Button(frame, text="Delete All", width=14, bg="#D4AC0D", font=("Arial", 12, "bold"), command=delete_all_tasks)
delete_all_button.grid(row=1, column=2, padx=5, pady=5)

task_list = tk.Listbox(
    frame,
    width=70,
    height=11,
    font=("Arial", 12),
    selectmode=tk.SINGLE,
    bg="white",
    fg="black",
    selectbackground="#FF8C00",
    selectforeground="black"
)
task_list.grid(row=2, column=0, columnspan=3, sticky="nsew", pady=12)

close_button = tk.Button(frame, text="Exit / Close", width=52, bg="#D4AC0D", font=("Arial", 12, "bold"), command=close_app)
close_button.grid(row=3, column=0, columnspan=3, pady=(5, 0))

frame.columnconfigure(1, weight=1)
window.protocol("WM_DELETE_WINDOW", close_app)

load_tasks()
task_entry.focus()
window.mainloop()
