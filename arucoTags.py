import cv2

def save_marker(dictionary_id, marker_id, file_name):
    dictionary = cv2.aruco.getPredefinedDictionary(dictionary_id)
    image = cv2.aruco.generateImageMarker(dictionary, marker_id, 600)

    # Add a white margin around the marker
    image = cv2.copyMakeBorder(image, 60, 60, 60, 60, cv2.BORDER_CONSTANT, value=255)
    cv2.imwrite(file_name, image)

save_marker(cv2.aruco.DICT_5X5_100, 0, "markers/aruco_0.png")
save_marker(cv2.aruco.DICT_5X5_100, 1, "markers/aruco_1.png")
print("ArUco markers saved.")