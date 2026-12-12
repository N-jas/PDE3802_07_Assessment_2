import streamlit as st
from ultralytics import YOLO
import av
from streamlit_webrtc import webrtc_streamer
import threading
from pathlib import Path
import cv2
import subprocess

KEYPOINT_CONNECTIONS = {
    'mouse': [
        (0, 1),
        (0, 3),
        (1, 4),
        (3, 5),
        (4, 5)
    ],
    'mug': [
        (1, 2),
        (1, 3),
        (2, 3),
        (4, 5)
    ],
    'stapler': [
        (0, 1),
        (0, 2),
        (1, 2),
        (1, 3),
        (2, 4),
        (3, 5)
    ]
}

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / 'runs/pose/object_pose_estimation/weights/best.pt'
DOCKER_DIR = Path.home() / "pde3802_docker"
CAMERA_DEVICE = Path('/dev/video0')

@st.cache_resource
def load_model():
    return YOLO(MODEL_PATH)

try:
    yolo_model = load_model()
except Exception as e:
    yolo_model = None

# prevent multiple threads from accessing model to avoid conflict
model_lock = threading.Lock()

def launch_rviz():
    ''' starts camera link, camera frame, object pose node and rviz '''
    ''' write terminal commands required for launch '''
    try:
        subprocess.run(["xhost", "+local:"], check=False)

        subprocess.run(
            ["docker", "compose", "up", "-d" ], 
            cwd=DOCKER_DIR,
            check=True
        )

        proc = subprocess.Popen(
            [
                "docker", "compose", "exec", "-T", "ros",
                "bash", "-lc",
                "ros2 launch pde3802_pose pose_demo.launch.py"
            ],
            cwd=DOCKER_DIR
        )
        return proc

    except Exception as e:
        show_popup(f"Failed to start RViz: {e}", "short")
        return None

def stop_rviz(proc):
    ''' stops ros2 launch and closes RViz '''
    
    if proc is None or proc.poll() is not None:
        return
    
    proc.terminate()

    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()

def camera_detected():
    ''' check if a camera is connected to the raspberry pi '''
    return CAMERA_DEVICE.exists()

def show_popup(msg, duration):
    st.toast(body=msg, duration=duration)

# set defaults
if 'rviz_running' not in st.session_state:
    st.session_state.rviz_running = False

if 'rviz_process' not in st.session_state:
    st.session_state.rviz_process = None

if 'visualisation_selected' not in st.session_state:
    st.session_state.visualisation_selected = 'rviz'

proc = st.session_state.rviz_process

if proc is None or proc.poll() is not None:
    st.session_state.rviz_running = False
    st.session_state.rviz_process = None

# page
st.title('Object Pose Estimation')

# system status container
system_status = st.container(border=True)
with system_status:

    st.subheader("System Status")

    cam_container, detection_container, rviz_container = st.columns(3)

    # display if camera is detected
    with cam_container:
        st.write("Camera")
        if camera_detected():
            st.success("Detected")
        else:
            st.error("Not Detected")

    # display if model has been loaded successfully
    with detection_container:
        st.write("YOLO11n-Pose Model")
        if yolo_model is not None:
            st.success("Loaded")
        else:
            st.error("Not Loaded")

    # display if RViz is currently running
    with rviz_container:
        st.write("RViz")
        if st.session_state.rviz_running:
            st.success("Running")
        else:
            st.error("Not Running")

# display list of objects that can be detected and describe what system does
objects_list = st.container(border=True)
with objects_list:
    st.write("The following objects can be detected by the system:")

    st.subheader("YOLO11n-Pose")
    st.write("Detect objects and estimate their keypoints. The detected keypoints are used with solvePnP to determine each object's position and orientation in 3D.")

    mouse_col, mug_col, stapler_col = st.columns(3, gap="large")
    with mouse_col:
        st.image(BASE_DIR/'assets/mouse.jpg', caption='Mouse (Class: mouse)')
    with mug_col:
        st.image(BASE_DIR/'assets/mug.jpg', caption='Mug (Class: mug)')
    with stapler_col:
        st.image(BASE_DIR/'assets/stapler.jpg', caption='Stapler (Class: stapler)')

    st.subheader("ArUco Markers (DICT_5X5_100)")
    st.write("ArUco markers are used to identify specific objects and estimate their poses using the known marker dimensions and camera calibration.")

    cardboard_col, notebook_col = st.columns(2, gap="large")
    with cardboard_col:
        st.image(BASE_DIR/'assets/mouse.jpg', caption='Cardboard box (Class: tagged_box, Marker ID:  0)')
    with notebook_col:
        st.image(BASE_DIR/'assets/mug.jpg', caption='(Class: tagged_notebook, Marker ID: 1)')

