from __future__ import annotations

import os
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import qrcode
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR.parent / "data"
DATA_DIR.mkdir(exist_ok=True)

app = FastAPI(title="AwaazEats 2.0", version="1.0.0", description="Multilingual, voice-first food ordering prototype")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

MENU: list[dict[str, Any]] = [
    {"id":"M001","name":"Paneer Power Bowl","name_hi":"पनीर पावर बाउल","name_kn":"ಪನೀರ್ ಪವರ್ ಬೌಲ್","name_ta":"பனீர் பவர் பவுல்","stall":"Green Fork Kitchen","category":"Bowls","price":145,"protein":24,"calories":420,"prep_minutes":8,"diet":"vegetarian","spice":"mild","tags":["high protein","balanced","light"],"available":True,"description":"Grilled paneer, brown rice, crunchy vegetables and mint yogurt.","emoji":"🥗","color":"mint"},
    {"id":"M002","name":"Grilled Chicken Millet Bowl","name_hi":"ग्रिल्ड चिकन मिलेट बाउल","name_kn":"ಗ್ರಿಲ್ಡ್ ಚಿಕನ್ ಮಿಲ್ಲೆಟ್ ಬೌಲ್","name_ta":"கிரில்ட் சிக்கன் மில்லெட் பவுல்","stall":"Protein Lab","category":"Bowls","price":175,"protein":32,"calories":460,"prep_minutes":10,"diet":"non-vegetarian","spice":"mild","tags":["high protein","gluten aware"],"available":True,"description":"Lean grilled chicken, foxtail millet, greens and lemon dressing.","emoji":"🍗","color":"peach"},
    {"id":"M003","name":"Chana Chaat Cup","name_hi":"चना चाट कप","name_kn":"ಕಡಲೆ ಚಾಟ್ ಕಪ್","name_ta":"சுண்டல் சாட் கப்","stall":"Chaat Junction","category":"Snacks","price":75,"protein":11,"calories":230,"prep_minutes":4,"diet":"vegan","spice":"medium","tags":["plant protein","quick","vegan"],"available":True,"description":"Chickpeas, cucumber, tomato, herbs and tangy house masala.","emoji":"🥙","color":"lime"},
    {"id":"M004","name":"Egg Bhurji Wrap","name_hi":"अंडा भुर्जी रैप","name_kn":"ಮೊಟ್ಟೆ ಭುರ್ಜಿ ರ್ಯಾಪ್","name_ta":"முட்டை புர்ஜி ரேப்","stall":"Wrap Works","category":"Wraps","price":110,"protein":19,"calories":350,"prep_minutes":6,"diet":"egg","spice":"medium","tags":["high protein","quick"],"available":True,"description":"Soft scrambled eggs, onion, capsicum and whole-wheat wrap.","emoji":"🌯","color":"sun"},
    {"id":"M005","name":"Idli Sambar Express","name_hi":"इडली सांभर","name_kn":"ಇಡ್ಲಿ ಸಾಂಬಾರ್","name_ta":"இட்லி சாம்பார்","stall":"Udupi Express","category":"South Indian","price":65,"protein":7,"calories":260,"prep_minutes":3,"diet":"vegan","spice":"mild","tags":["light","quick","vegan"],"available":True,"description":"Four steamed idlis with sambar and coconut chutney.","emoji":"🥥","color":"cream"},
    {"id":"M006","name":"Tofu Sesame Stir Fry","name_hi":"टोफू तिल स्टिर फ्राय","name_kn":"ಟೋಫು ಎಳ್ಳು ಸ್ಟಿರ್ ಫ್ರೈ","name_ta":"டோஃபு எள் ஸ்டிர் ஃப்ரை","stall":"Wok This Way","category":"Asian","price":155,"protein":21,"calories":390,"prep_minutes":9,"diet":"vegan","spice":"mild","tags":["high protein","vegan"],"available":True,"description":"Tofu, seasonal vegetables and sesame-soy glaze over rice.","emoji":"🥡","color":"mint"},
    {"id":"M007","name":"Masala Dosa","name_hi":"मसाला डोसा","name_kn":"ಮಸಾಲೆ ದೋಸೆ","name_ta":"மசாலா தோசை","stall":"Udupi Express","category":"South Indian","price":90,"protein":6,"calories":330,"prep_minutes":7,"diet":"vegetarian","spice":"medium","tags":["classic"],"available":True,"description":"Crisp dosa filled with potato masala, served with chutneys.","emoji":"🥞","color":"sun"},
    {"id":"M008","name":"Rajma Rice Mini","name_hi":"राजमा राइस मिनी","name_kn":"ರಾಜ್ಮಾ ರೈಸ್ ಮಿನಿ","name_ta":"ராஜ்மா ரைஸ் மினி","stall":"Homeplate Meals","category":"Meals","price":105,"protein":13,"calories":410,"prep_minutes":5,"diet":"vegetarian","spice":"mild","tags":["comfort","balanced"],"available":True,"description":"Slow-cooked kidney beans, steamed rice and cucumber salad.","emoji":"🍚","color":"peach"},
    {"id":"M009","name":"Chicken Pepper Roll","name_hi":"चिकन पेपर रोल","name_kn":"ಚಿಕನ್ ಪೆಪ್ಪರ್ ರೋಲ್","name_ta":"சிக்கன் பெப்பர் ரோல்","stall":"Wrap Works","category":"Wraps","price":135,"protein":26,"calories":390,"prep_minutes":7,"diet":"non-vegetarian","spice":"hot","tags":["high protein"],"available":True,"description":"Pepper chicken, onion slaw and yogurt sauce in a soft roll.","emoji":"🌯","color":"peach"},
    {"id":"M010","name":"Fruit & Yogurt Cup","name_hi":"फल और दही कप","name_kn":"ಹಣ್ಣು ಮತ್ತು ಮೊಸರು ಕಪ್","name_ta":"பழம் தயிர் கப்","stall":"Fresh Theory","category":"Snacks","price":80,"protein":8,"calories":190,"prep_minutes":2,"diet":"vegetarian","spice":"none","tags":["light","quick"],"available":True,"description":"Seasonal fruit, thick yogurt, seeds and a little honey.","emoji":"🍓","color":"pink"},
    {"id":"M011","name":"Dal Khichdi Comfort Bowl","name_hi":"दाल खिचड़ी बाउल","name_kn":"ಬೇಳೆ ಖಿಚಡಿ ಬೌಲ್","name_ta":"பருப்பு கிச்சடி பவுல்","stall":"Homeplate Meals","category":"Meals","price":95,"protein":12,"calories":360,"prep_minutes":6,"diet":"vegetarian","spice":"mild","tags":["light","comfort"],"available":True,"description":"Moong dal and rice khichdi with a side of curd.","emoji":"🍲","color":"cream"},
    {"id":"M012","name":"Peanut Butter Banana Toast","name_hi":"पीनट बटर बनाना टोस्ट","name_kn":"ಪೀನಟ್ ಬಟರ್ ಬಾಳೆಹಣ್ಣು ಟೋಸ್ಟ್","name_ta":"வேர்க்கடலை வெண்ணெய் வாழைப்பழ டோஸ்ட்","stall":"Fresh Theory","category":"Breakfast","price":85,"protein":10,"calories":310,"prep_minutes":3,"diet":"vegetarian","spice":"none","tags":["quick","energy"],"available":True,"description":"Whole-grain toast, peanut butter, banana and chia.","emoji":"🍞","color":"sun"},
]

