# PPT Hand Gesture Control

Control your PowerPoint slides without touching anything! Just use your hand gestures. This Python script uses your webcam to detect your hand movements and automatically switches slides.

## What You Need

- Python 3.7+
- OpenCV
- MediaPipe
- PyAutoGUI
- PyGetWindow
- NumPy

## Setup

Install the libraries:
```bash
pip install opencv-python mediapipe pyautogui pygetwindow numpy
```

Make sure your webcam works!

## How to Use

1. Run the script:
```bash
python python.py
```

2. Pick your PowerPoint file when asked

3. Your presentation starts automatically

4. Move your hand to control:
   - Move your index finger to the **left** → Previous slide
   - Move your index finger to the **right** → Next slide
   - Make a **fist** → Pause mode (stop responding to hand movements)
   - Make a fist again → Resume mode

5. Press **Q** to quit

## How It Works

The script watches your webcam and:
- Detects where your hand is
- Tracks your index finger movement
- Sends commands to PowerPoint based on your finger position
- Shows everything on screen so you can see what's happening

## Want to Tweak It?

You can change these values in the code:
- `CENTER_MARGIN`: How far from center you need to move (default: 40)
- `min_detection_confidence`: How good the hand detection needs to be (default: 0.8)
- Make it stricter or more lenient based on what works for you

## Issues?

- **Can't detect hand?** → Make sure the light is good and your hand is visible
- **It's having a seizure?** → Try adjusting the settings above
- **PowerPoint not responding?** → Click on PowerPoint first to make sure it's active

Have fun presenting!
"# KJD_Hand_gesture_PPT_Controllercode" 
