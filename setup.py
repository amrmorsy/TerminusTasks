#!/usr/bin/env python3
"""
Setup script for Terminal Task Manager.

This script sets up the task manager for easy command-line usage.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def check_python_version():
    """Check if Python version is 3.7 or higher."""
    if sys.version_info < (3, 7):
        print("❌ Error: Python 3.7 or higher is required")
        print(f"Current version: {sys.version}")
        sys.exit(1)
    print(f"✅ Python version: {sys.version.split()[0]}")

def install_dependencies():
    """Install required dependencies."""
    print("📦 Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        sys.exit(1)

def make_executable():
    """Make the task manager script executable."""
    script_path = Path("task_manager.py")
    if script_path.exists():
        os.chmod(script_path, 0o755)
        print("✅ Made task_manager.py executable")
    else:
        print("❌ task_manager.py not found")
        sys.exit(1)

def create_alias():
    """Suggest creating an alias for easier usage."""
    script_dir = Path.cwd()
    script_path = script_dir / "task_manager.py"
    
    print("\n🔗 Optional: Create an alias for easier usage")
    print("Add this line to your shell configuration file (.bashrc, .zshrc, etc.):")
    print(f"alias tasks='python {script_path}'")
    print("\nAfter adding the alias and reloading your shell, you can use:")
    print("  tasks add 'My new task'")
    print("  tasks list")
    print("  tasks search 'keyword'")

def run_tests():
    """Run the test suite to verify installation."""
    print("\n🧪 Running tests to verify installation...")
    try:
        subprocess.check_call([sys.executable, "-m", "pytest", "test_task_manager.py", "-v", "--tb=short"])
        print("✅ All tests passed!")
    except subprocess.CalledProcessError:
        print("❌ Some tests failed - please check the output above")
        return False
    except FileNotFoundError:
        print("⚠️  pytest not found - skipping tests")
        print("Install pytest with: pip install pytest")
        return True
    return True

def main():
    """Main setup function."""
    print("🚀 Setting up Terminal Task Manager...")
    print("=" * 50)
    
    # Check Python version
    check_python_version()
    
    # Install dependencies
    install_dependencies()
    
    # Make script executable
    make_executable()
    
    # Run tests
    tests_passed = run_tests()
    
    # Create alias suggestion
    create_alias()
    
    print("\n" + "=" * 50)
    if tests_passed:
        print("🎉 Setup completed successfully!")
        print("\nYou can now use the task manager:")
        print("  python task_manager.py --help")
        print("  python task_manager.py add 'My first task'")
    else:
        print("⚠️  Setup completed with test failures")
        print("The task manager should still work, but some features may not function correctly")

if __name__ == "__main__":
    main()