from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash, make_response
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import csv
import io
import re
from datetime import datetime
from database import get_db_connection, init_db

app = Flask(__name__)
# Secure session key configuration
app.secret_key = 'todo_app_secure_academic_project_key_2026'

# Ensure the database tables exist on server startup
init_db()

# --- HELPER FUNCTIONS & DECORATORS ---

def login_required(f):
    """
    Decorator to protect routes that require authentication.
    Redirects to login page if session user_id is missing.
    For JSON API endpoints, returns a 401 error.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            # If request expects JSON (typically API endpoints starting with /api)
            if request.path.startswith('/api/'):
                return jsonify({'error': 'Unauthorized. Please login.'}), 401
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def validate_username(username):
    """
    Validates username format (alphanumeric and underscores, 3-20 chars).
    """
    return bool(re.match(r'^[a-zA-Z0-9_]{3,20}$', username))

def validate_password(password):
    """
    Validates password strength (minimum 6 characters).
    """
    return len(password) >= 6

# --- PAGE ROUTING CONTROLLERS ---

@app.route('/')
def index():
    """
    Root URL. Redirects to dashboard if logged in, otherwise to login page.
    """
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    """
    Handles user registration.
    Performs input validation and hashes passwords securely.
    """
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        # Input Validations
        if not username or not password or not confirm_password:
            flash('All fields are required!', 'error')
            return render_template('register.html')
        
        if not validate_username(username):
            flash('Username must be 3-20 characters long and contain only letters, numbers, or underscores.', 'error')
            return render_template('register.html')

        if not validate_password(password):
            flash('Password must be at least 6 characters long.', 'error')
            return render_template('register.html')

        if password != confirm_password:
            flash('Passwords do not match!', 'error')
            return render_template('register.html')

        # Insert user into database
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            hashed_pw = generate_password_hash(password)
            cursor.execute(
                "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                (username, hashed_pw)
            )
            conn.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username already exists. Please choose a different one.', 'error')
        except Exception as e:
            flash('An error occurred during registration. Please try again.', 'error')
            print(f"Error in register: {e}")
        finally:
            conn.close()

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """
    Handles user login.
    Verifies user credentials and starts session.
    """
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        if not username or not password:
            flash('Please enter both username and password.', 'error')
            return render_template('login.html')

        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
            user = cursor.fetchone()

            if user and check_password_hash(user['password_hash'], password):
                # Setup session
                session['user_id'] = user['id']
                session['username'] = user['username']
                return redirect(url_for('dashboard'))
            else:
                flash('Invalid username or password.', 'error')
        except Exception as e:
            flash('An error occurred during login.', 'error')
            print(f"Error in login: {e}")
        finally:
            conn.close()

    return render_template('login.html')

@app.route('/logout')
def logout():
    """
    Logs out the user and clears session values.
    """
    session.clear()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    """
    Renders the tasks dashboard.
    Initial stats are calculated for layout rendering.
    """
    return render_template('dashboard.html', username=session['username'])

# --- TASK RESTFUL API ENDPOINTS (AJAX ACTIONS) ---

@app.route('/api/tasks', methods=['GET'])
@login_required
def get_tasks():
    """
    Fetches tasks for the logged-in user.
    Supports query parameters:
      - search: string filter on title/description
      - status: 'All', 'Pending', 'Completed'
      - priority: 'All', 'High', 'Medium', 'Low'
      - sort: 'due_date_asc', 'due_date_desc', 'priority_desc', 'created_at_desc'
    """
    user_id = session['user_id']
    search = request.args.get('search', '').strip()
    status = request.args.get('status', 'All').strip()
    priority = request.args.get('priority', 'All').strip()
    sort = request.args.get('sort', 'created_at_desc').strip()

    query = "SELECT * FROM tasks WHERE user_id = ?"
    params = [user_id]

    # Search filter
    if search:
        query += " AND (title LIKE ? OR description LIKE ?)"
        params.extend([f"%{search}%", f"%{search}%"])

    # Status filter
    if status != 'All':
        query += " AND status = ?"
        params.append(status)

    # Priority filter
    if priority != 'All':
        query += " AND priority = ?"
        params.append(priority)

    # Sorting
    if sort == 'due_date_asc':
        # Push empty/null due dates to the end
        query += " ORDER BY CASE WHEN due_date IS NULL OR due_date = '' THEN 1 ELSE 0 END, due_date ASC"
    elif sort == 'due_date_desc':
        query += " ORDER BY CASE WHEN due_date IS NULL OR due_date = '' THEN 1 ELSE 0 END, due_date DESC"
    elif sort == 'priority_desc':
        # Custom ordering: High -> Medium -> Low
        query += """ ORDER BY 
            CASE priority 
                WHEN 'High' THEN 1 
                WHEN 'Medium' THEN 2 
                WHEN 'Low' THEN 3 
                ELSE 4 
            END ASC"""
    else: # Default: created_at_desc
        query += " ORDER BY created_at DESC"

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(query, params)
        tasks = cursor.fetchall()
        
        # Convert sqlite Row objects to normal dictionaries
        tasks_list = []
        for task in tasks:
            tasks_list.append({
                'id': task['id'],
                'title': task['title'],
                'description': task['description'],
                'priority': task['priority'],
                'due_date': task['due_date'],
                'status': task['status'],
                'created_at': task['created_at']
            })
            
        return jsonify({'tasks': tasks_list})
    except Exception as e:
        print(f"Error getting tasks: {e}")
        return jsonify({'error': 'Failed to retrieve tasks.'}), 500
    finally:
        conn.close()

@app.route('/api/tasks', methods=['POST'])
@login_required
def create_task():
    """
    Creates a new task.
    Validates input and saves it to the user's list.
    """
    data = request.get_json() or {}
    title = data.get('title', '').strip()
    description = data.get('description', '').strip()
    priority = data.get('priority', 'Medium').strip()
    due_date = data.get('due_date', '').strip() # Expect YYYY-MM-DDTHH:MM or empty

    if not title:
        return jsonify({'error': 'Task title is required.'}), 400

    if priority not in ['High', 'Medium', 'Low']:
        priority = 'Medium'

    # Clean empty strings for due_date
    if not due_date:
        due_date = None

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO tasks (user_id, title, description, priority, due_date, status) 
               VALUES (?, ?, ?, ?, ?, 'Pending')""",
            (session['user_id'], title, description, priority, due_date)
        )
        conn.commit()
        return jsonify({'success': 'Task created successfully.'}), 201
    except Exception as e:
        print(f"Error creating task: {e}")
        return jsonify({'error': 'Failed to create task.'}), 500
    finally:
        conn.close()

