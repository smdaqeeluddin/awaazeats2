# AwaazEats 2.0 — Pitch deck

## 1. The problem
Busy employees and travellers have limited time to find and order food in crowded food courts. They move between stalls, scan cluttered menus, struggle to compare price, preparation time and dietary preferences, and wait in billing queues. For people who prefer speaking, typing on a phone in a noisy, fast-moving environment can add friction.

## 2. Who we serve
Our first users are time-constrained employees in Indian technology parks and travellers in airport food courts. The initial pilot focus is Bengaluru, Karnataka. The experience is designed for people who want to express several needs in one natural-language request and receive a short, useful shortlist.

## 3. The solution
AwaazEats is a multilingual, voice-first food guide. A diner can speak or type their budget, time, dietary preference, spice preference and nutrition goals. Awaaz keeps those constraints across turns, supports corrections, and recommends from a structured menu containing stall, price, prep estimate and nutrition fields. The user reviews and explicitly confirms an order before a simulated checkout and pickup token.

## 4. What is different
- Conversational constraint memory: corrections update one preference without erasing the rest.
- Ambiguity-aware behavior: when no menu item matches all constraints, the prototype asks the user to relax a constraint rather than silently guessing.
- Menu-grounded recommendations: results come from known sample menu records and deterministic filters/ranking.
- Safe transaction boundary: the assistant cannot charge money; the backend requires explicit confirmation and marks checkout as demo-only.
- Multilingual voice entry: browser speech input offers English (India), Hindi, Kannada and Tamil language choices where the browser/device supports them, with text as a fallback.

## 5. How it works
1. The browser captures typed input or speech-to-text using the device's speech service.
2. FastAPI extracts constraints and updates a session state.
3. A deterministic recommendation engine filters the menu by budget, time, diet, spice, protein and excluded ingredients.
4. The user selects a menu item and reviews the item and price.
5. The backend validates availability and explicit confirmation, then creates a simulated order ID, pickup token and QR.

## 6. Dependencies and readiness
The prototype runs with Python, FastAPI and a browser; Docker Compose provides one-command startup. It does not require paid API keys. Voice recognition and text-to-speech depend on browser/device support and may vary by language and network. The current menu, prices, nutrition and prep times are sample data. A real pilot requires stall partnerships, verified menus/inventory, nutrition review, persistent storage, privacy/security review and user testing. Adaption AI model fine-tuning is a future development stage, not a claimed completed feature.

## 7. Launch plan and impact measurement
Phase 1: conduct 10–15 user interviews with employees and food-court operators in Bengaluru; validate the top ordering constraints and language mix.
Phase 2: pilot with 3–5 stalls and a verified menu; measure time from first request to confirmed order, recommendation acceptance, constraint retention, clarification rate and user satisfaction.
Phase 3: improve speech performance in real food-court noise, integrate live availability and pickup operations, then expand to another tech park or airport food court.

Success measures: median time to shortlist; median time to confirmed order; percentage of recommendations meeting every stated constraint; percentage of corrections that preserve unrelated constraints; successful task completion; user-reported confidence and accessibility.

## 8. Prototype status and ask
AwaazEats 2.0 demonstrates the end-to-end interaction with a sample food-court menu and simulated checkout. We are seeking access to a Bengaluru food-court pilot, stall/menu partners and user testers to validate the experience with real operations. The next milestone is a small, measured pilot—not an unverified claim of production deployment.
