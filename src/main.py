import sys
import os
import argparse
from moviepy.editor import VideoFileClip
from effects import (
    create_scrolling_overlay,
    create_dual_overlay,
    create_fade_overlay,
    get_beat_flashes,
    load_config
)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Algo Roll Effect — overlay algorithm pseudocode on any video"
    )
    parser.add_argument("--input",    type=str, help="Path to input video")
    parser.add_argument("--output",   type=str, help="Path to output video")
    parser.add_argument(
        "--algo", type=str,
        choices=["bubble_sort", "quick_sort", "binary_search", "neural_net"],
        help="Algorithm to display"
    )
    parser.add_argument(
        "--algo2", type=str,
        choices=["bubble_sort", "quick_sort", "binary_search", "neural_net"],
        help="Second algorithm for dual mode"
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
    parser.add_argument(
        "--color2", type=str,
        choices=["green", "white", "cyan", "yellow", "red"],
        help="Second text color for dual mode"
    )
    parser.add_argument(
        "--mode", type=str,
        choices=["scroll", "dual", "fade"],
        default="scroll",
        help="Effect mode"
    )
    parser.add_argument(
        "--beat-sync", action="store_true",
        help="Sync overlay flash to audio beats"
    )
    parser.add_argument(
        "--custom-text", type=str,
        help="Custom text to scroll (use \\n to separate lines)"
    )
    return parser.parse_args()


def apply_speed(config, speed):
    speeds = {"slow": 30, "medium": 50, "fast": 80}
    config["overlay"]["speed"] = speeds.get(speed, 50)
    return config


def main():
    args = parse_args()
    config = load_config("src/config.json")

    if args.input:
        config["input_video"] = args.input
    if args.output:
        config["output_video"] = args.output
    if args.algo:
        config["algorithm"] = args.algo
    if args.algo2:
        config["algorithm2"] = args.algo2
    if args.speed:
        config = apply_speed(config, args.speed)
    if args.position:
        config["overlay"]["position"] = args.position
    if args.color:
        config["overlay"]["color"] = args.color
    if args.color2:
        config["overlay"]["color2"] = args.color2

    input_path  = config["input_video"]
    output_path = config["output_video"]

    if not os.path.exists(input_path):
        print(f"ERROR: Input video not found at '{input_path}'")
        sys.exit(1)

    print(f"Loading video:   {input_path}")
    print(f"Mode:            {args.mode}")
    print(f"Algorithm:       {config['algorithm']}")
    print(f"Beat sync:       {args.beat_sync}")
    print(f"Custom text:     {bool(args.custom_text)}")

    video = VideoFileClip(input_path)

    # Beat sync
    beat_times = None
    if args.beat_sync:
        print("Analysing audio beats...")
        beat_times = get_beat_flashes(input_path, video.duration)
        print(f"Found {len(beat_times)} beats")

    custom_text = args.custom_text if args.custom_text else None

    print("Applying overlay...")

    if args.mode == "dual":
        print(f"Algorithm 2:     {config.get('algorithm2', 'neural_net')}")
        final_video = create_dual_overlay(video, config, beat_times, custom_text)
    elif args.mode == "fade":
        final_video = create_fade_overlay(video, config, beat_times, custom_text)
    else:
        final_video = create_scrolling_overlay(video, config, beat_times, custom_text)

    print(f"Rendering to:    {output_path}")
    final_video.write_videofile(
        output_path,
        fps=video.fps,
        codec="libx264",
        audio_codec="aac"
    )

    print("Done! Check", output_path)


if __name__ == "__main__":
    main()