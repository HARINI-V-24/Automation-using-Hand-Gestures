import cv2 
import mediapipe as mp
import pyautogui
import time
import math
import webbrowser
import os

# Path to Microsoft Edge executable (Windows)
edge_path = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

# Register Edge as a browser
webbrowser.register('edge', None, webbrowser.BackgroundBrowser(edge_path))

# Open YouTube in Edge
webbrowser.get('edge').open("https://youtu.be/15PK38MUEPM")

time.sleep(5)

def count_fingers(lst):
    cnt = 0
    thresh = (lst.landmark[0].y*100 - lst.landmark[9].y*100)/2

    if (lst.landmark[5].y*100 - lst.landmark[8].y*100) > thresh:
        cnt += 1
    if (lst.landmark[9].y*100 - lst.landmark[12].y*100) > thresh:
        cnt += 1
    if (lst.landmark[13].y*100 - lst.landmark[16].y*100) > thresh:
        cnt += 1
    if (lst.landmark[17].y*100 - lst.landmark[20].y*100) > thresh:
        cnt += 1
    if (lst.landmark[5].x*100 - lst.landmark[4].x*100) > 6:
        cnt += 1

    return cnt 

def distance(p1, p2):
    return math.hypot(p2.x - p1.x, p2.y - p1.y)

cap = cv2.VideoCapture(0)

drawing = mp.solutions.drawing_utils
hands = mp.solutions.hands
hand_obj = hands.Hands(max_num_hands=2)

start_init = False 
prev = -1

while True:
    end_time = time.time()
    _, frm = cap.read()
    frm = cv2.flip(frm, 1)
    h, w, _ = frm.shape  # for converting normalized coords to pixels

    res = hand_obj.process(cv2.cvtColor(frm, cv2.COLOR_BGR2RGB))

    if res.multi_hand_landmarks and res.multi_handedness:
        for i, hand_keyPoints in enumerate(res.multi_hand_landmarks):
            handedness = res.multi_handedness[i].classification[0].label  # "Right" or "Left"

            if handedness == "Right":   # ✅ Right hand → keyboard actions
                cnt = count_fingers(hand_keyPoints)

                if not (prev == cnt):
                    if not start_init:
                        start_time = time.time()
                        start_init = True
                    elif (end_time - start_time) > 0.2:
                        if cnt == 1:
                            pyautogui.press("right")        #little finger
                        elif cnt == 2:
                            pyautogui.press("left")         #index+middle
                        elif cnt == 5:
                            pyautogui.press("space")        #plam(all 5 fingers)

                        prev = cnt
                        start_init = False

            elif handedness == "Left":   # ✅ Left hand → volume control
                thumb_tip = hand_keyPoints.landmark[4]
                index_tip = hand_keyPoints.landmark[8]

                # Convert to pixel coords
                x1, y1 = int(thumb_tip.x * w), int(thumb_tip.y * h)
                x2, y2 = int(index_tip.x * w), int(index_tip.y * h)

                # Calculate distance
                dist = distance(thumb_tip, index_tip)

                # Choose color based on distance
                if dist < 0.05:       # Fingers close → RED
                    color = (0, 0, 255)
                    pyautogui.press("volumedown")
                elif dist < 0.1:      # Medium distance → YELLOW
                    color = (0, 255, 255)
                else:                 # Fingers far → GREEN
                    color = (0, 255, 0)
                    pyautogui.press("volumeup")

                # Draw line between thumb and index
                cv2.line(frm, (x1, y1), (x2, y2), color, 3)

                # Draw circles on tips
                cv2.circle(frm, (x1, y1), 8, (0, 0, 255), -1)
                cv2.circle(frm, (x2, y2), 8, (0, 0, 255), -1)

            # Draw hand landmarks
            drawing.draw_landmarks(frm, hand_keyPoints, hands.HAND_CONNECTIONS)

    cv2.imshow("window", frm)

    if cv2.waitKey(1) == 27:
        cv2.destroyAllWindows()
        cap.release()
        break
