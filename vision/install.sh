set -euo pipefail
mkdir -p models
fetch() {
  curl --fail --silent --show-error -L --retry 2 --max-time 150 "$2" -o "models/$1"
  sha256sum "models/$1"
}
fetch foreground.onnx https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2netp.onnx
fetch pose.task https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task
fetch hand.task https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task
fetch depth.onnx https://huggingface.co/onnx-community/depth-anything-v2-small/resolve/main/onnx/model.onnx
