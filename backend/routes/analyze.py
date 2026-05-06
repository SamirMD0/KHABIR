import os
import json
import cv2
import numpy as np
from collections import Counter
from flask import Blueprint, jsonify, request, current_app
from ..database.models import db, AccidentCase
from .generate_video import generate_simulation_video
from PIL import Image
import requests
import time
from datetime import datetime
from roboflow import Roboflow
from dotenv import load_dotenv
from shapely.geometry import box as shapely_box
import webcolors
from sentence_transformers import SentenceTransformer
import faiss
import pickle
from ..utils.summary_index import search_similar_summary
import socket
from sklearn.cluster import KMeans


analyze_bp = Blueprint('analyze', __name__)

# Load .env
load_dotenv()
api_key = os.getenv("ROBOFLOW_API_KEY")

# Initialize Roboflow
rf = Roboflow(api_key=api_key)
project = rf.workspace().project("accident-detector-eubhd")
damage_model = project.version(4).model

# Sentence Transformer for embeddings
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

# FAISS index path
FAISS_INDEX_PATH = os.path.join("faiss", "accident_index.index")
FAISS_MAPPING_PATH = os.path.join("faiss", "accident_mapping.pkl")

# Create FAISS directory if needed
os.makedirs("faiss", exist_ok=True)

# Define damage keywords
damage_keywords = [
    "damaged_car", "damaged_flipped_car", "damaged_hood",
    "rear_end_damaged_car", "damaged_truck"
]

# Add this with your other constants
BOX_COLOR_MAP = {
    "car": (0, 255, 255),             # Yellow
    "truck": (128, 0, 128),             # Purple
    "bus": (255, 255, 0),               # Cyan (BGR)
    "motorcycle": (0, 165, 255),        # Orange (BGR)
    "bicycle": (0, 255, 255),           # Yellow (BGR)
    "damaged_car": (0, 0, 255),         # Red (BGR)
    "rear_end_damaged_car": (0, 0, 255),
    "damaged_flipped_car": (0, 0, 255),
    "damaged_hood": (0, 0, 255),
    "damaged_truck": (0, 0, 255),
    "snow": (255, 200, 200),            # Light blue (BGR)
    "default": (255, 255, 0)            # Teal/cyan fallback (BGR)
}



# ------------------ Helpers ------------------

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"
    


def get_dominant_color(image_crop, k=3):
    # Resize for performance
    resized = cv2.resize(image_crop, (50, 50))
    pixels = resized.reshape((-1, 3))

    # Run K-Means
    kmeans = KMeans(n_clusters=k, n_init=10, random_state=42)
    kmeans.fit(pixels)

    # Get cluster center with largest count
    counts = np.bincount(kmeans.labels_)
    dominant = kmeans.cluster_centers_[np.argmax(counts)]

    return tuple(int(c) for c in dominant)

def normalize_color(color):
    if color == "dark red":
        return "red"
    if color == "dark blue":
        return "black"
    if color == "silver":
        return "gray"
    return color


def resize_image(image, target_size=(696, 631)):
    h, w = image.shape[:2]
    if h > w:
        new_h = target_size[1]
        new_w = int(w * (new_h / h))
    else:
        new_w = target_size[0]
        new_h = int(h * (new_w / w))
    
    resized = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)
    return resized
    
    resized_image = cv2.resize(image, (new_w, new_h))
    return resized_image

def closest_color(requested_rgb):
    def distance(c1, c2):
        return sum((a - b) ** 2 for a, b in zip(c1, c2))

    min_dist = float('inf')
    closest_name = None

    color_names = [
        'red', 'maroon', 'brown', 'white', 'silver', 'gray', 'black',
        'yellow', 'olive', 'lime', 'green', 'aqua', 'teal',
        'blue', 'navy', 'fuchsia', 'purple', 'orange', 'gold', 'pink', 'cyan'
    ]

    for name in color_names:
        try:
            r, g, b = webcolors.name_to_rgb(name)
            d = distance((r, g, b), requested_rgb)
            if d < min_dist:
                min_dist = d
                closest_name = name
        except ValueError:
            continue

    return closest_name or "unknown"

