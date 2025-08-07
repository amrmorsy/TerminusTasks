#!/usr/bin/env python3
"""
Persistent Task Manager CLI

A fast and efficient terminal-based task manager using SQLite for persistence.
Supports adding, listing, removing, editing, and searching tasks with colored output.
"""

import sqlite3
import os
import sys
from datetime import datetime
from typing import List, Optional, Tuple
import click
from rich.console import Console
from rich.table import Table
from rich.text import Text
from rich import box

# Initialize rich console for colored output
console = Console()

# Database file path
DB_PATH = os.path.expanduser("~/.taskmanager.db")


class TaskManager:
    """Core task management class with SQLite persistence."""
    
    VALID_STATUSES = {'pending', 'in_progress', 'completed'}
    VALID_PRIORITIES = {'low', 'medium', 'high'}
    
    def __init__(self, db_path: str = DB_PATH):
        """Initialize the task manager with database connection."""
        self.db_path = db_path
        try:
            self._init_database()
        except sqlite3.Error as e:
            raise RuntimeError(f"Failed to initialize database: {e}")
    
    def _init_database(self) -> None:
        """Initialize the SQLite database with tasks table."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS tasks (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        title TEXT NOT NULL,
                        description TEXT,
                        status TEXT DEFAULT 'pending',
                        priority TEXT DEFAULT 'medium',
                        created_at TEXT NOT NULL,
                        updated_at TEXT NOT NULL,
                        CHECK (status IN ('pending', 'in_progress', 'completed')),
                        CHECK (priority IN ('low', 'medium', 'high'))
                    )
                """)
                conn.commit()
        except sqlite3.Error as e:
            raise RuntimeError(f"Failed to create database table: {e}")
    
    def _validate_status(self, status: str) -> None:
        """Validate task status."""
        if status not in self.VALID_STATUSES:
            raise ValueError(f"Invalid status '{status}'. Must be one of: {', '.join(self.VALID_STATUSES)}")
    
    def _validate_priority(self, priority: str) -> None:
        """Validate task priority."""
        if priority not in self.VALID_PRIORITIES:
            raise ValueError(f"Invalid priority '{priority}'. Must be one of: {', '.join(self.VALID_PRIORITIES)}")
    
    def _validate_title(self, title: str) -> None:
        """Validate task title."""
        if not title or not title.strip():
            raise ValueError("Task title cannot be empty")
        if len(title) > 500:
            raise ValueError("Task title cannot exceed 500 characters")
    
    def add_task(self, title: str, description: str = "", priority: str = "medium") -> int:
        """Add a new task to the database."""
        self._validate_title(title)
        self._validate_priority(priority)
        
        if description and len(description) > 1000:
            raise ValueError("Task description cannot exceed 1000 characters")
        
        now = datetime.now().isoformat()
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute(
                    "INSERT INTO tasks (title, description, priority, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
                    (title.strip(), description.strip(), priority, now, now)
                )
                conn.commit()
                return cursor.lastrowid
        except sqlite3.Error as e:
            raise RuntimeError(f"Failed to add task: {e}")
    
    def get_tasks(self, status: Optional[str] = None) -> List[Tuple]:
        """Retrieve tasks from database, optionally filtered by status."""
        if status:
            self._validate_status(status)
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                if status:
                    cursor = conn.execute(
                        "SELECT id, title, description, status, priority, created_at, updated_at FROM tasks WHERE status = ? ORDER BY id DESC",
                        (status,)
                    )
                else:
                    cursor = conn.execute(
                        "SELECT id, title, description, status, priority, created_at, updated_at FROM tasks ORDER BY id DESC"
                    )
                return cursor.fetchall()
        except sqlite3.Error as e:
            raise RuntimeError(f"Failed to retrieve tasks: {e}")
    
    def get_task(self, task_id: int) -> Optional[Tuple]:
        """Get a single task by ID."""
        if not isinstance(task_id, int) or task_id <= 0:
            raise ValueError("Task ID must be a positive integer")
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute(
                    "SELECT id, title, description, status, priority, created_at, updated_at FROM tasks WHERE id = ?",
                    (task_id,)
                )
                return cursor.fetchone()
        except sqlite3.Error as e:
            raise RuntimeError(f"Failed to retrieve task: {e}")
    
    def update_task(self, task_id: int, title: Optional[str] = None, 
                   description: Optional[str] = None, status: Optional[str] = None,
                   priority: Optional[str] = None) -> bool:
        """Update task fields."""
        if not isinstance(task_id, int) or task_id <= 0:
            raise ValueError("Task ID must be a positive integer")
        
        # Validate provided values
        if title is not None:
            self._validate_title(title)
        if status is not None:
            self._validate_status(status)
        if priority is not None:
            self._validate_priority(priority)
        if description is not None and len(description) > 1000:
            raise ValueError("Task description cannot exceed 1000 characters")
        
        updates = []
        params = []
        
        if title is not None:
            updates.append("title = ?")
            params.append(title.strip())
        if description is not None:
            updates.append("description = ?")
            params.append(description.strip())
        if status is not None:
            updates.append("status = ?")
            params.append(status)
        if priority is not None:
            updates.append("priority = ?")
            params.append(priority)
        
        if not updates:
            return False
        
        updates.append("updated_at = ?")
        params.append(datetime.now().isoformat())
        params.append(task_id)
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute(
                    f"UPDATE tasks SET {', '.join(updates)} WHERE id = ?",
                    params
                )
                conn.commit()
                return cursor.rowcount > 0
        except sqlite3.Error as e:
            raise RuntimeError(f"Failed to update task: {e}")
    
    def delete_task(self, task_id: int) -> bool:
        """Delete a task by ID."""
        if not isinstance(task_id, int) or task_id <= 0:
            raise ValueError("Task ID must be a positive integer")
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
                conn.commit()
                return cursor.rowcount > 0
        except sqlite3.Error as e:
            raise RuntimeError(f"Failed to delete task: {e}")
    
    def search_tasks(self, query: str) -> List[Tuple]:
        """Search tasks by title or description."""
        if not query or not query.strip():
            raise ValueError("Search query cannot be empty")
        if len(query) > 100:
            raise ValueError("Search query cannot exceed 100 characters")
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute(
                    "SELECT id, title, description, status, priority, created_at, updated_at FROM tasks WHERE title LIKE ? OR description LIKE ? ORDER BY id DESC",
                    (f"%{query.strip()}%", f"%{query.strip()}%")
                )
                return cursor.fetchall()
        except sqlite3.Error as e:
            raise RuntimeError(f"Failed to search tasks: {e}")


