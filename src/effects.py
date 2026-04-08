import cv2
import numpy as np
from moviepy.editor import VideoFileClip, VideoClip
import json
import librosa


def load_config(config_path="src/config.json"):
    with open(config_path, "r") as f:
        return json.load(f)


def get_pseudocode(algorithm, custom_text=None):
    if custom_text:
        return custom_text.split("\\n")

    algorithms = {
        "bubble_sort": [
            "BUBBLE SORT",
            "-----------------",
            "procedure bubbleSort(A)",
            "  n = length(A)",
            "  for i = 0 to n-1:",
            "    for j = 0 to n-i-1:",
            "      if A[j] > A[j+1]:",
            "        swap(A[j], A[j+1])",
            "      end if",
            "    end for",
            "  end for",
            "end procedure",
            "",
            "Time:  O(n^2)",
            "Space: O(1)",
            "-----------------",
        ],
        "quick_sort": [
            "QUICK SORT",
            "-----------------",
            "procedure quickSort(A, lo, hi)",
            "  if lo < hi:",
            "    p = partition(A, lo, hi)",
            "    quickSort(A, lo, p-1)",
            "    quickSort(A, p+1, hi)",
            "",
            "procedure partition(A, lo, hi)",
            "  pivot = A[hi]",
            "  i = lo - 1",
            "  for j = lo to hi-1:",
            "    if A[j] <= pivot:",
            "      i = i + 1",
            "      swap(A[i], A[j])",
            "  swap(A[i+1], A[hi])",
            "  return i + 1",
            "",
            "Time:  O(n log n) avg",
            "Space: O(log n)",
            "-----------------",
        ],
        "binary_search": [
            "BINARY SEARCH",
            "-----------------",
            "procedure binarySearch(A, target)",
            "  lo = 0",
            "  hi = length(A) - 1",
            "  while lo <= hi:",
            "    mid = (lo + hi) / 2",
            "    if A[mid] == target:",
            "      return mid",
            "    elif A[mid] < target:",
            "      lo = mid + 1",
            "    else:",
            "      hi = mid - 1",
            "  return -1",
            "",
            "Time:  O(log n)",
            "Space: O(1)",
            "-----------------",
        ],
        "neural_net": [
            "NEURAL NETWORK",
            "-----------------",
            "procedure forward(X, W, b)",
            "  Z1 = W1 * X + b1",
            "  A1 = ReLU(Z1)",
            "  Z2 = W2 * A1 + b2",
            "  A2 = Softmax(Z2)",
            "  return A2",
            "",
            "procedure ReLU(Z)",
            "  return max(0, Z)",
            "",
            "procedure backprop(loss)",
            "  dW = gradient(loss, W)",
            "  W = W - lr * dW",
            "",
            "Time:  O(n * layers)",
            "Space: O(n)",
            "-----------------",
        ],
    }
    return algorithms.get(algorithm, ["Algorithm not found"])


def get_color(color_name):
    colors = {
        "green":  (0, 255, 0),
        "white":  (255, 255, 255),
        "cyan":   (255, 255, 0),
        "yellow": (0, 255, 255),
        "red":    (0, 0, 255),
    }
    return colors.get(color_name, (0, 255, 0))


def get_beat_flashes(audio_path, duration):
    try:
        y, sr = librosa.load(audio_path, duration=duration)
        tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
        beat_times = librosa.frames_to_time(beat_frames, sr=sr)
        return set(round(float(t), 2) for t in beat_times)
    except Exception:
        return set()


def is_near_beat(t, beat_times, threshold=0.1):
    return any(abs(t - b) < threshold for b in beat_times)


def create_scrolling_overlay(video_clip, config, beat_times=None, custom_text=None):
    pseudocode = get_pseudocode(config["algorithm"], custom_text)
    cfg = config["overlay"]
    font_size = cfg["font_size"]
    speed = cfg["speed"]
    opacity = cfg["opacity"]
    position = cfg.get("position", "right")

    video_w, video_h = video_clip.size
    duration = video_clip.duration

    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = font_size / 20
    thickness = 1
    line_height = int(font_size * 1.8)
    padding = 10
    overlay_w = 300

    total_text_h = len(pseudocode) * line_height

    if position == "right":
        x_start = video_w - overlay_w - 10
    else:
        x_start = 10

    def make_frame(t):
        frame = video_clip.get_frame(t)
        frame = frame.astype(np.uint8).copy()

        # Beat flash effect
        on_beat = beat_times and is_near_beat(t, beat_times)
        bg_color = (0, 40, 0) if on_beat else (0, 0, 0)
        text_color = (0, 255, 0) if on_beat else get_color(cfg.get("color", "green"))

        overlay = frame.copy()
        cv2.rectangle(
            overlay,
            (x_start, 0),
            (x_start + overlay_w, video_h),
            bg_color, -1
        )
        frame = cv2.addWeighted(overlay, opacity, frame, 1 - opacity, 0)

        scroll_range = video_h + total_text_h
        scroll_y = int(video_h - (t / duration) * scroll_range * (speed / 50))

        for i, line in enumerate(pseudocode):
            y = scroll_y + i * line_height
            if -line_height < y < video_h + line_height:
                cv2.putText(
                    frame, line,
                    (x_start + padding, y),
                    font, font_scale,
                    text_color,
                    thickness,
                    cv2.LINE_AA
                )

        return frame

    final = VideoClip(make_frame, duration=duration)
    final = final.set_audio(video_clip.audio)
    return final


