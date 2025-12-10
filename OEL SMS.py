"""
🏫 SCHOOL MANAGEMENT SYSTEM
Lahore Garrison University
BSSE 4th Semester - SCD Lab
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import hashlib
import datetime

# ==================== DATABASE SETUP ====================
def setup_database():
    """Create database and tables"""
    conn = sqlite3.connect('school.db')
    cursor = conn.cursor()
    
    # Create tables
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        age INTEGER,
        grade TEXT,
        contact TEXT
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS teachers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        subject TEXT,
        contact TEXT
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER,
        date TEXT DEFAULT CURRENT_DATE,
        status TEXT
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )
    """)
    
    # Add admin user
    hashed_pwd = hashlib.sha256("admin123".encode()).hexdigest()
    cursor.execute("INSERT OR IGNORE INTO users (username, password) VALUES (?, ?)", 
                  ("admin", hashed_pwd))
    
    conn.commit()
    conn.close()
    print("✅ Database setup complete!")

# ==================== DATABASE MANAGER ====================
class SchoolDB:
    def __init__(self):
        self.conn = sqlite3.connect('school.db')
    
    def authenticate(self, username, password):
        """Check login credentials"""
        hashed = hashlib.sha256(password.encode()).hexdigest()
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username=? AND password=?", 
                      (username, hashed))
        return cursor.fetchone() is not None
    
    def add_student(self, name, age, grade, contact):
        """Add new student"""
        cursor = self.conn.cursor()
        cursor.execute("INSERT INTO students (name, age, grade, contact) VALUES (?, ?, ?, ?)",
                      (name, age, grade, contact))
        self.conn.commit()
        return True
    
    def get_students(self):
        """Get all students"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM students")
        return cursor.fetchall()
    
    def add_teacher(self, name, subject, contact):
        """Add new teacher"""
        cursor = self.conn.cursor()
        cursor.execute("INSERT INTO teachers (name, subject, contact) VALUES (?, ?, ?)",
                      (name, subject, contact))
        self.conn.commit()
        return True
    
    def get_teachers(self):
        """Get all teachers"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM teachers")
        return cursor.fetchall()
    
    def mark_attendance(self, student_id, status):
        """Mark attendance"""
        cursor = self.conn.cursor()
        cursor.execute("INSERT INTO attendance (student_id, status) VALUES (?, ?)",
                      (student_id, status))
        self.conn.commit()
        return True
    
    def close(self):
        """Close connection"""
        self.conn.close()

