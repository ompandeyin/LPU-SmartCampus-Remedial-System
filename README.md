# 🎓 LPU Smart Campus – Make-Up Class Management System

A Smart Campus Web Application developed using **Flask, SQLAlchemy, and Bootstrap** for managing make-up classes and remedial attendance in a secure, structured, and scalable way.

Developed as part of the **Python & Full Stack Project – LPU (2026)**.

---

## 📌 Project Overview

The LPU Smart Campus system allows faculty members to schedule make-up classes and generate secure remedial session codes. Students can use these codes to mark attendance digitally.

The system ensures:

- Role-based access control
- Secure authentication
- Unique LPU session codes
- Prevention of duplicate attendance
- Separate make-up attendance tracking

---

## 🚀 Features

### 👨‍🏫 Faculty Features
- Create make-up sessions
- Automatic secure session code generation (Prefix: `LPU`)
- View all created sessions
- Monitor attendance records
- Close sessions manually

### 🎓 Student Features
- Secure registration and login
- Enter session code to validate attendance
- Duplicate attendance prevention
- View personal make-up attendance history

---

## 🔐 Security Implementation

- Passwords hashed using **Werkzeug Security**
- Role-based authorization using **Flask-Login**
- CSRF protection via **Flask-WTF**
- Unique database constraint prevents duplicate attendance
- Secure random code generation using Python `secrets`
- Strong SECRET_KEY configuration

---

## 🏗️ Tech Stack

- **Backend:** Flask (Python)
- **Database:** SQLite (SQLAlchemy ORM)
- **Frontend:** HTML, Bootstrap 5, CSS
- **Authentication:** Flask-Login
- **Form Handling:** Flask-WTF
- **Password Security:** Werkzeug
- **Secure Code Generation:** Python secrets module

---

## 🗂️ Project Structure

```
LPU-SmartCampus-Remedial-System/
│
├── app.py
├── forms.py
├── requirements.txt
├── README.md
│
├── templates/
│   ├── auth/
│   ├── faculty/
│   ├── student/
│   ├── base.html
│   └── landing.html
│
├── static/
│   └── app.css
│
└── .gitignore
```

---

## ⚙️ Installation & Setup

### 1️⃣ Clone Repository

```bash
git clone https://github.com/YOUR_USERNAME/LPU-SmartCampus-Remedial-System.git
cd LPU-SmartCampus-Remedial-System
```

### 2️⃣ Create Virtual Environment

```bash
python -m venv venv
venv\Scripts\activate   # Windows
```

### 3️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

### 4️⃣ Run Application

```bash
python app.py
```

### 5️⃣ Open in Browser

```
http://127.0.0.1:5000/
```

---

## 🧠 How It Works

1. User registers as **Faculty** or **Student**
2. Faculty creates a make-up session
3. System generates a secure LPU session code
4. Students enter that code to mark attendance
5. Attendance is stored securely in the database
6. Duplicate marking is prevented automatically

---

## 🗃️ Database Models

### User
- id
- username
- email
- password_hash
- role (FACULTY / STUDENT)

### MakeupSession
- id
- faculty_id
- title
- subject
- section
- room
- start_time
- end_time
- code
- is_active
- created_at

### MakeupAttendance
- id
- session_id
- student_id
- marked_at

---

## 🔄 System Flow

Login → Dashboard → Create Session → Generate Code  
Student Enters Code → Attendance Stored → View Records  

---

## 🧩 Architecture

The project follows **MVC Architecture**:

- **Model:** SQLAlchemy database models
- **View:** Flask routes
- **Template:** Jinja2 templates with Bootstrap UI

---

## 🌟 Future Improvements (AI Integration)

- Face recognition-based attendance
- Smart scheduling recommendations
- Class rush prediction
- Email/SMS notifications
- Attendance analytics dashboard

---

## 🎥 Project Submission Components

- GitHub Repository
- Technical Blog (Medium)
- OBS Studio Explanation Video
- Theory & Practical Viva

---

## 👨‍💻 Developer
**Om Pandey**  
Computer Science Student  
Lovely Professional University, Punjab

---

## 📜 License

This project is developed strictly for academic and educational purposes.
