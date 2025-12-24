#!/usr/bin/env python3
"""
Todo List Application - Flask Backend with SQLite Database
Provides REST API endpoints for managing tasks and persisting them to SQLite database
"""

import sys
import io
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import sqlite3
import os
from datetime import datetime
import json
import pandas as pd

app = Flask(__name__)
CORS(app)  # Enable CORS for local development

# Database configuration
DB_PATH = 'tasks.db'

# ============================================================================
# DATABASE INITIALIZATION AND CONNECTION MANAGEMENT
# ============================================================================

def init_db():
    """
    Initialize SQLite database and create tasks table if it doesn't exist.
    This function is called on application startup.
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Create tasks table with all required fields
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY,
            text TEXT NOT NULL,
            category TEXT NOT NULL,
            urgency TEXT NOT NULL,
            dueDate TEXT NOT NULL,
            completed INTEGER NOT NULL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.commit()
    conn.close()
    print(f"[OK] Database initialized at {DB_PATH}")


def get_db_connection():
    """
    Create and return a database connection with row factory enabled.
    This ensures rows are returned as dictionaries instead of tuples.
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Return rows as dictionaries
    return conn


# ============================================================================
# ROUTE: SERVE HTML FILE
# ============================================================================

@app.route('/')
def serve_html():
    """
    Serve the todo-list.html file when user navigates to root URL.
    This allows the Flask server to serve both the frontend and API.
    """
    return send_from_directory('.', 'todo-list.html')


# ============================================================================
# API ENDPOINTS - TASK MANAGEMENT
# ============================================================================

