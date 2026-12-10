# PDE3802 Week 10 starter files

```
pde3802_pose/            ROS 2 (Jazzy) Python package -> copy to ~/ros2_ws/src/
  pde3802_pose/
    object_pose_node.py  one node: camera -> ArUco + YOLO-pose -> solvePnP -> one TF frame per object
    pose_utils.py        quaternions, PnP helpers, smoothing, Image message (no ROS needed)
  config/objects.yaml    YOUR objects: marker ids, frame names, 3D keypoints, thresholds
  launch/pose_demo.launch.py   static camera transform + node + RViz (one command for the demo)
  models/                put best_ncnn_model/ here (Lab 1)
tools/                   run on the Pi itself (not in Docker) or in Colab
  capture_images.py      capture 640x480 images for calibration / the dataset
  calibrate_camera.py    chessboard calibration -> calib.npz (K, dist)
  kp_pnp_check.py        offline check: YOLO-pose keypoints + 3D model + calibration -> pose drawing
```

Build and run (inside the ros_dev container):

```
cd /root/ros2_ws && colcon build --symlink-install && source install/setup.bash
ros2 run pde3802_pose object_pose_node          # or:
ros2 launch pde3802_pose pose_demo.launch.py
```

All distances are in metres. The TF parent frame is `camera_optical_frame`
(z forward, x right, y down = the OpenCV camera frame).
