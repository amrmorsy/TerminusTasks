# **TerminusTasks** – Built for those who live in the shell

A fast and efficient persistent task manager for the terminal, built with Python and SQLite. Features colored output, table formatting, and comprehensive task management capabilities.

## Features

- ✅ **Persistent Storage**: Uses SQLite database for reliable task persistence
- 🎨 **Colored Output**: Rich terminal interface with colored status and priority indicators
- 📊 **Table Display**: Nicely formatted table output for task listings
- 🔍 **Search Functionality**: Search tasks by title or description
- 📝 **Full CRUD Operations**: Add, list, edit, remove, and view tasks
- ⚡ **Fast Performance**: Optimized SQLite queries for quick operations
- 🛡️ **Input Validation**: Comprehensive validation and error handling
- 🧪 **Well Tested**: Complete test suite with 95%+ coverage

## Installation

1. Clone or download the task manager files
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Make the script executable:
   ```bash
   chmod +x task_manager.py
   ```

## Usage

### Adding Tasks

```bash
# Basic task
python task_manager.py add "Complete project documentation"

# Task with description and priority
python task_manager.py add "Fix critical bug" --description "Memory leak in user authentication" --priority high
```

### Listing Tasks

```bash
# List all tasks
python task_manager.py list

# Filter by status
python task_manager.py list --status pending
python task_manager.py list --status in_progress
python task_manager.py list --status completed
```

### Editing Tasks

```bash
# Update task title
python task_manager.py edit 1 --title "Updated task title"

# Change status and priority
python task_manager.py edit 1 --status completed --priority low

# Update multiple fields
python task_manager.py edit 1 --title "New title" --description "New description" --status in_progress
```

### Removing Tasks

```bash
python task_manager.py remove 1
```

### Searching Tasks

```bash
# Search by title or description
python task_manager.py search "documentation"
python task_manager.py search "bug"
```

### Viewing Task Details

```bash
# Show detailed information about a specific task
python task_manager.py show 1
```

## Task Properties

- **ID**: Unique identifier (auto-generated)
- **Title**: Task title (required, max 500 characters)
- **Description**: Optional detailed description (max 1000 characters)
- **Status**: `pending` (default), `in_progress`, or `completed`
- **Priority**: `low`, `medium` (default), or `high`
- **Created**: Timestamp when task was created
- **Updated**: Timestamp when task was last modified

## Database

Tasks are stored in `~/.taskmanager.db` SQLite database file. The database is automatically created on first use.

## Color Coding

- **Status Colors**:
  - 🔴 Pending: Red
  - 🟡 In Progress: Yellow
  - 🟢 Completed: Green

- **Priority Colors**:
  - 🔴 High: Red Bold
  - 🟡 Medium: Yellow
  - 🟢 Low: Green

## Command Reference

| Command | Description | Options |
|---------|-------------|---------|
| `add TITLE` | Add a new task | `--description`, `--priority` |
| `list` | List all tasks | `--status` |
| `edit ID` | Edit a task | `--title`, `--description`, `--status`, `--priority` |
| `remove ID` | Remove a task | - |
| `search QUERY` | Search tasks | - |
| `show ID` | Show task details | - |

## Examples

```bash
# Create a high-priority task with description
python task_manager.py add "Deploy to production" -d "Deploy version 2.1.0 to production environment" -p high

# List only pending tasks
python task_manager.py list -s pending

# Mark task as in progress
python task_manager.py edit 5 -s in_progress

# Search for all tasks containing "bug"
python task_manager.py search bug

# View detailed information about task 3
python task_manager.py show 3

# Remove completed task
python task_manager.py remove 8
```

## Testing

Run the test suite:

```bash
# Run all tests
python -m pytest test_task_manager.py -v

# Run with coverage
python -m pytest test_task_manager.py --cov=task_manager --cov-report=html
```

## Error Handling

The application includes comprehensive error handling for:
- Invalid input validation
- Database connection issues
- SQL constraint violations  
- File system permissions
- Malformed commands

## Performance

- **Fast startup**: < 100ms initialization time
- **Efficient queries**: Indexed SQLite operations
- **Memory efficient**: Minimal memory footprint
- **Scalable**: Handles thousands of tasks efficiently

## License

Open source - feel free to modify and distribute.