def create_fade_overlay(video_clip, config, beat_times=None, custom_text=None):
    cfg = config["overlay"]
    font_size = cfg["font_size"]
    speed = cfg["speed"]
    position = cfg.get("position", "right")

    video_w, video_h = video_clip.size
    duration = video_clip.duration

    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = font_size / 20
    thickness = 1
    line_height = int(font_size * 1.8)
    padding = 10
    overlay_w = 300

    pseudocode = get_pseudocode(config["algorithm"], custom_text)
    total_text_h = len(pseudocode) * line_height

    if position == "right":
        x_start = video_w - overlay_w - 10
    else:
        x_start = 10

    def get_opacity(t):
        fade_time = 2.0
        if t < fade_time:
            return t / fade_time
        elif t > duration - fade_time:
            return (duration - t) / fade_time
        return 1.0

    def make_frame(t):
        frame = video_clip.get_frame(t)
        frame = frame.astype(np.uint8).copy()

        current_opacity = get_opacity(t)
        on_beat = beat_times and is_near_beat(t, beat_times)
        bg_color = (0, 40, 0) if on_beat else (0, 0, 0)

        overlay = frame.copy()
        cv2.rectangle(
            overlay,
            (x_start, 0),
            (x_start + overlay_w, video_h),
            bg_color, -1
        )
        frame = cv2.addWeighted(
            overlay, current_opacity * 0.8,
            frame, 1 - current_opacity * 0.8, 0
        )

        scroll_y = int(video_h - (t / duration) * (video_h + total_text_h) * (speed / 50))

        for i, line in enumerate(pseudocode):
            y = scroll_y + i * line_height
            if -line_height < y < video_h + line_height:
                color = get_color(cfg.get("color", "green"))
                faded_color = tuple(int(c * current_opacity) for c in color)
                cv2.putText(
                    frame, line,
                    (x_start + padding, y),
                    font, font_scale,
                    faded_color,
                    thickness,
                    cv2.LINE_AA
                )

        return frame

    final = VideoClip(make_frame, duration=duration)
    final = final.set_audio(video_clip.audio)
    return final


def create_dual_overlay(video_clip, config, beat_times=None, custom_text=None):
    cfg = config["overlay"]
    font_size = cfg["font_size"]
    opacity = cfg["opacity"]
    speed = cfg["speed"]

    video_w, video_h = video_clip.size
    duration = video_clip.duration

    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = font_size / 20
    thickness = 1
    line_height = int(font_size * 1.8)
    padding = 10
    overlay_w = 300

    left_code = get_pseudocode(config.get("algorithm", "bubble_sort"), custom_text)
    right_code = get_pseudocode(config.get("algorithm2", "neural_net"))

    left_total_h = len(left_code) * line_height
    right_total_h = len(right_code) * line_height

    x_left = 10
    x_right = video_w - overlay_w - 10

    def make_frame(t):
        frame = video_clip.get_frame(t)
        frame = frame.astype(np.uint8).copy()

        on_beat = beat_times and is_near_beat(t, beat_times)
        bg_color = (0, 40, 0) if on_beat else (0, 0, 0)

        overlay = frame.copy()
        cv2.rectangle(overlay, (x_left, 0), (x_left + overlay_w, video_h), bg_color, -1)
        cv2.rectangle(overlay, (x_right, 0), (x_right + overlay_w, video_h), bg_color, -1)
        frame = cv2.addWeighted(overlay, opacity, frame, 1 - opacity, 0)

        scroll_left = int(video_h - (t / duration) * (video_h + left_total_h) * (speed / 50))
        scroll_right = int(video_h - (t / duration) * (video_h + right_total_h) * (speed / 50))

        for i, line in enumerate(left_code):
            y = scroll_left + i * line_height
            if -line_height < y < video_h + line_height:
                cv2.putText(
                    frame, line,
                    (x_left + padding, y),
                    font, font_scale,
                    get_color(cfg.get("color", "green")),
                    thickness,
                    cv2.LINE_AA
                )

        for i, line in enumerate(right_code):
            y = scroll_right + i * line_height
            if -line_height < y < video_h + line_height:
                cv2.putText(
                    frame, line,
                    (x_right + padding, y),
                    font, font_scale,
                    get_color(cfg.get("color2", "cyan")),
                    thickness,
                    cv2.LINE_AA
                )

        return frame

    final = VideoClip(make_frame, duration=duration)
    final = final.set_audio(video_clip.audio)
    return final