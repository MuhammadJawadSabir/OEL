"""
LGU School Management System - Database Setup
Run this file FIRST
"""

import pyodbc
import hashlib

print("="*60)
print("LAHORE GARRISON UNIVERSITY - DATABASE SETUP")
print("="*60)

try:
    # Try SQL Server first
    conn = pyodbc.connect(
        'DRIVER={ODBC Driver 17 for SQL Server};'
        'SERVER=localhost\\SQLEXPRESS;'
        'DATABASE=master;'
        'TRUSTED_CONNECTION=Yes;'
    )
    cursor = conn.cursor()
    print("✅ Connected to SQL Server")
    
    # Create database
    cursor.execute("IF DB_ID('SchoolDB_LGU') IS NULL CREATE DATABASE SchoolDB_LGU;")
    cursor.execute("USE SchoolDB_LGU;")
    print("✅ Database created")
    
    # Create tables
    tables = [
        ("users", """
        IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='users' AND xtype='U')
        CREATE TABLE users (
            user_id INT IDENTITY PRIMARY KEY,
            username VARCHAR(50) UNIQUE NOT NULL,
            password VARCHAR(255) NOT NULL,
            role VARCHAR(20) DEFAULT 'admin'
        )
        """),
        
        ("lgu_students", """
        IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='lgu_students' AND xtype='U')
        CREATE TABLE lgu_students (
            student_id INT IDENTITY PRIMARY KEY,
            full_name VARCHAR(100) NOT NULL,
            father_name VARCHAR(100),
            age INT,
            class_section VARCHAR(20),
            roll_no VARCHAR(20) UNIQUE,
            contact VARCHAR(20),
            address VARCHAR(200),
            admission_date DATE DEFAULT GETDATE()
        )
        """),
        
        ("lgu_teachers", """
        IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='lgu_teachers' AND xtype='U')
        CREATE TABLE lgu_teachers (
            teacher_id INT IDENTITY PRIMARY KEY,
            full_name VARCHAR(100) NOT NULL,
            qualification VARCHAR(100),
            subject_specialization VARCHAR(100),
            contact VARCHAR(20),
            joining_date DATE DEFAULT GETDATE(),
            salary DECIMAL(10,2)
        )
        """),
        
        ("lgu_attendance", """
        IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='lgu_attendance' AND xtype='U')
        CREATE TABLE lgu_attendance (
            attendance_id INT IDENTITY PRIMARY KEY,
            student_id INT,
            date DATE DEFAULT GETDATE(),
            status VARCHAR(10) CHECK(status IN ('Present', 'Absent', 'Leave')),
            remarks VARCHAR(200),
            FOREIGN KEY (student_id) REFERENCES lgu_students(student_id)
        )
        """),
        
        ("lgu_fees", """
        IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='lgu_fees' AND xtype='U')
        CREATE TABLE lgu_fees (
            fee_id INT IDENTITY PRIMARY KEY,
            student_id INT,
            fee_type VARCHAR(50),
            amount DECIMAL(10,2),
            due_date DATE,
            paid_date DATE,
            status VARCHAR(10) CHECK(status IN ('Paid', 'Pending', 'Partial')),
            payment_method VARCHAR(50),
            FOREIGN KEY (student_id) REFERENCES lgu_students(student_id)
        )
        """),
        
        ("lgu_performance", """
        IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='lgu_performance' AND xtype='U')
        CREATE TABLE lgu_performance (
            performance_id INT IDENTITY PRIMARY KEY,
            student_id INT,
            subject VARCHAR(50),
            exam_type VARCHAR(50),
            marks_obtained INT,
            total_marks INT DEFAULT 100,
            percentage DECIMAL(5,2),
            grade VARCHAR(5),
            exam_date DATE DEFAULT GETDATE(),
            teacher_comments VARCHAR(500),
            FOREIGN KEY (student_id) REFERENCES lgu_students(student_id)
        )
        """)
    ]
    
    for table_name, create_sql in tables:
        cursor.execute(create_sql)
        print(f"✅ Created table: {table_name}")
    
    # Add admin user
    hashed_password = hashlib.sha256("admin@lgu2025".encode()).hexdigest()
    cursor.execute("""
    IF NOT EXISTS (SELECT * FROM users WHERE username='admin')
    INSERT INTO users (username, password, role) VALUES (?, ?, ?)
    """, ("admin", hashed_password, "admin"))
    
    # Add sample students
    sample_students = [
        ("Ali Ahmed Khan", "Ahmed Khan", 16, "10th-A", "LGU-2025-001", "0300-1111111", "Lahore"),
        ("Sara Fatima", "Muhammad Ali", 15, "9th-B", "LGU-2025-002", "0300-2222222", "Gulberg"),
        ("Ahmed Raza", "Raza Muhammad", 17, "11th-C", "LGU-2025-003", "0300-3333333", "DHA")
    ]
    
    for student in sample_students:
        cursor.execute("""
        INSERT INTO lgu_students (full_name, father_name, age, class_section, roll_no, contact, address)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, student)
    
    print("✅ Added sample students")
    
    conn.commit()
    conn.close()
    
    print("\n" + "="*60)
    print("🎉 DATABASE SETUP COMPLETED SUCCESSFULLY!")
    print("="*60)
    print("\nNow you can run the main application:")
    print("python school_lgu.py")
    
except Exception as e:
    print(f"❌ SQL Server Error: {e}")
    print("\n🔧 Using SQLite database instead...")
    
    import sqlite3
    conn = sqlite3.connect('school_lgu.db')
    cursor = conn.cursor()
    
    # Create SQLite tables
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT DEFAULT 'admin'
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS lgu_students (
        student_id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT NOT NULL,
        father_name TEXT,
        age INTEGER,
        class_section TEXT,
        roll_no TEXT UNIQUE,
        contact TEXT,
        address TEXT,
        admission_date DATE DEFAULT CURRENT_DATE
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS lgu_teachers (
        teacher_id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT NOT NULL,
        qualification TEXT,
        subject_specialization TEXT,
        contact TEXT,
        joining_date DATE DEFAULT CURRENT_DATE,
        salary REAL
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS lgu_attendance (
        attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER,
        date DATE DEFAULT CURRENT_DATE,
        status TEXT CHECK(status IN ('Present', 'Absent', 'Leave')),
        remarks TEXT,
        FOREIGN KEY (student_id) REFERENCES lgu_students(student_id)
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS lgu_fees (
        fee_id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER,
        fee_type TEXT,
        amount REAL,
        due_date DATE,
        paid_date DATE,
        status TEXT CHECK(status IN ('Paid', 'Pending', 'Partial')),
        payment_method TEXT,
        FOREIGN KEY (student_id) REFERENCES lgu_students(student_id)
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS lgu_performance (
        performance_id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER,
        subject TEXT,
        exam_type TEXT,
        marks_obtained INTEGER,
        total_marks INTEGER DEFAULT 100,
        percentage REAL,
        grade TEXT,
        exam_date DATE DEFAULT CURRENT_DATE,
        teacher_comments TEXT,
        FOREIGN KEY (student_id) REFERENCES lgu_students(student_id)
    )
    """)
    
    # Add admin user
    hashed_password = hashlib.sha256("admin@lgu2025".encode()).hexdigest()
    cursor.execute("INSERT OR IGNORE INTO users (username, password, role) VALUES (?, ?, ?)",
                  ("admin", hashed_password, "admin"))
    
    # Add sample students
    sample_students = [
        ("Ali Ahmed Khan", "Ahmed Khan", 16, "10th-A", "LGU-2025-001", "0300-1111111", "Lahore"),
        ("Sara Fatima", "Muhammad Ali", 15, "9th-B", "LGU-2025-002", "0300-2222222", "Gulberg"),
        ("Ahmed Raza", "Raza Muhammad", 17, "11th-C", "LGU-2025-003", "0300-3333333", "DHA")
    ]
    
    for student in sample_students:
        cursor.execute("""
        INSERT OR IGNORE INTO lgu_students (full_name, father_name, age, class_section, roll_no, contact, address)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, student)
    
    conn.commit()
    conn.close()
    
    print("✅ SQLite database created successfully!")
    print("📁 Database file: school_lgu.db")
    print("\n" + "="*60)
    print("🎉 DATABASE SETUP COMPLETED!")
    print("="*60)
    print("\nNow you can run the main application:")
    print("python school_lgu.py")


input("\nPress Enter to exit...")