# user selection for visualisation
visualisation_section = st.container(border=True)
with visualisation_section:
    st.subheader("Visualisation")
    st.write("Select how to view the detected objects and their poses")

    left, rviz_btn_col, cam_btn_col, right = st.columns([1, 2, 2, 1], gap="large")
    with rviz_btn_col:
        if st.button('3D Visualisation (Rviz)', use_container_width=True):
            st.session_state.visualisation_selected = 'rviz'

    with cam_btn_col:
        if st.button('Live Camera', use_container_width=True):
            st.session_state.visualisation_selected = 'camera'

# aruco tags
dictionary = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_5X5_100)
detector = cv2.aruco.ArucoDetector(dictionary)

TAGS = {
    0: "tagged_box",
    1: "tagged_notebook",
}

def detect_live_pose(frame, model, model_lock):
    ''' display results on live frame '''

    # convert frame to open cv format
    img = frame.to_ndarray(format="bgr24")

    # run model
    with model_lock:
        result = model.predict(
            source=img,
            imgsz=416,
            conf=0.25,
            verbose=False
        )[0]

    # draw bounding boxes and keypoints
    annotated_img = result.plot(kpt_radius=3)

    keypoints = result.keypoints.xy.cpu().numpy()
    keypoints_conf = result.keypoints.conf

    if keypoints_conf is not None:
        keypoints_conf = keypoints_conf.cpu().numpy()

    for i, box in enumerate(result.boxes):
        class_id = int(box.cls[0])
        class_name = model.names[class_id]

        connections = KEYPOINT_CONNECTIONS.get(class_name, [])
        points = [(int(u), int(v)) for u, v in keypoints[i]]

        for start, end in connections:
            # skip connection with invalid keypoints indices 
            if start >= len(points) or end >= len(points):
                continue

            if (keypoints_conf is not None):
                # check confidence score of keypoint
                if (keypoints_conf[i][start] < 0.25 or keypoints_conf[i][end] < 0.25):
                    continue

            # draw keypoint connections
            cv2.line(annotated_img, points[start], points[end], (0, 0, 0), 1)

    # aruco tags 
    corners, ids, _ = detector.detectMarkers(annotated_img)
    if ids is not None:
        cv2.aruco.drawDetectedMarkers(annotated_img, corners, ids)

        for c, marker_id in zip(corners, ids.flatten()):
            name = TAGS.get(int(marker_id))

            # skip tags with ID other than 0 or 1
            if name is None:
                continue

            x, y = c.reshape(4, 2)[0].astype(int)
            cv2.putText(annotated_img, name, (x, max(y-10, 20)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 255), 1)

    
    # return processed frame to live video
    return av.VideoFrame.from_ndarray(
        annotated_img,
        format="bgr24"
    )

visualisation_selection = st.container(border=True)
with visualisation_selection:
    # button to open or close RViz
    if st.session_state.visualisation_selected == 'rviz':
        if st.session_state.rviz_running:
            # close RViz
            if st.button('Close Rviz', use_container_width=True):
                stop_rviz(st.session_state.rviz_process)
                st.session_state.rviz_process = None
                st.session_state.rviz_running = False
                show_popup("RViz closed", "short")
                st.rerun()

        else:
            # launch RViz
            if st.button('Open Rviz', use_container_width=True):
                launch_process = launch_rviz()
                if (launch_process is not None):
                    st.session_state.rviz_process = launch_process
                    st.session_state.rviz_running = True
                    show_popup("RViz Opened", "short")
                    st.rerun()

    else:
        if st.session_state.rviz_running:
            st.warning('Please close RViz before opening live camera feed.')
        else:
            st.subheader("Live Camera Feed")
            # live camera display
            webrtc_streamer(
                key="live-detection",
                video_frame_callback = lambda frame: detect_live_pose(
                    frame,
                    yolo_model,
                    model_lock
                ),
                media_stream_constraints={
                    "video": True,
                    "audio": False
                }
            )