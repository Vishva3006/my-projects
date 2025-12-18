import cv2
import mediapipe as mp
import pyautogui
import numpy as np
# For frame rate limiting
import time
 
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
 
screen_width, screen_height = pyautogui.size()

# Capture video from webcam with Windows-friendly backends and fallback indices
def open_first_working_camera(indices=(0, 1, 2, 3, 4, 5), backends=None):
    if backends is None:
        # Removed CAP_MSMF (1400) for direct camera connection
        backends = [cv2.CAP_DSHOW, getattr(cv2, 'CAP_VFW', cv2.CAP_ANY), cv2.CAP_ANY]
    print("[Camera] Trying to open camera...")
    for idx in indices:
        for backend in backends:
            print(f"[Camera] Trying index {idx} with backend {backend} ({get_backend_name(backend)})...")
            cap = cv2.VideoCapture(idx, backend)
            if cap.isOpened():
                # Warm up camera
                warm_ok = False
                for _ in range(8):
                    ok, frame = cap.read()
                    if ok and frame is not None:
                        warm_ok = True
                        break
                    time.sleep(0.05)
                if warm_ok:
                    print(f"[Camera] Opened camera index {idx} with backend {backend} ({get_backend_name(backend)})")
                    return cap, idx, backend
            cap.release()
    # Final plain fallback without specifying backend (most direct connection)
    print("[Camera] Trying plain VideoCapture(0) without backend...")
    cap = cv2.VideoCapture(0)
    if cap.isOpened():
        # Warm up
        for _ in range(8):
            ok, frame = cap.read()
            if ok and frame is not None:
                print("[Camera] Opened camera index 0 with default backend")
                return cap, 0, cv2.CAP_ANY
            time.sleep(0.05)
    return None, None, None

# Capture video from webcam with Windows-friendly backends and fallback indices
def open_first_working_camera(indices=(0, 1, 2, 3, 4, 5), backends=None):
    if backends is None:
        # Removed CAP_MSMF (1400) for direct camera connection
        backends = [cv2.CAP_DSHOW, getattr(cv2, 'CAP_VFW', cv2.CAP_ANY), cv2.CAP_ANY]

    print("[Camera] Trying to open camera...")
    print(f"[Camera] Available camera indices to try: {list(indices)}")

    for idx in indices:
        for backend in backends:
            print(f"[Camera] Trying index {idx} with backend {backend} ({get_backend_name(backend)})...")
            cap = cv2.VideoCapture(idx, backend)
            if cap.isOpened():
                # Warm up camera
                warm_ok = False
                for _ in range(8):
                    ok, frame = cap.read()
                    if ok and frame is not None:
                        warm_ok = True
                        break
                    time.sleep(0.05)
                if warm_ok:
                    print(f"[Camera] Opened camera index {idx} with backend {backend} ({get_backend_name(backend)})")
                    return cap, idx, backend
            cap.release()

    # Final plain fallback without specifying backend (most direct connection)
    print("[Camera] Trying plain VideoCapture(0) without backend...")
    cap = cv2.VideoCapture(0)
    if cap.isOpened():
        # Warm up
        for _ in range(8):
            ok, frame = cap.read()
            if ok and frame is not None:
                print("[Camera] Opened camera index 0 with default backend")
                return cap, 0, cv2.CAP_ANY
            time.sleep(0.05)
    return None, None, None

def list_available_cameras(max_cameras=10):
    """List all available camera devices"""
    print("[Camera] Scanning for available cameras...")
    available = []

    for i in range(max_cameras):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            # Try to read a frame to confirm it's working
            ret, frame = cap.read()
            if ret and frame is not None and frame.size > 0:
                height, width = frame.shape[:2]
                print(f"[Camera] ✓ Camera {i}: {width}x{height} resolution")
                available.append(i)
            else:
                print(f"[Camera] ✗ Camera {i}: Opens but no frame data")
            cap.release()
        else:
            print(f"[Camera] ✗ Camera {i}: Not available")

    return available

def get_backend_name(backend):
    backend_names = {
        0: "CAP_ANY",
        200: "CAP_VFW",
        700: "CAP_DSHOW",
        1400: "CAP_MSMF",
        1900: "CAP_MJPG",
        2000: "CAP_FFMPEG"
    }
    return backend_names.get(backend, f"Unknown ({backend})")

# ... existing code ...

# First, let's scan for available cameras

