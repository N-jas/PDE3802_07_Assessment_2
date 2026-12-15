# Mug – 3D Object Coordinates

## Object information

- Object class: `mug`
- ROS 2 object frame: `mug`
- Number of keypoints: 6
- Coordinate units: metres (m)
- Object origin: `k0 = (0, 0, 0)`
- Parent frame for estimated pose: `camera_optical_frame`

## 3D keypoint coordinates

The following coordinates define the object-local 3D model used for pose estimation. The order corresponds to the keypoint indices in the trained YOLO pose model. Negative X means towards left, negative Y means backwards and negative Z means downwards.

| Keypoint | X (m) | Y (m) | Z (m) |
|---|---:|---:|---:|
| k0 | 0.000 | 0.000 | 0.000 |
| k1 | -0.038 | 0.038 | 0.036 |
| k2 | 0.038 | 0.038 | 0.036 |
| k3 | 0.000 | 0.000 | -0.051 |
| k4 | 0.066 | 0.038 | 0.027 |
| k5 | 0.042 | 0.038 | -0.033 |

## YAML configuration

```yaml
mug:
  frame: mug
  points:
    - [0.000, 0.000, 0.000]
    - [-0.038, 0.038, 0.036]
    - [0.038, 0.038, 0.036]
    - [0.000, 0.000, -0.051]
    - [0.066, 0.038, 0.027]
    - [0.042, 0.038, -0.033]
```

## Application in pose estimation

The corresponding 2D keypoints detected by YOLO are paired with these 3D points in OpenCV solvePnP, together with the camera calibration parameters, to estimate the rotation and translation of the object relative to the camera. ROS 2 publishes the estimated transform for visualisation in RViz.