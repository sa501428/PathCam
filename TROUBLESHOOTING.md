# PATHCAM Troubleshooting Guide

## Common Issues and Solutions

### 1. Import Errors

#### PySide6 Import Issues
**Error**: `ImportError: cannot import name 'pyqtSignal'`
**Solution**: This is fixed in the current version. If you encounter this, make sure you're using the latest code.

#### Scikit-image Import Issues
**Error**: `ImportError: cannot import name 'peak_local_maxima'` or `peak_local_maximum`
**Solution**: The function name has changed in newer versions. The current code uses `peak_local_max` which is the correct function name.

**Error**: `ImportError: cannot import name 'threshold_adaptive'`
**Solution**: The function name has changed in newer versions. The current code uses `threshold_local` which is the correct function name.

#### Other Import Errors
**Error**: `ModuleNotFoundError: No module named 'cv2'`
**Solution**: Install dependencies with `pip install -r requirements.txt`

### 2. Camera Issues

#### Camera Not Working on macOS
**Error**: "OpenCV: not authorized to capture video"
**Solution**: 
1. Go to System Preferences > Security & Privacy > Privacy > Camera
2. Add your terminal application (Terminal.app or iTerm2) to the allowed list
3. Restart the application

#### Camera Not Found
**Error**: "Camera failed to properly initialize"
**Solution**:
1. Make sure no other application is using the camera
2. Try closing other video applications (Zoom, FaceTime, etc.)
3. Restart your computer if the issue persists

### 3. GUI Issues

#### Application Won't Start
**Error**: Various GUI-related errors
**Solution**:
1. Make sure you're using the virtual environment: `source .venv/bin/activate`
2. Try running with: `pythonw main.py` (macOS) or `python main.py` (Windows)

#### Matplotlib Backend Issues
**Error**: Matplotlib display issues
**Solution**: The application uses the Qt5Agg backend which should work automatically.

### 4. Analysis Issues

#### Segmentation Not Working
**Error**: "Error during segmentation"
**Solution**:
1. Make sure the image has sufficient contrast
2. Try adjusting the image brightness/contrast
3. Ensure the image is not too dark or too bright

#### Intense Points Detection Issues
**Error**: "Error during counting"
**Solution**:
1. Make sure the image has clear intense points
2. The algorithm works best with IHC-stained images
3. Adjust the threshold parameters if needed

### 5. File Permission Issues

#### Cannot Save Images
**Error**: Permission denied when saving
**Solution**:
1. Make sure the `saved_images` folder exists
2. Check folder permissions: `chmod 755 saved_images`
3. Run the application from a directory where you have write permissions

### 6. Performance Issues

#### Slow Application
**Solution**:
1. Close other applications using the camera
2. Reduce the camera resolution if needed
3. Make sure you have sufficient RAM available

#### Analysis Taking Too Long
**Solution**:
1. Use smaller images for analysis
2. Close other applications to free up CPU resources
3. The analysis algorithms are optimized for typical microscopy images

## Getting Help

If you encounter issues not covered here:

1. **Check the logs**: Look for error messages in the terminal
2. **Test dependencies**: Run `python test_dependencies.py`
3. **Reinstall**: Delete `.venv` folder and run `python setup.py` again
4. **Update**: Make sure you have the latest version of the code

## System Requirements

- **Python**: 3.8 or higher
- **RAM**: At least 4GB recommended
- **Camera**: USB webcam or built-in camera
- **OS**: Windows 10+, macOS 10.14+, or Linux 