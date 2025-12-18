import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
import hashlib  # For password hashing

# Connect to MySQL database
def connect_to_db():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="tiger",  # Replace with your actual password
            database="company_db"  # Replace with your actual database name
        )
        return conn
    except mysql.connector.Error as err:
        print(f"Error: {err}")
        return None

class LoginApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Employee Management System - Login")
        self.root.geometry("400x300")
        
        # Username and password labels and entries
        tk.Label(self.root, text="Username:").pack(pady=10)
        self.username_entry = tk.Entry(self.root)
        self.username_entry.pack(pady=5)
        
        tk.Label(self.root, text="Password:").pack(pady=10)
        self.password_entry = tk.Entry(self.root, show="*")
        self.password_entry.pack(pady=5)

        # Login button
        tk.Button(self.root, text="Login", command=self.login).pack(pady=20)

        # Sign Up button
        tk.Button(self.root, text="Sign Up", command=self.sign_up).pack(pady=10)

    def login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()

        # Hash the password before checking
        hashed_password = hashlib.sha256(password.encode()).hexdigest()

        conn = connect_to_db()
        if conn:
            cursor = conn.cursor()
            query = "SELECT id, role FROM users WHERE username = %s AND password = %s"
            cursor.execute(query, (username, hashed_password))
            result = cursor.fetchone()
            cursor.close()

            if result:
                user_id, role = result
                if role == "admin":
                    self.root.destroy()
                    AdminDashboard(user_id)
                elif role == "employee":
                    self.root.destroy()
                    EmployeeDashboard(user_id)
            else:
                messagebox.showerror("Login Failed", "Invalid username or password")
            conn.close()
        else:
            messagebox.showerror("Database Error", "Could not connect to the database")

    def sign_up(self):
        """Opens the sign-up window for creating a new user."""
        self.sign_up_window = tk.Toplevel(self.root)
        self.sign_up_window.title("Create New Account")
        self.sign_up_window.geometry("400x300")

        tk.Label(self.sign_up_window, text="Username:").pack(pady=10)
        self.new_username_entry = tk.Entry(self.sign_up_window)
        self.new_username_entry.pack(pady=5)

        tk.Label(self.sign_up_window, text="Password:").pack(pady=10)
        self.new_password_entry = tk.Entry(self.sign_up_window, show="*")
        self.new_password_entry.pack(pady=5)

        tk.Label(self.sign_up_window, text="Role:").pack(pady=10)
        self.new_role_entry = ttk.Combobox(self.sign_up_window, values=["admin", "employee"])
        self.new_role_entry.pack(pady=5)

        tk.Button(self.sign_up_window, text="Sign Up", command=self.register_user).pack(pady=20)

    def register_user(self):
        """Registers a new user and saves it to the database."""
        username = self.new_username_entry.get()
        password = self.new_password_entry.get()
        role = self.new_role_entry.get()

        if not username or not password or not role:
            messagebox.showerror("Input Error", "All fields are required.")
            return

        # Hash the password before saving it
        hashed_password = hashlib.sha256(password.encode()).hexdigest()

        conn = connect_to_db()
        if conn:
            cursor = conn.cursor()

            # Check if the username already exists
            cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
            if cursor.fetchone():
                messagebox.showerror("Error", "Username already exists!")
                conn.close()
                return

            # Insert new user into the users table
            cursor.execute("INSERT INTO users (username, password, role) VALUES (%s, %s, %s)", (username, hashed_password, role))
            conn.commit()
            conn.close()

            messagebox.showinfo("Success", "Account created successfully!")
            self.sign_up_window.destroy()

    def logout(self):
        self.root.destroy()
        main()

