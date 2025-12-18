import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
from datetime import date

# ---------------- DATABASE ----------------
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="workregistrationsystem"
)

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS employees (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255),
    position VARCHAR(255),
    department VARCHAR(255),
    email VARCHAR(255) UNIQUE
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS work_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    employee_id INT,
    work_date DATE,
    task VARCHAR(255),
    hours INT,
    status VARCHAR(50),
    FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE CASCADE
)
""")
conn.commit()

# ---------------- MAIN WINDOW ----------------
root = tk.Tk()
root.title("Work Registration System")
root.geometry("1000x600")

# ---------------- NOTEBOOK (TABS) ----------------
notebook = ttk.Notebook(root)
notebook.pack(fill="both", expand=True)

tab_employees = tk.Frame(notebook)
tab_work = tk.Frame(notebook)

notebook.add(tab_employees, text="Employees")
notebook.add(tab_work, text="Work Records")

# ================= EMPLOYEES TAB =================
form = tk.Frame(tab_employees)
form.pack(pady=10)

tk.Label(form, text="Employee Name").grid(row=0, column=0, sticky="w")
entry_name = tk.Entry(form, width=30)
entry_name.grid(row=1, column=0, padx=5)

tk.Label(form, text="Position").grid(row=0, column=1, sticky="w")
position_var = tk.StringVar()
ttk.Combobox(form, textvariable=position_var,
             values=["Manager", "Engineer", "Technician", "HR", "Intern"],
             width=27).grid(row=1, column=1, padx=5)

tk.Label(form, text="Department").grid(row=0, column=2, sticky="w")
department_var = tk.StringVar()
ttk.Combobox(form, textvariable=department_var,
             values=["IT", "HR", "Finance", "Sales"],
             width=27).grid(row=1, column=2, padx=5)

tk.Label(form, text="Email").grid(row=0, column=3, sticky="w")
entry_email = tk.Entry(form, width=30)
entry_email.grid(row=1, column=3, padx=5)

# ---------- Employee Functions ----------
def add_employee():
    try:
        cursor.execute(
            "INSERT INTO employees (name, position, department, email) VALUES (%s,%s,%s,%s)",
            (entry_name.get(), position_var.get(), department_var.get(), entry_email.get())
        )
        conn.commit()
        view_employees()
        messagebox.showinfo("Success", "Employee added")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def view_employees():
    tree_emp.delete(*tree_emp.get_children())
    cursor.execute("SELECT * FROM employees")
    for row in cursor.fetchall():
        tree_emp.insert("", "end", values=row)

# ---------- Employee Table ----------
tree_emp = ttk.Treeview(tab_employees,
                        columns=("ID", "Name", "Position", "Department", "Email"),
                        show="headings", height=12)
tree_emp.pack(fill="both", expand=True, pady=10)

for col in ("ID", "Name", "Position", "Department", "Email"):
    tree_emp.heading(col, text=col)
    tree_emp.column(col, width=150)

ttk.Button(tab_employees, text="Add Employee", command=add_employee).pack(pady=5)

# ================= WORK RECORDS TAB =================
work_form = tk.Frame(tab_work)
work_form.pack(pady=10)

tk.Label(work_form, text="Employee ID").grid(row=0, column=0)
entry_emp_id = tk.Entry(work_form, width=20)
entry_emp_id.grid(row=1, column=0, padx=5)

tk.Label(work_form, text="Task").grid(row=0, column=1)
entry_task = tk.Entry(work_form, width=30)
entry_task.grid(row=1, column=1, padx=5)

tk.Label(work_form, text="Hours").grid(row=0, column=2)
entry_hours = tk.Entry(work_form, width=10)
entry_hours.grid(row=1, column=2, padx=5)

tk.Label(work_form, text="Status").grid(row=0, column=3)
status_var = tk.StringVar(value="Completed")
ttk.Combobox(work_form, textvariable=status_var,
             values=["Completed", "Pending"],
             width=15).grid(row=1, column=3, padx=5)

# ---------- Work Functions ----------
def add_work():
    cursor.execute("""
        INSERT INTO work_records (employee_id, work_date, task, hours, status)
        VALUES (%s,%s,%s,%s,%s)
    """, (
        entry_emp_id.get(),
        date.today(),
        entry_task.get(),
        entry_hours.get(),
        status_var.get()
    ))
    conn.commit()
    view_work()
    messagebox.showinfo("Success", "Work record added")

def view_work():
    tree_work.delete(*tree_work.get_children())
    cursor.execute("""
        SELECT w.id, e.name, w.work_date, w.task, w.hours, w.status
        FROM work_records w
        JOIN employees e ON w.employee_id = e.id
    """)
    for row in cursor.fetchall():
        tree_work.insert("", "end", values=row)

# ---------- Work Table ----------
tree_work = ttk.Treeview(tab_work,
                         columns=("ID", "Employee", "Date", "Task", "Hours", "Status"),
                         show="headings", height=12)
tree_work.pack(fill="both", expand=True, pady=10)

for col in ("ID", "Employee", "Date", "Task", "Hours", "Status"):
    tree_work.heading(col, text=col)
    tree_work.column(col, width=150)

ttk.Button(tab_work, text="Add Work Record", command=add_work).pack(pady=5)

# ---------------- INIT ----------------
view_employees()
view_work()

root.mainloop()
