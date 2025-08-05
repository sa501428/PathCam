# PATHCAM - Camera Application

A Python-based desktop camera application for capturing images, drawing annotations, running analysis algorithms, and viewing saved images in a gallery.

## Features

- **Camera Capture**: Real-time webcam feed with capture functionality
- **Image Saving**: Automatically saves captured images to a local folder with timestamps
- **Annotation Drawing**: Click and drag to draw rectangular annotations on images
- **Analysis Algorithms**: 
  - Segmentation using watershed algorithm
  - Intense points counting for IHC analysis
- **Gallery View**: Browse and view all saved images
- **Cross-platform**: Works on both Windows and macOS

## Installation

### Quick Setup (Recommended)
```bash
python setup.py
```

### Manual Setup
1. **Install Python 3.8+** if not already installed

2. **Create virtual environment**:
   ```bash
   python -m venv .venv
   ```

3. **Activate virtual environment**:
   - **macOS/Linux**: `source .venv/bin/activate`
   - **Windows**: `.venv\Scripts\activate`

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. **Run the application**:
   ```bash
   # Using launcher scripts
   ./run.sh          # macOS/Linux
   run.bat           # Windows
   
   # Or manually
   source .venv/bin/activate && python main.py  # macOS/Linux
   .venv\Scripts\activate && python main.py     # Windows
   ```

2. **Camera Controls**:
   - Click "Start Camera" to begin camera feed
   - Click "Capture Image" to save the current frame
   - Click "Stop Camera" to stop the feed

3. **Annotations**:
   - Click and drag in the annotation area to draw rectangular boxes
   - Annotations are saved with the image when captured

4. **Analysis**:
   - "Run Segmentation": Performs watershed segmentation to detect and count regions
   - "Count Intense Points": Detects and counts intense brown-stained points (IHC analysis)
   - "Clear Results": Clears the analysis display

5. **Gallery**:
   - Click "Refresh Gallery" to load all saved images
   - Images are displayed in a grid layout with filenames

## File Structure

```
PATHCAM/
├── main.py              # Main application
├── requirements.txt     # Python dependencies
├── README.md           # This file
├── instructions.txt    # Original requirements
└── saved_images/       # Folder where captured images are saved
    ├── capture_YYYYMMDD_HHMMSS.png
    └── capture_YYYYMMDD_HHMMSS_annotations.json
```

## Technical Details

### Dependencies
- **PySide6**: Modern Qt-based GUI framework
- **OpenCV**: Camera capture and image processing
- **scikit-image**: Image analysis algorithms
- **NumPy**: Numerical computations
- **Matplotlib**: Results visualization

### Analysis Algorithms

#### Segmentation
1. Converts image to grayscale
2. Applies Otsu's thresholding
3. Performs morphological operations (opening/closing)
4. Uses distance transform and watershed algorithm
5. Counts connected regions

#### Intense Points Counting
1. Applies adaptive thresholding
2. Finds connected components
3. Filters by area and intensity
4. Counts qualifying points

## Troubleshooting

- **Camera not working**: The app tries multiple camera indices (0, 1). Ensure your webcam is connected and not in use by other applications.
- **Analysis errors**: Make sure the image has sufficient contrast and is not too dark/bright.
- **GUI issues**: On macOS, you might need to run with `pythonw main.py` instead of `python main.py`.

## Future Enhancements

- Support for different camera resolutions
- More annotation types (polygons, circles)
- Additional analysis algorithms
- Export results to CSV/Excel
- Batch processing of saved images
- Integration with external AI models 