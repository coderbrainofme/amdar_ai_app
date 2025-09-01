**Prashant Bumb Schemes Chatbot**

- Goal: Provide citizens of Khultabad–Gangapur a simple chatbot to learn about government schemes, eligibility, required documents, and how to apply.
- Stack: FastAPI backend with a simple keyword retriever, minimal web UI (vanilla JS). Optional LLM integration via OpenAI when an API key is provided.

**Folder Structure**
- `backend/`: FastAPI app and services
  - `app.py`: App entry, routers, static serve
  - `routers/`: API endpoints
  - `services/`: RAG and LLM services
  - `models/`: Pydantic types
  - `utils/`: file loading helpers
  - `data/schemes.json`: Seed schemes
  - `requirements.txt`: Python deps
  - `.env.example`: Env var template
- `frontend/`: Minimal chat UI (static)
  - `index.html`, `assets/app.js`, `assets/style.css`

**Quick Start**
- Requirements: Python 3.10+
- Install deps: `pip install -r backend/requirements.txt`
- Copy env: `cp backend/.env.example backend/.env` and edit values
- Run server: `uvicorn backend.app:app --reload`
- Open UI: http://localhost:8000/

**Docker (optional)**
- Build: `docker build -t schemes-chatbot -f backend/Dockerfile .`
- Run: `docker run -p 8000:8000 --env-file backend/.env schemes-chatbot`

**Configuration**
- `ADMIN_KEY`: Simple admin token for scheme creation (`X-Admin-Key` header)
- `OPENAI_API_KEY` (optional): Enables LLM answers. Without it, responses use a clear, structured template from retrieved schemes.

**API**
- POST `/api/chat` → `{ message, user_id?, location?, language? }`
  - Returns `{ reply, sources: [{id,title}], followups }`
- GET `/api/schemes` → list schemes
- POST `/api/schemes` (admin) → add a new scheme

**Data**
- Schemes live in `backend/data/schemes.json`. Edit or POST new ones. Keep fields: `id, title, description, eligibility, benefits, documents, how_to_apply, category, state, tags`.

**Notes**
- Retrieval is lightweight and fast; it ranks by keyword overlap with slight boosting for title matches.
- Replace or augment `services/llm.py` to integrate other LLMs or on-prem models.

**Android APK (WebView app)**
- Location: `mobile/` (Android Studio project)
- What it does: Works OFFLINE by default (bundled UI + on-device retriever). You can also set a server URL in the app menu to use the hosted backend (e.g., `http://10.0.2.2:8000` for emulator or `http://<your-PC-LAN-IP>:8000` for a physical phone on same Wi‑Fi).
- Build steps:
  - Option A — Android Studio (GUI):
    - Install Android Studio (latest), open the `mobile/` folder.
    - Let it sync Gradle; accept prompts for SDK/platform installation.
    - Build → Build Bundle(s) / APK(s) → Build APK(s).
    - Output: `mobile/app/build/outputs/apk/debug/app-debug.apk`.
  - Option B — CLI (with JDK 17):
    - `cd mobile && ./gradlew assembleDebug`
    - Output: `mobile/app/build/outputs/apk/debug/app-debug.apk`.
  - Option C — GitHub Actions (auto-build):
    - Push this repo to GitHub with default branch `main` or `master`.
    - Workflow `.github/workflows/android.yml` builds on push and uploads `app-debug.apk` as an artifact.
    - After push, open your repo → Actions → latest run → Download artifact `app-debug.apk`.
- Permissions: INTERNET only. Cleartext traffic allowed for local dev; use HTTPS for production and set `usesCleartextTraffic=false`.

**Signing a Release APK**
- Generate a keystore: `keytool -genkeypair -v -keystore release.keystore -alias pbumb -keyalg RSA -keysize 2048 -validity 3650`
- Create `mobile/keystore.properties` with:
  - `storeFile=../release.keystore`
  - `storePassword=...`
  - `keyAlias=pbumb`
  - `keyPassword=...`
- Update `mobile/app/build.gradle` to use signingConfig for release, then build: `./gradlew assembleRelease`.