# Prefer camera 1 if available and valid, otherwise fallback to camera 0
available_cameras = list_available_cameras()
if available_cameras:
    print(f"[Camera] Found {len(available_cameras)} working camera(s): {available_cameras}")
    # Prefer camera 1 if available
    if 1 in available_cameras:
        indices_to_try = [1, 0] + [i for i in available_cameras if i not in (0, 1)]
    else:
        indices_to_try = [0] + [i for i in available_cameras if i != 0]
else:
    print("[Camera] No working cameras found, trying default indices...")
    indices_to_try = [1, 0, 2, 3, 4, 5]

cap, current_camera_index, current_backend = open_first_working_camera(indices=indices_to_try)
if cap is None:
    raise RuntimeError("Could not open any webcam (tried indices 0-2). Close other camera apps (e.g., Teams/Zoom) and try again.")
else:
    print(f"[Camera] Successfully opened camera {current_camera_index} using {get_backend_name(current_backend)}")
    # Optional: set a common resolution that many webcams support
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

# Cursor smoothing and sensitivity (DPI) parameters
SMOOTHING = 0.95  # higher for more smoothness
SENSITIVITY = 1.0  # lower for easier control (DPI)
prev_cursor_x, prev_cursor_y = None, None
CLICK_COOLDOWN = 0.5  # seconds
last_click_time = 0

# Accelerator state
ACCELERATOR_KEY = 'right'  # Key to simulate for accelerator
accelerator_active = False
last_accelerator_time = 0
ACCELERATOR_DELAY = 0.1  # seconds between accelerator presses

# Frame rate limiting
FRAME_DELAY = 1/30  # 30 FPS
last_frame_time = time.time()

with mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7) as hands:

    while True:
        # Robust frame grab with retry and reopen on error
        try:
            ret, frame = cap.read()
        except cv2.error as e:
            print(f"[Camera] Read error: {e}. Reopening camera...")
            if 'cap' in locals() and cap is not None:
                cap.release()
            cap, current_camera_index, _ = open_first_working_camera()
            if cap is None:
                print("[Camera] Reopen failed. Exiting.")
                break
            continue
        if not ret or frame is None:
            # quick retries before reopening
            retry_ok = False
            for _ in range(3):
                time.sleep(0.05)
                try:
                    ret2, frame2 = cap.read()
                except cv2.error:
                    ret2, frame2 = False, None
                if ret2 and frame2 is not None:
                    ret, frame = ret2, frame2
                    retry_ok = True
                    break
            if not retry_ok:
                print("[Camera] Frame grab failed. Reopening camera...")
                cap.release()
                cap, current_camera_index, _ = open_first_working_camera()
                if cap is None:
                    break
                continue
        # If frame is black or invalid, show error on window
        if frame is None or (hasattr(frame, 'sum') and frame.sum() == 0):
            error_frame = None
            if frame is None:
                error_frame = 255 * np.ones((480, 640, 3), dtype=np.uint8)
            else:
                error_frame = frame.copy()
            cv2.putText(error_frame, 'Camera Error: No Frame', (50, 200), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0,0,255), 3)
            cv2.imshow('Hand Tracking Mouse Control', error_frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
            continue

        # Frame rate limiting (sleep instead of infinite continue)
        current_time = time.time()
        elapsed = current_time - last_frame_time
        if elapsed < FRAME_DELAY:
            time.sleep(FRAME_DELAY - elapsed)
        last_frame_time = time.time()

        # Flip the frame horizontally for natural interaction
        frame = cv2.flip(frame, 1)
        frame_height, frame_width, _ = frame.shape

        # Show active camera index
        cv2.putText(frame, f'Camera: {current_camera_index}', (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)

        # Convert frame color to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Process the frame to find hands
        results = hands.process(rgb_frame)

        if results.multi_hand_landmarks:
            hand_landmarks = results.multi_hand_landmarks[0]
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            landmarks = hand_landmarks.landmark
                    # If frame is black or invalid, show error on window
            if frame is None or frame.sum() == 0:
                        error_frame = None
                        if frame is None:
                            error_frame = 255 * np.ones((480, 640, 3), dtype=np.uint8)
                        else:
                            error_frame = frame.copy()
                        cv2.putText(error_frame, 'Camera Error: No Frame', (50, 200), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0,0,255), 3)
                        cv2.imshow('Hand Tracking Mouse Control', error_frame)
                        if cv2.waitKey(1) & 0xFF == ord('q'):
                            break
                        continue
            index_finger_tip = landmarks[8]
            x_norm = index_finger_tip.x
            y_norm = index_finger_tip.y
            cursor_x = int(x_norm * screen_width * SENSITIVITY)
            cursor_y = int(y_norm * screen_height * SENSITIVITY)
            if prev_cursor_x is not None and prev_cursor_y is not None:
                cursor_x = int(prev_cursor_x + SMOOTHING * (cursor_x - prev_cursor_x))
                cursor_y = int(prev_cursor_y + SMOOTHING * (cursor_y - prev_cursor_y))
            pyautogui.moveTo(cursor_x, cursor_y)
            prev_cursor_x, prev_cursor_y = cursor_x, cursor_y
            
            # Finger tips
            thumb_tip = landmarks[4]
            index_tip = landmarks[8]
            middle_tip = landmarks[12]
            ring_tip = landmarks[16]  # New: ring finger for accelerator
            
            # Calculate distances
            tip_distance = ((thumb_tip.x - index_tip.x) ** 2 + (thumb_tip.y - index_tip.y) ** 2) ** 0.5
            tip_distance_middle = ((thumb_tip.x - middle_tip.x) ** 2 + (thumb_tip.y - middle_tip.y) ** 2) ** 0.5
            tip_distance_ring = ((thumb_tip.x - ring_tip.x) ** 2 + (thumb_tip.y - ring_tip.y) ** 2) ** 0.5  # New: ring finger distance
            
            TOUCH_THRESHOLD = 0.05  # Reduced from 0.06 for easier clicking
            RIGHT_TOUCH_THRESHOLD = 0.06
            ACCELERATOR_THRESHOLD = 0.07  # New: threshold for accelerator
            CLICK_HOLD_DURATION = 0.1  # seconds
            
            cursor_color = (255, 0, 0)
            clicked = False
            
            # Visual feedback state
            FEEDBACK_TIMEOUT = 0.5  # seconds
            if 'last_feedback_time' not in locals():
                last_feedback_time = 0
                last_feedback_text = ''
                last_feedback_color = (255, 255, 255)
                last_feedback_pos = (10, 50)
            
            # Double click detection
            DOUBLE_CLICK_DELAY = 0.3  # Max time between clicks (seconds)
            
            # Thumb + index finger: left click
            if tip_distance < TOUCH_THRESHOLD:
                current_click_time = time.time()
                
                # Check for double click (two quick taps)
                if current_click_time - last_click_time < DOUBLE_CLICK_DELAY:
                    pyautogui.doubleClick()
                    last_feedback_text = 'Double Click!'
                else:
                    pyautogui.click()
                    last_feedback_text = 'Click!'
                
                last_click_time = current_click_time
                last_feedback_time = current_click_time
                last_feedback_color = (0, 255, 0)
                last_feedback_pos = (10, 50)
                cursor_color = (0, 255, 0)

            # Thumb + middle finger: right click
            if tip_distance_middle < RIGHT_TOUCH_THRESHOLD:
                current_click_time = time.time()
                if current_click_time - last_click_time > CLICK_COOLDOWN:
                    pyautogui.rightClick()
                    last_click_time = current_click_time
                    last_feedback_text = 'Right Click!'
                    last_feedback_time = current_click_time
                    last_feedback_color = (0, 0, 255)
                    last_feedback_pos = (10, 90)
                    cursor_color = (0, 0, 255)
                    clicked = True
            # Thumb + ring finger: accelerator (continuous press)
            if tip_distance_ring < ACCELERATOR_THRESHOLD:
                if not accelerator_active:
                    pyautogui.keyDown(ACCELERATOR_KEY)
                    accelerator_active = True
                last_feedback_text = 'ACCELERATING >>>'
                last_feedback_time = time.time()
                last_feedback_color = (255, 165, 0)
                last_feedback_pos = (10, 130)
                cursor_color = (255, 165, 0)
            elif accelerator_active:
                pyautogui.keyUp(ACCELERATOR_KEY)
                accelerator_active = False
            
            # Draw feedback if within timeout
            if time.time() - last_feedback_time < FEEDBACK_TIMEOUT:
                cv2.putText(frame, last_feedback_text, last_feedback_pos, cv2.FONT_HERSHEY_SIMPLEX,
                            1, last_feedback_color, 2)
            cv2.circle(frame, (cursor_x, cursor_y), 15, cursor_color, -1)

        # Show the frame
        cv2.imshow('Hand Tracking Mouse Control', frame)

        # Exit on pressing 'q'
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

# Make sure to release accelerator when exiting
pyautogui.keyUp(ACCELERATOR_KEY)
cap.release()
cv2.destroyAllWindows()
