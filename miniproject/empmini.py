import sqlite3
import hashlib

# ---------- DB Connection ----------
conn = sqlite3.connect("employee_management.db")
cursor = conn.cursor()

# ---------- Hashing ----------
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# ---------- Tables ----------
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    role TEXT NOT NULL CHECK(role IN ('employee', 'hr'))
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS departments (
    dept_id INTEGER PRIMARY KEY AUTOINCREMENT,
    dept_name TEXT NOT NULL UNIQUE
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS employee_details (
    emp_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER UNIQUE,
    first_name TEXT,
    last_name TEXT,
    phone TEXT UNIQUE,
    email TEXT UNIQUE,
    address TEXT,
    dept_id INTEGER,
    base_salary REAL DEFAULT 0,
    allowance REAL DEFAULT 0,
    deduction REAL DEFAULT 0,
    FOREIGN KEY (dept_id) REFERENCES departments(dept_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id)
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS projects (
    project_id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_name TEXT NOT NULL,
    dept_id INTEGER,
    status TEXT DEFAULT 'Not Started' CHECK(status IN ('Not Started','In Progress','Completed')),
    FOREIGN KEY (dept_id) REFERENCES departments(dept_id)
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS employee_projects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    emp_id INTEGER,
    project_id INTEGER,
    FOREIGN KEY (emp_id) REFERENCES employee_details(emp_id),
    FOREIGN KEY (project_id) REFERENCES projects(project_id)
)
""")
conn.commit()

# ---------- Register ----------
def register():
    username = input("Enter username: ")
    password = hash_password(input("Enter password: "))
    role = input("Enter role (employee/hr): ").lower()

    try:
        cursor.execute("INSERT INTO users (username,password,role) VALUES (?,?,?)", (username,password,role))
        conn.commit()
        user_id = cursor.lastrowid
        print(" Registration successful!")

        if role == "employee":
            print("\n--- Enter Personal Details ---")
            first = input("First name: ")
            last = input("Last name: ")
            phone = input("Phone: ")
            email = input("Email: ")
            address = input("Address: ")
            dept_id = input("Department ID (or leave blank): ") or None

            cursor.execute("""INSERT INTO employee_details 
                (user_id,first_name,last_name,phone,email,address,dept_id) 
                VALUES (?,?,?,?,?,?,?)""",
                (user_id,first,last,phone,email,address,dept_id))
            conn.commit()
            print(" Personal details saved!")

    except sqlite3.IntegrityError:
        print(" Username already exists!")

# ---------- Login ----------
def login():
    username = input("Enter username: ")
    password = hash_password(input("Enter password: "))

    cursor.execute("SELECT user_id, role FROM users WHERE username=? AND password=?", (username,password))
    result = cursor.fetchone()

    if result:
        user_id, role = result
        print(f" Login successful as {role}!")
        if role == "employee":
            employee_menu(user_id)
        elif role == "hr":
            hr_menu()
    else:
        print("Invalid username or password!")

# ---------- HR Menu ----------
def hr_menu():
    while True:
        print("\n--- HR Menu ---")
        print("1. Add Department")
        print("2. View All Departments")          # NEW OPTION
        print("3. Add Employee (Basic Info)")
        print("4. Assign/Update Salary")
        print("5. Add Project")
        print("6. Update Project Status")
        print("7. Assign Project to Employee")
        print("8. View All Employees with Salary")
        print("9. Logout")

        choice = input("Enter choice: ")

        if choice == "1":
            dept_name = input("Enter department name: ")
            cursor.execute("INSERT OR IGNORE INTO departments (dept_name) VALUES (?)", (dept_name,))
            conn.commit()
            print(" Department added!")

        elif choice == "2":    # VIEW ALL DEPARTMENTS
            cursor.execute("SELECT dept_id, dept_name FROM departments")
            depts = cursor.fetchall()
            print("\n--- All Departments ---")
            if depts:
                for d in depts:
                    print(f"ID:{d[0]} Name:{d[1]}")
            else:
                print("No departments found!")

        elif choice == "3":
            first = input("First name: ")
            last = input("Last name: ")
            phone = input("Phone: ")
            email = input("Email: ")
            address = input("Address: ")
            dept_id = input("Department ID: ")
            cursor.execute("""INSERT INTO employee_details 
                (first_name,last_name,phone,email,address,dept_id) 
                VALUES (?,?,?,?,?,?)""", (first,last,phone,email,address,dept_id))
            conn.commit()
            print("Employee added!")

        elif choice == "4":
            emp_id = input("Enter employee ID: ")
            base = float(input("Enter Base Salary: "))
            allowance = float(input("Enter Allowance: "))
            deduction = float(input("Enter Deduction: "))
            cursor.execute("""UPDATE employee_details 
                              SET base_salary=?, allowance=?, deduction=? 
                              WHERE emp_id=?""", (base,allowance,deduction,emp_id))
            conn.commit()
            print(" Salary updated!")

        elif choice == "5":
            project_name = input("Project name: ")
            dept_id = input("Department ID: ")
            cursor.execute("INSERT INTO projects (project_name,dept_id) VALUES (?,?)", (project_name,dept_id))
            conn.commit()
            print("Project added!")

        elif choice == "6":
            cursor.execute("SELECT project_id, project_name, status FROM projects")
            projects = cursor.fetchall()
            print("\n--- All Projects ---")
            for p in projects:
                print(f"ID:{p[0]} Name:{p[1]} Status:{p[2]}")

            proj_id = input("Enter Project ID to update status: ")
            new_status = input("Enter new status (Not Started/In Progress/Completed): ")
            if new_status not in ('Not Started', 'In Progress', 'Completed'):
                print("Invalid status!")
            else:
                cursor.execute("UPDATE projects SET status=? WHERE project_id=?", (new_status, proj_id))
                conn.commit()
                print("Project status updated!")

        elif choice == "7":
            emp_id = input("Enter employee ID: ")
            project_id = input("Enter project ID: ")
            cursor.execute("INSERT INTO employee_projects (emp_id,project_id) VALUES (?,?)", (emp_id,project_id))
            conn.commit()
            print(" Project assigned!")

        elif choice == "8":
            cursor.execute("""SELECT e.emp_id, e.first_name, e.last_name, d.dept_name,
                                     e.base_salary, e.allowance, e.deduction
                              FROM employee_details e
                              LEFT JOIN departments d ON e.dept_id = d.dept_id""")
            rows = cursor.fetchall()
            print("\n--- All Employees ---")
            for r in rows:
                net = (r[4] or 0) + (r[5] or 0) - (r[6] or 0)
                print(f"ID:{r[0]} Name:{r[1]} {r[2]} Dept:{r[3]} "
                      f"Base:{r[4]} Allow:{r[5]} Ded:{r[6]} Net:{net}")

        elif choice == "9":
            break
        else:
            print(" Invalid choice!")

# ---------- Employee Menu ----------
def employee_menu(user_id):
    while True:
        print("\n--- Employee Menu ---")
        print("1. View My Details & Salary")
        print("2. View My Projects")
        print("3. Logout")

        choice = input("Enter choice: ")

        if choice == "1":
            cursor.execute("""SELECT first_name, last_name, phone, email, address, 
                                     d.dept_name, base_salary, allowance, deduction
                              FROM employee_details e
                              LEFT JOIN departments d ON e.dept_id = d.dept_id
                              WHERE user_id=?""", (user_id,))
            emp = cursor.fetchone()
            if emp:
                net_salary = (emp[6] or 0) + (emp[7] or 0) - (emp[8] or 0)
                print("\n--- My Details ---")
                print(f"Name       : {emp[0]} {emp[1]}")
                print(f"Phone      : {emp[2]}")
                print(f"Email      : {emp[3]}")
                print(f"Address    : {emp[4]}")
                print(f"Department : {emp[5] if emp[5] else 'Not Assigned'}")
                print(f"Base Salary: {emp[6]}")
                print(f"Allowance  : {emp[7]}")
                print(f"Deduction  : {emp[8]}")
                print(f"Net Salary : {net_salary}")
            else:
                print(" No details found!")

        elif choice == "2":
            cursor.execute("""SELECT p.project_name, p.status FROM projects p
                              JOIN employee_projects ep ON p.project_id = ep.project_id
                              JOIN employee_details e ON ep.emp_id = e.emp_id
                              WHERE e.user_id=?""", (user_id,))
            projects = cursor.fetchall()
            if projects:
                print("\n--- My Projects ---")
                for proj in projects:
                    print(f"Project: {proj[0]} | Status: {proj[1]}")
            else:
                print("No projects assigned!")

        elif choice == "3":
            break
        else:
            print(" Invalid choice!")

# ---------- Main Menu ----------
while True:
    print("\n=== Employee Management System ===")
    print("1. Register")
    print("2. Login")
    print("3. Exit")

    option = input("Enter choice: ")

    if option == "1":
        register()
    elif option == "2":
        login()
    elif option == "3":
        print(" Goodbye!")
        break
    else:
        print(" Invalid option!")