def classify_color(bgr):
    import colorsys

    # Convert BGR to normalized RGB [0–1]
    r, g, b = bgr[2] / 255.0, bgr[1] / 255.0, bgr[0] / 255.0
    brightness = (r + g + b) / 3

    try:
        # Convert to HSV
        h, s, v = colorsys.rgb_to_hsv(r, g, b)
        h_deg = h * 360  # hue in degrees

        # Debug output
        print(f"[Color Debug] BGR: {bgr}, RGB: ({int(r*255)}, {int(g*255)}, {int(b*255)}), Brightness: {brightness:.2f}")
        print(f"[Color Debug] HSV: ({h_deg:.1f}°, {s:.2f}, {v:.2f})")

        # --- Dark colors ---
        if v < 0.35:
            if 345 <= h_deg or h_deg < 15:
                return 'dark red'
            elif 200 <= h_deg < 250:
                return 'dark blue'
            else:
                return 'black'

        # --- Light/desaturated colors ---
        if v > 0.92 and s < 0.15:
            return 'white'
        if s < 0.1 and 0.35 <= v <= 0.85:
            return 'gray'
        if 0.75 < v < 0.92 and s < 0.25:
            return 'silver'

        # --- Hue-based colors ---
        if h_deg < 15 or h_deg >= 345:
            return 'red'
        elif 15 <= h_deg < 45:
            return 'orange'
        elif 45 <= h_deg < 65:
            return 'yellow'
        elif 65 <= h_deg < 170:
            return 'green'
        elif 170 <= h_deg < 250:
            return 'blue'
        elif 250 <= h_deg < 290:
            return 'purple'
        elif 290 <= h_deg < 345:
            return 'pink'

        return 'unknown'

    except Exception as e:
        current_app.logger.warning(f"Color detection failed: {e}")
        return "unknown"




def get_follow_up_questions(case):
    questions = []
    if not case.vehicle_type:
        questions.append("What type of vehicle was involved?")
    if not case.vehicle_color:
        questions.append("What was the color of the vehicle?")
    if not case.user_role:
        questions.append("Were you inside the car, a bystander, or an expert?")
    if not case.damage_location:
        questions.append("Where exactly is the vehicle damaged?")
    if not case.damage_details:
        questions.append("Any other relevant conditions? For example, was it raining?")
    return questions

def iou(a, b):
    return a.intersection(b).area / a.union(b).area


def remove_duplicate_vehicles(vehicles, iou_threshold=0.3):
    unique = []
    for v in vehicles:
        rect_v = shapely_box(v['position']['x1'], v['position']['y1'], v['position']['x2'], v['position']['y2'])
        v_type = normalize_type(v['type'])
        duplicate = False

        for u in unique:
            rect_u = shapely_box(u['position']['x1'], u['position']['y1'], u['position']['x2'], u['position']['y2'])
            u_type = normalize_type(u['type'])

            if v_type == u_type and iou(rect_v, rect_u) > iou_threshold:
                # If overlapping and same normalized type
                if v['damage_status'] == 'damaged' and u['damage_status'] == 'safe':
                    unique.remove(u)
                    unique.append(v)
                duplicate = True
                break

        if not duplicate:
            unique.append(v)

    return unique


# Add this helper inside analyze.py
def normalize_type(vtype):
    cleaned = vtype.lower()
    for prefix in ["damaged_", "rear_end_", "flipped_", "hood_"]:
        cleaned = cleaned.replace(prefix, "")
    return cleaned.replace("hood", "").strip("_")