@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    """
    GET /api/tasks

    Retrieve all tasks from the SQLite database.
    Returns a JSON array of task objects sorted by most recent first.

    Response: [
        {
            'id': 1234567890,
            'text': 'Task description',
            'category': 'work',
            'urgency': 'high',
            'dueDate': '2025-12-25',
            'completed': False
        }, ...
    ]
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    # Query all tasks, ordered by ID descending (most recent first)
    cursor.execute('SELECT * FROM tasks ORDER BY id DESC')
    tasks = cursor.fetchall()
    conn.close()

    # Convert database rows to list of dictionaries
    tasks_list = []
    for task in tasks:
        tasks_list.append({
            'id': task['id'],
            'text': task['text'],
            'category': task['category'],
            'urgency': task['urgency'],
            'dueDate': task['dueDate'],
            'completed': bool(task['completed'])
        })

    return jsonify(tasks_list), 200


@app.route('/api/tasks', methods=['POST'])
def create_task():
    """
    POST /api/tasks

    Create a new task in the SQLite database.
    Expects JSON payload with task details from the frontend.

    Request payload: {
        'id': 1234567890,
        'text': 'Task description',
        'category': 'work',
        'urgency': 'high',
        'dueDate': '2025-12-25',
        'completed': False
    }

    Response: {'success': True, 'id': 1234567890}
    """
    try:
        task_data = request.json

        # Validate required fields
        required_fields = ['id', 'text', 'category', 'urgency', 'dueDate']
        if not all(field in task_data for field in required_fields):
            return jsonify({'error': 'Missing required fields'}), 400

        conn = get_db_connection()
        cursor = conn.cursor()

        # Insert task into database
        cursor.execute('''
            INSERT INTO tasks (id, text, category, urgency, dueDate, completed)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            task_data['id'],
            task_data['text'],
            task_data['category'],
            task_data['urgency'],
            task_data['dueDate'],
            1 if task_data.get('completed', False) else 0
        ))

        conn.commit()
        conn.close()

        return jsonify({'success': True, 'id': task_data['id']}), 201

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    """
    PUT /api/tasks/<task_id>

    Update an existing task in the SQLite database.
    Expects JSON payload with updated task details.

    Request payload: {
        'text': 'Updated description',
        'category': 'work',
        'urgency': 'medium',
        'dueDate': '2025-12-26',
        'completed': True
    }

    Response: {'success': True}
    """
    try:
        task_data = request.json

        conn = get_db_connection()
        cursor = conn.cursor()

        # Update task in database
        cursor.execute('''
            UPDATE tasks
            SET text = ?, category = ?, urgency = ?, dueDate = ?, completed = ?
            WHERE id = ?
        ''', (
            task_data.get('text'),
            task_data.get('category'),
            task_data.get('urgency'),
            task_data.get('dueDate'),
            1 if task_data.get('completed', False) else 0,
            task_id
        ))

        conn.commit()
        conn.close()

        return jsonify({'success': True}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    """
    DELETE /api/tasks/<task_id>

    Delete a task from the SQLite database by ID.

    Response: {'success': True}
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Delete task from database
        cursor.execute('DELETE FROM tasks WHERE id = ?', (task_id,))

        conn.commit()
        conn.close()

        return jsonify({'success': True}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================================================
# ANALYSIS ENDPOINT
# ============================================================================

@app.route('/api/analysis', methods=['POST'])
def analyze_tasks():
    """
    POST /api/analysis

    Analyzes all tasks from the database and returns statistics.
    Calculates urgency breakdown, category breakdown, due date analysis,
    and identifies the next priority task.

    Response: {
        'total_tasks': 10,
        'completed_tasks': 3,
        'incomplete_tasks': 7,
        'completion_percentage': 30.0,
        'urgency_breakdown': {'urgent': 1, 'high': 4, 'medium': 2, 'low': 3},
        'category_breakdown': {'work': 4, 'study': 3, 'private': 3},
        'due_date_analysis': {
            'overdue': 3,
            'due_today': 2,
            'due_soon': 2,
            'future': 0
        },
        'next_action': {...},
        'overdue_tasks': [...]
    }
    """
    try:
        conn = get_db_connection()

        # Read tasks into DataFrame
        df = pd.read_sql_query('SELECT * FROM tasks', conn)
        conn.close()

        if len(df) == 0:
            return jsonify({
                'total_tasks': 0,
                'completed_tasks': 0,
                'incomplete_tasks': 0,
                'completion_percentage': 0,
                'urgency_breakdown': {'urgent': 0, 'high': 0, 'medium': 0, 'low': 0},
                'category_breakdown': {},
                'due_date_analysis': {'overdue': 0, 'due_today': 0, 'due_soon': 0, 'future': 0},
                'next_action': None,
                'overdue_tasks': []
            }), 200

        # Convert data types
        df['completed'] = df['completed'].astype(bool)
        df['dueDate'] = pd.to_datetime(df['dueDate'], errors='coerce')

        # Basic statistics
        total_tasks = len(df)
        completed_tasks = df['completed'].sum()
        incomplete_tasks = total_tasks - completed_tasks
        completion_percentage = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0

        # Urgency breakdown
        urgency_counts = df['urgency'].value_counts().to_dict()
        urgency_breakdown = {
            'urgent': int(urgency_counts.get('urgent', 0)),
            'high': int(urgency_counts.get('high', 0)),
            'medium': int(urgency_counts.get('medium', 0)),
            'low': int(urgency_counts.get('low', 0))
        }

        # Category breakdown
        category_counts = {str(k): int(v) for k, v in df['category'].value_counts().to_dict().items()}

        # Due date analysis
        today = datetime.now().date()
        incomplete_df = df[~df['completed']].copy()
        incomplete_df['dueDate_date'] = incomplete_df['dueDate'].dt.date

        overdue_count = len(incomplete_df[incomplete_df['dueDate_date'] < today])
        due_today_count = len(incomplete_df[incomplete_df['dueDate_date'] == today])
        due_soon_count = len(incomplete_df[
            (incomplete_df['dueDate_date'] > today) &
            (incomplete_df['dueDate_date'] <= pd.Timestamp(today).date() + pd.Timedelta(days=7))
        ])
        future_count = len(incomplete_df[incomplete_df['dueDate_date'] > (pd.Timestamp(today).date() + pd.Timedelta(days=7))])

        due_date_analysis = {
            'overdue': overdue_count,
            'due_today': due_today_count,
            'due_soon': due_soon_count,
            'future': future_count
        }

        # Find next action (closest due date among incomplete tasks)
        next_action = None
        overdue_tasks = []

        if len(incomplete_df) > 0:
            closest_idx = incomplete_df['dueDate'].idxmin()
            closest_task = df.loc[closest_idx]
            closest_due = closest_task['dueDate'].date()
            days_until = (closest_due - today).days

            status = ""
            if days_until < 0:
                status = f"OVERDUE by {abs(days_until)} days"
            elif days_until == 0:
                status = "DUE TODAY"
            else:
                status = f"Due in {days_until} days"

            next_action = {
                'id': int(closest_task['id']),
                'text': str(closest_task['text']),
                'category': str(closest_task['category']),
                'urgency': str(closest_task['urgency']),
                'due_date': str(closest_due),
                'status': status
            }

            # Get overdue tasks
            overdue_df = incomplete_df[incomplete_df['dueDate_date'] < today]
            for idx, task in overdue_df.iterrows():
                days_overdue = int((today - task['dueDate_date']).days)
                overdue_tasks.append({
                    'id': int(task['id']),
                    'text': str(task['text']),
                    'category': str(task['category']),
                    'urgency': str(task['urgency']),
                    'due_date': str(task['dueDate_date']),
                    'days_overdue': days_overdue
                })

        return jsonify({
            'total_tasks': int(total_tasks),
            'completed_tasks': int(completed_tasks),
            'incomplete_tasks': int(incomplete_tasks),
            'completion_percentage': float(completion_percentage),
            'urgency_breakdown': urgency_breakdown,
            'category_breakdown': category_counts,
            'due_date_analysis': due_date_analysis,
            'next_action': next_action,
            'overdue_tasks': overdue_tasks
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================================================
# HEALTH CHECK ENDPOINT
# ============================================================================

@app.route('/api/health', methods=['GET'])
def health_check():
    """
    GET /api/health

    Health check endpoint to verify the server is running.
    Returns status and timestamp.
    """
    return jsonify({
        'status': 'ok',
        'timestamp': datetime.now().isoformat(),
        'database': 'sqlite3',
        'db_path': DB_PATH
    }), 200


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors - route not found"""
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors - server error"""
    return jsonify({'error': 'Internal server error'}), 500


# ============================================================================
# APPLICATION ENTRY POINT
# ============================================================================

if __name__ == '__main__':
    # Initialize database on startup
    init_db()

    # Print startup information
    print("\n" + "="*60)
    print("[OK] Todo List Application - Flask Backend")
    print("="*60)
    print("[*] Starting Flask server...")
    print(f"[OK] Database: {DB_PATH}")
    print("\nAccess the application at: http://localhost:5000")
    print("\nAvailable API Endpoints:")
    print("  GET    /api/tasks          - Get all tasks")
    print("  POST   /api/tasks          - Create new task")
    print("  PUT    /api/tasks/<id>     - Update task")
    print("  DELETE /api/tasks/<id>     - Delete task")
    print("  POST   /api/analysis       - Analyze tasks")
    print("  GET    /api/health         - Health check")
    print("="*60 + "\n")

    # Run Flask development server
    app.run(debug=True, host='0.0.0.0', port=5000)
