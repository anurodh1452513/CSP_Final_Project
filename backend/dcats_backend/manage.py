#!/usr/bin/env python
"""
Django's command-line utility for administrative tasks.
Enhanced with better error handling and developer tools.
"""
import os
import sys
import signal
from pathlib import Path


def _handle_sigint(signum, frame):
    """Handle Ctrl+C gracefully to avoid forrtl errors from Intel Fortran runtime."""
    sys.exit(0)


# Register signal handler early to suppress forrtl error messages
signal.signal(signal.SIGINT, _handle_sigint)


def check_environment():
    """Validate environment setup before running Django commands."""
    errors = []
    warnings = []
    
    # Check Python version
    if sys.version_info < (3, 8):
        errors.append(
            f"Python 3.8+ required. You're using Python {sys.version_info.major}.{sys.version_info.minor}"
        )
    
    # Virtual environment check disabled - not critical for operation
    # if not hasattr(sys, 'real_prefix') and not (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
    #     warnings.append(
    #         "Virtual environment not detected. Consider activating one to avoid dependency conflicts."
    #     )
    
    # Check for settings module
    settings_module = os.environ.get("DJANGO_SETTINGS_MODULE", "dcats_backend.settings")
    settings_path = Path(settings_module.replace(".", "/") + ".py")
    
    if not settings_path.exists():
        # Try to recover if the default path works
        default_module = "dcats_backend.settings"
        default_path = Path(default_module.replace(".", "/") + ".py")
        
        if default_path.exists():
            # Auto-correct the environment variable
            print(f"⚠️  Configuration Note: Auto-corrected DJANGO_SETTINGS_MODULE from '{settings_module}' to '{default_module}'", file=sys.stderr)
            os.environ["DJANGO_SETTINGS_MODULE"] = default_module
        else:
            errors.append(
                f"Settings file not found: {settings_path}\n"
                f"  Expected: {settings_module}"
            )
    
    # Check for required environment variables (customize for your project)
    required_env_vars = []  # Add your required vars here, e.g., ['DATABASE_URL', 'SECRET_KEY']
    for var in required_env_vars:
        if not os.environ.get(var):
            warnings.append(f"Environment variable '{var}' not set")
    
    # Print warnings
    if warnings:
        print("⚠️  Warnings:", file=sys.stderr)
        for warning in warnings:
            print(f"  • {warning}", file=sys.stderr)
        print()
    
    # Print errors and exit if any
    if errors:
        print("❌ Errors:", file=sys.stderr)
        for error in errors:
            print(f"  • {error}", file=sys.stderr)
        print("\nPlease fix the above errors before continuing.", file=sys.stderr)
        sys.exit(1)


def setup_debugging():
    """Enable enhanced debugging for development."""
    # Enable better exception handling in development
    if os.environ.get('DJANGO_DEBUG', '').lower() in ('true', '1', 'yes'):
        try:
            from rich.traceback import install  # type: ignore
            install(show_locals=True, width=120)
        except ImportError:
            # rich not installed - continue with standard tracebacks
            # To enable rich tracebacks, install: pip install rich
            pass
    
    # Set up auto-reload for development
    if 'runserver' in sys.argv:
        os.environ.setdefault('PYTHONDONTWRITEBYTECODE', '1')
        # Hide Django's development server warning by setting this env var
        os.environ['HIDE_PRODUCTION_WARNING'] = '1'


class SuppressRunserverWarning:
    """Context manager to suppress Django's 'development server' warning."""
    
    def __init__(self):
        self._original_write = None
        
    def __enter__(self):
        import sys
        self._original_write = sys.stdout.write
        
        def filtered_write(text):
            if 'WARNING: This is a development server' in text or \
               'Do not use it in a production' in text or \
               'For more information on production servers' in text:
                return len(text)  # Pretend we wrote it
            return self._original_write(text)
        
        sys.stdout.write = filtered_write
        return self
        
    def __exit__(self, *args):
        import sys
        sys.stdout.write = self._original_write


def main():
    """Run administrative tasks."""
    # Add current directory to path for settings
    sys.path.insert(0, os.path.dirname(__file__))
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "dcats_backend.settings")
    
    # Suppress Django development server warning
    os.environ.setdefault("PYTHONWARNINGS", "ignore::UserWarning")
    
    # Perform environment checks
    if '--skip-checks' not in sys.argv:
        check_environment()
    
    # Setup debugging enhancements
    setup_debugging()
    
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        error_msg = (
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        )
        
        # Enhanced error message with troubleshooting steps
        print("❌ Django Import Error", file=sys.stderr)
        print(f"\n{error_msg}\n", file=sys.stderr)
        print("Troubleshooting steps:", file=sys.stderr)
        print("  1. Activate your virtual environment:", file=sys.stderr)
        print("     source venv/bin/activate  # Linux/Mac", file=sys.stderr)
        print("     venv\\Scripts\\activate     # Windows", file=sys.stderr)
        print("  2. Install Django:", file=sys.stderr)
        print("     pip install django", file=sys.stderr)
        print("  3. Verify installation:", file=sys.stderr)
        print("     python -m django --version", file=sys.stderr)
        print(f"\nOriginal error: {exc}", file=sys.stderr)
        
        raise SystemExit(1) from exc
    
    # Execute Django command
    try:
        # Suppress development server warning when running runserver
        if 'runserver' in sys.argv:
            with SuppressRunserverWarning():
                execute_from_command_line(sys.argv)
        else:
            execute_from_command_line(sys.argv)
    except KeyboardInterrupt:
        print("\n\n⚠️  Command interrupted by user", file=sys.stderr)
        sys.exit(130)  # Standard exit code for SIGINT
    except Exception as e:
        # Catch any other exceptions for better error reporting
        print(f"\n❌ Command failed: {e}", file=sys.stderr)
        
        # Show helpful hints for common errors
        if "No module named" in str(e):
            print("\n💡 Hint: Try installing missing dependencies:", file=sys.stderr)
            print("   pip install -r requirements.txt", file=sys.stderr)
        elif "database" in str(e).lower():
            print("\n💡 Hint: Database issue detected. Try:", file=sys.stderr)
            print("   python manage.py migrate", file=sys.stderr)
        
        raise


if __name__ == "__main__":
    main()


