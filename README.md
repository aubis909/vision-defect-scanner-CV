# Vision Defect Scanner (CV)

A lightweight desktop computer vision application built with OpenCV, NumPy, and [FreeSimpleGUI](https://pypi.org/project/FreeSimpleGUI/) that compares a test image against a reference ("perfect") template image and highlights detected defects.

> **Note:** This project uses `FreeSimpleGUI`, an open-source drop-in replacement for PySimpleGUI (which has been discontinued and removed from public PyPI).

## How It Works

1. **Resize** the test image to match the template image dimensions.
2. **Convert** both images to grayscale.
3. **Blur** both images with a Gaussian filter (`(9, 9)`) to suppress minor noise and texture differences.
4. **Compute the absolute difference** (`cv2.absdiff`) between the template and test images.
5. **Threshold** the difference image (`20`) to create a binary mask of changed regions.
6. **Dilate** the mask (`5x5` kernel, `2` iterations) to fill small holes and merge nearby noise.
7. **Find contours** and draw red bounding boxes labeled `Defect` around any contour larger than the area threshold (`500` pixels).

## Project Structure

```text
vision-defect-scanner-CV/
├── main.py                 # GUI application and defect detection logic
├── requirements.txt        # Python dependencies
├── .gitignore              # Git ignore rules
├── template.png            # Sample reference (non-defective) image
├── defective_scissors.png  # Sample defective test image
└── README.md               # Project documentation
```

## Prerequisites

- **Python 3.9+**
- **Tkinter** (required by FreeSimpleGUI)
  - Windows / macOS: Included with standard Python installers.
  - Linux (Debian/Ubuntu): `sudo apt-get install python3-tk`

## Installation

1. Clone the repository and enter the project directory:
   ```bash
   git clone https://github.com/aubis909/vision-defect-scanner-CV.git
   cd vision-defect-scanner-CV
   ```

2. Create and activate a virtual environment:

   **Windows (PowerShell):**
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

   **macOS / Linux:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Install the dependencies:
   ```bash
   python -m pip install -r requirements.txt
   ```

## Usage

Run the application:

```bash
python main.py
```

1. Click **Browse** next to field 1 and select the reference template image (e.g., `template.png`).
2. Click **Browse** next to field 2 and select the test image to inspect (e.g., `defective_scissors.png`).
3. Click **Compare Images & Find Defects**.
4. View the status message and output image with detected defects outlined in red.

## Configuration / Tuning

You can adjust sensitivity directly in `find_defects()` inside [main.py](main.py):

- **Minimum defect area** (line 49):
  ```python
  if cv2.contourArea(contour) > 500:
  ```
  Increase to ignore smaller differences; decrease to detect finer defects.
- **Pixel difference threshold** (line 34):
  ```python
  _, thresh_image = cv2.threshold(diff_image, 20, 255, cv2.THRESH_BINARY)
  ```
  Increase to be less sensitive to lighting/noise differences; decrease to be more sensitive.
