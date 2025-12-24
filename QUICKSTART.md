# Quick Start Guide

Get the Todo List application running in minutes.

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

## Local Development Setup

### 1. Create Virtual Environment

```bash
# On Windows
python -m venv venv
venv\Scripts\activate

# On macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the Application

```bash
python todo-list.py
```

You'll see output like:
```
============================================================
[OK] Todo List Application - Flask Backend
============================================================
[*] Starting Flask server...
[OK] Database: tasks.db

Access the application at: http://localhost:5000

Available API Endpoints:
  GET    /api/tasks          - Get all tasks
  POST   /api/tasks          - Create new task
  PUT    /api/tasks/<id>     - Update task
  DELETE /api/tasks/<id>     - Delete task
  POST   /api/analysis       - Analyze tasks
  GET    /api/health         - Health check
============================================================
```

### 4. Access the Application

Open your browser and go to:
```
http://localhost:5000
```

## Using the Application

### Main Features

1. **Add Tasks**: Enter task description, select category, urgency, and due date
2. **Edit Tasks**: Click on any task description to open the edit dialog
3. **Mark Complete**: Check the checkbox to mark tasks as complete
4. **Delete Tasks**: Click the delete button (trash icon) to remove tasks
5. **Sort Tasks**: Click column headers (Task Description, Category, Urgency, Due Date) to sort ascending/descending
6. **View Analytics**: Click the "Analytics" button to see task statistics and trends
7. **Dark Mode**: Toggle dark/light mode with the theme button

### Running Analysis

The analysis feature uses Pandas to generate comprehensive task statistics:

```bash
# From command line
python task_analysis.py
```

This creates:
- `task_analysis_report.txt` - Detailed text report
- `task_analysis_report.png` - Visual dashboard with charts

## Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed instructions on deploying to:
- Heroku
- Railway
- DigitalOcean
- Docker
- AWS and other cloud platforms

## Production Setup

### Before Deploying

1. **Create `.env` file** (do NOT commit to Git):
   ```
   FLASK_ENV=production
   SECRET_KEY=your-secret-key-here
   DATABASE_URL=sqlite:///tasks.db
   ```

2. **Update Flask Configuration** in `todo-list.py`:
   Change line 458 from:
   ```python
   app.run(debug=True, host='0.0.0.0', port=5000)
   ```

   To read from environment:
   ```python
   debug = os.getenv('FLASK_ENV') == 'development'
   app.run(debug=debug, host='0.0.0.0', port=5000)
   ```

3. **Using Gunicorn** (production server):
   ```bash
   gunicorn -w 4 -b 0.0.0.0:5000 todo-list:app
   ```

## Troubleshooting

### Port Already in Use
If port 5000 is already in use:
```bash
# Find the process using port 5000 and kill it
# Or specify a different port:
python todo-list.py  # Edit app.run(port=5001) in the code
```

### Database Issues
If you get database errors:
```bash
# Delete the old database and start fresh
rm tasks.db
python todo-list.py
```

### Module Not Found
Make sure you've activated the virtual environment and installed requirements:
```bash
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

### Cannot Find todo-list.html
Make sure you're running the command from the project root directory where `todo-list.html` is located.

## Project Structure

```
C:\tmp\ToDo-List - Server Based\
├── todo-list.py           # Flask backend server
├── todo-list.html         # Frontend application (HTML/CSS/JS)
├── task_analysis.py       # Analytics script using Pandas
├── tasks.db               # SQLite database (auto-created)
├── requirements.txt       # Python dependencies
├── Procfile              # Heroku deployment config
├── .gitignore            # Git ignore rules
├── README.md             # Full project documentation
├── DEPLOYMENT.md         # Deployment guide
├── QUICKSTART.md         # This file
└── CLAUDE.md             # Claude Code guidance document
```

## Development Commands

```bash
# Run the Flask server with auto-reload
python todo-list.py

# Run analytics analysis
python task_analysis.py

# Test API endpoints
curl http://localhost:5000/api/health
curl http://localhost:5000/api/tasks

# Format Python code (if using Black)
black todo-list.py task_analysis.py
```

## API Quick Reference

### Get All Tasks
```bash
curl http://localhost:5000/api/tasks
```

### Create Task
```bash
curl -X POST http://localhost:5000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "id": 1234567890,
    "text": "My task",
    "category": "work",
    "urgency": "high",
    "dueDate": "2025-12-25",
    "completed": false
  }'
```

### Update Task
```bash
curl -X PUT http://localhost:5000/api/tasks/1234567890 \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Updated task",
    "category": "work",
    "urgency": "high",
    "dueDate": "2025-12-25",
    "completed": true
  }'
```

### Delete Task
```bash
curl -X DELETE http://localhost:5000/api/tasks/1234567890
```

### Get Analytics
```bash
curl -X POST http://localhost:5000/api/analysis
```

## Next Steps

1. Try adding some tasks in the UI
2. Click on task descriptions to edit them
3. Click column headers to sort tasks
4. Use the Analytics button to see statistics
5. When ready, follow [DEPLOYMENT.md](DEPLOYMENT.md) to go live

## Need Help?

- Check [README.md](README.md) for detailed documentation
- Check [DEPLOYMENT.md](DEPLOYMENT.md) for hosting questions
- See [CLAUDE.md](CLAUDE.md) for codebase architecture
