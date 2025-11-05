
from flask import Flask, render_template, request, jsonify, Response, abort
import os
import cv2
from ultralytics import YOLO
import time


app = Flask(__name__)

BASE_DIR = os.path.dirname(__file__)
# Ensure upload and models directories exist
UPLOAD_DIR = os.path.join(BASE_DIR, 'uploads')
MODELS_DIR = os.path.join(BASE_DIR, 'models')
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)

# Load all YOLO models from models directory
# Key: model key (filename without extension); Value: YOLO model instance
MODELS = {}

# Per-model class name mapping: { model_key: {class_id: class_name} }
MODEL_NAMES = {}


for fname in os.listdir(MODELS_DIR):
    if not fname.lower().endswith('.pt'):
        continue
    model_key = os.path.splitext(fname)[0]
    model_path = os.path.join(MODELS_DIR, fname)
    try:
        m = YOLO(model_path)
        names = {int(k): v for k, v in getattr(getattr(m, 'model', m), 'names', {}).items()} if hasattr(getattr(m, 'model', m), 'names') else getattr(m, 'names', {})
        if isinstance(names, list):
            names = {i: n for i, n in enumerate(names)}
        MODELS[model_key] = m
        MODEL_NAMES[model_key] = names
    except Exception:
        continue


def allowed_file(filename: str) -> bool:
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in {'mp4', 'avi', 'mov', 'mkv', 'webm'}


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/classes')
def get_classes():
    # Return union of available class names from all loaded models
    union = set()
    for names in MODEL_NAMES.values():
        union.update(names.values())
    return jsonify(sorted(list(union)))


@app.route('/upload', methods=['POST'])
def upload_video():
    if 'file' not in request.files:
        return jsonify({'error': 'Aucun fichier reçu'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'Nom de fichier vide'}), 400
    if not allowed_file(file.filename):
        return jsonify({'error': 'Format non supporté'}), 400

    # Create a safe filename with timestamp
    ts = int(time.time())
    ext = file.filename.rsplit('.', 1)[1].lower()
    dest_name = f"upload_{ts}.{ext}"
    dest_path = os.path.join(UPLOAD_DIR, dest_name)
    file.save(dest_path)
    return jsonify({'path': dest_name})


def yolo_stream_generator(source, selected_names, selected_models=None):
    # Determine which models to use (default: all)
    model_items = list(MODELS.items()) if not selected_models else [(k, MODELS[k]) for k in selected_models if k in MODELS]

    # Precompute allowed class IDs per model based on selected class names
    selected_lower = {n.strip().lower() for n in selected_names} if selected_names else set()
    allowed_ids_per_model = {}
    for mkey, _ in model_items:
        names_map = MODEL_NAMES.get(mkey, {})
        allowed_ids_per_model[mkey] = {cid for cid, name in names_map.items() if name.lower() in selected_lower} if selected_lower else None

    cap = cv2.VideoCapture(source)
    if not cap.isOpened():
        raise RuntimeError('Impossible d\'ouvrir la source vidéo')

    try:
        while True:
            ok, frame = cap.read()
            if not ok or frame is None:
                break

            # For each model, run inference and draw boxes
            for mkey, m in model_items:
                results = m.predict(frame, verbose=False)[0]
                names_map = MODEL_NAMES.get(mkey, {})
                allowed_ids = allowed_ids_per_model.get(mkey)

                if results.boxes is not None:
                    for box in results.boxes:
                        cls_id = int(box.cls[0]) if hasattr(box, 'cls') else int(box.cls)
                        conf = float(box.conf[0]) if hasattr(box, 'conf') else float(box.conf)
                        if allowed_ids is not None and cls_id not in allowed_ids:
                            continue
                        x1, y1, x2, y2 = map(int, box.xyxy[0])
                        label = f"{names_map.get(cls_id, str(cls_id))} {conf:.2f}"
                        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 170, 255), 2)
                        cv2.putText(frame, label, (x1, max(y1 - 5, 10)), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 170, 255), 2)

            # Encode as JPEG
            ret, buffer = cv2.imencode('.jpg', frame)
            if not ret:
                continue

            jpg_bytes = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + jpg_bytes + b'\r\n')
    finally:
        cap.release()


@app.route('/stream')
def stream():
    source = request.args.get('source', 'live')
    classes = request.args.get('classes', '')
    selected_names = [c for c in classes.split(',') if c]
    models_param = request.args.get('models', '')
    selected_models = [m for m in models_param.split(',') if m] or None

    if source == 'live':
        src = 0  # default webcam
    elif source == 'file':
        rel_path = request.args.get('path', '')
        if not rel_path:
            return abort(400, description='Chemin vidéo manquant')
        src = os.path.join(UPLOAD_DIR, os.path.basename(rel_path))
        if not os.path.exists(src):
            return abort(404, description='Fichier non trouvé')
    else:
        return abort(400, description='Source invalide')

    try:
        gen = yolo_stream_generator(src, selected_names, selected_models)
    except RuntimeError as e:
        return abort(500, description=str(e))

    return Response(gen, mimetype='multipart/x-mixed-replace; boundary=frame')


if __name__ == '__main__':
    # Use threaded to support streaming while serving uploads
    app.run(host='0.0.0.0', port=5000, debug=True, threaded=True)

