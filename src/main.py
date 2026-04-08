import sys
import os
from moviepy.editor import VideoFileClip
from effects import create_scrolling_overlay, load_config

def main():
    # Load config
    config = load_config("src/config.json")

    input_path = config["input_video"]
    output_path = config["output_video"]

    # Check input video exists
    if not os.path.exists(input_path):
        print(f"ERROR: Input video not found at '{input_path}'")
        print("Please add a test video at tests/test_video.mp4")
        sys.exit(1)

    print(f"Loading video: {input_path}")
    video = VideoFileClip(input_path)

    print("Applying scrolling pseudocode overlay...")
    final_video = create_scrolling_overlay(video, config)

    print(f"Rendering output to: {output_path}")
    final_video.write_videofile(
        output_path,
        fps=video.fps,
        codec="libx264",
        audio_codec="aac"
    )

    print("Done! Check tests/output.mp4")

if __name__ == "__main__":
    main()