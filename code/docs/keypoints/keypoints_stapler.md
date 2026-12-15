# Stapler – 3D Object Coordinates

## Object information

- Object class: `stapler`
- ROS 2 object frame: `stapler`
- Number of keypoints: 6
- Coordinate units: metres (m)
- Object origin: `k0 = (0, 0, 0)`
- Parent frame for estimated pose: `camera_optical_frame`

## 3D keypoint coordinates

The following coordinates define the object-local 3D model used for pose estimation. The order corresponds to the keypoint indices in the trained YOLO pose model. Negative X means towards left, negative Y means backwards and negative Z means downwards.

| Keypoint | X (m) | Y (m) | Z (m) |
|---|---:|---:|---:|
| k0 | 0.000 | 0.000 | 0.000 |
| k1 | -0.0125 | 0.015 | 0.011 |
| k2 | 0.0125 | 0.015 | 0.011 |
| k3 | -0.0075 | 0.016 | 0.025 |
| k4 | 0.0125 | 0.061 | 0.050 |
| k5 | -0.013 | 0.146 | 0.022 |

## YAML configuration

```yaml
stapler:
  frame: stapler
  points:
    - [0.000, 0.000, 0.000]
    - [-0.0125, 0.015, 0.011]
    - [0.0125, 0.015, 0.011]
    - [-0.0075, 0.016, 0.025]
    - [0.0125, 0.061, 0.050]
    - [-0.013, 0.146, 0.022]
```

## Application in pose estimation

The corresponding 2D keypoints detected by YOLO are paired with these 3D points in OpenCV solvePnP, together with the camera calibration parameters, to estimate the rotation and translation of the object relative to the camera. ROS 2 publishes the estimated transform for visualisation in RViz.