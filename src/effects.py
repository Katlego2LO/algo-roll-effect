import cv2
import numpy as np
from moviepy.editor import VideoFileClip, VideoClip
import json

def load_config(config_path="src/config.json"):
    with open(config_path, "r") as f:
        return json.load(f)

def get_pseudocode(algorithm):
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

def create_scrolling_overlay(video_clip, config):
    pseudocode = get_pseudocode(config["algorithm"])
    cfg = config["overlay"]
    font_size = cfg["font_size"]
    speed = cfg["speed"]
    opacity = cfg["opacity"]
    position = cfg.get("position", "right")

    video_w, video_h = video_clip.size
    duration = video_clip.duration

    # Font settings
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = font_size / 20
    thickness = 1
    line_height = int(font_size * 1.8)
    padding = 10
    overlay_w = 300

    # Calculate total text height
    total_text_h = len(pseudocode) * line_height

    # Position left or right
    if position == "right":
        x_start = video_w - overlay_w - 10
    else:
        x_start = 10

    def make_frame(t):
        frame = video_clip.get_frame(t)
        frame = frame.astype(np.uint8).copy()

        # Dark background
        overlay = frame.copy()
        cv2.rectangle(
            overlay,
            (x_start, 0),
            (x_start + overlay_w, video_h),
            (0, 0, 0), -1
        )
        frame = cv2.addWeighted(overlay, opacity, frame, 1 - opacity, 0)

        # Scroll speed control
        scroll_range = video_h + total_text_h
        scroll_y = int(video_h - (t / duration) * scroll_range * (speed / 50))

        # Draw each line
        for i, line in enumerate(pseudocode):
            y = scroll_y + i * line_height
            if -line_height < y < video_h + line_height:
                cv2.putText(
                    frame, line,
                    (x_start + padding, y),
                    font, font_scale,
                    get_color(cfg.get("color", "green")),
                    thickness,
                    cv2.LINE_AA
                )

        return frame

    final = VideoClip(make_frame, duration=duration)
    final = final.set_audio(video_clip.audio)
    return final