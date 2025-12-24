#!/usr/bin/env python3
"""
Task Analysis Report Generator
Analyzes task database and generates visualizations and insights
"""

import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import os
import sys

# Fix Unicode encoding on Windows
if sys.stdout.encoding != 'utf-8':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Set style for better-looking plots
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (14, 10)

# Database path
DB_PATH = 'tasks.db'

print("="*70)
print("TASK ANALYSIS REPORT GENERATOR")
print("="*70)
print()

# ============================================================================
# 1. READ DATA FROM DATABASE
# ============================================================================

print("[*] Loading tasks from database...")

try:
    # Read data from SQLite using Pandas
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query('SELECT * FROM tasks', conn)
    conn.close()

    print(f"[OK] Successfully loaded {len(df)} tasks from database")
    print()
except Exception as e:
    print(f"[ERROR] Error reading database: {e}")
    exit(1)

# ============================================================================
# 2. DATA PREPARATION
# ============================================================================

print("[*] Preparing data for analysis...")

# Convert data types
df['completed'] = df['completed'].astype(bool)
df['created_at'] = pd.to_datetime(df['created_at'], errors='coerce')
df['dueDate'] = pd.to_datetime(df['dueDate'], errors='coerce')

# Display first few records
print("\nDatabase Preview (first 5 records):")
print(df[['id', 'text', 'category', 'urgency', 'dueDate', 'completed']].head())
print()

# ============================================================================
# 3. BASIC STATISTICS
# ============================================================================

print("[STATS] TASK STATISTICS")
print("-" * 70)

total_tasks = len(df)
completed_tasks = df['completed'].sum()
incomplete_tasks = total_tasks - completed_tasks
completion_percentage = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0

print(f"Total Tasks:           {total_tasks}")
print(f"Completed Tasks:       {completed_tasks}")
print(f"Incomplete Tasks:      {incomplete_tasks}")
print(f"Completion Rate:       {completion_percentage:.1f}%")
print()

# ============================================================================
# 4. URGENCY BREAKDOWN
# ============================================================================

print("[URGENCY] URGENCY BREAKDOWN")
print("-" * 70)

urgency_counts = df['urgency'].value_counts().sort_values(ascending=False)
urgency_order = ['urgent', 'high', 'medium', 'low']
urgency_display = {
    'urgent': 'Urgent',
    'high': 'High',
    'medium': 'Medium',
    'low': 'Low'
}

for level in urgency_order:
    if level in urgency_counts.index:
        count = urgency_counts[level]
        percentage = (count / total_tasks * 100)
        print(f"{urgency_display[level]:12} Tasks:  {count:3d} ({percentage:5.1f}%)")

print()

# ============================================================================
# 5. CATEGORY BREAKDOWN
# ============================================================================

print("[CATEGORY] CATEGORY BREAKDOWN")
print("-" * 70)

category_counts = df['category'].value_counts().sort_values(ascending=False)
for category, count in category_counts.items():
    percentage = (count / total_tasks * 100)
    print(f"{category.title():12} Tasks:  {count:3d} ({percentage:5.1f}%)")

print()

# ============================================================================
# 6. DUE DATE ANALYSIS
# ============================================================================

print("[DUE DATE] DUE DATE ANALYSIS")
print("-" * 70)

today = datetime.now().date()

# Find overdue, due soon, and future tasks
incomplete_df = df[~df['completed']]

