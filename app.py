import streamlit as st
import subprocess
from random import randint
import numpy as np
import pickle
import streamlit as st
import base64
import streamlit as st

def get_base64(bin_file):
    with open(bin_file, 'rb') as f:
        data = f.read()
    return base64.b64encode(data).decode()

def set_background(png_file):
    bin_str = get_base64(png_file)
    page_bg_img = '''
    <style>
    .stApp {
    background-image: url("data:background/background.avif;base64,%s");
    background-position: center;
    background-size: cover;
    }
    </style>
    ''' % bin_str
    st.markdown('<style>h1 { color: Black ; }</style>', unsafe_allow_html=True)

    st.markdown('<style>p { color: Black; }</style>', unsafe_allow_html=True)
    st.markdown(page_bg_img, unsafe_allow_html=True)
set_background('background/3.webp')
# Streamlit app title
st.title("Mouse Cursor Control using Eye Movements")


import streamlit as st
import cv2
import pyautogui
import numpy as np

# Title of the app
# st.title("Mouse Cursor Control using Eye Movements")

# Checkbox to start/stop the webcam feed
run = st.checkbox('Run')
FRAME_WINDOW = st.empty()  # Placeholder for the video frame

# Load OpenCV's pre-trained Haar Cascade classifiers for face and eyes detection
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')

# Initialize the webcam
camera = cv2.VideoCapture(0)  # If you have multiple cameras, try changing the index (0, 1, 2)

if not camera.isOpened():
    st.error("Failed to access the webcam. Make sure it's connected and accessible.")
else:
    st.success("Webcam accessed successfully.")

# Function to detect face and eyes and perform mouse actions
def detect_face_and_eyes(gray_frame, frame):
    """
    Detect face and eyes in the frame and move the mouse cursor
    based on the position of the eyes. Detect left and right clicks
    based on eye movement patterns.
    """
    faces = face_cascade.detectMultiScale(gray_frame, 1.3, 5)

    for (x, y, w, h) in faces:
        # Draw rectangle around the face
        cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 0, 0), 2)
        roi_gray = gray_frame[y:y + h, x:x + w]
        roi_color = frame[y:y + h, x:x + w]

        # Detect eyes within the region of interest (ROI) of the face
        eyes = eye_cascade.detectMultiScale(roi_gray)
        eye_positions = []
        for (ex, ey, ew, eh) in eyes:
            # Draw rectangle around the eyes
            cv2.rectangle(roi_color, (ex, ey), (ex + ew, ey + eh), (0, 255, 0), 2)

            # Track the center of the eye
            eye_center_x = x + ex + ew // 2
            eye_center_y = y + ey + eh // 2
            eye_positions.append((eye_center_x, eye_center_y))

            # Get screen size for proportional cursor movement
            screen_width, screen_height = pyautogui.size()

            # Move mouse cursor based on eye position (scaling eye position to screen size)
            pyautogui.moveTo(eye_center_x * screen_width // frame.shape[1],
                             eye_center_y * screen_height // frame.shape[0])

        # If two eyes are detected, track the movement and simulate clicks
        if len(eye_positions) == 2:
            left_eye, right_eye = eye_positions
            left_x, left_y = left_eye
            right_x, right_y = right_eye

            # Measure horizontal movement between eyes to simulate left/right clicks
            horizontal_movement = abs(left_x - right_x)

            # Simulate left click if eyes are close together (indicating focus on a point)
            if horizontal_movement < 20:
                pyautogui.click(button='left')

            # Simulate right click if eyes are far apart (as a custom indicator)
            elif horizontal_movement > 100:
                pyautogui.click(button='right')

            # Display eye movement direction (left, right, up, down)
            if left_x < frame.shape[1] // 3:
                cv2.putText(frame, "Looking Left", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            elif left_x > 2 * frame.shape[1] // 3:
                cv2.putText(frame, "Looking Right", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            if left_y < frame.shape[0] // 3:
                cv2.putText(frame, "Looking Up", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            elif left_y > 2 * frame.shape[0] // 3:
                cv2.putText(frame, "Looking Down", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    return frame

# Loop to process the webcam feed while the checkbox is checked
while run:
    ret, frame = camera.read()
    if ret:
        # Convert the frame to grayscale for face and eye detection
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # Detect face and eyes, and control the cursor
        detected_frame = detect_face_and_eyes(gray, frame)

        # Display the processed frame in Streamlit
        FRAME_WINDOW.image(cv2.cvtColor(detected_frame, cv2.COLOR_BGR2RGB))
    else:
        st.error("Failed to capture video from the webcam.")

# If the checkbox is not checked, stop the webcam
if not run:
    camera.release()
    st.write("Webcam feed stopped.")
