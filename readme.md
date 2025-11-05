 # OpenCV + YOLO Live Stream Detection (Flask)

 [![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
 [![OpenCV](https://img.shields.io/badge/OpenCV-4.8%2B-5C3EE8?logo=opencv&logoColor=white)](https://opencv.org/)
 [![YOLOv8](https://img.shields.io/badge/Ultralytics%20YOLOv8-8.2%2B-00FFFF)](https://docs.ultralytics.com/)

 A simple Flask application to run object detection on live webcam or uploaded video files using Ultralytics YOLO (v8) and OpenCV. The server streams annotated frames over MJPEG so you can view detections in real time in the browser.

 ---

 ## Features
 - **Live webcam detection** streamed via MJPEG at `'/stream'`.
 - **Video file upload and detection** via `'/upload'` and `'/stream?source=file&path=...'`.
 - **Multiple models support**: drop multiple `.pt` files into the `models/` folder; the app loads all of them.
 - **Per-class filtering**: select class names to display only specific detections.
 - **Simple Flask backend** with OpenCV for drawing boxes and class labels.

 ---

 ## Project Structure
 - **app.py**: Flask server (routes, streaming, detection pipeline).
 - **models/**: place your YOLO `.pt` weights here (auto-loaded on startup).
 - **uploads/**: video files uploaded via the UI/API are saved here.
 - **templates/index.html**: browser UI (if present) that interacts with the endpoints.
 - **requirements.txt**: Python dependencies.

 ---

 ## Prerequisites
 - Python 3.8+
 - A working webcam (for live mode) or video files to test.
 - YOLOv8 weights (`.pt` files), e.g., `yolov8n.pt`, `yolov8s.pt`.

 ---

 ## Installation

 1) Create and activate a virtual environment (recommended)

 - Windows PowerShell
 ```powershell
 python -m venv .venv
 . .venv\Scripts\Activate.ps1
 ```

 2) Install dependencies

 ```bash
 pip install -r requirements.txt
 ```

 3) Prepare folders (auto-created on first run if missing)
 - `models/` for YOLO weights
 - `uploads/` for uploaded videos

 ---

 ## Add YOLO Models
 Place your YOLOv8 `.pt` files inside the `models/` directory. On startup, the app scans `models/` and loads every `.pt` file it finds. Model names are derived from filenames (without extension) for selection/filtering.

 Examples:
 - `models/yolov8n.pt`
 - `models/yolov8s.pt`

 ---

 ## Run the App

 ```bash
 python app.py
 ```

 The server starts on `http://127.0.0.1:5000` (or `http://<your-ip>:5000`).

 ---

 ## Endpoints

 - **GET `/`**
   - Returns the UI (if `templates/index.html` is present).

 - **GET `/classes`**
   - Returns the union of class names across all loaded models.
   - Response: JSON array of class names.

 - **POST `/upload`**
   - Form-data key: `file` (video). Saves the file into `uploads/` and returns `{ path: "<relative_name>" }`.
   - Supported extensions: `mp4, avi, mov, mkv, webm`.

 - **GET `/stream`**
   - Streams MJPEG. Query params:
     - `source`: `live` (default) to use webcam `0`, or `file` to stream an uploaded file.
     - `path`: relative file name inside `uploads/` (required if `source=file`).
     - `classes`: comma-separated class names to filter (optional).
     - `models`: comma-separated model keys (filenames without `.pt`) to select specific models (optional).

 ### Examples
 - Live webcam:
   - `http://127.0.0.1:5000/stream`
 - Uploaded video:
   - `http://127.0.0.1:5000/stream?source=file&path=upload_1730790000.mp4`
 - Filter for persons and cars across models:
   - `http://127.0.0.1:5000/stream?classes=person,car`
 - Select models explicitly (e.g., `yolov8n` and `yolov8s`):
   - `http://127.0.0.1:5000/stream?models=yolov8n,yolov8s`

 ---

 ## Notes
 - The app opens the default camera at index `0` for `source=live`.
 - If a frame fails to encode, it is skipped to keep the stream responsive.
 - Class name mappings come from each model's `names` attribute and may vary by weights.
 - For GPU acceleration, ensure your environment has CUDA-enabled PyTorch before running Ultralytics.

 ---

 ## Troubleshooting
 - If no models are loaded, ensure `.pt` files are present in `models/` and readable.
 - If the webcam cannot be opened, check that another application is not using it and that index `0` is valid.
 - On Windows PowerShell, you might need to allow script execution to activate venv: `Set-ExecutionPolicy -Scope Process RemoteSigned`.

 ---

 ## License
 Add your license file (e.g., MIT) and update this section accordingly.

