import cv2

dictionary = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_5X5_100)
detector = cv2.aruco.ArucoDetector(dictionary)
camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

try:
    while True:
        ok, frame = camera.read()
        if not ok:
            raise SystemExit("Could not read the webcam. Try camera index 1.")

        corners, ids, _ = detector.detectMarkers(frame)
        if ids is not None:
            cv2.aruco.drawDetectedMarkers(frame, corners, ids)

        cv2.imshow("ArUco IDs - press Q to quit", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
finally:
    camera.release()
    cv2.destroyAllWindows()