@app.route('/api/tasks/<int:task_id>', methods=['PUT'])
@login_required
def update_task(task_id):
    """
    Updates an existing task's details.
    """
    data = request.get_json() or {}
    title = data.get('title', '').strip()
    description = data.get('description', '').strip()
    priority = data.get('priority', 'Medium').strip()
    due_date = data.get('due_date', '').strip()

    if not title:
        return jsonify({'error': 'Task title is required.'}), 400

    if priority not in ['High', 'Medium', 'Low']:
        priority = 'Medium'

    if not due_date:
        due_date = None

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        # Verify ownership before updating
        cursor.execute("SELECT id FROM tasks WHERE id = ? AND user_id = ?", (task_id, session['user_id']))
        task = cursor.fetchone()
        if not task:
            return jsonify({'error': 'Task not found or access denied.'}), 404

        cursor.execute(
            """UPDATE tasks 
               SET title = ?, description = ?, priority = ?, due_date = ? 
               WHERE id = ? AND user_id = ?""",
            (title, description, priority, due_date, task_id, session['user_id'])
        )
        conn.commit()
        return jsonify({'success': 'Task updated successfully.'})
    except Exception as e:
        print(f"Error updating task {task_id}: {e}")
        return jsonify({'error': 'Failed to update task.'}), 500
    finally:
        conn.close()

@app.route('/api/tasks/<int:task_id>/toggle', methods=['PATCH'])
@login_required
def toggle_task(task_id):
    """
    Toggles the completion status of a task between Pending and Completed.
    """
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        # Verify ownership and get current status
        cursor.execute("SELECT status FROM tasks WHERE id = ? AND user_id = ?", (task_id, session['user_id']))
        task = cursor.fetchone()
        if not task:
            return jsonify({'error': 'Task not found or access denied.'}), 404

        new_status = 'Completed' if task['status'] == 'Pending' else 'Pending'
        cursor.execute(
            "UPDATE tasks SET status = ? WHERE id = ? AND user_id = ?",
            (new_status, task_id, session['user_id'])
        )
        conn.commit()
        return jsonify({
            'success': 'Task status updated.',
            'new_status': new_status
        })
    except Exception as e:
        print(f"Error toggling task {task_id}: {e}")
        return jsonify({'error': 'Failed to update task status.'}), 500
    finally:
        conn.close()

