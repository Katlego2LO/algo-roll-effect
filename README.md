# Algo Roll Effect

A free, open-source Python tool that overlays animated algorithm
pseudocode onto any video.

## Setup

```bash
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Usage

```bash
# Basic scroll
python src/main.py --algo bubble_sort

# Dual overlay
python src/main.py --algo bubble_sort --algo2 neural_net --mode dual

# Fade in/out
python src/main.py --algo neural_net --mode fade --color cyan

# All options
python src/main.py \
  --input tests/test_video.mp4 \
  --output tests/output.mp4 \
  --algo quick_sort \
  --mode scroll \
  --speed fast \
  --color white \
  --position right
```

## Algorithms
- `bubble_sort`
- `quick_sort`
- `binary_search`
- `neural_net`

## Modes
- `scroll` — pseudocode scrolls up the side
- `dual` — two algorithms scroll on both sides
- `fade` — fades in and out smoothly

## Colors
`green` `white` `cyan` `yellow` `red`