if len(incomplete_df) > 0:
    incomplete_df_copy = incomplete_df.copy()
    incomplete_df_copy['dueDate_date'] = incomplete_df_copy['dueDate'].dt.date

    overdue = incomplete_df_copy[incomplete_df_copy['dueDate_date'] < today]
    due_today = incomplete_df_copy[incomplete_df_copy['dueDate_date'] == today]
    due_soon = incomplete_df_copy[
        (incomplete_df_copy['dueDate_date'] > today) &
        (incomplete_df_copy['dueDate_date'] <= pd.Timestamp(today).date() + pd.Timedelta(days=7))
    ]
    future = incomplete_df_copy[incomplete_df_copy['dueDate_date'] > (pd.Timestamp(today).date() + pd.Timedelta(days=7))]

    print(f"Overdue Tasks:         {len(overdue)}")
    print(f"Due Today:             {len(due_today)}")
    print(f"Due in Next 7 Days:    {len(due_soon)}")
    print(f"Due Later:             {len(future)}")
    print()

    # Find closest due date
    if len(incomplete_df_copy) > 0:
        closest_task_idx = incomplete_df_copy['dueDate'].idxmin()
        closest_task = df.loc[closest_task_idx]
        closest_due = closest_task['dueDate'].date()
        days_until = (closest_due - today).days

        print(f"[ACTION] NEXT ACTION REQUIRED")
        print("-" * 70)
        print(f"Task:                  {closest_task['text']}")
        print(f"Urgency:               {urgency_display.get(closest_task['urgency'], 'Unknown')}")
        print(f"Category:              {closest_task['category'].title()}")
        print(f"Due Date:              {closest_due}")

        if days_until < 0:
            print(f"Status:                [WARNING] OVERDUE by {abs(days_until)} days")
        elif days_until == 0:
            print(f"Status:                [URGENT] DUE TODAY")
        else:
            print(f"Status:                Due in {days_until} days")
        print()
else:
    print("No incomplete tasks")
    print()

# ============================================================================
# 7. CREATE VISUALIZATIONS
# ============================================================================

print("[VIZ] Generating visualizations...")

fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle('Task Analysis Dashboard', fontsize=16, fontweight='bold')

# --- Plot 1: Total Tasks vs Completed ---
ax1 = axes[0, 0]
tasks_status = [incomplete_tasks, completed_tasks]
colors = ['#FF6B6B', '#51CF66']
wedges, texts, autotexts = ax1.pie(
    tasks_status,
    labels=['Incomplete', 'Completed'],
    autopct='%1.1f%%',
    colors=colors,
    startangle=90,
    textprops={'fontsize': 11, 'weight': 'bold'}
)
ax1.set_title('Task Completion Status', fontsize=12, fontweight='bold', pad=20)

# --- Plot 2: Urgency Distribution ---
ax2 = axes[0, 1]
urgency_data = df['urgency'].value_counts().reindex(urgency_order, fill_value=0)
urgency_colors = ['#DC2626', '#EA580C', '#CA8A04', '#16A34A']
bars = ax2.bar(
    [urgency_display[u] for u in urgency_order],
    [urgency_data[u] for u in urgency_order],
    color=urgency_colors,
    edgecolor='black',
    linewidth=1.5
)
ax2.set_title('Tasks by Urgency Level', fontsize=12, fontweight='bold', pad=20)
ax2.set_ylabel('Number of Tasks', fontsize=10, fontweight='bold')
ax2.set_ylim(0, max(urgency_data) * 1.15)

# Add value labels on bars
for bar in bars:
    height = bar.get_height()
    if height > 0:
        ax2.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(height)}',
                ha='center', va='bottom', fontweight='bold', fontsize=10)

# --- Plot 3: Category Distribution ---
ax3 = axes[1, 0]
category_data = df['category'].value_counts()
category_colors = plt.cm.Set3(range(len(category_data)))
bars = ax3.barh(
    [c.title() for c in category_data.index],
    category_data.values,
    color=category_colors,
    edgecolor='black',
    linewidth=1.5
)
ax3.set_title('Tasks by Category', fontsize=12, fontweight='bold', pad=20)
ax3.set_xlabel('Number of Tasks', fontsize=10, fontweight='bold')

# Add value labels on bars
for bar in bars:
    width = bar.get_width()
    if width > 0:
        ax3.text(width, bar.get_y() + bar.get_height()/2.,
                f' {int(width)}',
                ha='left', va='center', fontweight='bold', fontsize=10)

# --- Plot 4: Summary Statistics ---
ax4 = axes[1, 1]
ax4.axis('off')

summary_text = f"""
SUMMARY STATISTICS

Total Tasks:                {total_tasks}
Completed:                  {completed_tasks}
Incomplete:                 {incomplete_tasks}
Completion Rate:            {completion_percentage:.1f}%

URGENCY BREAKDOWN
Urgent:                     {urgency_data.get('urgent', 0)}
High:                       {urgency_data.get('high', 0)}
Medium:                     {urgency_data.get('medium', 0)}
Low:                        {urgency_data.get('low', 0)}

NEXT ACTION
"""

if len(incomplete_df) > 0:
    closest_task_idx = incomplete_df_copy['dueDate'].idxmin()
    closest_task = df.loc[closest_task_idx]
    summary_text += f"Task: {closest_task['text'][:30]}...\nDue: {closest_task['dueDate'].date()}"
