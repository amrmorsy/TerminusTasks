"""
Test suite for the Task Manager CLI application.

Tests cover database operations, CLI commands, and edge cases.
"""

import pytest
import os
import tempfile
import sqlite3
from datetime import datetime
from click.testing import CliRunner
from task_manager import TaskManager, cli


class TestTaskManager:
    """Test cases for the TaskManager class."""
    
    @pytest.fixture
    def temp_db(self):
        """Create a temporary database for testing."""
        fd, path = tempfile.mkstemp(suffix='.db')
        os.close(fd)
        yield path
        os.unlink(path)
    
    @pytest.fixture
    def task_manager(self, temp_db):
        """Create a TaskManager instance with temporary database."""
        return TaskManager(temp_db)
    
    def test_database_initialization(self, task_manager):
        """Test that database and tables are created properly."""
        # Check that the database file exists
        assert os.path.exists(task_manager.db_path)
        
        # Check that the tasks table exists
        with sqlite3.connect(task_manager.db_path) as conn:
            cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='tasks'")
            assert cursor.fetchone() is not None
    
    def test_add_task_basic(self, task_manager):
        """Test adding a basic task."""
        task_id = task_manager.add_task("Test Task")
        assert task_id is not None
        assert isinstance(task_id, int)
        assert task_id > 0
    
    def test_add_task_with_details(self, task_manager):
        """Test adding a task with description and priority."""
        task_id = task_manager.add_task(
            "Important Task", 
            "This is a detailed description",
            "high"
        )
        
        task = task_manager.get_task(task_id)
        assert task is not None
        assert task[1] == "Important Task"  # title
        assert task[2] == "This is a detailed description"  # description
        assert task[4] == "high"  # priority
    
    def test_get_tasks_empty(self, task_manager):
        """Test getting tasks when database is empty."""
        tasks = task_manager.get_tasks()
        assert tasks == []
    
    def test_get_tasks_with_data(self, task_manager):
        """Test getting tasks with data in database."""
        # Add some test tasks
        task_manager.add_task("Task 1")
        task_manager.add_task("Task 2", "Description", "high")
        
        tasks = task_manager.get_tasks()
        assert len(tasks) == 2
        # Tasks should be ordered by ID DESC
        assert tasks[0][1] == "Task 2"
        assert tasks[1][1] == "Task 1"
    
    def test_get_tasks_filtered_by_status(self, task_manager):
        """Test filtering tasks by status."""
        # Add tasks with different statuses
        task_id1 = task_manager.add_task("Pending Task")
        task_id2 = task_manager.add_task("In Progress Task")
        task_manager.update_task(task_id2, status="in_progress")
        
        pending_tasks = task_manager.get_tasks("pending")
        in_progress_tasks = task_manager.get_tasks("in_progress")
        
        assert len(pending_tasks) == 1
        assert len(in_progress_tasks) == 1
        assert pending_tasks[0][1] == "Pending Task"
        assert in_progress_tasks[0][1] == "In Progress Task"
    
    def test_get_single_task(self, task_manager):
        """Test getting a single task by ID."""
        task_id = task_manager.add_task("Single Task", "Test description")
        task = task_manager.get_task(task_id)
        
        assert task is not None
        assert task[0] == task_id
        assert task[1] == "Single Task"
        assert task[2] == "Test description"
    
    def test_get_nonexistent_task(self, task_manager):
        """Test getting a task that doesn't exist."""
        task = task_manager.get_task(999)
        assert task is None
    
    def test_update_task_title(self, task_manager):
        """Test updating task title."""
        task_id = task_manager.add_task("Original Title")
        success = task_manager.update_task(task_id, title="Updated Title")
        
        assert success is True
        task = task_manager.get_task(task_id)
        assert task[1] == "Updated Title"
    
    def test_update_task_multiple_fields(self, task_manager):
        """Test updating multiple task fields."""
        task_id = task_manager.add_task("Task")
        success = task_manager.update_task(
            task_id,
            title="New Title",
            description="New Description",
            status="completed",
            priority="high"
        )
        
        assert success is True
        task = task_manager.get_task(task_id)
        assert task[1] == "New Title"
        assert task[2] == "New Description"
        assert task[3] == "completed"
        assert task[4] == "high"
    
    def test_update_nonexistent_task(self, task_manager):
        """Test updating a task that doesn't exist."""
        success = task_manager.update_task(999, title="New Title")
        assert success is False
    
    def test_update_task_no_changes(self, task_manager):
        """Test updating task with no actual changes."""
        task_id = task_manager.add_task("Task")
        success = task_manager.update_task(task_id)
        assert success is False
    
    def test_delete_task(self, task_manager):
        """Test deleting a task."""
        task_id = task_manager.add_task("Task to Delete")
        success = task_manager.delete_task(task_id)
        
        assert success is True
        task = task_manager.get_task(task_id)
        assert task is None
    
    def test_delete_nonexistent_task(self, task_manager):
        """Test deleting a task that doesn't exist."""
        success = task_manager.delete_task(999)
        assert success is False
    
    def test_search_tasks_by_title(self, task_manager):
        """Test searching tasks by title."""
        task_manager.add_task("Python Programming")
        task_manager.add_task("Java Development")
        task_manager.add_task("Python Web Framework")
        
        results = task_manager.search_tasks("Python")
        assert len(results) == 2
        
        titles = [task[1] for task in results]
        assert "Python Programming" in titles
        assert "Python Web Framework" in titles
        assert "Java Development" not in titles
    
    def test_search_tasks_by_description(self, task_manager):
        """Test searching tasks by description."""
        task_manager.add_task("Task 1", "Learn Python programming")
        task_manager.add_task("Task 2", "Study Java basics")
        task_manager.add_task("Task 3", "Advanced Python topics")
        
        results = task_manager.search_tasks("Python")
        assert len(results) == 2
    
    def test_search_tasks_case_insensitive(self, task_manager):
        """Test that search is case insensitive."""
        task_manager.add_task("Python Task")
        
        results = task_manager.search_tasks("python")
        assert len(results) == 1
        
        results = task_manager.search_tasks("PYTHON")
        assert len(results) == 1
    
    def test_search_tasks_no_results(self, task_manager):
        """Test searching with no matching results."""
        task_manager.add_task("Python Task")
        results = task_manager.search_tasks("JavaScript")
        assert len(results) == 0
    
    def test_timestamps_are_set(self, task_manager):
        """Test that created_at and updated_at timestamps are set properly."""
        before_create = datetime.now()
        task_id = task_manager.add_task("Test Task")
        after_create = datetime.now()
        
        task = task_manager.get_task(task_id)
        created_at = datetime.fromisoformat(task[5])
        updated_at = datetime.fromisoformat(task[6])
        
        assert before_create <= created_at <= after_create
        assert before_create <= updated_at <= after_create
        assert created_at == updated_at  # Should be same on creation
    
    def test_updated_at_changes_on_update(self, task_manager):
        """Test that updated_at timestamp changes when task is updated."""
        task_id = task_manager.add_task("Test Task")
        original_task = task_manager.get_task(task_id)
        original_updated_at = datetime.fromisoformat(original_task[6])
        
        # Small delay to ensure different timestamps
        import time
        time.sleep(0.01)
        
        task_manager.update_task(task_id, title="Updated Task")
        updated_task = task_manager.get_task(task_id)
        new_updated_at = datetime.fromisoformat(updated_task[6])
        
        assert new_updated_at > original_updated_at