class AdminDashboard:
    def __init__(self, admin_id):
        self.root = tk.Tk()
        self.root.title("Admin Dashboard")
        self.root.geometry("600x400")

        # Add Buttons for CRUD operations and login creation
        tk.Button(self.root, text="View Employees", command=self.view_employees).pack(pady=10)
        tk.Button(self.root, text="Add Employee", command=self.add_employee).pack(pady=10)
        tk.Button(self.root, text="Update Employee", command=self.update_employee).pack(pady=10)
        tk.Button(self.root, text="Delete Employee", command=self.delete_employee).pack(pady=10)
        tk.Button(self.root, text="Manage Leave Requests", command=self.manage_leave_requests).pack(pady=10)
        tk.Button(self.root, text="Create Login ID", command=self.create_login_id).pack(pady=10)
        tk.Button(self.root, text="Logout", command=self.logout).pack(pady=10)

        self.tree = None
        self.root.mainloop()

    def view_employees(self):
        conn = connect_to_db()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM employees")
            employees = cursor.fetchall()

            if not self.tree:
                self.tree = ttk.Treeview(self.root, columns=("ID", "Name", "Role", "Salary"), show="headings")
                self.tree.heading("ID", text="ID")
                self.tree.heading("Name", text="Name")
                self.tree.heading("Role", text="Role")
                self.tree.heading("Salary", text="Salary")
                self.tree.pack()

            # Clear existing rows
            for row in self.tree.get_children():
                self.tree.delete(row)

            # Insert new data
            for employee in employees:
                self.tree.insert("", tk.END, values=employee)

            conn.close()

    def add_employee(self):
        self.add_window = tk.Toplevel(self.root)
        self.add_window.title("Add Employee")

        tk.Label(self.add_window, text="Name:").pack(pady=5)
        self.name_entry = tk.Entry(self.add_window)
        self.name_entry.pack(pady=5)

        tk.Label(self.add_window, text="Role:").pack(pady=5)
        self.role_entry = tk.Entry(self.add_window)
        self.role_entry.pack(pady=5)

        tk.Label(self.add_window, text="Salary:").pack(pady=5)
        self.salary_entry = tk.Entry(self.add_window)
        self.salary_entry.pack(pady=5)

        tk.Button(self.add_window, text="Add Employee", command=self.save_employee).pack(pady=10)

    def save_employee(self):
        name = self.name_entry.get()
        role = self.role_entry.get()
        salary = self.salary_entry.get()

        if not name or not role or not salary:
            messagebox.showerror("Input Error", "All fields are required.")
            return

        conn = connect_to_db()
        if conn:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO employees (name, role, salary) VALUES (%s, %s, %s)", (name, role, salary))
            conn.commit()
            conn.close()
            messagebox.showinfo("Success", "Employee added successfully.")
            self.add_window.destroy()
            self.view_employees()

    def update_employee(self):
        """Allow admin to select an employee and update their details."""
        selected = self.tree.selection()
        if not selected:
            messagebox.showerror("Error", "Select an employee to update.")
            return

        employee_id = self.tree.item(selected, "values")[0]

        self.update_window = tk.Toplevel(self.root)
        self.update_window.title("Update Employee")

        tk.Label(self.update_window, text="New Name:").pack(pady=5)
        self.update_name_entry = tk.Entry(self.update_window)
        self.update_name_entry.pack(pady=5)

        tk.Label(self.update_window, text="New Role:").pack(pady=5)
        self.update_role_entry = tk.Entry(self.update_window)
        self.update_role_entry.pack(pady=5)

        tk.Label(self.update_window, text="New Salary:").pack(pady=5)
        self.update_salary_entry = tk.Entry(self.update_window)
        self.update_salary_entry.pack(pady=5)

        tk.Button(self.update_window, text="Update Employee", command=lambda: self.save_updated_employee(employee_id)).pack(pady=10)

    def save_updated_employee(self, employee_id):
        name = self.update_name_entry.get()
        role = self.update_role_entry.get()
        salary = self.update_salary_entry.get()

        if not name or not role or not salary:
            messagebox.showerror("Input Error", "All fields are required.")
            return

        conn = connect_to_db()
        if conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE employees SET name=%s, role=%s, salary=%s WHERE id=%s", (name, role, salary, employee_id))
            conn.commit()
            conn.close()
            messagebox.showinfo("Success", "Employee updated successfully.")
            self.update_window.destroy()
            self.view_employees()

    def delete_employee(self):
        """Allow admin to delete an employee."""
        selected = self.tree.selection()
        if not selected:
            messagebox.showerror("Error", "Select an employee to delete.")
            return

        employee_id = self.tree.item(selected, "values")[0]
        conn = connect_to_db()
        if conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM employees WHERE id = %s", (employee_id,))
            conn.commit()
            conn.close()
            messagebox.showinfo("Success", "Employee deleted successfully.")
            self.view_employees()

    def manage_leave_requests(self):
        self.leave_window = tk.Toplevel(self.root)
        self.leave_window.title("Manage Leave Requests")

        conn = connect_to_db()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM leave_requests WHERE status='pending'")
            leave_requests = cursor.fetchall()

            self.leave_tree = ttk.Treeview(self.leave_window, columns=("ID", "Employee ID", "Leave Date", "Reason", "Status"), show="headings")
            self.leave_tree.heading("ID", text="Request ID")
            self.leave_tree.heading("Employee ID", text="Employee ID")
            self.leave_tree.heading("Leave Date", text="Leave Date")
            self.leave_tree.heading("Reason", text="Reason")
            self.leave_tree.heading("Status", text="Status")
            self.leave_tree.pack()

            # Insert leave requests
            for request in leave_requests:
                self.leave_tree.insert("", tk.END, values=request)

            tk.Button(self.leave_window, text="Accept Leave", command=self.accept_leave).pack(pady=10)
            tk.Button(self.leave_window, text="Reject Leave", command=self.reject_leave).pack(pady=10)

            conn.close()

    def accept_leave(self):
        selected = self.leave_tree.selection()
        if not selected:
            messagebox.showerror("Error", "Select a leave request to accept.")
            return

        request_id = self.leave_tree.item(selected, "values")[0]

        conn = connect_to_db()
        if conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE leave_requests SET status='accepted' WHERE id=%s", (request_id,))
            conn.commit()
            conn.close()
            messagebox.showinfo("Success", "Leave accepted.")
            self.manage_leave_requests()

    def reject_leave(self):
        selected = self.leave_tree.selection()
        if not selected:
            messagebox.showerror("Error", "Select a leave request to reject.")
            return

        request_id = self.leave_tree.item(selected, "values")[0]

        conn = connect_to_db()
        if conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE leave_requests SET status='rejected' WHERE id=%s", (request_id,))
            conn.commit()
            conn.close()
            messagebox.showinfo("Success", "Leave rejected.")
            self.manage_leave_requests()

    def create_login_id(self):
        self.create_login_window = tk.Toplevel(self.root)
        self.create_login_window.title("Create Login ID")

        tk.Label(self.create_login_window, text="Username:").pack(pady=5)
        self.new_username_entry = tk.Entry(self.create_login_window)
        self.new_username_entry.pack(pady=5)

        tk.Label(self.create_login_window, text="Password:").pack(pady=5)
        self.new_password_entry = tk.Entry(self.create_login_window, show="*")
        self.new_password_entry.pack(pady=5)

        tk.Label(self.create_login_window, text="Role:").pack(pady=5)
        self.new_role_entry = ttk.Combobox(self.create_login_window, values=["admin", "employee"])
        self.new_role_entry.pack(pady=5)

        tk.Button(self.create_login_window, text="Create ID", command=self.register_user).pack(pady=10)

    def register_user(self):
        """Registers a new user for creating login ID"""
        username = self.new_username_entry.get()
        password = self.new_password_entry.get()
        role = self.new_role_entry.get()

        if not username or not password or not role:
            messagebox.showerror("Input Error", "All fields are required.")
            return

        # Hash the password before saving
        hashed_password = hashlib.sha256(password.encode()).hexdigest()

        conn = connect_to_db()
        if conn:
            cursor = conn.cursor()

            # Check if username already exists
            cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
            if cursor.fetchone():
                messagebox.showerror("Error", "Username already exists!")
                conn.close()
                return

            # Insert new user into users table
            cursor.execute("INSERT INTO users (username, password, role) VALUES (%s, %s, %s)", (username, hashed_password, role))
            conn.commit()
            conn.close()

            messagebox.showinfo("Success", "Login ID created successfully!")
            self.create_login_window.destroy()

    def logout(self):
        self.root.destroy()
        main()