@app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
@login_required
def delete_task(task_id):
    """
    Deletes a task from the database.
    """
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        # Verify ownership
        cursor.execute("SELECT id FROM tasks WHERE id = ? AND user_id = ?", (task_id, session['user_id']))
        task = cursor.fetchone()
        if not task:
            return jsonify({'error': 'Task not found or access denied.'}), 404

        cursor.execute("DELETE FROM tasks WHERE id = ? AND user_id = ?", (task_id, session['user_id']))
        conn.commit()
        return jsonify({'success': 'Task deleted successfully.'})
    except Exception as e:
        print(f"Error deleting task {task_id}: {e}")
        return jsonify({'error': 'Failed to delete task.'}), 500
    finally:
        conn.close()

@app.route('/export')
@login_required
def export_tasks():
    """
    Exports the user's tasks to a CSV file.
    Opens natively in Excel or similar applications.
    """
    user_id = session['user_id']
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT title, description, priority, due_date, status, created_at FROM tasks WHERE user_id = ? ORDER BY created_at DESC",
        (user_id,)
    )
    tasks = cursor.fetchall()
    conn.close()

    # Generate CSV in memory
    si = io.StringIO()
    cw = csv.writer(si)
    # Write header
    cw.writerow(['Title', 'Description', 'Priority', 'Due Date & Time', 'Status', 'Created At'])
    # Write data
    for task in tasks:
        # Format due date for friendly viewing
        due = task['due_date'] if task['due_date'] else 'N/A'
        cw.writerow([
            task['title'], 
            task['description'], 
            task['priority'], 
            due, 
            task['status'], 
            task['created_at']
        ])

    response = make_response(si.getvalue())
    filename = f"todo_list_{session['username']}_{datetime.now().strftime('%Y%m%d')}.csv"
    response.headers["Content-Disposition"] = f"attachment; filename={filename}"
    response.headers["Content-type"] = "text/csv"
    return response

# --- SYSTEM STATS API (FOR DASHBOARD COUNTERS) ---

@app.route('/api/stats', methods=['GET'])
@login_required
def get_stats():
    """
    Provides real-time statistics of tasks for the dashboard header.
    """
    user_id = session['user_id']
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # Total tasks
        cursor.execute("SELECT COUNT(*) FROM tasks WHERE user_id = ?", (user_id,))
        total = cursor.fetchone()[0]
        
        # Completed tasks
        cursor.execute("SELECT COUNT(*) FROM tasks WHERE user_id = ? AND status = 'Completed'", (user_id,))
        completed = cursor.fetchone()[0]

        # Pending tasks
        cursor.execute("SELECT COUNT(*) FROM tasks WHERE user_id = ? AND status = 'Pending'", (user_id,))
        pending = cursor.fetchone()[0]

        # High priority pending
        cursor.execute("SELECT COUNT(*) FROM tasks WHERE user_id = ? AND status = 'Pending' AND priority = 'High'", (user_id,))
        high_pending = cursor.fetchone()[0]

        # Overdue tasks (status is pending and due date is in the past)
        # Check current time
        now_str = datetime.now().strftime('%Y-%m-%dT%H:%M')
        cursor.execute(
            "SELECT COUNT(*) FROM tasks WHERE user_id = ? AND status = 'Pending' AND due_date IS NOT NULL AND due_date != '' AND due_date < ?", 
            (user_id, now_str)
        )
        overdue = cursor.fetchone()[0]

        completion_rate = round((completed / total * 100), 1) if total > 0 else 0

        return jsonify({
            'total': total,
            'completed': completed,
            'pending': pending,
            'high_pending': high_pending,
            'overdue': overdue,
            'completion_rate': completion_rate
        })
    except Exception as e:
        print(f"Error getting stats: {e}")
        return jsonify({'error': 'Failed to calculate stats.'}), 500
    finally:
        conn.close()

if __name__ == '__main__':
    # Launch application in debug mode on port 5000
    app.run(host='0.0.0.0', port=5000, debug=True)
