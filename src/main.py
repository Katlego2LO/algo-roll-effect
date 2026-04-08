import sys
import os
import argparse
from moviepy.editor import VideoFileClip
from effects import create_scrolling_overlay, load_config

def parse_args():
    parser = argparse.ArgumentParser(description="Algo Roll Effect Tool")
    parser.add_argument("--input", type=str, help="Path to input video")
    parser.add_argument("--output", type=str, help="Path to output video")
    parser.add_argument(
        "--algo", type=str,
        choices=["bubble_sort", "quick_sort", "binary_search", "neural_net"],
        help="Algorithm to display"
    )
    parser.add_argument(
        "--speed", type=str,
        choices=["slow", "medium", "fast"],
        help="Scroll speed"
    )
    parser.add_argument(
        "--position", type=str,
        choices=["left", "right"],
        help="Overlay position"
    )
    parser.add_argument(
        "--color", type=str,
        choices=["green", "white", "cyan", "yellow", "red"],
        help="Text color"
    )
    return parser.parse_args()

def apply_speed(config, speed):
    speeds = {"slow": 30, "medium": 50, "fast": 80}
    config["overlay"]["speed"] = speeds.get(speed, 50)
    return config

def main():
    args = parse_args()
    config = load_config("src/config.json")

    # Override config with CLI args if provided
    if args.input:
        config["input_video"] = args.input
    if args.output:
        config["output_video"] = args.output
    if args.algo:
        config["algorithm"] = args.algo
    if args.speed:
        config = apply_speed(config, args.speed)
    if args.position:
        config["overlay"]["position"] = args.position
    if args.color:
        config["overlay"]["color"] = args.color

    input_path = config["input_video"]
    output_path = config["output_video"]

    if not os.path.exists(input_path):
        print(f"ERROR: Input video not found at '{input_path}'")
        sys.exit(1)

    print(f"Loading video: {input_path}")
    print(f"Algorithm: {config['algorithm']}")
    print(f"Speed: {config['overlay']['speed']}")
    print(f"Position: {config['overlay']['position']}")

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

    print("Done! Check", output_path)

if __name__ == "__main__":
    main()