def format_tasks_table(tasks: List[Tuple]) -> Table:
    """Format tasks as a rich table with colors."""
    table = Table(box=box.ROUNDED, show_header=True, header_style="bold magenta")
    
    table.add_column("ID", style="cyan", width=4)
    table.add_column("Title", style="white", width=30)
    table.add_column("Description", style="dim white", width=40)
    table.add_column("Status", width=10)
    table.add_column("Priority", width=8)
    table.add_column("Created", style="dim", width=16)
    
    for task in tasks:
        task_id, title, description, status, priority, created_at, _ = task
        
        # Color code status
        if status == "completed":
            status_text = Text(status, style="green")
        elif status == "in_progress":
            status_text = Text(status, style="yellow")
        else:
            status_text = Text(status, style="red")
        
        # Color code priority
        if priority == "high":
            priority_text = Text(priority, style="red bold")
        elif priority == "medium":
            priority_text = Text(priority, style="yellow")
        else:
            priority_text = Text(priority, style="green")
        
        # Format date
        created_date = datetime.fromisoformat(created_at).strftime("%Y-%m-%d %H:%M")
        
        # Truncate long text
        title = title[:28] + "..." if len(title) > 30 else title
        description = description[:38] + "..." if len(description) > 40 else description
        
        table.add_row(
            str(task_id),
            title,
            description,
            status_text,
            priority_text,
            created_date
        )
    
    return table


# CLI Commands
@click.group()
def cli():
    """Persistent Task Manager - Fast and efficient terminal task management."""
    pass


@cli.command()
@click.argument('title')
@click.option('--description', '-d', default="", help='Task description')
@click.option('--priority', '-p', type=click.Choice(['low', 'medium', 'high']), 
              default='medium', help='Task priority')
def add(title: str, description: str, priority: str):
    """Add a new task."""
    try:
        tm = TaskManager()
        task_id = tm.add_task(title, description, priority)
        console.print(f"✅ Task added with ID: {task_id}", style="green")
    except ValueError as e:
        console.print(f"❌ Validation error: {e}", style="red")
        sys.exit(1)
    except RuntimeError as e:
        console.print(f"❌ Database error: {e}", style="red")
        sys.exit(1)
    except Exception as e:
        console.print(f"❌ Unexpected error: {e}", style="red")
        sys.exit(1)


@cli.command()
@click.option('--status', '-s', type=click.Choice(['pending', 'in_progress', 'completed']),
              help='Filter by status')
def list(status: Optional[str]):
    """List all tasks or filter by status."""
    try:
        tm = TaskManager()
        tasks = tm.get_tasks(status)
        
        if not tasks:
            console.print("📝 No tasks found.", style="yellow")
            return
        
        table = format_tasks_table(tasks)
        console.print(table)
        console.print(f"\n📊 Total: {len(tasks)} tasks", style="dim")
    except ValueError as e:
        console.print(f"❌ Validation error: {e}", style="red")
        sys.exit(1)
    except RuntimeError as e:
        console.print(f"❌ Database error: {e}", style="red")
        sys.exit(1)
    except Exception as e:
        console.print(f"❌ Unexpected error: {e}", style="red")
        sys.exit(1)


