import cv2
import mediapipe as mp
import pyautogui
import time
import numpy as np
from collections import deque
import os
import pygetwindow as gw
import tkinter as tk
from tkinter import filedialog

root = tk.Tk()
root.withdraw()
ppt_path = filedialog.askopenfilename(
    title="Select PowerPoint file",
    filetypes=[("PowerPoint files", "*.pptx *.ppt")]
)
if not ppt_path:
    print("No file selected. Exiting.")
    exit()

os.startfile(ppt_path)
time.sleep(3)
pyautogui.press('f5')
time.sleep(1)

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.8,
    min_tracking_confidence=0.8,
    model_complexity=1
)
mp_drawing = mp.solutions.drawing_utils

ZONE_WIDTH = 150  
DWELL_TIME = 0.8 
PAUSE_Y = 10     
CENTER_LINE = None
CENTER_MARGIN = 40

PAUSE_BTN_W = 1900
PAUSE_BTN_H = 150
PAUSE_BTN_X = None
PAUSE_BTN_Y = 30

last_zone = None
zone_entry_time = 0
ppt_win = None

cap = cv2.VideoCapture(0)

cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920) 
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)

def get_powerpoint_window():
    """Get PowerPoint slideshow window"""
    for w in gw.getAllTitles():
        if "powerpoint slide show" in w.lower():
            return gw.getWindowsWithTitle(w)[0]
    return None

cv2.namedWindow("Index Finger Control", cv2.WND_PROP_FULLSCREEN)
cv2.setWindowProperty("Index Finger Control", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

def is_fist(landmarks):
    tips = [8, 12, 16, 20]
    return all(landmarks[tip].y > landmarks[tip-2].y for tip in tips)

def is_index_middle_extended(landmarks):
    return (landmarks[8].y < landmarks[6].y) and (landmarks[12].y < landmarks[10].y)

def is_only_index_middle_extended(landmarks):
    index_extended = landmarks[8].y < landmarks[6].y
    middle_extended = landmarks[12].y < landmarks[10].y
    ring_folded = landmarks[16].y > landmarks[14].y
    pinky_folded = landmarks[20].y > landmarks[18].y
    thumb_folded = landmarks[4].x < landmarks[3].x
    min_dist = abs(landmarks[8].x - landmarks[12].x) > 0.10
    hand_upright = landmarks[0].y < landmarks[8].y

    return (
        index_extended and
        middle_extended and
        ring_folded and
        pinky_folded and
        thumb_folded and
        min_dist and
        hand_upright
    )

hold_mode = False
prev_fist = False
show_hold_off = False
hold_off_time = 0

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        continue

    frame = cv2.flip(frame, 1)
    h, w = frame.shape[:2]
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    if CENTER_LINE is None:
        CENTER_LINE = w // 2
        PAUSE_BTN_X = (w - PAUSE_BTN_W) // 2

    btn_color = (0, 0, 255) if hold_mode else (0, 255, 0)
    btn_label = "RESUME" if hold_mode else "PAUSE"
    cv2.rectangle(frame, (PAUSE_BTN_X, PAUSE_BTN_Y), (PAUSE_BTN_X + PAUSE_BTN_W, PAUSE_BTN_Y + PAUSE_BTN_H), btn_color, -1)
    cv2.putText(frame, btn_label, (PAUSE_BTN_X + 30, PAUSE_BTN_Y + 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255,255,255), 3)

    if results.multi_hand_landmarks:
        hand = results.multi_hand_landmarks[0]
        landmarks = hand.landmark

        x = int(landmarks[8].x * w)
        y = int(landmarks[8].y * h)

        cv2.circle(frame, (x, y), 15, (0,255,0), -1)

        is_current_fist = is_fist(landmarks)
        finger_on_btn = (PAUSE_BTN_X <= x <= PAUSE_BTN_X + PAUSE_BTN_W) and (PAUSE_BTN_Y <= y <= PAUSE_BTN_Y + PAUSE_BTN_H)

        if not hold_mode:
            if is_current_fist and not prev_fist:
                hold_mode = True
                time.sleep(0.5) 
            prev_fist = is_current_fist
        else:
            if finger_on_btn and not prev_fist:
                hold_mode = False
                show_hold_off = True
                hold_off_time = time.time()
                time.sleep(0.5)  
            prev_fist = finger_on_btn

        if hold_mode:
            cv2.putText(frame, "HOLD MODE: ON", (w//2-120, PAUSE_BTN_Y + PAUSE_BTN_H + 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 2)
        else:
            if x < CENTER_LINE - CENTER_MARGIN:
                ppt_win = get_powerpoint_window()
                if ppt_win:
                    ppt_win.activate()
                pyautogui.press('left')
                cv2.putText(frame, "PREV SLIDE", (50, 50),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)
                time.sleep(1.5)
            elif x > CENTER_LINE + CENTER_MARGIN:
                ppt_win = get_powerpoint_window()
                if ppt_win:
                    ppt_win.activate()
                pyautogui.press('right')
                cv2.putText(frame, "NEXT SLIDE", (w-250, 50),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)
                time.sleep(1.5)
        mp_drawing.draw_landmarks(frame, hand, mp_hands.HAND_CONNECTIONS)

    if hold_mode:
        cv2.putText(frame, "HOLD MODE: ON", (w//2-120, PAUSE_BTN_Y + PAUSE_BTN_H + 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 2)
    if show_hold_off and (time.time() - hold_off_time < 1.5):
        cv2.putText(frame, "HOLD MODE: OFF", (w//2-120, PAUSE_BTN_Y + PAUSE_BTN_H + 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)
    elif show_hold_off:
        show_hold_off = False

    cv2.imshow("Index Finger Control", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()