# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a full-stack todo list application with a Flask REST backend and an embedded HTML/JavaScript frontend. The application provides task management with categorization, urgency levels, due dates, and persistence to SQLite. Tasks are synced between the browser, local storage, and a server database for reliability.

## Architecture

### Backend: Flask REST API (todo-list.py)

The Flask server provides REST endpoints for complete task CRUD operations:

- **GET /api/tasks**: Retrieve all tasks from SQLite database
- **POST /api/tasks**: Create a new task
- **PUT /api/tasks/<id>**: Update an existing task
- **DELETE /api/tasks/<id>**: Delete a task
- **GET /api/health**: Health check endpoint
- **GET /**: Serve the HTML frontend

**Key Design Points:**
- Uses SQLite for persistent storage (tasks.db)
- CORS enabled for local development
- Implements optimistic UI updates (client updates immediately, syncs to server in background)
- Fallback to localStorage if server is unavailable
- All database rows converted to dictionaries via `sqlite3.Row` factory
- Task fields: id, text, category, urgency, dueDate, completed, created_at

### Frontend: Single-page Application (todo-list.html)

Self-contained HTML file with embedded CSS and JavaScript. The app synchronizes with the server but maintains full functionality offline via localStorage.

**Key Sections:**
1. **Theme System** (Lines 9-32): CSS variables for light/dark mode switching via `data-theme` attribute
2. **Responsive Layout** (Lines 57-227): Flexbox-based design that converts table to card layout on mobile (≤768px breakpoint)
3. **RTL Support** (Lines 131-145, 279-290, 529-545): Full right-to-left language support via `dir` attribute
4. **Task Table Display** (Lines 255-574): Responsive table rendering with sorting and filtering
5. **JavaScript Logic** (Lines 840-1432): Core application state management and UI interactions

## Development Workflow

### Starting the Application

```bash
python todo-list.py
```

This starts the Flask development server at `http://localhost:5000` and initializes the SQLite database if it doesn't exist.

### Key Commands

**Check application health:**
```bash
curl http://localhost:5000/api/health
```

**Fetch all tasks:**
```bash
curl http://localhost:5000/api/tasks
```

**Create a task:**
```bash
curl -X POST http://localhost:5000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{"id": 1234567890, "text": "Task", "category": "work", "urgency": "high", "dueDate": "2025-12-25", "completed": false}'
```

## State Management Architecture

The application uses a **multi-tier persistence strategy**:

1. **In-Memory State**: `tasks` array in JavaScript holds current task list
2. **Local Storage**: `localStorage.getItem('todos')` persists tasks offline
3. **Server Database**: SQLite database via Flask API
4. **UI Rendering**: `renderTasks()` function updates DOM from in-memory state

**Data Flow:**
- User adds task → Update `tasks` array → Call `renderTasks()` → Call `saveTasks()` to localStorage → Background fetch to server
- Server responds with all tasks on app load → Overwrite `tasks` array → Fall back to localStorage on error
- All server updates are fire-and-forget (errors logged to console, don't block UI)

## Core JavaScript Functions

**Data Loading & Initialization:**
- `loadTasksFromServer()`: Fetches tasks from API, falls back to localStorage
- `initializeApp()`: Sets date constraints, applies saved theme/direction, loads tasks
- `saveTasks()`: Persists `tasks` array to localStorage

**Task Operations:**
- `addTask()`: Creates task with validation, immediate UI update + background server sync
- `toggleTask(id)`: Toggles completion, triggers celebration when all complete
- `deleteTask(id)`: Removes task with immediate UI update
- `clearAllTasks()`: Deletes all tasks with confirmation, syncs each deletion to server

**Rendering & Display:**
- `renderTasks()`: Renders sorted task table with filtering, sorting rules:
  1. Overdue tasks first
  2. Then by urgency (urgent → low)
  3. Then incomplete tasks before completed
  4. Finally by creation time (newer last)
- `formatDate(dateString)`: Converts YYYY-MM-DD to readable format
- `escapeHtml(text)`: Prevents XSS via `textContent` assignment

**Utilities:**
- `validateDueDate(dateString)`: Ensures due date isn't in past
- `isOverdue(dueDate)`: Checks if task past its due date
- `getUrgencyPriority(urgency)`: Maps urgency level to numeric priority

**Theme & Direction:**
- `toggleTheme()`: Switches light/dark mode via `data-theme` attribute
- `toggleDirection()`: Switches LTR/RTL via `dir` attribute
- Both persist to localStorage

**Effects:**
- `showCompletionEmoji(taskElement)`: Animates clapping emoji on completion
- `triggerCelebration()`: Shows falling emoji animation when all tasks complete

## Database Schema

```sql
CREATE TABLE tasks (
    id INTEGER PRIMARY KEY,
    text TEXT NOT NULL,
    category TEXT NOT NULL,           -- 'private', 'work', 'family', 'study'
    urgency TEXT NOT NULL,            -- 'urgent', 'high', 'medium', 'low'
    dueDate TEXT NOT NULL,            -- YYYY-MM-DD format
    completed INTEGER NOT NULL DEFAULT 0,  -- 0 or 1 (stored as integer)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

## Common Development Tasks

**To add a new task category:**
1. Add option to `#categorySelect` in HTML (line 781-786)
2. Add corresponding CSS class `.category-[name]` with color styling (follow pattern at lines 400-417)
3. No backend changes needed—category is just a string field

**To add urgency level:**
1. Add option to `#urgencySelect` in HTML (line 788-793)
2. Add CSS class `.urgency-[name]` with styling (follow pattern at lines 432-454)
3. Update `getUrgencyPriority()` map (lines 1225-1233) to assign numeric priority
4. No backend changes needed

**To modify sorting behavior:**
Edit the sort logic in `renderTasks()` (lines 1264-1282). Sort function compares task pairs and returns -1, 0, or 1 to control order.

**To handle server errors:**
All API calls use `.catch()` and log to console. For UI feedback, add `showError()` function and update catch blocks in `addTask()`, `deleteTask()`, `clearAllTasks()`, `toggleTask()`, `loadTasksFromServer()`.

## Important Implementation Details

- **Date handling**: Uses YYYY-MM-DD string format throughout; dates are normalized to midnight for comparison
- **XSS prevention**: Task text escaped via `escapeHtml()` before DOM insertion
- **Responsive design breakpoints**: 480px (mobile), 768px (tablet)
- **localStorage keys**: `todos` (task array), `theme` (light/dark), `direction` (ltr/rtl)
- **Server errors don't crash UI**: All Promise rejections caught, async operations don't block
- **Task ID generation**: Uses `Date.now()` timestamp for uniqueness
- **Checkbox state**: Uses HTML inline `onchange` handler (line 1312) not event listeners
