# PaperCue (Pixel 10 Paper Reading Personal Agent)

T0 scaffold generated from `docs/PaperCue_Pixel10_Coding_Agent_TaskSpec.md`.

## Structure
- `backend/` — FastAPI + Pydantic v2 + sandboxed SymPy verification + Mock LLM adapter
- `android/` — Kotlin + Jetpack Compose + Material 3 + Room entities + OnDeviceRouter + Anti-spoiler formula state machine
- `.github/workflows/ci.yml` — Automated backend tests and Android checks

## Quick Start (Backend)
```bash
cd backend
pip install -r requirements.txt
pytest -q
uvicorn app.main:app --reload --port 8000
```

## Quick Start (Android)
Open `android/` in Android Studio (with Android 16 / SDK 36) and run `./gradlew testDebugUnitTest`.
Replace `MockLlmAdapter` / fallback router bindings with your real API keys and AICore SDK when deploying to Pixel 10.
