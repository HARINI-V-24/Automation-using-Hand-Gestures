from cvzone.HandTrackingModule import HandDetector
import cv2
import os
import numpy as np

# Parameters
width, height = 1280, 720
gestureThreshold = 300
folderPath = "Presentation"

# Setup
cap = cv2.VideoCapture(0)
cap.set(3, width)
cap.set(4, height)

detector = HandDetector(detectionCon=0.8, maxHands=1)

# Slide data
slides = sorted([os.path.join(folderPath, f) for f in os.listdir(folderPath) if f.endswith('.png')])
totalSlides = len(slides)
currentSlide = 0

# Drawing vars
annotations = [[]]
annotationNumber = -1
annotationStart = False
buttonPressed = False
counter = 0
delay = 20
gestureName = ""
hs, ws = 120, 213  # Webcam overlay size

while True:
    success, img = cap.read()
    img = cv2.flip(img, 1)
    fullSlide = cv2.imread(slides[currentSlide])
    fullSlide = cv2.resize(fullSlide, (1280, 720))

    hands, img = detector.findHands(img)
    cv2.line(img, (0, gestureThreshold), (width, gestureThreshold), (0, 255, 0), 5)

    if hands and not buttonPressed:
        hand = hands[0]
        lmList = hand["lmList"]
        fingers = detector.fingersUp(hand)
        cx, cy = hand["center"]

        # Convert index finger pos to slide space
        xVal = int(np.interp(lmList[8][0], [width // 2, width], [0, width]))
        yVal = int(np.interp(lmList[8][1], [150, height-150], [0, height]))
        indexFinger = xVal, yVal

        if cy <= gestureThreshold:
            if fingers == [1, 0, 0, 0, 0]:  # Thumb up → previous
                if currentSlide > 0:
                    currentSlide -= 1
                    annotations = [[]]
                    annotationNumber = -1
                    annotationStart = False
                    gestureName = "Previous Slide"
                    buttonPressed = True
            elif fingers == [0, 0, 0, 0, 1]:  # Little finger → next
                if currentSlide < totalSlides - 1:
                    currentSlide += 1
                    annotations = [[]]
                    annotationNumber = -1
                    annotationStart = False
                    gestureName = "Next Slide"
                    buttonPressed = True
        
        
        elif fingers == [0, 1, 0, 0, 0]:  # Index → draw start
            if not annotationStart:
                annotationStart = True
                annotationNumber += 1
                annotations.append([])
                # Ensure annotationNumber is valid
            if 0 <= annotationNumber < len(annotations):
                annotations[annotationNumber].append(indexFinger)
            gestureName = "Draw"
            cv2.circle(fullSlide, indexFinger, 10, (0, 0, 255), cv2.FILLED)

        elif fingers == [0, 1, 1, 0, 0]:  # Index + middle → pointer
            cv2.circle(fullSlide, indexFinger, 12, (255, 255, 0), cv2.FILLED)
            gestureName = "Pointer"

        elif fingers == [0, 1, 1, 1, 0]:  # Erase gesture
            if annotations:
                annotations.pop(-1)
                annotationNumber -= 1
                gestureName = "Erase"
                buttonPressed = True

        else:
            annotationStart = False

    # Delay logic
    if buttonPressed:
        counter += 1
        if counter > delay:
            counter = 0
            buttonPressed = False

    # Draw annotations
    for annotation in annotations:
        for j in range(1, len(annotation)):
            cv2.line(fullSlide, annotation[j - 1], annotation[j], (0, 0, 200), 12)

    # Small webcam window with gesture text
    smallCam = cv2.resize(img, (ws, hs))
    if gestureName:
        cv2.putText(smallCam, f"Gesture: {gestureName}", (10, hs - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

    h, w, _ = fullSlide.shape
    fullSlide[0:hs, w - ws:w] = smallCam

    cv2.imshow("Slides", fullSlide)
    cv2.imshow("Webcam", img)

    key = cv2.waitKey(1)
    if key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()