SESSIONS: dict[str, dict[str, Any]] = {}
ORDERS: dict[str, dict[str, Any]] = {}

class ChatRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=100)
    message: str = Field(min_length=1, max_length=1000)
    language: str = "en-IN"

class OrderRequest(BaseModel):
    item_id: str
    quantity: int = Field(default=1, ge=1, le=5)
    customer_name: str = Field(default="Guest", max_length=60)
    confirmed: bool = False


def fresh_state() -> dict[str, Any]:
    return {"budget": None, "max_time": None, "diet": None, "spice": None, "min_protein": None, "protein_source": None, "avoid": [], "last_recommendations": [], "last_item": None}


def detect_language(text: str, preferred: str) -> str:
    if preferred in {"hi-IN", "kn-IN", "ta-IN", "en-IN"}:
        return preferred
    return "en-IN"


def extract_constraints(message: str, state: dict[str, Any]) -> list[str]:
    m = message.lower()
    changes = []
    budget_match = re.search(r"(?:under|below|within|budget|₹|rs\.?|rupees?)\s*₹?\s*(\d{2,4})|₹\s*(\d{2,4})|(\d{2,4})\s*(?:rupees?|rs\.?|rupaye|रुपये|रुपए|ರೂಪಾಯಿ|ரூபாய்)", m)
    if budget_match:
        val = int(next(g for g in budget_match.groups() if g))
        state["budget"] = val
        changes.append(f"budget ₹{val}")
    time_match = re.search(r"(\d{1,2})\s*(?:min|mins|minutes|minute|मिनट|ನಿಮಿಷ|நிமிடம்)", m)
    if time_match:
        state["max_time"] = int(time_match.group(1))
        changes.append(f"time {state['max_time']} min")
    if any(x in m for x in ["vegetarian", "veg only", "veg food", "शाकाहारी", "ಸಸ್ಯಾಹಾರಿ", "சைவம்"]):
        state["diet"] = "vegetarian"; changes.append("vegetarian")
    elif any(x in m for x in ["vegan", "dairy free", "no dairy"]):
        state["diet"] = "vegan"; changes.append("vegan")
    elif any(x in m for x in ["chicken", "ಚಿಕನ್", "கோழி", "चिकन", "non veg", "non-veg", "meat", "egg"]):
        state["diet"] = "non-vegetarian"; changes.append("non-vegetarian")
        if any(x in m for x in ["chicken", "ಚಿಕನ್", "கோழி", "चिकन"]): state["protein_source"] = "chicken"
        elif "egg" in m: state["protein_source"] = "egg"
    if any(x in m for x in ["mild", "not spicy", "less spicy", "कम तीखा", "ಖಾರ ಕಡಿಮೆ", "காரம் குறைவு"]):
        state["spice"] = "mild"; changes.append("mild spice")
    elif any(x in m for x in ["spicy", "hot", "extra spicy"]):
        state["spice"] = "hot"; changes.append("spicy")
    protein_match = re.search(r"(\d{1,2})\s*(?:g|gram|grams)\s*(?:of\s*)?protein|(?:high protein|protein rich)", m)
    if protein_match:
        state["min_protein"] = int(protein_match.group(1)) if protein_match.group(1) else 18
        changes.append(f"at least {state['min_protein']}g protein")
    for ingredient in ["paneer", "peanut", "egg", "chicken", "onion", "mushroom"]:
        if re.search(rf"(?:no|without|avoid|exclude)\s+{ingredient}", m):
            if ingredient not in state["avoid"]: state["avoid"].append(ingredient)
            changes.append(f"no {ingredient}")
    if "clear" in m and ("filter" in m or "preference" in m or "constraint" in m):
        state.update(fresh_state()); changes.append("cleared preferences")
    return changes


