#!/usr/bin/env python3
"""
Test script to verify all dependencies are properly installed
"""

def test_imports():
    """Test all required imports"""
    try:
        import sys
        print("✓ Python version:", sys.version)
        
        import cv2
        print("✓ OpenCV version:", cv2.__version__)
        
        import numpy as np
        print("✓ NumPy version:", np.__version__)
        
        from PySide6.QtWidgets import QApplication
        from PySide6.QtCore import Signal
        print("✓ PySide6 imported successfully")
        
        import matplotlib.pyplot as plt
        print("✓ Matplotlib imported successfully")
        
        from skimage import filters, morphology, measure
        from skimage.feature import peak_local_max
        from skimage.filters import threshold_otsu, threshold_local
        from skimage.segmentation import watershed
        print("✓ scikit-image imported successfully")
        
        from PIL import Image
        print("✓ Pillow imported successfully")
        
        print("\n🎉 All dependencies are properly installed!")
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Please install missing dependencies with: pip install -r requirements.txt")
        return False

def test_camera():
    """Test camera access"""
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            print("✓ Camera access successful")
            cap.release()
            return True
        else:
            print("⚠ Camera not accessible (may be in use by another application)")
            return False
    except Exception as e:
        print(f"❌ Camera test failed: {e}")
        return False

if __name__ == "__main__":
    print("Testing PATHCAM dependencies...\n")
    
    imports_ok = test_imports()
    camera_ok = test_camera()
    
    if imports_ok:
        print("\n✅ Ready to run PATHCAM!")
        print("Run: python main.py")
    else:
        print("\n❌ Please fix dependency issues before running PATHCAM") 