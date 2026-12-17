# 3D Object Pose Estimation with ROS 2 and RViz
## 1. Project Overview
This project aims to develop a computer vision system using a Raspberry Pi and Pi Camera to detect and estimate the 3D poses of five physical objects using the Robot Operating System (ROS) to publish the estimated object poses and visualize their positions in RViz, with each object having its own uniquely named frame.

### 1.1 Approach
- **ArUco-tagged objects:** pose estimated from ArUco marker detection and the camera calibration intrinsics.
- **Objects without tags:** detected with a custom YOLO-pose model that predicts object keypoints, then pose is solved from the keypoints and the object's known 3D points.
- **Docker:** Used to run ROS 2 in a compatible Ubuntu environment on the Raspberry Pi, ensuring compatibility with ROS 2 dependencies and providing a reproducible setup.
- **ROS 2 integration:** Poses are broadcasted as TF frames and displayed live in RViz, updating as they move.
- **Streamlit Interface:** UI for running the system, viewing detections and launching RViz.

### 1.2 Objects Detected
| Object    | Method |
| -------- | ------- |
| Mouse  | YOLO Pose Model  |
| Mug | YOLO Pose Model     |
| Stapler    | YOLO Pose Model   |
| Clipboard |   ArUco Tags   |
| Notebook   | ArUco Tags   |


## 2. Folder Structure

```
.
├── code
│   ├── .streamlit/
│   │   └── config.toml
│   │
│   ├── aruco_scripts/
│   │   ├── aruco.py
│   │   ├── arucoTags.py
│   │   └── identify_tags.py
│   │
│   ├── assets/
│   │
│   ├── docs/
│   │   ├── keypoints/
│   │   └── markers/
│   │
│   ├── notebook/
│   │    └── PDE3802_07.ipynb
│   │
│   ├── PDE3802_Week11_starter/
│   │   ├──pde3802_pose/
│   │   │   ├── config/
│   │   │   ├── launch/
│   │   │   ├── models/
│   │   │   ├── pde3802_pose/
│   │   │   ├── resource/
│   │   │   ├── rviz/
│   │   │   ├── package.xml
│   │   │   ├── setup.cfg
│   │   │   └── setup.py
│   │   │
│   │   ├── tools/
│   │   │   ├── calibrate_camera.py
│   │   │   ├── capture_images.py
│   │   │   └── kp_pnp_check.py
│   │   │
│   │   └── README.md
│   │
│   ├── pde3802-group07-5/
│   │
│   ├── runs/
│   │
│   └── app.py
│
├── demo/
│   └── demonstration_video.mp4
│
├── presentation/
│   └── presentation_slides.pptx
│
└── README.md
```

### 2.1 Folder at Root

| Folder/File    | Description |
| -------- | ------- |
| code/  | Contains the source code, trained model, and files required to run the system and UI.  |
| demo/ | Contains a video demonstrating the Streamlit UI and visualisation in RViz.    |
| presentation/    | Contains the presentation slides for the coursework.  |
| README.md |   Project README .  |


### 2.2 `Code` Folder

| Folder/File   | Description |
| -------- | ------- |
| .streamlit/  | Contains the Streamlit configuration file. |
| aruco_scripts/ | Contains scripts for generating and testing the ArUco markers.   |
| assets/    | Contains images used in the UI and README file.  |
| docs/ |  Contains documentation about the object keypoints and the generated ArUco markers used.  |
| notebook/ |  Contains the Google Colab notebook used to train and evaluate the YOLO-pose model.  |
| PDE3802_Week11_starter/ |  Contains the system implementation, ROS 2 packages and associated setup files.  |
| pde3802-group07-5/ |  Contains the dataset used to train and evaluate the YOLO-pose model. |
| runs/ |   Contains the results generated during model training and testing.   |
| app.py |   Implements the Streamlit user interface.   |

### 2.3 `PDE3802_Week11_starter/pde3802_pose` Folder

| Folder   | Description |
| -------- | ------- |
| config/  | Contains the camera calibration file (`calib.npz`) and `objects.yaml` which defines the camera configuration, ArUco marker settings, and 3D keypoints for the objects detected by the YOLO-pose model.|
| launch/ | Contains the ROS 2 launch files to start the object pose estimation system and RViz.  |
| models/    | Contains the trained YOLO-pose model exported in NCNN format and a ZIP archive containing the original `best.pt` model and its exported NCNN model.  |
| pde3802_pose/ | Contains the Python scripts implementing the ROS 2 nodes for object pose estimation. |
| resource/ |  Contains the ROS 2 package resource marker.  |
| rviz/ |  Contains the RViz configuration settings. |

