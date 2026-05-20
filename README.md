# TaskFlow: Modern Responsive To-Do List Application

TaskFlow is a state-of-the-art, feature-rich, and mobile-responsive To-Do List Web Application built with **Python (Flask)** and **SQLite**. It features a modern glassmorphic UI, user registration and authentication, priority-based task categorization, dynamic AJAX updates, dark/light theme options, and file export functionality.

This project is structured specifically to serve as a high-quality academic project for BCA/MCA computer science students.

---

## 🌟 Key Features

1. **User Authentication System:** Secure registration and login with encrypted password storage using Werkzeug security hashing.
2. **Dynamic Task Management (CRUD):** Add, view, edit, and delete tasks dynamically without full-page reloads (powered by AJAX/Fetch).
3. **Completion Toggle:** Checkboxes to quickly mark tasks as complete or pending.
4. **Prioritization Levels:** Color-coded priority badges: **High** (Crimson), **Medium** (Amber), and **Low** (Emerald) with corresponding visual indicator borders on task cards.
5. **Due Date & Time Tracking:** Integrated calendar select that highlights overdue tasks with a flashing alert badge.
6. **Real-time Statistics:** Interactive counters reflecting Total, Completed, Pending, Overdue, and High-Priority tasks.
7. **Dual Themes (Dark Mode):** LocalStorage-backed theme toggler for toggling between Light and Dark styles instantly.
8. **Data Export:** Instant download of all user tasks into a CSV file compatible with Microsoft Excel and Google Sheets.
9. **Fully Responsive Layout:** Optimized for mobile phones, tablets, and desktop displays.

---

## 📁 Project Architecture & Folder Structure

```text
d:\NEW PROJECT\
│   app.py                 # Main Flask server engine & REST API controllers
│   database.py            # SQLite connection helper & database schema setup
│   requirements.txt       # Declared python dependencies
│   README.md              # Deployment guide (This file)
│
├───static/
│   ├───css/
│   │       style.css      # Premium styling sheet with dark/light themes & grids
│   │
│   └───js/
│           main.js        # Dynamic AJAX controller, modals, and notifications
│
├───templates/
│       base.html          # Global page layout framework & third-party CDNs
│       login.html         # User sign-in screen
│       register.html      # New account registration form
│       dashboard.html     # Tasks dashboard board view
│
└───docs/
        project_report.md  # Detailed BCA/MCA Academic Project Report
        er_diagram.mermaid # Entity-Relationship Diagram code (Mermaid format)
        dfd_diagram.mermaid# Data Flow Diagrams code (Mermaid format)
```

---

## 💻 Tech Stack & Requirements

- **Backend:** Python (version 3.8 or above), Flask Framework
- **Database:** SQLite3 (embedded file-based database, zero server installation required)
- **Frontend:** Semantic HTML5, Vanilla CSS3 (Custom Variables, Flexbox, Grid), JavaScript (ES6, Fetch API)
- **Icons:** Lucide Icons CDN

---

## 🚀 Step-by-Step Installation & Run Guide

Follow these simple steps to set up and execute the application locally:

### Step 1: Clone or Copy Project Files
Ensure all project folders and files are placed in a single directory on your system.

### Step 2: Install Dependencies
Open your command terminal (Command Prompt or PowerShell on Windows, Terminal on macOS/Linux) inside the project directory and install Flask:

```bash
pip install -r requirements.txt
```

### Step 3: Run the Application
Start the Flask server by running the main controller:

```bash
python app.py
```

Upon launching, the console will print:
```text
Initializing SQLite Database...
Database tables initialized successfully.
 * Running on http://127.0.0.1:5000
 (Press CTRL+C to quit)
```

### Step 4: Access in the Web Browser
Open your web browser and navigate to:
`http://127.0.0.1:5000`

---

## 📊 Database Schema Details
On start-up, a SQLite database file named `todo.db` is auto-generated in the project root with the following tables:
- **`users`**: Manages member logins. Contains `id` (PK), `username` (Unique), `password_hash`, and `created_at`.
- **`tasks`**: Manages task details. Contains `id` (PK), `user_id` (FK), `title`, `description`, `priority`, `due_date`, `status`, and `created_at`.
