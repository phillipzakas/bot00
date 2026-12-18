# Third-party files (bot00)

Libraries and models the app loads from its own server. The original site serves these but the
upstream repo does not include them, so bot00 carries copies. Each keeps its own licence.

| what | version | licence | source | served at |
|---|---|---|---|---|
| meSpeak, with eSpeak's en-us voice (the robot's voice) | 2.0.7 | GPL ([License.txt](mespeak/License.txt)) | https://www.masswerk.at/mespeak/ | `/v3/mespeak.js`, `/v3/mespeak-core.js`, `/v2/en-us.json` |
| ONNX Runtime Web (runs the voice detector) | 1.19.2 | MIT | npm `onnxruntime-web` | `/ml/ort.min.js`, `/ml/ort-wasm-simd-threaded.*` |
| Silero VAD v5 (hears when you start and stop talking) | v5 | MIT | npm `@ricky0123/vad-web` 0.0.31, `dist/silero_vad_v5.onnx` (from github.com/snakers4/silero-vad) | `/ml/silero_vad.onnx` |
| MediaPipe Tasks Vision (face tracking) | 0.10.18 | Apache 2.0 | npm `@mediapipe/tasks-vision` | `/vendor/mediapipe/tasks-vision-0.10.18/` |
| BlazeFace short-range face model | float16 v1 | Apache 2.0 | storage.googleapis.com/mediapipe-models | `/vendor/mediapipe/models/` |