else:
    summary_text += "No incomplete tasks"

ax4.text(0.05, 0.95, summary_text, transform=ax4.transAxes,
        fontsize=10, verticalalignment='top', fontfamily='monospace',
        bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

plt.tight_layout()

# Save visualization
output_file = 'task_analysis_report.png'
plt.savefig(output_file, dpi=300, bbox_inches='tight')
print(f"[OK] Visualization saved as '{output_file}'")

# ============================================================================
# 8. GENERATE TEXT REPORT
# ============================================================================

print("[*] Generating text report...")

report_file = 'task_analysis_report.txt'
with open(report_file, 'w') as f:
    f.write("="*70 + "\n")
    f.write("TASK ANALYSIS REPORT\n")
    f.write("="*70 + "\n")
    f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    f.write("\n")

    f.write("[STATS] TASK STATISTICS\n")
    f.write("-" * 70 + "\n")
    f.write(f"Total Tasks:           {total_tasks}\n")
    f.write(f"Completed Tasks:       {completed_tasks}\n")
    f.write(f"Incomplete Tasks:      {incomplete_tasks}\n")
    f.write(f"Completion Rate:       {completion_percentage:.1f}%\n")
    f.write("\n")

    f.write("[URGENCY] URGENCY BREAKDOWN\n")
    f.write("-" * 70 + "\n")
    for level in urgency_order:
        if level in urgency_counts.index:
            count = urgency_counts[level]
            percentage = (count / total_tasks * 100)
            f.write(f"{urgency_display[level]:12} Tasks:  {count:3d} ({percentage:5.1f}%)\n")
    f.write("\n")

    f.write("[CATEGORY] CATEGORY BREAKDOWN\n")
    f.write("-" * 70 + "\n")
    for category, count in category_counts.items():
        percentage = (count / total_tasks * 100)
        f.write(f"{category.title():12} Tasks:  {count:3d} ({percentage:5.1f}%)\n")
    f.write("\n")

    f.write("[DUE DATE] DUE DATE ANALYSIS\n")
    f.write("-" * 70 + "\n")
    if len(incomplete_df) > 0:
        f.write(f"Overdue Tasks:         {len(overdue)}\n")
        f.write(f"Due Today:             {len(due_today)}\n")
        f.write(f"Due in Next 7 Days:    {len(due_soon)}\n")
        f.write(f"Due Later:             {len(future)}\n")
        f.write("\n")

        if len(overdue) > 0:
            f.write("OVERDUE TASKS:\n")
            for idx, row in overdue.iterrows():
                days_overdue = (today - row['dueDate_date']).days
                f.write(f"  • {row['text']} ({days_overdue} days overdue)\n")
            f.write("\n")

        f.write("[ACTION] NEXT ACTION REQUIRED\n")
        f.write("-" * 70 + "\n")
        closest_task_idx = incomplete_df_copy['dueDate'].idxmin()
        closest_task = df.loc[closest_task_idx]
        closest_due = closest_task['dueDate'].date()
        days_until = (closest_due - today).days

        f.write(f"Task:                  {closest_task['text']}\n")
        f.write(f"Urgency:               {urgency_display.get(closest_task['urgency'], 'Unknown')}\n")
        f.write(f"Category:              {closest_task['category'].title()}\n")
        f.write(f"Due Date:              {closest_due}\n")

        if days_until < 0:
            f.write(f"Status:                [WARNING] OVERDUE by {abs(days_until)} days\n")
        elif days_until == 0:
            f.write(f"Status:                [URGENT] DUE TODAY\n")
        else:
            f.write(f"Status:                Due in {days_until} days\n")
    else:
        f.write("No incomplete tasks\n")
    f.write("\n")

    f.write("=" * 70 + "\n")
    f.write("END OF REPORT\n")
    f.write("=" * 70 + "\n")

print(f"[OK] Text report saved as '{report_file}'")
print()

# ============================================================================
# 9. DISPLAY COMPLETION SUMMARY
# ============================================================================

print("="*70)
print("[OK] ANALYSIS COMPLETE")
print("="*70)
print(f"\nGenerated Files:")
print(f"  1. {output_file} - Visual dashboard with charts")
print(f"  2. {report_file} - Detailed text report")
print()