def score_items(state: dict[str, Any]) -> list[dict[str, Any]]:
    items = []
    for item in MENU:
        if not item["available"]: continue
        if state["budget"] is not None and item["price"] > state["budget"]: continue
        if state["max_time"] is not None and item["prep_minutes"] > state["max_time"]: continue
        if state["diet"] == "vegetarian" and item["diet"] not in ["vegetarian", "vegan"]: continue
        if state["diet"] == "vegan" and item["diet"] != "vegan": continue
        if state["diet"] == "non-vegetarian" and item["diet"] not in ["non-vegetarian", "egg"]: continue
        if state.get("protein_source") == "chicken" and "chicken" not in item["name"].lower(): continue
        if state.get("protein_source") == "egg" and "egg" not in item["name"].lower(): continue
        if state["spice"] == "mild" and item["spice"] not in ["mild", "none"]: continue
        if state["spice"] == "hot" and item["spice"] not in ["hot", "medium"]: continue
        if state["min_protein"] is not None and item["protein"] < state["min_protein"]: continue
        if any(a in item["name"].lower() for a in state["avoid"]): continue
        score = item["protein"] * 1.6 - item["price"] * .025 - item["prep_minutes"] * 1.1
        if "light" in item["tags"]: score += 3
        items.append((score, item))
    return [x[1] for x in sorted(items, key=lambda x: x[0], reverse=True)[:3]]