@analyze_bp.route('/analyze/<int:case_id>', methods=['POST'])
def analyze_case(case_id):
    case = AccidentCase.query.get_or_404(case_id)
    if not os.path.exists(case.image_path):
        return jsonify({'error': 'Image not found'}), 404

    image = cv2.imread(case.image_path)
    if image is None:
        return jsonify({'error': 'Failed to read image'}), 500

    image = resize_image(image)

    temp_path = "temp_resized.jpg"
    cv2.imwrite(temp_path, image)

    result = damage_model.predict(temp_path).json()
    predictions = result["predictions"]

    annotated_image = image.copy()
    vehicle_colors = []
    os.makedirs(os.path.join(current_app.root_path, 'static', 'CropImg'), exist_ok=True)

    for i, pred in enumerate(predictions):
        label = pred["class"]
        x, y, w, h = int(pred["x"]), int(pred["y"]), int(pred["width"]), int(pred["height"])
        x1, y1 = max(0, x - w // 2), max(0, y - h // 2)
        x2, y2 = x + w // 2, y + h // 2
        crop = image[y1:y2, x1:x2]
        if crop.size > 0:
            crop_path = os.path.join(current_app.root_path, 'static', 'CropImg', f"crop_{case.id}_{i}.jpg")
            cv2.imwrite(crop_path, crop)
            dom_color = get_dominant_color(crop)
            color_name = classify_color(dom_color)
            
            damage_status = "damaged" if any(k in label.lower() for k in damage_keywords) else "safe"

            # Optional color correction for damaged vehicles
            if damage_status == "damaged" and color_name in ["blue", "gray"]:
             r, g, b = dom_color[2], dom_color[1], dom_color[0]
             brightness = (r + g + b) / 3

             if brightness < 80 and abs(r - g) < 15 and abs(g - b) < 15:
              print(f"[Color Correction] '{color_name}' overridden to 'black' due to low brightness for damaged object {i}")
              color_name = "black"

            


            vehicle_colors.append({
                "id": f"vehicle_{i}",
                "type": label,
                "color": color_name,
                "damage_status": damage_status,
                "position": {"x1": x1, "y1": y1, "x2": x2, "y2": y2},
                "confidence": float(pred.get("confidence", 0))
            })
        box_color = BOX_COLOR_MAP.get(label.lower(), BOX_COLOR_MAP["default"])
        cv2.rectangle(annotated_image, (x1, y1), (x2, y2), box_color, 2)
        cv2.putText(annotated_image, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, box_color, 2)

    vehicle_colors = remove_duplicate_vehicles(vehicle_colors)
    snow_detected = any(normalize_type(v['type']) == "snow" for v in vehicle_colors)

    annotated_path = f"results/annotated_{case.id}.jpg"
    full_annotated_path = os.path.join(current_app.root_path, 'static', annotated_path)
    os.makedirs(os.path.dirname(full_annotated_path), exist_ok=True)
    cv2.imwrite(full_annotated_path, annotated_image)

    case.annotated_image = annotated_path
    case.analysis_context = {
        "vehicle_colors": vehicle_colors,
        "follow_up_questions": get_follow_up_questions(case)
    }
    case.analyzed_at = datetime.utcnow()
    case.status = "analyzed"

    vehicle_summary = ", ".join([
    f"{normalize_type(v['type']).capitalize()} ({normalize_color(v['color'])}, {v['damage_status']})"
    for v in vehicle_colors
     ])

    vehicle_types = ", ".join(sorted(set(normalize_type(v["type"]).capitalize() for v in vehicle_colors)))

    similar_summaries = search_similar_summary(vehicle_summary, top_k=1)
    most_similar_summary = similar_summaries[0]["summary"] if similar_summaries else "None found."

    # Check other user perspectives
    other_cases = AccidentCase.query.filter(
        AccidentCase.image_hash == case.image_hash,
        AccidentCase.id != case.id,
        AccidentCase.analysis_result != None
    ).order_by(AccidentCase.id.desc()).limit(3).all()

    def run_ollama_prompt(prompt: str) -> str:
        try:
            response = requests.post(
                f"http://{get_local_ip() if not request.remote_addr.startswith('127.') else 'localhost'}:11434/api/generate",
                json={"model": "llama3", "prompt": prompt, "stream": True},
                timeout=60,
                stream=True
            )
            if response.ok:
                result = ""
                for line in response.iter_lines():
                    if line:
                        try:
                            result += json.loads(line.decode("utf-8")).get("response", "")
                        except json.JSONDecodeError:
                            pass
                return result
            return "AI response error."
        except Exception as e:
            return f"AI request failed: {e}"

    def format_ai(text: str) -> str:
        return text.replace("1. ", "<strong>1. Likely Cause:</strong><br>") \
                   .replace("2. ", "<br><strong>2. Who Is At Fault:</strong><br>") \
                   .replace("3. ", "<br><strong>3. Agreements / Contradictions:</strong><br>") \
                   .replace("4. ", "<br><strong>4. Recommended Actions:</strong><br>")

    # Individual Prompt
    individual_prompt = f"""
You are an accident investigation assistant. Based on the image analysis, here are the extracted details:

Detected Vehicles: {vehicle_types}
Detailed Conditions: {vehicle_summary}
{"Note: Snow is visible in the image, which may have affected visibility or road grip." if snow_detected else ""}

User Info:
- Vehicle Type: {case.vehicle_type or 'Unknown'}
- Color: {case.vehicle_color or 'Unknown'}
- Role: {case.user_role or 'Unknown'}
- Damage Location: {case.damage_location or 'Unspecified'}
- Notes: {case.damage_details or 'None'}

Now, based only on this user's data:

1. What is the most likely cause of the accident?
2. Which vehicle appears to be at fault, and why?
3. What actions should this user take next?
"""

    individual_result = run_ollama_prompt(individual_prompt)
    formatted_individual = format_ai(individual_result)
    case.analysis_result = formatted_individual

    # Cross-User Prompt (only if others exist)
    if other_cases:
        perspective_text = "\n\n".join(
            f"- Case #{c.id} ({c.user_role or 'Unknown'}):\n{c.analysis_result.strip()[:600]}" for c in other_cases
        )
        cross_prompt = f"""
You are an accident investigation assistant. Based on the image analysis, here are the extracted details:

Detected Vehicles: {vehicle_types}
Detailed Conditions: {vehicle_summary}
{"Note: Snow is visible in the image, which may have affected visibility or road grip." if snow_detected else ""}

User Info:
- Vehicle Type: {case.vehicle_type or 'Unknown'}
- Color: {case.vehicle_color or 'Unknown'}
- Role: {case.user_role or 'Unknown'}
- Damage Location: {case.damage_location or 'Unspecified'}
- Notes: {case.damage_details or 'None'}

Other User Perspectives (same image):
{perspective_text}

Most Similar Historical Case:
\"\"\"{most_similar_summary}\"\"\"

Now, based on all this information, please answer the following:

1. What is the most **likely cause** of the accident? Consider this user and others' input.
2. Who appears to be **at fault** based on the available damage, roles, and timeline?
3. Highlight any **agreement or contradiction** in the perspectives.
4. What are the recommended next steps for this user?

Be objective. Use only the information given. Don’t assume or speculate beyond the input.
"""
        cross_result = run_ollama_prompt(cross_prompt)
        case.cross_analysis_result = format_ai(cross_result)
    else:
        case.cross_analysis_result = None

    # Store vector for similarity
    embedding = embedding_model.encode([individual_result])[0]
    case.embedding = np.array([embedding], dtype=np.float32).tobytes()
    db.session.commit()

    # Update FAISS
    if os.path.exists(FAISS_INDEX_PATH) and os.path.exists(FAISS_MAPPING_PATH):
        index = faiss.read_index(FAISS_INDEX_PATH)
        with open(FAISS_MAPPING_PATH, "rb") as f:
            mapping = pickle.load(f)
    else:
        index = faiss.IndexFlatL2(embedding.shape[1])
        mapping = {}

    index.add(np.array([embedding]))
    mapping[len(mapping)] = case.id
    faiss.write_index(index, FAISS_INDEX_PATH)
    with open(FAISS_MAPPING_PATH, "wb") as f:
        pickle.dump(mapping, f)

    similar_summaries = search_similar_summary(formatted_individual, top_k=3)
    context_snippets = "\n".join(f"- {s['summary']}" for s in similar_summaries)

    if os.path.exists(temp_path):
        os.remove(temp_path)

    return jsonify({
        "success": True,
        "case_id": case.id,
        "vehicle_colors": vehicle_colors,
        "follow_up_questions": case.analysis_context["follow_up_questions"],
        "ai_analysis": formatted_individual,
        "cross_analysis": case.cross_analysis_result,
        "similar_summaries": context_snippets
    })
