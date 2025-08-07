#!/bin/bash

# Terminal Task Manager Installation Script

set -e

echo "🚀 Installing Terminal Task Manager..."
echo "=====================================

# Check Python version
python3 --version >/dev/null 2>&1 || {
    echo "❌ Error: Python 3 is required but not installed."
    echo "Please install Python 3.7+ and try again."
    exit 1
}

# Check if pip is available
python3 -m pip --version >/dev/null 2>&1 || {
    echo "❌ Error: pip is required but not available."
    echo "Please install pip and try again."
    exit 1
}

echo "✅ Python 3 detected"

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv taskmanager_env

# Activate virtual environment
echo "🔄 Activating virtual environment..."
source taskmanager_env/bin/activate

# Install requirements
echo "📚 Installing dependencies..."
pip install -r requirements.txt

# Make scripts executable
echo "🔧 Making scripts executable..."
chmod +x task_manager.py setup.py

echo ""
echo "🎉 Installation completed successfully!"
echo ""
echo "To use the task manager:"
echo "  1. Activate the virtual environment:"
echo "     source taskmanager_env/bin/activate"
echo ""
echo "  2. Run the task manager:"
echo "     python task_manager.py --help"
echo "     python task_manager.py add 'My first task'"
echo "     python task_manager.py list"
echo ""
echo "  3. Optional: Create an alias by adding this to your ~/.bashrc or ~/.zshrc:"
echo "     alias tasks='$(pwd)/taskmanager_env/bin/python $(pwd)/task_manager.py'"
echo ""
echo "Happy task managing! 📝"