class TestCLI:
    """Test cases for CLI commands."""
    
    @pytest.fixture
    def runner(self):
        """Create a CLI test runner with isolated filesystem."""
        return CliRunner()
    
    @pytest.fixture(autouse=True)
    def temp_db_env(self):
        """Create temporary database environment variable for each test."""
        # Create a unique database path for this test
        fd, path = tempfile.mkstemp(suffix='.db')
        os.close(fd)
        os.unlink(path)  # Remove the file, we just want the path
        
        # Patch the DB_PATH in the module
        import task_manager
        original_path = task_manager.DB_PATH
        task_manager.DB_PATH = path
        
        yield path
        
        # Restore original path and cleanup
        task_manager.DB_PATH = original_path
        if os.path.exists(path):
            os.unlink(path)
    
    def test_add_command_basic(self, runner, temp_db_env):
        """Test the add command with basic usage."""
        result = runner.invoke(cli, ['add', 'Test Task'])
        assert result.exit_code == 0
        assert "Task added with ID:" in result.output
    
    def test_add_command_with_options(self, runner, temp_db_env):
        """Test the add command with description and priority."""
        result = runner.invoke(cli, [
            'add', 'Important Task',
            '--description', 'This is important',
            '--priority', 'high'
        ])
        assert result.exit_code == 0
        assert "Task added with ID:" in result.output
    
    def test_list_command_empty(self, runner, temp_db_env):
        """Test list command with no tasks."""
        result = runner.invoke(cli, ['list'])
        assert result.exit_code == 0
        assert "No tasks found" in result.output
    
    def test_list_command_with_tasks(self, runner, temp_db_env):
        """Test list command with tasks."""
        # Add a task first
        runner.invoke(cli, ['add', 'Test Task'])
        
        result = runner.invoke(cli, ['list'])
        assert result.exit_code == 0
        assert "Test Task" in result.output
        assert "Total: 1 tasks" in result.output
    
    def test_list_command_with_status_filter(self, runner, temp_db_env):
        """Test list command with status filter."""
        # Add tasks and update one status
        runner.invoke(cli, ['add', 'Pending Task'])
        add_result = runner.invoke(cli, ['add', 'In Progress Task'])
        task_id = add_result.output.split("ID: ")[1].strip()
        runner.invoke(cli, ['edit', task_id, '--status', 'in_progress'])
        
        # Test filtering
        result = runner.invoke(cli, ['list', '--status', 'pending'])
        assert result.exit_code == 0
        assert "Pending Task" in result.output
        assert "In Progress Task" not in result.output
    
    def test_remove_command_existing_task(self, runner, temp_db_env):
        """Test removing an existing task."""
        # Add a task first
        add_result = runner.invoke(cli, ['add', 'Task to Remove'])
        task_id = add_result.output.split("ID: ")[1].strip()
        
        result = runner.invoke(cli, ['remove', task_id])
        assert result.exit_code == 0
        assert f"Task {task_id} removed" in result.output
    
    def test_remove_command_nonexistent_task(self, runner, temp_db_env):
        """Test removing a non-existent task."""
        result = runner.invoke(cli, ['remove', '999'])
        assert result.exit_code == 0
        assert "Task 999 not found" in result.output
    
    def test_edit_command(self, runner, temp_db_env):
        """Test editing a task."""
        # Add a task first
        add_result = runner.invoke(cli, ['add', 'Original Task'])
        task_id = add_result.output.split("ID: ")[1].strip()
        
        result = runner.invoke(cli, [
            'edit', task_id,
            '--title', 'Updated Task',
            '--status', 'completed'
        ])
        assert result.exit_code == 0
        assert f"Task {task_id} updated" in result.output
    
    def test_edit_command_nonexistent_task(self, runner, temp_db_env):
        """Test editing a non-existent task."""
        result = runner.invoke(cli, ['edit', '999', '--title', 'New Title'])
        assert result.exit_code == 0
        assert "Task 999 not found" in result.output
    
    def test_search_command_with_results(self, runner, temp_db_env):
        """Test search command with matching results."""
        runner.invoke(cli, ['add', 'Python Programming'])
        runner.invoke(cli, ['add', 'Java Development'])
        
        result = runner.invoke(cli, ['search', 'Python'])
        assert result.exit_code == 0
        assert "Python Programming" in result.output
        assert "Found: 1 tasks" in result.output
    
    def test_search_command_no_results(self, runner, temp_db_env):
        """Test search command with no matching results."""
        runner.invoke(cli, ['add', 'Python Programming'])
        
        result = runner.invoke(cli, ['search', 'JavaScript'])
        assert result.exit_code == 0
        assert "No tasks found matching 'JavaScript'" in result.output
    
    def test_show_command_existing_task(self, runner, temp_db_env):
        """Test show command for existing task."""
        add_result = runner.invoke(cli, [
            'add', 'Detailed Task',
            '--description', 'This has details',
            '--priority', 'high'
        ])
        task_id = add_result.output.split("ID: ")[1].strip()
        
        result = runner.invoke(cli, ['show', task_id])
        assert result.exit_code == 0
        assert "Task Details" in result.output
        assert "Detailed Task" in result.output
        assert "This has details" in result.output
        assert "high" in result.output
    
    def test_show_command_nonexistent_task(self, runner, temp_db_env):
        """Test show command for non-existent task."""
        result = runner.invoke(cli, ['show', '999'])
        assert result.exit_code == 0
        assert "Task 999 not found" in result.output
    
    def test_cli_help(self, runner):
        """Test that CLI help works."""
        result = runner.invoke(cli, ['--help'])
        assert result.exit_code == 0
        assert "Persistent Task Manager" in result.output


