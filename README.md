# AwaazEats 2.0

**Your break is short. Your choices shouldn't be.**

AwaazEats is a voice-first food discovery and ordering prototype for busy people in Indian corporate food courts and airport lounges. It helps a diner express constraints in natural language, remembers those constraints during a conversation, filters a grounded sample menu, and supports an explicit demo checkout with a pickup QR/token.

> This is a competition prototype. Menu items, prices, prep times, nutrition values, availability and checkout are demo data. Checkout is simulated; no real payment is collected and no restaurant receives an order.

## Features

- Responsive web interface designed for desktop and mobile.
- Voice input through the browser Web Speech API when supported (Chrome recommended); text input is always available.
- Language selector for English (India), Hindi, Kannada and Tamil voice recognition. Actual language availability depends on browser/device speech services.
- Conversation state remembers budget, time, diet, spice preference, protein target and excluded ingredients for the current browser session.
- Deterministic menu filtering and ranking against the sample menu; it does not invent menu items or prices.
- Menu browsing, search and dietary/quick/high-protein filters.
- Explicit order review and confirmation before simulated checkout.
- Backend validates the selected item and creates a pickup token and QR code.
- No external API keys required.
- Docker Compose and Render deployment configuration.

## Run locally on Windows (beginner-friendly)

### Option A: Python (no Docker required)

1. Install Python 3.11+ from https://www.python.org/downloads/ and select **Add Python to PATH** during installation.
2. Download/clone this repository and open the `awaazeats2` folder in VS Code.
3. In VS Code, choose **Terminal → New Terminal**.
4. Run these commands one at a time:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

5. Open http://127.0.0.1:8000 in Chrome.
6. API health check: http://127.0.0.1:8000/api/health

If PowerShell blocks activation, run this once in the same terminal and then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### Option B: Docker (one command)

Install and start Docker Desktop first. From the project folder, run:

```powershell
docker compose up --build
```

Open http://localhost:8000. Stop the app with `Ctrl+C`; to stop and remove the container, run `docker compose down` in another terminal.

## Deploy a live link on Render

1. Create a public GitHub repository named `awaazeats2`.
2. Upload/push all files in this folder to the repository root (including `Dockerfile` and `render.yaml`).
3. Sign in to https://render.com/ and choose **New → Blueprint** (or create a Web Service using the repository and Docker runtime).
4. Select the GitHub repository. Render will read `render.yaml` and build the Docker image.
5. Wait for deployment to finish. Open the generated `https://...onrender.com` URL and test `/api/health`.
6. Free services may sleep when inactive and can take time to wake. Do not present the live link as guaranteed always-on.

## Demo flow to show judges

1. Open the app and explain the lunch-break problem.
2. Click the quick prompt **Quick & protein-rich** or say/type: `I have 15 minutes, vegetarian, high protein and under 150 rupees`.
3. Show the remembered constraints and shortlist. Explain that the backend filters actual menu records.
4. Add a correction: `Actually, no paneer. Something with chicken.` The system should preserve time/budget while updating the food preference; if no match exists, it asks to relax a constraint rather than silently ignoring it.
5. Choose an item, review the exact price and confirm the demo order.
6. Show the pickup token and QR code. State clearly that payment is simulated.

## API endpoints

- `GET /api/health` — health status.
- `GET /api/menu` — sample menu and stalls.
- `POST /api/chat` — extract/update conversational constraints and recommend menu items.
- `POST /api/reset` — reset a demo conversation session.
- `POST /api/orders` — create an order only when `confirmed: true`.
- `GET /api/orders/{order_id}` — retrieve a demo order.
- `GET /api/orders/{order_id}/qr` — pickup QR image.

## Important limitations (be transparent in the pitch)

- The current prototype uses a deterministic conversational parser and ranking engine, not a fine-tuned LLM. This makes the core demo reproducible without API credentials. Adaption AI fine-tuning (SFT/DPO) is a planned next stage and must only be claimed as completed after training and evaluation have actually been run.
- Browser speech recognition and speech synthesis are provided by the browser/device. Support and accuracy vary by browser, operating system, language and network. Use Chrome and allow microphone access for the best demo; text input remains available.
- The sample menu and nutritional information are illustrative, not live restaurant inventory or verified dietary/medical advice.
- Sessions and orders are stored in memory for this demo. Restarting the service clears them. A production release needs persistent storage, authentication, restaurant integrations, privacy review, accessibility testing and real operational agreements.
- The QR code is a demo pickup token, not a payment receipt or live restaurant ticket.

## Project structure

```text
awaazeats2/
├── app/
│   ├── main.py
│   └── static/
│       ├── index.html
│       ├── styles.css
│       └── app.js
├── data/
├── Dockerfile
├── docker-compose.yml
├── render.yaml
├── requirements.txt
└── README.md
```

## License

MIT — see `LICENSE`.
