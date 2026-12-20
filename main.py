import cv2
import numpy as np
import FreeSimpleGUI as sg

def find_defects(template_image, test_image):
    """
    Finds defects by comparing a test image to a template.
    Returns a tuple containing: (the final image with defects marked, the status message).
    """
    # Create a copy of the test image to draw the results on
    output_image = test_image.copy()
    defect_found = False # A flag to track if we find any significant defects

    # --- Pre-processing ---
    # Resize images to be the same size for an accurate comparison
    height, width = template_image.shape[:2]
    test_image_resized = cv2.resize(test_image, (width, height))
    # --- THIS IS THE CORRECTED LINE ---
    output_image_resized = cv2.resize(output_image, (width, height))

    # Convert images to grayscale for simpler analysis
    template_gray = cv2.cvtColor(template_image, cv2.COLOR_BGR2GRAY)
    test_image_gray = cv2.cvtColor(test_image_resized, cv2.COLOR_BGR2GRAY)

    # Apply a slight blur to reduce minor camera noise and texture differences
    template_blur = cv2.GaussianBlur(template_gray, (9, 9), 0)
    test_image_blur = cv2.GaussianBlur(test_image_gray, (9, 9), 0)

    # --- Core Logic ---
    # Calculate the absolute difference between the template and the test image
    diff_image = cv2.absdiff(template_blur, test_image_blur)
    
    # Threshold the difference image to create a binary (black & white) mask of the defects
    _, thresh_image = cv2.threshold(diff_image, 20, 255, cv2.THRESH_BINARY)
    
    # Use Morphology to clean up the mask (fill in holes, remove small noise spots)
    kernel = np.ones((5, 5), np.uint8)
    dilated_image = cv2.dilate(thresh_image, kernel, iterations=2)

    # --- Analysis ---
    # Find the contours (outlines) of all the white blobs (potential defects)
    contours, _ = cv2.findContours(dilated_image, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # Loop through all the found contours
    for contour in contours:
        # --- This is the SENSITIVITY knob ---
        # Change this value to detect smaller or larger defects.
        # A higher number means less sensitive (ignores smaller defects).
        if cv2.contourArea(contour) > 500:
            defect_found = True # If a contour is large enough, we set our flag to True
            x, y, w, h = cv2.boundingRect(contour)
            # Draw a red rectangle around the defect on the output image
            cv2.rectangle(output_image_resized, (x, y), (x + w, y + h), (0, 0, 255), 2)
            cv2.putText(output_image_resized, "Defect", (x, max(y - 5, 15)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
            
    # After checking all contours, create the final status message
    if defect_found:
        status_message = "Status: DEFECT DETECTED!"
    else:
        status_message = "Status: No Defects Found."
            
    # Return both the final image and the status message
    return output_image_resized, status_message

def main():
    # --- GUI Setup ---
    sg.theme('SystemDefault1')

    # A simplified layout showing only the final result
    file_types = (("Image Files", "*.png *.jpg *.jpeg *.bmp"), ("All Files", "*.*"))
    layout = [
        [sg.Text("1. Select the 'perfect' template image:")],
        [sg.Input(key="-TEMPLATE-", readonly=True, size=(50, 1)), sg.FileBrowse(file_types=file_types)],
        [sg.Text("2. Select the test image to inspect:")],
        [sg.Input(key="-TEST-", readonly=True, size=(50, 1)), sg.FileBrowse(file_types=file_types)],
        [sg.Button("Compare Images & Find Defects", size=(30, 2), font=('Helvetica', 12))],
        [sg.HSeparator()],
        [
            sg.Column([
                [sg.Text("Analysis Result", font=('Helvetica', 14))],
                [sg.Text("Status: Waiting for analysis...", key='-STATUS-', font=('Helvetica', 12), text_color='blue')],
                [sg.Image(key="-RESULT-")]
            ])
        ]
    ]

    window = sg.Window("Image Defect Detector", layout)

    # --- Main Application Loop ---
    while True:
        event, values = window.read()

        if event == sg.WIN_CLOSED:
            break

        if event == "Compare Images & Find Defects":
            template_path = values["-TEMPLATE-"]
            test_path = values["-TEST-"]
            
            if not template_path or not test_path:
                sg.popup_error("Error: Please select both a template and a test image.")
                continue

            template_img = cv2.imread(template_path)
            test_img = cv2.imread(test_path)

            if template_img is None or test_img is None:
                sg.popup_error("Error: Could not read one of the image files. Check paths.")
                continue

            # --- Run the core logic ---
            # The function now only returns two values
            result_image, status_msg = find_defects(template_img, test_img)
            
            # --- Update the GUI ---
            res_imgbytes = cv2.imencode('.png', result_image)[1].tobytes()
            window['-RESULT-'].update(data=res_imgbytes)
            
            status_color = 'red' if "DEFECT" in status_msg else 'green'
            window['-STATUS-'].update(status_msg, text_color=status_color)

    # --- Cleanup ---
    window.close()


if __name__ == "__main__":
    main()