# ==================== GUI APPLICATION ====================
class SchoolApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🏫 School Management System")
        self.root.geometry("900x600")
        
        self.db = SchoolDB()
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill='both', expand=True)
        
        # Create tabs
        self.create_login_tab()
        self.create_dashboard_tab()
        self.create_students_tab()
        self.create_teachers_tab()
        self.create_attendance_tab()
        
        # Show login first
        self.notebook.hide(1)
        self.notebook.hide(2)
        self.notebook.hide(3)
        self.notebook.hide(4)
    
    # ========== LOGIN TAB ==========
    def create_login_tab(self):
        tab = tk.Frame(self.notebook)
        self.notebook.add(tab, text="Login")
        
        tk.Label(tab, text="🏫 SCHOOL MANAGEMENT SYSTEM", 
                font=("Arial", 20, "bold"), fg="navy").pack(pady=50)
        
        # Login frame
        frame = tk.Frame(tab, bg="white", relief="groove", bd=2)
        frame.pack(pady=20, padx=100)
        
        tk.Label(frame, text="🔐 ADMIN LOGIN", 
                font=("Arial", 16, "bold"), bg="white").pack(pady=20)
        
        # Username
        tk.Label(frame, text="Username:", bg="white").pack()
        self.username = tk.Entry(frame, width=30)
        self.username.pack(pady=5)
        self.username.insert(0, "admin")
        
        # Password
        tk.Label(frame, text="Password:", bg="white").pack()
        self.password = tk.Entry(frame, width=30, show="*")
        self.password.pack(pady=5)
        self.password.insert(0, "admin123")
        
        # Login button
        tk.Button(frame, text="Login", command=self.login, 
                 bg="green", fg="white", width=15).pack(pady=20)
        
        tk.Label(tab, text="Default: admin / admin123", 
                font=("Arial", 10), fg="gray").pack()
    
    def login(self):
        """Handle login"""
        if self.db.authenticate(self.username.get(), self.password.get()):
            self.notebook.hide(0)  # Hide login
            self.notebook.select(1)  # Show dashboard
            self.refresh_dashboard()
        else:
            messagebox.showerror("Error", "Invalid username or password!")
    
    # ========== DASHBOARD TAB ==========
    def create_dashboard_tab(self):
        tab = tk.Frame(self.notebook)
        self.notebook.add(tab, text="Dashboard")
        
        tk.Label(tab, text="📊 DASHBOARD", 
                font=("Arial", 20, "bold"), fg="navy").pack(pady=20)
        
        # Stats
        frame = tk.Frame(tab, bg="#f0f0f0", relief="sunken", bd=2)
        frame.pack(pady=10, padx=50, fill='x')
        
        self.student_count = tk.Label(frame, text="Students: 0", 
                                     font=("Arial", 12), bg="#f0f0f0")
        self.student_count.grid(row=0, column=0, padx=20, pady=10)
        
        self.teacher_count = tk.Label(frame, text="Teachers: 0", 
                                     font=("Arial", 12), bg="#f0f0f0")
        self.teacher_count.grid(row=0, column=1, padx=20, pady=10)
        
        # Quick actions
        tk.Label(tab, text="Quick Actions:", 
                font=("Arial", 14, "bold")).pack(pady=20)
        
        actions = [
            ("👨‍🎓 Students", lambda: self.notebook.select(2)),
            ("👨‍🏫 Teachers", lambda: self.notebook.select(3)),
            ("📅 Attendance", lambda: self.notebook.select(4))
        ]
        
        for text, cmd in actions:
            tk.Button(tab, text=text, command=cmd, 
                     width=20, height=2).pack(pady=5)
        
        # Logout
        tk.Button(tab, text="Logout", command=self.logout, 
                 bg="red", fg="white").pack(pady=20)
    
    def refresh_dashboard(self):
        """Update dashboard stats"""
        students = self.db.get_students()
        teachers = self.db.get_teachers()
        self.student_count.config(text=f"Students: {len(students)}")
        self.teacher_count.config(text=f"Teachers: {len(teachers)}")
    
    def logout(self):
        """Return to login"""
        self.notebook.hide(1)
        self.notebook.hide(2)
        self.notebook.hide(3)
        self.notebook.hide(4)
        self.notebook.select(0)
    
    # ========== STUDENTS TAB ==========
    def create_students_tab(self):
        tab = tk.Frame(self.notebook)
        self.notebook.add(tab, text="Students")
        
        tk.Label(tab, text="👨‍🎓 STUDENT MANAGEMENT", 
                font=("Arial", 16, "bold"), fg="darkgreen").pack(pady=10)
        
        # Add student form
        frame = tk.Frame(tab, bg="#f0f0f0", relief="groove", bd=2)
        frame.pack(pady=10, padx=20, fill='x')
        
        labels = ["Name:", "Age:", "Grade:", "Contact:"]
        self.student_fields = []
        
        for i, label in enumerate(labels):
            tk.Label(frame, text=label, bg="#f0f0f0").grid(row=i, column=0, padx=10, pady=5, sticky='e')
            entry = tk.Entry(frame, width=30)
            entry.grid(row=i, column=1, padx=10, pady=5)
            self.student_fields.append(entry)
        
        # Add button
        tk.Button(frame, text="➕ Add Student", command=self.add_student,
                 bg="green", fg="white").grid(row=4, column=0, columnspan=2, pady=10)
        
        # Student list
        tk.Label(tab, text="Student List:", 
                font=("Arial", 12, "bold")).pack(pady=10)
        
        # Treeview
        columns = ("ID", "Name", "Age", "Grade", "Contact")
        self.student_tree = ttk.Treeview(tab, columns=columns, show='headings', height=10)
        
        for col in columns:
            self.student_tree.heading(col, text=col)
            self.student_tree.column(col, width=100)
        
        scrollbar = ttk.Scrollbar(tab, orient="vertical", command=self.student_tree.yview)
        self.student_tree.configure(yscrollcommand=scrollbar.set)
        
        self.student_tree.pack(pady=10, padx=20, fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Refresh button
        tk.Button(tab, text="🔄 Refresh", command=self.refresh_students,
                 bg="blue", fg="white").pack(pady=10)
        
        self.refresh_students()
    
    def add_student(self):
        """Add new student"""
        try:
            name = self.student_fields[0].get()
            age = int(self.student_fields[1].get())
            grade = self.student_fields[2].get()
            contact = self.student_fields[3].get()
            
            if name and grade and contact:
                if self.db.add_student(name, age, grade, contact):
                    messagebox.showinfo("Success", "Student added!")
                    self.refresh_students()
                    self.refresh_dashboard()
                    # Clear fields
                    for field in self.student_fields:
                        field.delete(0, tk.END)
                else:
                    messagebox.showerror("Error", "Failed to add student!")
            else:
                messagebox.showwarning("Warning", "Please fill all fields!")
        except ValueError:
            messagebox.showerror("Error", "Age must be a number!")
    
    def refresh_students(self):
        """Refresh student list"""
        # Clear tree
        for item in self.student_tree.get_children():
            self.student_tree.delete(item)
        
        # Add students
        students = self.db.get_students()
        for student in students:
            self.student_tree.insert("", "end", values=student)
    
    # ========== TEACHERS TAB ==========
    def create_teachers_tab(self):
        tab = tk.Frame(self.notebook)
        self.notebook.add(tab, text="Teachers")
        
        tk.Label(tab, text="👨‍🏫 TEACHER MANAGEMENT", 
                font=("Arial", 16, "bold"), fg="purple").pack(pady=10)
        
        # Add teacher form
        frame = tk.Frame(tab, bg="#f0f0f0", relief="groove", bd=2)
        frame.pack(pady=10, padx=20, fill='x')
        
        labels = ["Name:", "Subject:", "Contact:"]
        self.teacher_fields = []
        
        for i, label in enumerate(labels):
            tk.Label(frame, text=label, bg="#f0f0f0").grid(row=i, column=0, padx=10, pady=5, sticky='e')
            entry = tk.Entry(frame, width=30)
            entry.grid(row=i, column=1, padx=10, pady=5)
            self.teacher_fields.append(entry)
        
        # Add button
        tk.Button(frame, text="➕ Add Teacher", command=self.add_teacher,
                 bg="green", fg="white").grid(row=3, column=0, columnspan=2, pady=10)
        
        # Teacher list
        tk.Label(tab, text="Teacher List:", 
                font=("Arial", 12, "bold")).pack(pady=10)
        
        # Treeview
        columns = ("ID", "Name", "Subject", "Contact")
        self.teacher_tree = ttk.Treeview(tab, columns=columns, show='headings', height=8)
        
        for col in columns:
            self.teacher_tree.heading(col, text=col)
            self.teacher_tree.column(col, width=120)
        
        self.teacher_tree.pack(pady=10, padx=20, fill='both', expand=True)
        
        # Refresh button
        tk.Button(tab, text="🔄 Refresh", command=self.refresh_teachers,
                 bg="blue", fg="white").pack(pady=10)
        
        self.refresh_teachers()
    
    def add_teacher(self):
        """Add new teacher"""
        name = self.teacher_fields[0].get()
        subject = self.teacher_fields[1].get()
        contact = self.teacher_fields[2].get()
        
        if name and subject and contact:
            if self.db.add_teacher(name, subject, contact):
                messagebox.showinfo("Success", "Teacher added!")
                self.refresh_teachers()
                self.refresh_dashboard()
                # Clear fields
                for field in self.teacher_fields:
                    field.delete(0, tk.END)
            else:
                messagebox.showerror("Error", "Failed to add teacher!")
        else:
            messagebox.showwarning("Warning", "Please fill all fields!")
    
    def refresh_teachers(self):
        """Refresh teacher list"""
        for item in self.teacher_tree.get_children():
            self.teacher_tree.delete(item)
        
        teachers = self.db.get_teachers()
        for teacher in teachers:
            self.teacher_tree.insert("", "end", values=teacher)
    
    # ========== ATTENDANCE TAB ==========
    def create_attendance_tab(self):
        tab = tk.Frame(self.notebook)
        self.notebook.add(tab, text="Attendance")
        
        tk.Label(tab, text="📅 ATTENDANCE MANAGEMENT", 
                font=("Arial", 16, "bold")).pack(pady=10)
        
        # Student selection
        tk.Label(tab, text="Student ID:").pack()
        self.att_student_id = tk.Entry(tab, width=30)
        self.att_student_id.pack(pady=5)
        
        # Status selection
        tk.Label(tab, text="Status:").pack()
        self.att_status = tk.StringVar(value="Present")
        
        tk.Radiobutton(tab, text="Present", variable=self.att_status, 
                      value="Present").pack()
        tk.Radiobutton(tab, text="Absent", variable=self.att_status, 
                      value="Absent").pack()
        tk.Radiobutton(tab, text="Late", variable=self.att_status, 
                      value="Late").pack()
        
        # Mark attendance button
        tk.Button(tab, text="✅ Mark Attendance", command=self.mark_attendance,
                 bg="blue", fg="white", width=20).pack(pady=20)
    
    def mark_attendance(self):
        """Mark attendance for student"""
        try:
            student_id = int(self.att_student_id.get())
            status = self.att_status.get()
            
            if self.db.mark_attendance(student_id, status):
                messagebox.showinfo("Success", f"Attendance marked for Student ID: {student_id}")
                self.att_student_id.delete(0, tk.END)
            else:
                messagebox.showerror("Error", "Failed to mark attendance!")
        except ValueError:
            messagebox.showerror("Error", "Student ID must be a number!")

# ==================== UNIT TESTS ====================
def run_tests():
    """Simple unit tests"""
    print("="*50)
    print("Running Unit Tests...")
    print("="*50)
    
    # Test grade calculation
    test_cases = [
        (95, "A+"),
        (85, "A+"),
        (84, "A"),
        (75, "B"),
        (65, "C"),
        (55, "D"),
        (45, "F")
    ]
    
    all_passed = True
    for marks, expected in test_cases:
        if marks >= 85: grade = "A+"
        elif marks >= 80: grade = "A"
        elif marks >= 70: grade = "B"
        elif marks >= 60: grade = "C"
        elif marks >= 50: grade = "D"
        else: grade = "F"
        
        if grade == expected:
            print(f"✅ Marks {marks}: {grade} (CORRECT)")
        else:
            print(f"❌ Marks {marks}: {grade} (EXPECTED: {expected})")
            all_passed = False
    
    print("="*50)
    if all_passed:
        print("✅ ALL TESTS PASSED!")
    else:
        print("❌ SOME TESTS FAILED")
    print("="*50)

# ==================== MAIN FUNCTION ====================
def main():
    """Start the application"""
    print("="*50)
    print("🏫 SCHOOL MANAGEMENT SYSTEM")
    print("Lahore Garrison University - BSSE 4th")
    print("="*50)
    
    # Setup database
    setup_database()
    
    # Run tests
    test_option = input("Run unit tests? (y/n): ").lower()
    if test_option == 'y':
        run_tests()
    
    # Start GUI
    root = tk.Tk()
    app = SchoolApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()