@cli.command()
@click.argument('task_id', type=int)
def remove(task_id: int):
    """Remove a task by ID."""
    try:
        tm = TaskManager()
        if tm.delete_task(task_id):
            console.print(f"🗑️  Task {task_id} removed.", style="green")
        else:
            console.print(f"❌ Task {task_id} not found.", style="red")
    except ValueError as e:
        console.print(f"❌ Validation error: {e}", style="red")
        sys.exit(1)
    except RuntimeError as e:
        console.print(f"❌ Database error: {e}", style="red")
        sys.exit(1)
    except Exception as e:
        console.print(f"❌ Unexpected error: {e}", style="red")
        sys.exit(1)


@cli.command()
@click.argument('task_id', type=int)
@click.option('--title', '-t', help='New title')
@click.option('--description', '-d', help='New description')
@click.option('--status', '-s', type=click.Choice(['pending', 'in_progress', 'completed']),
              help='New status')
@click.option('--priority', '-p', type=click.Choice(['low', 'medium', 'high']),
              help='New priority')
def edit(task_id: int, title: Optional[str], description: Optional[str], 
         status: Optional[str], priority: Optional[str]):
    """Edit a task by ID."""
    try:
        tm = TaskManager()
        
        # Check if task exists
        if not tm.get_task(task_id):
            console.print(f"❌ Task {task_id} not found.", style="red")
            return
        
        if tm.update_task(task_id, title, description, status, priority):
            console.print(f"✏️  Task {task_id} updated.", style="green")
        else:
            console.print("❌ No changes made.", style="yellow")
    except ValueError as e:
        console.print(f"❌ Validation error: {e}", style="red")
        sys.exit(1)
    except RuntimeError as e:
        console.print(f"❌ Database error: {e}", style="red")
        sys.exit(1)
    except Exception as e:
        console.print(f"❌ Unexpected error: {e}", style="red")
        sys.exit(1)


@cli.command()
@click.argument('query')
def search(query: str):
    """Search tasks by title or description."""
    try:
        tm = TaskManager()
        tasks = tm.search_tasks(query)
        
        if not tasks:
            console.print(f"🔍 No tasks found matching '{query}'.", style="yellow")
            return
        
        console.print(f"🔍 Search results for '{query}':", style="cyan")
        table = format_tasks_table(tasks)
        console.print(table)
        console.print(f"\n📊 Found: {len(tasks)} tasks", style="dim")
    except ValueError as e:
        console.print(f"❌ Validation error: {e}", style="red")
        sys.exit(1)
    except RuntimeError as e:
        console.print(f"❌ Database error: {e}", style="red")
        sys.exit(1)
    except Exception as e:
        console.print(f"❌ Unexpected error: {e}", style="red")
        sys.exit(1)


@cli.command()
@click.argument('task_id', type=int)
def show(task_id: int):
    """Show detailed information about a specific task."""
    try:
        tm = TaskManager()
        task = tm.get_task(task_id)
        
        if not task:
            console.print(f"❌ Task {task_id} not found.", style="red")
            return
        
        task_id, title, description, status, priority, created_at, updated_at = task
        
        console.print(f"\n📋 Task Details:", style="bold cyan")
        console.print(f"ID: {task_id}", style="cyan")
        console.print(f"Title: {title}", style="white")
        console.print(f"Description: {description}", style="dim white")
        
        # Status with color
        status_style = {"completed": "green", "in_progress": "yellow", "pending": "red"}
        console.print(f"Status: {status}", style=status_style.get(status, "white"))
        
        # Priority with color
        priority_style = {"high": "red bold", "medium": "yellow", "low": "green"}
        console.print(f"Priority: {priority}", style=priority_style.get(priority, "white"))
        
        console.print(f"Created: {datetime.fromisoformat(created_at).strftime('%Y-%m-%d %H:%M:%S')}", style="dim")
        console.print(f"Updated: {datetime.fromisoformat(updated_at).strftime('%Y-%m-%d %H:%M:%S')}", style="dim")
    except ValueError as e:
        console.print(f"❌ Validation error: {e}", style="red")
        sys.exit(1)
    except RuntimeError as e:
        console.print(f"❌ Database error: {e}", style="red")
        sys.exit(1)
    except Exception as e:
        console.print(f"❌ Unexpected error: {e}", style="red")
        sys.exit(1)


if __name__ == "__main__":
    cli()