def format_reply(items: list[dict[str, Any]], state: dict[str, Any], changes: list[str], message: str, language: str = "en-IN") -> dict[str, Any]:
    m = message.lower()
    if re.search(r"\b(pay|payment|checkout|order it|place order|book it)\b", m):
        payment_text = {
            "hi-IN": "मैं आपका ऑर्डर तैयार कर सकता हूँ, लेकिन केवल चैट संदेश से भुगतान या ऑर्डर पूरा नहीं होगा। आइटम चुनें, कुल कीमत देखें और डेमो ऑर्डर की पुष्टि करें। कोई वास्तविक भुगतान नहीं होगा।",
            "kn-IN": "ನಿಮ್ಮ ಆರ್ಡರ್ ಸಿದ್ಧಪಡಿಸಬಹುದು, ಆದರೆ ಚಾಟ್ ಸಂದೇಶದಿಂದ ಮಾತ್ರ ಪಾವತಿ ಅಥವಾ ಆರ್ಡರ್ ಪೂರ್ಣಗೊಳ್ಳುವುದಿಲ್ಲ. ಆಹಾರವನ್ನು ಆಯ್ಕೆಮಾಡಿ, ಒಟ್ಟು ಬೆಲೆಯನ್ನು ಪರಿಶೀಲಿಸಿ ಮತ್ತು ಡೆಮೊ ಆರ್ಡರ್ ದೃಢೀಕರಿಸಿ. ನಿಜವಾದ ಪಾವತಿ ನಡೆಯುವುದಿಲ್ಲ.",
            "ta-IN": "உங்கள் ஆர்டரைத் தயாரிக்கலாம்; ஆனால் ஒரு அரட்டைச் செய்தியால் மட்டும் பணம் செலுத்தப்படாது அல்லது ஆர்டர் உறுதியாகாது. உணவைத் தேர்ந்தெடுத்து மொத்த விலையைப் பார்த்து டெமோ ஆர்டரை உறுதிப்படுத்துங்கள். உண்மையான பணம் வசூலிக்கப்படாது.",
        }
        text = payment_text.get(language, "I can prepare your order, but I won't charge or place anything from a chat message. Choose an item, review the exact total, and press Confirm order to create a simulated order. No real payment will happen.")
        return {"text":text, "items":items, "state":state, "needs_clarification":False}
    if not items:
        missing = []
        if state["budget"] is not None: missing.append("a higher budget")
        if state["max_time"] is not None: missing.append("a little more preparation time")
        if state["min_protein"] is not None: missing.append("a lower protein target")
        no_match = {
            "hi-IN": "आपकी सभी शर्तों से मेल खाने वाला उपलब्ध भोजन नहीं मिला। क्या आप बजट, समय या प्रोटीन की शर्त में थोड़ी छूट दे सकते हैं? मैं आपकी पसंद को चुपचाप नज़रअंदाज़ नहीं करूँगा।",
            "kn-IN": "ನಿಮ್ಮ ಎಲ್ಲಾ ಆಯ್ಕೆಗಳಿಗೆ ಹೊಂದುವ ಲಭ್ಯವಿರುವ ಆಹಾರ ಸಿಗಲಿಲ್ಲ. ಬಜೆಟ್, ಸಮಯ ಅಥವಾ ಪ್ರೋಟೀನ್ ಗುರಿಯಲ್ಲಿ ಸ್ವಲ್ಪ ಬದಲಾವಣೆ ಮಾಡಬಹುದೇ? ನಿಮ್ಮ ಆಯ್ಕೆಯನ್ನು ಮೌನವಾಗಿ ನಿರ್ಲಕ್ಷಿಸುವುದಿಲ್ಲ.",
            "ta-IN": "உங்கள் எல்லா நிபந்தனைகளுக்கும் பொருந்தும் உணவு கிடைக்கவில்லை. பட்ஜெட், நேரம் அல்லது புரத இலக்கில் சிறிய தளர்வு செய்யலாமா? உங்கள் விருப்பத்தை அமைதியாகப் புறக்கணிக்க மாட்டேன்.",
        }
        text = no_match.get(language, "I couldn't find an available menu item that matches every constraint" + (". Could you allow " + " or ".join(missing) + "?" if missing else ". Could you relax one preference?") + " I won't silently ignore your requirements.")
        return {"text":text, "items":[], "state":state, "needs_clarification":True}
    if any(k in m for k in ["what do you mean", "which one", "that one", "order"]):
        pass
    constraints = []
    if state["budget"]: constraints.append(f"under ₹{state['budget']}")
    if state["max_time"]: constraints.append(f"ready in {state['max_time']} min")
    if state["diet"]: constraints.append(state["diet"])
    if state["min_protein"]: constraints.append(f"at least {state['min_protein']}g protein")
    lead = "I updated your preferences" if changes else "Here are the best matches"
    localized_leads = {
        "hi-IN": ("मैंने आपकी पसंद अपडेट की है" if changes else "ये आपके लिए सबसे अच्छे विकल्प हैं"),
        "kn-IN": ("ನಿಮ್ಮ ಆಯ್ಕೆಗಳನ್ನು ನವೀಕರಿಸಿದ್ದೇನೆ" if changes else "ನಿಮಗಾಗಿ ಉತ್ತಮ ಆಯ್ಕೆಗಳು ಇವು"),
        "ta-IN": ("உங்கள் விருப்பங்களைப் புதுப்பித்துள்ளேன்" if changes else "உங்களுக்கான சிறந்த தேர்வுகள் இவை"),
    }
    lead = localized_leads.get(language, lead)
    if constraints: lead += " (" + ", ".join(constraints) + ")"
    lead += "."
    top = items[0]
    localized_detail = {
        "hi-IN": f" मेरी पहली पसंद {top['name']} है, {top['stall']} से: ₹{top['price']}, {top['protein']} ग्राम प्रोटीन, लगभग {top['prep_minutes']} मिनट। आप पसंद बदल सकते हैं या आइटम चुन सकते हैं।",
        "kn-IN": f" ನನ್ನ ಮೊದಲ ಆಯ್ಕೆ {top['name']}, {top['stall']} ನಿಂದ: ₹{top['price']}, {top['protein']} ಗ್ರಾಂ ಪ್ರೋಟೀನ್, ಸುಮಾರು {top['prep_minutes']} ನಿಮಿಷ. ನೀವು ಆಯ್ಕೆಯನ್ನು ಬದಲಾಯಿಸಬಹುದು ಅಥವಾ ಆಹಾರವನ್ನು ಆಯ್ಕೆಮಾಡಬಹುದು.",
        "ta-IN": f" எனது முதல் பரிந்துரை {top['name']}, {top['stall']} வழங்குவது: ₹{top['price']}, {top['protein']} கிராம் புரதம், சுமார் {top['prep_minutes']} நிமிடங்கள். விருப்பத்தை மாற்றலாம் அல்லது உணவைத் தேர்ந்தெடுக்கலாம்.",
    }
    detail = f" My top pick is {top['name']} at {top['stall']}: ₹{top['price']}, {top['protein']}g protein, about {top['prep_minutes']} minutes. You can change any preference, or select an item to review it."
    return {"text":lead + localized_detail.get(language, detail), "items":items, "state":state, "needs_clarification":False}