class TestEdgeCases:
    """Test edge cases and error conditions."""
    
    @pytest.fixture
    def task_manager(self):
        """Create a TaskManager instance with temporary database."""
        fd, path = tempfile.mkstemp(suffix='.db')
        os.close(fd)
        tm = TaskManager(path)
        yield tm
        os.unlink(path)
    
    def test_empty_title(self, task_manager):
        """Test adding task with empty title raises ValueError."""
        with pytest.raises(ValueError, match="Task title cannot be empty"):
            task_manager.add_task("")
    
    def test_very_long_title(self, task_manager):
        """Test adding task with very long title raises ValueError."""
        long_title = "A" * 1000
        with pytest.raises(ValueError, match="Task title cannot exceed 500 characters"):
            task_manager.add_task(long_title)
    
    def test_special_characters_in_title(self, task_manager):
        """Test adding task with special characters."""
        special_title = "Task with émojis 🚀 and spëcial chars!"
        task_id = task_manager.add_task(special_title)
        task = task_manager.get_task(task_id)
        assert task[1] == special_title
    
    def test_sql_injection_prevention(self, task_manager):
        """Test that SQL injection is prevented."""
        malicious_title = "'; DROP TABLE tasks; --"
        task_id = task_manager.add_task(malicious_title)
        
        # Task should be added normally
        task = task_manager.get_task(task_id)
        assert task[1] == malicious_title
        
        # Table should still exist
        tasks = task_manager.get_tasks()
        assert len(tasks) == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])