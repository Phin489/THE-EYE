#!/usr/bin/env python3
"""
The Eye - Startup Verification Script
Verifies all system components before launching the app
"""

import os
import sys
import importlib
from pathlib import Path

class StartupVerifier:
    """Comprehensive startup verification"""
    
    def __init__(self):
        self.issues = []
        self.warnings = []
        self.app_dir = os.path.dirname(os.path.abspath(__file__))
    
    def verify_all(self):
        """Run all verifications"""
        print("=" * 60)
        print("THE EYE - STARTUP VERIFICATION")
        print("=" * 60)
        print()
        
        self.verify_python()
        self.verify_modules()
        self.verify_files()
        self.verify_directories()
        self.verify_models()
        
        self.print_results()
        return len(self.issues) == 0
    
    def verify_python(self):
        """Verify Python version"""
        print("🔍 Python Environment:")
        print(f"   Version: {sys.version}")
        print(f"   Executable: {sys.executable}")
        print(f"   Platform: {sys.platform}")
        
        if sys.version_info < (3, 7):
            self.issues.append("Python 3.7+ required")
        print()
    
    def verify_modules(self):
        """Verify all required modules are installed"""
        print("🔍 Required Modules:")
        
        required_modules = {
            'streamlit': 'Dashboard Framework',
            'cv2': 'OpenCV - Computer Vision',
            'ultralytics': 'YOLOv11 Deep Learning',
            'numpy': 'NumPy - Numerical Computing',
            'PIL': 'Pillow - Image Processing',
            'twilio': 'Twilio - WhatsApp Integration',
        }
        
        missing = []
        for module_name, description in required_modules.items():
            try:
                mod = importlib.import_module(module_name)
                version = getattr(mod, '__version__', 'unknown')
                print(f"   ✅ {module_name:<15} - {description}")
                if version != 'unknown':
                    print(f"      Version: {version}")
            except ImportError as e:
                print(f"   ❌ {module_name:<15} - {description}")
                missing.append(module_name)
                self.issues.append(f"Missing module: {module_name}")
        
        print()
        return len(missing) == 0
    
    def verify_files(self):
        """Verify all required files exist"""
        print("🔍 Required Files:")
        
        required_files = [
            'Home.py', 'launcher.py', 'detection.py', 
            'whatsapp_service.py', 'requirements.txt',
            'run_app.bat', 'install.bat'
        ]
        
        missing = []
        for filename in required_files:
            filepath = os.path.join(self.app_dir, filename)
            if os.path.exists(filepath):
                size = os.path.getsize(filepath)
                print(f"   ✅ {filename:<25} ({size} bytes)")
            else:
                print(f"   ❌ {filename:<25} (MISSING)")
                missing.append(filename)
                self.issues.append(f"Missing file: {filename}")
        
        print()
        return len(missing) == 0
    
    def verify_directories(self):
        """Verify directory structure"""
        print("🔍 Directory Structure:")
        
        venv_path = os.path.join(self.app_dir, '.venv')
        if os.path.exists(venv_path):
            print(f"   ✅ Virtual Environment (.venv)")
            
            python_exe = os.path.join(venv_path, 'Scripts', 'python.exe')
            if os.path.exists(python_exe):
                print(f"      ✅ Python executable found")
            else:
                print(f"      ❌ Python executable NOT found")
                self.issues.append("Virtual environment Python not found")
        else:
            print(f"   ❌ Virtual Environment (.venv) NOT found")
            self.warnings.append("Virtual environment not created - run install.bat")
        
        # Check .streamlit directory
        streamlit_dir = os.path.join(self.app_dir, '.streamlit')
        if os.path.exists(streamlit_dir):
            print(f"   ✅ Streamlit config directory (.streamlit)")
        else:
            print(f"   ⚠️  Streamlit config directory not found (will be created)")
        
        print()
    
    def verify_models(self):
        """Verify model files"""
        print("🔍 Model Files:")
        
        model_file = os.path.join(self.app_dir, 'yolo11n.pt')
        if os.path.exists(model_file):
            size = os.path.getsize(model_file) / (1024 * 1024)  # Convert to MB
            print(f"   ✅ YOLOv11 Model (yolo11n.pt)")
            print(f"      Size: {size:.1f} MB")
        else:
            print(f"   ⚠️  YOLOv11 Model (yolo11n.pt) not found locally")
            print(f"      It will be auto-downloaded on first run (~250 MB)")
        
        print()
    
    def print_results(self):
        """Print verification results"""
        print("=" * 60)
        if not self.issues:
            print("✅ ALL CHECKS PASSED - System is ready!")
        else:
            print(f"❌ {len(self.issues)} ISSUE(S) FOUND:")
            for i, issue in enumerate(self.issues, 1):
                print(f"   {i}. {issue}")
        
        if self.warnings:
            print(f"\n⚠️  {len(self.warnings)} WARNING(S):")
            for i, warning in enumerate(self.warnings, 1):
                print(f"   {i}. {warning}")
        
        print()
        print("=" * 60)
        
        if self.issues:
            print("\n💡 SOLUTIONS:")
            print("1. Run install.bat to set up the environment")
            print("2. Make sure Python 3.7+ is installed and in PATH")
            print("3. Check internet connection for model download")
            print()
        
        return len(self.issues) == 0

def main():
    """Run verification"""
    try:
        verifier = StartupVerifier()
        success = verifier.verify_all()
        
        if success:
            print("\n🚀 You can now launch the app using:")
            print("   1. Double-click 'The Eye' desktop icon")
            print("   2. Run: python launcher.py")
            print("   3. Run: python -m streamlit run Home.py")
            print()
        
        input("Press Enter to exit...")
        sys.exit(0 if success else 1)
        
    except Exception as e:
        print(f"\n❌ Verification failed: {str(e)}")
        import traceback
        traceback.print_exc()
        input("Press Enter to exit...")
        sys.exit(1)

if __name__ == "__main__":
    main()