@app.get("/")
def home():
    return FileResponse(BASE_DIR / "static" / "index.html")

@app.get("/api/health")
def health():
    return {"status":"ok", "app":"AwaazEats 2.0", "mode":"demo", "api_keys_required":False}

@app.get("/api/menu")
def get_menu():
    return {"items":MENU, "stalls":sorted({x["stall"] for x in MENU})}

@app.post("/api/chat")
def chat(req: ChatRequest):
    state = SESSIONS.setdefault(req.session_id, fresh_state())
    changes = extract_constraints(req.message, state)
    items = score_items(state)
    state["last_recommendations"] = [x["id"] for x in items]
    localized_items = []
    suffix = {"hi-IN":"hi", "kn-IN":"kn", "ta-IN":"ta"}.get(req.language)
    for item in items:
        entry = dict(item)
        if suffix: entry["localized_name"] = item.get(f"name_{suffix}", item["name"])
        localized_items.append(entry)
    result = format_reply(localized_items, state, changes, req.message, req.language)
    result["session_id"] = req.session_id
    result["changes"] = changes
    return result

@app.post("/api/reset")
def reset(req: ChatRequest):
    SESSIONS[req.session_id] = fresh_state()
    return {"ok":True, "state":SESSIONS[req.session_id]}

@app.post("/api/orders")
def create_order(req: OrderRequest):
    if not req.confirmed:
        raise HTTPException(status_code=400, detail="Explicit confirmation is required before simulated checkout.")
    item = next((x for x in MENU if x["id"] == req.item_id and x["available"]), None)
    if not item:
        raise HTTPException(status_code=404, detail="This menu item is unavailable.")
    order_id = "AW" + uuid.uuid4().hex[:7].upper()
    token = str(1000 + (uuid.uuid4().int % 8999))
    order = {"order_id":order_id,"token":token,"item":item,"quantity":req.quantity,"total":item["price"]*req.quantity,"customer_name":req.customer_name.strip() or "Guest","status":"PAID — DEMO ONLY","created_at":datetime.now(timezone.utc).isoformat(),"payment_note":"Simulated payment only. No real money was collected."}
    qr_path = DATA_DIR / f"{order_id}.png"
    qr = qrcode.QRCode(box_size=8, border=2); qr.add_data(f"AwaazEats pickup|{order_id}|{token}|{item['id']}"); qr.make(fit=True)
    qr.make_image(fill_color="#17211d", back_color="white").save(qr_path)
    order["qr_url"] = f"/api/orders/{order_id}/qr"
    ORDERS[order_id] = order
    return order

@app.get("/api/orders/{order_id}/qr")
def order_qr(order_id: str):
    path = DATA_DIR / f"{order_id}.png"
    if not path.exists(): raise HTTPException(status_code=404, detail="QR code not found")
    return FileResponse(path, media_type="image/png", filename=f"{order_id}-pickup.png")

@app.get("/api/orders/{order_id}")
def get_order(order_id: str):
    if order_id not in ORDERS: raise HTTPException(status_code=404, detail="Order not found")
    return ORDERS[order_id]
