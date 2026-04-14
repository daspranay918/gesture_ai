import subprocess
import uuid
import os

import cvzone
import cv2
from cvzone.HandTrackingModule import HandDetector
import numpy as np
import streamlit as st
import time

# -------------------- GLOBAL --------------------
last_call_time = 0

# -------------------- STREAMLIT UI --------------------
st.set_page_config(layout="wide")

col1, col2 = st.columns([3, 2])

with col1:
    run = st.checkbox("Run Camera", value=True)
    FRAME_WINDOW = st.image([])

with col2:
    st.title("Answer")
    subject_query = st.text_input("Enter math problem (optional):", "")
    output_text_area = st.empty()

# -------------------- CAMERA --------------------
cap = cv2.VideoCapture(0)
cap.set(3, 1280)
cap.set(4, 720)

# -------------------- HAND DETECTOR --------------------
detector = HandDetector(
    staticMode=False,
    maxHands=1,
    modelComplexity=1,
    detectionCon=0.7,
    minTrackCon=0.5
)

# -------------------- FUNCTIONS --------------------
def getHandInfo(img):
    hands, img = detector.findHands(img, draw=False, flipType=True)
    if hands:
        hand = hands[0]
        lmList = hand["lmList"]
        fingers = detector.fingersUp(hand)
        return fingers, lmList
    return None


def draw(info, prev_pos, canvas):
    fingers, lmList = info
    current_pos = None

    # ✍️ Draw with index finger
    if fingers == [0, 1, 0, 0, 0]:
        current_pos = lmList[8][0:2]
        if prev_pos is None:
            prev_pos = current_pos
        cv2.line(canvas, current_pos, prev_pos, (255, 0, 255), 10)

    # 🧹 Clear with thumb
    elif fingers == [1, 0, 0, 0, 0]:
        canvas = np.zeros_like(canvas)

    return current_pos, canvas


def sendToAI(canvas, fingers, query):
    global last_call_time

    # ✋ Trigger: 4 fingers
    if fingers == [1, 1, 1, 1, 0]:
        current_time = time.time()

        # ⏳ Cooldown (avoid multiple calls)
        if current_time - last_call_time < 3:
            return None

        last_call_time = current_time

        try:
            # 📸 Save drawing
            filename = f"temp_{uuid.uuid4().hex}.png"
            cv2.imwrite(filename, canvas)

            # 🧠 Call Gemini (env_ai)
            result = subprocess.check_output(
                ["env_ai\\Scripts\\python", "gemini_api.py", filename, query],
                text=True
            )

            # 🧹 Delete temp file
            os.remove(filename)

            return result.strip()

        except Exception as e:
            return f"Error: {str(e)}"

    return None


# -------------------- MAIN LOOP --------------------
prev_pos = None
canvas = None

if run:
    while True:
        success, img = cap.read()
        if not success or img is None:
            continue

        img = cv2.flip(img, 1)

        if canvas is None:
            canvas = np.zeros_like(img)

        info = getHandInfo(img)

        if info:
            fingers, lmList = info
            prev_pos, canvas = draw(info, prev_pos, canvas)

            result = sendToAI(canvas, fingers, subject_query)

            if result:
                output_text_area.subheader(result)

        # 🖼️ Combine camera + drawing
        image_combined = cv2.addWeighted(img, 0.7, canvas, 0.3, 0)
        FRAME_WINDOW.image(image_combined, channels="BGR")

        cv2.waitKey(1)