import cv2
import numpy as np
import os
import subprocess

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

ICON_PATHS = {
    "car": os.path.join(BASE_DIR, "..", "static", "icons", "car.png"),
    "motorcycle": os.path.join(BASE_DIR, "..", "static", "icons", "motorcycle.png"),
    "truck": os.path.join(BASE_DIR, "..", "static", "icons", "truck.png"),
    "bus": os.path.join(BASE_DIR, "..", "static", "icons", "bus.png"),
    "bicycle": os.path.join(BASE_DIR, "..", "static", "icons", "bicycle.png"),
    "unknown": os.path.join(BASE_DIR, "..", "static", "icons", "car.png")
}

def load_icon(path, width=60):
    icon = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if icon is None:
        icon = np.zeros((width, width, 4), dtype=np.uint8)
    return cv2.resize(icon, (width, width))

def overlay_icon(bg, icon, pos):
    x, y = pos
    h, w = icon.shape[:2]
    if y + h > bg.shape[0] or x + w > bg.shape[1]:
        return bg
    roi = bg[y:y+h, x:x+w]
    if icon.shape[2] == 4:
        alpha = icon[:, :, 3] / 255.0
        for c in range(3):
            roi[:, :, c] = roi[:, :, c] * (1 - alpha) + icon[:, :, c] * alpha
    else:
        roi[:] = icon
    bg[y:y+h, x:x+w] = roi
    return bg

  

def reencode_for_web(input_path):
    temp_output = input_path.replace(".mp4", "_web.mp4")
    subprocess.run([
        "ffmpeg",
        "-i", input_path,
        "-vcodec", "libx264",
        "-pix_fmt", "yuv420p",
        "-y", temp_output
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Replace original with re-encoded version
    os.replace(temp_output, input_path)

def generate_simulation_video(scene_data, output_path):
    W, H = 640, 360
    fps = 24
    duration = scene_data.get("duration", 6)
    collision_time = scene_data.get("collision_time", 3)
    vehicles = scene_data.get("vehicles", [])
    collision_point = scene_data.get("collision_point", (W // 2, H // 2))

    total_frames = int(duration * fps)
    collision_frame = int(collision_time * fps)

    for v in vehicles:
        icon_path = ICON_PATHS.get(v["type"].lower(), ICON_PATHS["unknown"])
        v["icon"] = load_icon(icon_path)

    out = cv2.VideoWriter(output_path, cv2.VideoWriter_fourcc(*'mp4v'), fps, (W, H))

    for frame_idx in range(total_frames):
        frame = np.full((H, W, 3), (255, 0, 0), dtype=np.uint8)  # blue background

        for v in vehicles:
            start = v["start"]
            action = v.get("action", "straight")

            # Define end position
            if action == "straight":
                end = (collision_point[0], start[1])
            elif action == "turn_left":
                end = (collision_point[0] - 40, collision_point[1])
            elif action == "turn_right":
                end = (collision_point[0] + 40, collision_point[1])
            elif action == "reverse":
                end = (start[0] - 80, start[1])
            else:
                end = collision_point

            # Interpolation t = 0 to 1
            t = min(frame_idx / collision_frame, 1.0)
            pos = (
                int(start[0] + (end[0] - start[0]) * t),
                int(start[1] + (end[1] - start[1]) * t)
            )

            # Draw vehicle icon
            frame = overlay_icon(frame, v["icon"], pos)

            # Draw motion arrow from center of vehicle icon
            arrow_start = (pos[0] + 30, pos[1] + 30)
            arrow_end = (
                arrow_start[0] + int((end[0] - start[0]) * 0.05),
                arrow_start[1] + int((end[1] - start[1]) * 0.05)
            )

            cv2.arrowedLine(
                frame,
                arrow_start,
                arrow_end,
                color=(0, 255, 0),  # green arrow
                thickness=2,
                tipLength=0.3
            )

        # Draw collision flash
        if frame_idx == collision_frame:
            cx, cy = collision_point
            cv2.rectangle(frame, (cx - 25, cy - 25), (cx + 25, cy + 25), (0, 0, 255), -1)

        out.write(frame)

    out.release()
    reencode_for_web(output_path)
