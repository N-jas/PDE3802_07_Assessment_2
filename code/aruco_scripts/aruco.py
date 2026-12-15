from pathlib import Path

import cv2
import numpy as np

CAMERA_INDEX = 0
WIDTH, HEIGHT = 640, 480
CALIBRATION = Path(__file__).resolve().with_name("calib.npz")

TAGS = {
    0: ("tagged_clipboard", 0.050),
    1: ("tagged_notebook", 0.050),
}


def marker_corners(length_m):
    half = length_m / 2
    return np.array(
        [
            [-half,  half, 0],  # top left
            [ half,  half, 0],  # top right
            [ half, -half, 0],  # bottom right
            [-half, -half, 0],  # bottom left
        ],
        dtype=np.float32,
    )


def main():
    if not CALIBRATION.is_file():
        raise SystemExit(f"Calibration file not found: {CALIBRATION}")

    with np.load(CALIBRATION) as data:
        K = data["K"]
        dist = data["dist"]

    dictionary = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_5X5_100)
    detector = cv2.aruco.ArucoDetector(
        dictionary, cv2.aruco.DetectorParameters()
    )

    camera = cv2.VideoCapture(CAMERA_INDEX, cv2.CAP_V4L2)

    try:
        if not camera.isOpened():
            raise SystemExit(f"Could not open /dev/video{CAMERA_INDEX}")

        camera.set(cv2.CAP_PROP_FRAME_WIDTH, WIDTH)
        camera.set(cv2.CAP_PROP_FRAME_HEIGHT, HEIGHT)

        while True:
            ok, frame = camera.read()
            if not ok:
                raise SystemExit("Frame grab failed. Check the USB camera device.")

            height, width = frame.shape[:2]
            if (width, height) != (WIDTH, HEIGHT):
                raise SystemExit(
                    f"Camera returned {width}x{height}. "
                    f"Calibration requires {WIDTH}x{HEIGHT}."
                )

            corners, ids, _ = detector.detectMarkers(frame)

            if ids is not None:
                cv2.aruco.drawDetectedMarkers(frame, corners, ids)

                for image_corners, detected_id in zip(corners, ids.ravel()):
                    marker_id = int(detected_id)
                    if marker_id not in TAGS:
                        continue

                    name, length_m = TAGS[marker_id]
                    image_points = image_corners.reshape(4, 2)
                    success, rvec, tvec = cv2.solvePnP(
                        marker_corners(length_m),
                        image_points,
                        K,
                        dist,
                        flags=cv2.SOLVEPNP_IPPE_SQUARE,
                    )

                    if success:
                        cv2.drawFrameAxes(frame, K, dist, rvec, tvec, length_m / 2)
                        z_m = float(tvec[2, 0])
                        distance_m = float(np.linalg.norm(tvec))
                        message = (
                            f"ID {marker_id} {name} | "
                            f"Z: {z_m:.2f} m | distance: {distance_m:.2f} m"
                        )
                        cv2.putText(
                            frame, message, (10, 28 + 26 * marker_id),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.48, (0, 255, 0), 2,
                        )

            cv2.imshow("ArUco tag measurement - press Q to exit", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()