### 2.4 `PDE3802_Week11_starter/tools` Folder

| File   | Description |
| -------- | ------- |
| calibrate_camera.py  | Calibrates camera using captured chessboard images and generates `calib.npz` which stores the camera intrinsic matrix and distortion coefficients used for pose estimation. |
| capture_images.py |  Captures images for the camera calibration and dataset collection using the camera connected to the Raspberry Pi. |
| kp_pnp_check.py    |  Performs offline 3D pose estimation by detecting object keypoints using the YOLO pose model and applying PnP algorithm. |


## 3. Requirements
### 3.1 Hardware Requirements
1. Raspberry Pi 4 with an SD card 
2. Raspberry Pi Camera
3. Power supply for the Raspberry Pi 4

To control the Pi, use **either**:
- **Monitor**: micro-HDMI cable, USB keyboard and USB mouse
- **Screen Sharing**: a laptop with [Raspberry Pi Connect](https://www.raspberrypi.com/documentation/services/connect.html) (needs to have a free [Raspberry Pi ID](https://id.raspberrypi.com))

### 3.2 Software Requirements
1. Raspberry Pi OS (64-bit, Debian)
2. Docker
3. Ubuntu 24.04 (Docker container)
4. ROS 2 Jazzy
5. RViz2

## 4. Installations
### 4.1 Install Docker on the Raspberry Pi
These steps follow [Docker's guide for Debian](#https://docs.docker.com/engine/install/debian/).

Run the following commands on the **Raspberry Pi** terminal:

#### 4.1.1 Add Docker's Signing Key

```bash
sudo apt update
sudo apt install -y ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/debian/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
```

#### 4.1.2 Add the Docker Repository
```bash
sudo tee /etc/apt/sources.list.d/docker.sources <<EOF
Types: deb
URIs: https://download.docker.com/linux/debian
Suites: $(. /etc/os-release && echo "$VERSION_CODENAME")
Components: stable
Architectures: $(dpkg --print-architecture)
Signed-By: /etc/apt/keyrings/docker.asc
EOF
```

#### 4.1.3 Verify the Repository configuration
Check that the Docker repository configuration contains the correct Debian version and architecture (Suites = bookworm/trixie, Architectures = arm64).

```bash
cat /etc/apt/sources.list.d/docker.sources  
```

#### 4.1.4 Install the Packages
```bash
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

#### 4.1.5 Verify the Docker Installation
```bash
sudo systemctl status docker --no-pager
sudo docker run hello-world
```
The docker service should display `active (running)`.

#### 4.1.6 Configure Docker to run without sudo
```bash
sudo usermod -aG docker $USER
sudo systemctl enable docker.service containerd.service
```

Log out and reconnect to the pi so the group changes take effect.
Verify the configuration:
```bash
groups 
docker run hello-world 
docker --version ; docker compose version
```
The groups should include docker

### 4.2 Create the Docker Environment
Docker is used to run Ubuntu 24.04 with ROS 2 Jazzy, RViz 2 and the required computer vision libraries.

#### 4.2.1 Create the Docker Directory

Write these commands on the **Raspberry Pi**:
```bash
mkdir -p ~/pde3802_docker 
cd ~/pde3802_docker
```

#### 4.2.2 Create the Dockerfile

```bash
nano Dockerfile
```

Paste this into the Dockerfile:
```dockerfile
FROM ros:jazzy-ros-base
 
# ROS packages: demos (Week 9) + TF tools and RViz (Week 11)
RUN apt-get update && apt-get install -y --no-install-recommends \
    ros-jazzy-demo-nodes-cpp ros-jazzy-demo-nodes-py ros-jazzy-turtlesim \
    ros-jazzy-tf2-ros ros-jazzy-tf2-tools ros-jazzy-rviz2 \
    python3-pip v4l-utils nano less iputils-ping \
    && rm -rf /var/lib/apt/lists/*
 
# Vision stack. ROS Jazzy is built against NumPy 1.x, so keep NumPy below 2.
RUN pip3 install --no-cache-dir --break-system-packages "numpy<2"
# CPU-only PyTorch (the default PyPI wheel for arm64 pulls in large CUDA libraries)
RUN pip3 install --no-cache-dir --break-system-packages \
    torch torchvision --index-url https://download.pytorch.org/whl/cpu
RUN pip3 install --no-cache-dir --break-system-packages \
    "numpy<2" "opencv-python==4.11.0.86" ultralytics ncnn
 
# Source ROS (and our workspace, once built) in every shell
RUN echo "source /opt/ros/jazzy/setup.bash" >> /root/.bashrc \
 && echo "[ -f /root/ros2_ws/install/setup.bash ] && source /root/ros2_ws/install/setup.bash" >> /root/.bashrc
WORKDIR /root/ros2_ws
CMD ["bash"]
```

### 4.3 Create the ROS 2 Workspace 

Create the directory on the **Raspberry Pi**:
```bash
mkdir -p ~/ros2_ws/src
```
The src folder will contain the ROS 2 packages used by the project.

### 4.4 Configure Docker Compose

#### 4.4.1 Create the Compose File
```bash
cd ~/pde3802_docker
nano compose.yaml
```

Paste this into compose.yaml:
```yaml
services:
  ros:
    image: pde3802/ros:jazzy-vision    # new tag: the old image stays usable
    build: .
    container_name: ros_dev
    network_mode: host
    ipc: host
    environment:
      - ROS_DOMAIN_ID=7
      - DISPLAY=:0                     # draw GUIs (RViz) on the Pi desktop
      - QT_X11_NO_MITSHM=1
    volumes:
      - ~/ros2_ws:/root/ros2_ws
      - /dev:/dev                      # camera and GPU devices
      - /tmp/.X11-unix:/tmp/.X11-unix  # X11 socket for GUIs
    privileged: true                   # lab use only
    restart: unless-stopped
    stdin_open: true
    tty: true

```

### 4.5 Build the Docker Image
Run these commands on the **Raspberry Pi**:
```bash
cd ~/pde3802_docker
nohup docker compose build > ~/build.log 2>&1 &
tail -f ~/build.log  # Ctrl+C stops watching, NOT the build
```
Wait until the build has completed before proceeding.

### 4.6 Start and Stop the Docker container
#### 4.6.1 Start the Container
```bash
docker compose up -d          # start (builds the image first if needed)
docker compose exec ros bash  # get a shell; repeat for more terminals
```

#### 4.6.2 Stop the container
```bash
docker compose down
```

#### 4.6.3 Fix the Workspace File Ownership
```bash
sudo chown -R $USER:$USER ~/ros2_ws
```

### 4.7 Clone the Project Repository
Run these commands on the **Raspberry Pi**, outside the container:

#### 4.7.1 Install Git
```bash
sudo apt install -y git  #run this only if git is not installed yet
```

#### 4.7.2 Clone the Repository
```bash
cd ~
git clone https://github.com/N-jas/PDE3802_07_Assessment_2.git
```

### 4.8 Configure the ROS 2 Package
#### 4.8.1 Copy the ROS 2 Package into the Workspace
```bash
cp -r ~/<repo>/code/PDE3802_Week11_starter/pde3802_pose ~/ros2_ws/src
```

Verify that the files have been copied successfully
```bash
ls ~/ros2_ws/src/pde3802_pose
```

#### 4.8.2 Build the Workspace
Start the container and open a shell in it:
```bash
xhost +local:
cd ~/pde3802_docker 
docker compose up -d
docker compose exec ros bash
```

Inside the container:
```bash
colcon build --symlink-install --packages-select pde3802_pose && source install/setup.bash
```

Leave container:
```bash
exit
```

## 5. Libraries
### 5.1 Computer Vision and Pose Estimation
| Library    | Purpose |
| -------- | ------- |
| OpenCV  | Image Processing, camera handling and image manipulation. |
| Ultralytics | YOLO-Pose Model.   |
| Numpy    | Numerical computations and array operations.   |
| PyYAML |   Reading object configuration and YAML files.   |
| Roboflow |   Download dataset from Roboflow.   |

### 5.2 User Interface
| Library    | Purpose |
| -------- | ------- |
| Streamlit  | Provides the application interface. |
| streamlit_webrtc | Enables streaming live camera frames through the UI.   |
| av    | Handles video frame processing.   |

### 5.3 ROS 2
| Library    | Purpose |
| -------- | ------- |
| rcply  | client library for ROS 2. |
| launch | Defining and executing ROS 2 launch descriptions.   |
| launch_ros    | Launching ROS 2 nodes.  |
| geometry_msgs    | Providing message types for geometric data, including transformations.  |
| sensor_msgs    |  Providing sensor message types, including camera images. |
| tf2_ros    | Broadcasting and managing coordinate frame transformations.  |

### 5.4 Data Visualisation
| Library    | Purpose |
| -------- | ------- |
| Matplotlib  | Generating graphs. |
| Google Collab Utilities | Managing notebook files, secrets and displaying images.    |

### 5.5 Installing Additional Libraries
Run the following commands in a terminal on the **Raspberry Pi**.

**Step 1: Create a virtual environment within the project directory.**

```bash
cd ~/PDE3802_07_Assessment_2
python3 -m venv .venv
```

**Step 2: Activate the virtual environment.**
```bash
source .venv/bin/activate
```

**Step 3: Install the libraries in the virtual environment.**

```bash
pip install streamlit streamlit_webrtc av
```

## 6. Dataset and Model
### 6.1 Dataset
Images were captured using the Pi Camera and include:
- individual objects (mug, stapler and mouse), 
- a mix of these objects in the same frame, 
- backgrounds with no objects

Images were labelled manually in Roboflow with class labels, bounding boxes and keypoints.
They were split into training (70%), validation (20%) and testing (10%) sets. 

The following augmentations were then applied to the **training** set:
- Brightness: ±20% 
- Exposure: ±15%
- Blur: up to 1px
- Augmentation multiplier: 3x

**Source:** https://universe.roboflow.com/megane-coret/pde3802-group07/dataset/5

### 6.2 Model
A YOLO11n-Pose Model is used for the 3 untagged objects (mug, mouse and stapler).
- **Detection**: each object is detected and its 2D keypoints are predicted.
- **Pose estimation**: `solvePnP` matches the 2D keypoints with the object’s measured 3D coordinates to estimate its pose.
- **Deployment**: The model was exported to NCNN format for faster inference speed on the Raspberry Pi.

### 6.3 Running the Notebook
The notebook contains the code used to train, test and evaluate the model.

Use **Google Colab** if you want to run the notebook:
- Select **Python 3** as the runtime type and choose a **GPU** as the hardware accelerator.
- Add your Roboflow API Key as a secret in Google Collab and name it `ROBOFLOW_API_KEY`. This is required to run the cell that downloads the dataset.
- Ensure that the notebook has permission to access `ROBOFLOW_API_KEY` secret.

## 7. How to Run
The following instructions should be executed in a terminal on the **Raspberry Pi**.

## 7.1 Camera Calibration
Before running the pose estimation system through the UI, calibrate the camera to obtain its intrinsic matrix and distortion coefficients.

**Step 1: Prepare the chessboard**

- Print a [9 x 6 chessboard pattern](https://github.com/kyle-bersani/opencv-examples/blob/master/CalibrationByChessboard/chessboard-to-print.pdf) and attach it to a flat board. The dimensions refer to the number of inner corners.
- Measure the length of one square.

Note: The default chessboard pattern uses a 9 x 6 inner corners. If you use a chessboard with different dimensions, update the `--cols` and `--rows` arguments in the terminal command to match the number of inner corners in your pattern.


**Step 2: Capture Calibration Images**

Navigate to the camera calibration tools directory
```bash
cd ~/PDE3802_07_Assessment_2/code/PDE3802_Week11_starter/tools
```
Start image capture
```bash
python3 capture_images.py --name calib --count 25 --interval 1.5
```

Hold the chessboard in front of the camera and move it between captures. Vary its distance, orientation and position to cover different areas of the image.

**Step 3: Generate the camera calibration file**

Run the calibration script, replace SQUARE_LENGTH with the measured length of one chessboard square in metres:
```bash
python3 calibrate_camera.py ~/dataset/calib --cols 9 --rows 6 --square SQUARE_LENGTH --out calib.npz
```

At least 8 images should be successful (OK). If the resulting RMS reprojection error is above 1 px, recapture images and repeat the calibration.

**Step4: Copy the calibration file**

```bash
mkdir -p ~/ros2_ws/src && cp calib.npz ~/ros2_ws/src/pde3802_pose/config/
```

## 7.2 Open the Streamlit UI
**Step 1: Navigate to the cloned repository**
```bash
cd ~/PDE3802_07_Assessment_2/
```

**Step 2: Activate the virtual environment**
```bash
source .venv/bin/activate
```

**Step 3: Start the application**
```bash
streamlit run code/app.py
```

The streamlit web application will open in your default browser.

To stop the application, return to the terminal where the Streamlit application is running and press `Ctrl + C`.

## 8. Using the Applications
1. **Check the system status:** The UI shows whether a camera is detected on the Raspberry Pi (using the device specified in `objects.yaml`), whether the model has loaded successfully and whether RViz has been opened. It also lists the objects that can be detected and the detection methods used for each.

<img src='code/assets/UI1.jpeg' width=500/>

2. **3D visualisation:** Click on `open RViz` to launch RViz and `close RViz` to close it.

<img src='code/assets/UI2.jpeg' width=500/>
<img src='code/assets/UI3.jpeg' width=450/>

3. **View live detections:** Click `Live Camera`, then `Start` to see the camera feed with annotated detections. 

<img src='code/assets/UI4.jpeg' width=500/>

## 9. Expected Outputs
### 9.1 Streamlit Interface
- The interface provides a live camera feed displaying with detections overlaid (keypoints for untagged objects and tags for ArUco objects)

<img src='code/assets/liveCamera.jpeg' width=500/>

- It launches RViz for 3D visualisation, showing each detected object's name, estimated pose and estimated distance.

### 9.2 ROS 2 Topics and TF frames
Each detected object is published as its own TF frame relative to the camera frame:
| Object    | TF Frame |
| -------- | ------- |
| Mouse  | `mouse`  |
| Mug | `mug`     |
| Stapler    | `stapler`  |
| Clipboard |   `tagged_clipboard`   |
| Notebook   | `tagged_notebook`   |

### 9.3 3D Visualisation (RViz)
- Each detected object appears as a labelled TF frame and moves as the object moves. 
- A frame disappears when the object leaves the view.
- When two or more objects are in view, each has its own TF frame shown in RViz at the same time.

<img src='code/assets/rviz1.jpeg' width=500/>
<img src='code/assets/rviz2.jpeg' width=500/>

## 10. Troubleshooting
The following table lists issues that may occur when setting up and running the system and their possible solutions.

| Issue    | Possible Solution |
| -------- | ------- |
|  Camera cannot be accessed or camera grab failed. | Ensure the camera is connected to the Raspberry Pi (or disconnect and reconnect it). Run `ls /dev/video*` and set `camera:device` in `config/objects.yaml` to the matching number (`0` for `/dev/video0`). Close any other applications using the camera. To check the camera, run `ffplay -f v4l2 -i /dev/video0` (replace 0 with your camera number) to view a live preview, then close it before using the system. |
| Camera is already in use. | Close any other applications using the camera. |
| YOLO model weights cannot be found. | Ensure that the exported `best_ncnn_model` folder is located inside `/ros2_ws/src/pde3802_pose/models/`. |
|  `streamlit: command not found`. |  Activate the virtual environment with `cd ~/PDE3802_07_Assessment_2/ && source .venv/bin/activate` before running the application. If streamlit is still missing, run `pip install streamlit` inside it. |
|  RViz lags.   |  Close other applications or running terminals. Lower **Frame Rate** under Global options in RViz. Some lag is still expected on the Raspberry Pi 4 while the YOLO model is running. |
| Docker `permission denied`. |  Run `sudo usermod -aG docker $USER`, then log out and back in.    |
| Virtual environment cannot be created | Run `sudo apt install -y python3-venv` on the Raspberry pi terminal, delete the incomplete `.venv` folder, then create it again. |
| Libraries failed to install because the Pi is offline | Download the LinuxARM64 (`aarch64`) versions of the libraries matching the Pi's python version on a Windows laptop, transfer them to the Pi, then install them inside the virtual environment. |
| `Package 'pde3802_pose' not found`. | Rebuild the ROS 2 Workspace inside the container (step 4.8).|
| ROS 2 nodes or topics cannot be found | Run `docker compose up -d`, followed by `docker compose exec ros bash` to enter the ROS 2 container. Ensure the ROS 2 workspace has been built and sourced. Check that the required nodes are running using `ros2 node list` and verify available topics using `ros2 topic list`. |
| Objects are not detected. | Ensure objects or ArUco tags are within the camera's field of view and are not heavily occluded. Due to processing latency, avoid moving the objects too abruptly, as the detection results may not immediately reflect their latest positions. |
|  `ModuleNotFoundError` |  Activate the virtual environment with `cd ~/PDE3802_07_Assessment_2/ && source .venv/bin/activate`. Install the missing package using `pip install package_name`, replacing package_name with the corresponding missing package. |
| The Streamlit application does not open in the browser automatically.| Follow the local URL displayed in the terminal. |

## 11. Team Contributions
**Mégane Coret** (Student ID: M01014266, GitHub Username: `megane09`, `meganeMDX` )
- Model training and evaluation
- YOLO-based pose estimation
- Streamlit interface development (UI)
- System diagram design
- README file

**Nkosiyapha Senzanje** (Student ID: M01018927, GitHub Username: `N-jas` )
- Docker environment setup
- ArUco-based pose estimation
- UI testing on Raspberry Pi
- GitHub setup

**Joint Tasks**
- Camera calibration
- Dataset image capture and labeling
- Keypoint definition and 3D object measurements
- ROS 2 and RViz integration
- Model robustness and system testing
- Presentation slides