class EmployeeDashboard:
    def __init__(self, employee_id):
        self.employee_id = employee_id
        self.root = tk.Tk()
        self.root.title("Employee Dashboard")
        self.root.geometry("600x400")

        # Employee buttons
        tk.Button(self.root, text="View My Details", command=self.view_details).pack(pady=10)
        tk.Button(self.root, text="Apply for Leave", command=self.apply_leave).pack(pady=10)
        tk.Button(self.root, text="View Leave Status", command=self.view_leave_status).pack(pady=10)
        tk.Button(self.root, text="Logout", command=self.logout).pack(pady=10)

        self.root.mainloop()

    def view_details(self):
        conn = connect_to_db()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM employees WHERE id = %s", (self.employee_id,))
            employee = cursor.fetchone()
            cursor.close()

            details_window = tk.Toplevel(self.root)
            details_window.title("My Details")

            if employee:
                tk.Label(details_window, text=f"Name: {employee[1]}").pack(pady=5)
                tk.Label(details_window, text=f"Role: {employee[2]}").pack(pady=5)
                tk.Label(details_window, text=f"Salary: {employee[3]}").pack(pady=5)
            else:
                tk.Label(details_window, text="No details found!").pack(pady=10)

    def apply_leave(self):
        self.leave_window = tk.Toplevel(self.root)
        self.leave_window.title("Apply for Leave")

        tk.Label(self.leave_window, text="Leave Reason:").pack(pady=5)
        self.leave_reason_entry = tk.Entry(self.leave_window)
        self.leave_reason_entry.pack(pady=5)

        tk.Label(self.leave_window, text="Leave Date:").pack(pady=5)
        self.leave_date_entry = tk.Entry(self.leave_window)
        self.leave_date_entry.pack(pady=5)

        tk.Button(self.leave_window, text="Apply Leave", command=self.submit_leave).pack(pady=10)

    def submit_leave(self):
        reason = self.leave_reason_entry.get()
        leave_date = self.leave_date_entry.get()

        if not reason or not leave_date:
            messagebox.showerror("Input Error", "All fields are required.")
            return

        conn = connect_to_db()
        if conn:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO leave_requests (employee_id, leave_date, reason, status) VALUES (%s, %s, %s, 'pending')",
                           (self.employee_id, leave_date, reason))
            conn.commit()
            conn.close()

            messagebox.showinfo("Success", "Leave request submitted successfully!")
            self.leave_window.destroy()

    def view_leave_status(self):
        conn = connect_to_db()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT leave_date, reason, status FROM leave_requests WHERE employee_id = %s", (self.employee_id,))
            leave_requests = cursor.fetchall()
            cursor.close()

            leave_status_window = tk.Toplevel(self.root)
            leave_status_window.title("Leave Status")

            if leave_requests:
                tree = ttk.Treeview(leave_status_window, columns=("Leave Date", "Reason", "Status"), show="headings")
                tree.heading("Leave Date", text="Leave Date")
                tree.heading("Reason", text="Reason")
                tree.heading("Status", text="Status")
                tree.pack()

                for request in leave_requests:
                    tree.insert("", tk.END, values=request)
            else:
                tk.Label(leave_status_window, text="No leave requests found!").pack(pady=10)

    def logout(self):
        self.root.destroy()
        main()

def main():
    root = tk.Tk()
    app = LoginApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
