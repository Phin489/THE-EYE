"""
The Eye - Application Launcher
Launches the Streamlit dashboard with proper configuration
"""

import subprocess
import sys
import os
import webbrowser
import time

# Fix Unicode encoding on Windows
if sys.platform == "win32":
    import io
    import codecs
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

def verify_environment():
    """Verify that the environment is properly configured"""
    issues = []
    
    # Check Python version
    if sys.version_info < (3, 7):
        issues.append(f"Python 3.7+ required (found {sys.version_info.major}.{sys.version_info.minor})")
    
    # Check critical modules
    critical_modules = ['streamlit', 'cv2', 'ultralytics', 'numpy']
    for module in critical_modules:
        try:
            __import__(module)
        except ImportError:
            issues.append(f"Missing module: {module}")
    
    # Check required files
    required_files = ['Home.py', 'detection.py', 'whatsapp_service.py']
    script_dir = os.path.dirname(os.path.abspath(__file__))
    for file in required_files:
        file_path = os.path.join(script_dir, file)
        if not os.path.exists(file_path):
            issues.append(f"Missing file: {file}")
    
    return issues

def main():
    """Launch The Eye application"""
    
    # Get the directory of this script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Change to the app directory
    os.chdir(script_dir)
    
    # Verify environment before launching
    env_issues = verify_environment()
    if env_issues:
        print("\n⚠️ Environment Issues Detected:")
        for issue in env_issues:
            print(f"  • {issue}")
        print("\n💡 Please run install.bat to fix these issues.")
        sys.exit(1)
    
    # Launch Streamlit
    try:
        print("🚀 Starting The Eye - Real-Time Theft Detection System...")
        print("📱 Dashboard will open in your browser at http://localhost:8501")
        print("\n⏳ Please wait while the application loads...\n")
        
        # Run streamlit with custom configuration
        process = subprocess.run([
            sys.executable, "-m", "streamlit", "run",
            "Home.py",
            "--logger.level=warning",
            "--client.showErrorDetails=false",
            "--client.toolbarMode=minimal"
        ], cwd=script_dir)
        
        sys.exit(process.returncode)
        
    except KeyboardInterrupt:
        print("\n👋 The Eye application closed.")
        sys.exit(0)
    except FileNotFoundError:
        print("\n❌ Error: Streamlit not found in virtual environment")
        print("💡 Please run install.bat to install dependencies")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error launching application: {str(e)}")
        print(f"📍 Working directory: {os.getcwd()}")
        print("💡 Please run install.bat to verify installation")
        sys.exit(1)

if __name__ == "__main__":
    main()
