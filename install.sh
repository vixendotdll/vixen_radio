#!/usr/bin/env bash
set -euo pipefail
[[ "${1:-}" =~ ^(-h|--help)$ ]] && {
  echo "usage: $(basename "$0") [-h|--help]"
  echo "requirements: bash, yt-dlp, wget, ffmpeg"
  exit 0
}
echo "checking compat..."
for cmd in yt-dlp wget; do
  command -v "$cmd" >/dev/null 2>&1 || { echo "missing $cmd" >&2; exit 1; }
done
command -v ffmpeg >/dev/null 2>&1 || echo "warn: ffmpeg not found (-t mp3 may fail)" >&2
echo "creating dirs..."
mkdir -p "$HOME/.local/share/vixen_radio"/{verity,jschlatt} "$HOME/vixen_radio"
echo "downloading files..."
(
  cd "$HOME/vixen_radio"
  wget -O "vixen_radio.py" "https://raw.githubusercontent.com/vixendotdll/vixen_radio/main/vixen_radio.py"
)
(
  cd "$HOME/.local/share/vixen_radio/verity"
  wget -O "verity.mp3" "https://raw.githubusercontent.com/vixendotdll/vixen_radio/main/assets/verity.mp3"
  yt-dlp -t mp3 -o "lord_verity.mp3" "https://www.youtube.com/watch?v=lhCPiauHI-g"
)
(
  cd "$HOME/.local/share/vixen_radio/jschlatt"
  yt-dlp -t mp3 -o "%(title)s.%(ext)s" "https://www.youtube.com/playlist?list=PLu2OeuncaGegB7lpWctz6tAciQckq1Qr7"
)
echo "setup complete!"
