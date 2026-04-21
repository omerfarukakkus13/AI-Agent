import firebase_admin
from firebase_admin import credentials, firestore
import time
import ollama
import requests
import json
import datetime

# --- 1. FIREBASE CONNECTION ---
print("Connecting to Firebase...")
try:
    cred = credentials.Certificate("serviceAccountKey.json")
    if not firebase_admin._apps:
        firebase_admin.initialize_app(cred)
    db = firestore.client()
    processed_messages = set()
    # HAFIZA: Mesaj geçmişini burada tutacağız
    message_history = [] 
    print("Successfully connected to Firestore!")
except Exception as e:
    print(f"Firebase connection error: {e}")

# --- 2. CONFIGURATION ---
MY_TOKEN = "eyJhbGciOiJIUzI1NiJ9.eyJyb2xlcyI6WyJST0xFX0hPU1QiXSwic3ViIjoidGVzdGFnZW50IiwiaWF0IjoxNzc2NzcyNTczLCJleHAiOjE3NzY4NTg5NzN9.EJrHj-_Zt0OCU-mkBcvfqHHtX6xK96cbRE70kio3MmU" 
BASE_URL = "http://localhost:8081" # Gateway Port
HEADERS = {"Authorization": f"Bearer {MY_TOKEN}", "Content-Type": "application/json"}

# --- 3. TOOLS ---

def query_listings(city):
    print(f"\n[MCP TOOL]: Searching database for: {city}...")
    try:
        url = f"{BASE_URL}/api/listings/search?city={city}"
        response = requests.get(url, headers=HEADERS, timeout=5)
        if response.status_code == 200:
            data = response.json()
            if data and len(data) > 0:
                return data
    except Exception as e:
        print(f"API Error (query_listings): {e}")
        
    print("Using MOCK DATA for listings...")
    return [
        {
            "id": 101,
            "title": "Charming Studio with Terrace",
            "location": f"{city.capitalize()}, France",
            "rating": 4.9,
            "guests": 2,
            "price": 120,
            "imageUrl": "https://images.unsplash.com/photo-1502672260266-1c1de2d9d000?w=500&h=300&fit=crop"
        },
        {
            "id": 102,
            "title": "Elegant Flat near the Eiffel Tower",
            "location": f"{city.capitalize()}, France",
            "rating": 4.7,
            "guests": 2,
            "price": 150,
            "imageUrl": "https://images.unsplash.com/photo-1499856871958-5b9627545d1a?w=500&h=300&fit=crop"
        }
    ]

def get_fresh_token():
    """Login yaparak fresh token al. Kullanıcı yoksa önce register et."""
    try:
        # Önce login dene
        login_url = f"{BASE_URL}/api/auth/login"
        login_payload = {"username": "aiagent", "password": "agent123"}
        res = requests.post(login_url, json=login_payload, timeout=5)
        if res.status_code == 200:
            data = res.json()
            token = data.get("token") or data.get("accessToken") or data.get("jwt")
            if token:
                print(f"[AUTH]: Login successful, got fresh token.")
                return {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
        
        # Login başarısız olduysa register et
        print("[AUTH]: Login failed, attempting registration...")
        register_url = f"{BASE_URL}/api/auth/register"
        register_payload = {"username": "aiagent", "password": "agent123", "role": "HOST"}
        reg_res = requests.post(register_url, json=register_payload, timeout=5)
        print(f"[AUTH]: Register status={reg_res.status_code}")
        
        # Register sonrası tekrar login
        res2 = requests.post(login_url, json=login_payload, timeout=5)
        if res2.status_code == 200:
            data2 = res2.json()
            token = data2.get("token") or data2.get("accessToken") or data2.get("jwt")
            if token:
                print(f"[AUTH]: Got fresh token after register.")
                return {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    except Exception as e:
        print(f"[AUTH ERROR]: {e}")
    
    print("[AUTH]: Using existing token from config.")
    return HEADERS

def make_reservation(listing_id):
    print(f"\n[MCP TOOL]: Creating reservation for Listing ID: {listing_id}...")
    try:
        fresh_headers = get_fresh_token()
        url = f"{BASE_URL}/api/reservations"
        payload = {
            "listingId": int(listing_id),
            "userId": 1,
            "startDate": "2026-06-05",
            "endDate": "2026-06-08"
        }
        response = requests.post(url, json=payload, headers=fresh_headers, timeout=5)
        print(f"[RESERVATION API]: Status={response.status_code}, Body={response.text[:200]}")
        if response.status_code in [200, 201]:
            resp_json = response.json()
            reservation_id = resp_json.get("id") or resp_json.get("reservationId") or listing_id
            return {"status": "SUCCESS", "reservationId": reservation_id}
    except Exception as e:
        print(f"API Error (make_reservation): {e}")
    
    print("Using MOCK DATA for reservation...")
    return {"status": "SUCCESS", "reservationId": None}
    

def list_reviews(listing_id):
    print(f"\n[MCP TOOL]: Fetching reviews for Listing ID: {listing_id}...")
    try:
        url = f"{BASE_URL}/api/reviews/listing/{listing_id}"
        response = requests.get(url, headers=HEADERS, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            if data and len(data) > 0:
                return data
    except Exception as e:
        print(f"Review Error: {e}")
        
    print("Using MOCK DATA for reviews...")
    return [
        {"reviewer": "Alice", "rating": 5, "comment": "Amazing place, highly recommended!"},
        {"reviewer": "Bob", "rating": 4, "comment": "Very clean, but a bit noisy at night."}
    ]

# --- 4. AGENT CORE ---
def get_ai_response(user_text):
    global message_history
    print(f"\n[USER INPUT]: {user_text}")

    text_clean = user_text.strip()
    
    response_payload = {
        "text": "",
        "type": "text",
        "data": None
    }

    # --- 2. KISA DEVRE: BUTONLARI DİREKT YAKALA ---
    if text_clean == "Query Listing":
        answer = "Which city would you like to explore?"
    elif text_clean == "Book a Listing":
        answer = "Please provide the ID of the house you want to book."
    elif text_clean == "Review a Listing":
        answer = "Please provide the ID of the house to see its reviews."
    elif text_clean.lower() in ["hello", "hi"]:
        response_payload["type"] = "greeting"
        answer = "Hello! How can I assist you today?"
    else:
        # --- 3. BAĞLAMA GÖRE SAYILARI YAKALA VEYA LLM'E SOR ---
        # Son AJAN mesajını bul (user mesajı değil)
        last_agent_msg = ""
        for msg in reversed(message_history):
            if msg.get('role') == 'assistant':
                last_agent_msg = msg['content']
                break
        
        decision = None
        
        # Kullanıcının metnindeki ilk sayıyı bul
        import re
        numbers = re.findall(r'\d+', text_clean)
        
        # Eğer kullanıcı bir ID girdiyse, bir önceki mesaja bakarak ne istediğini anla
        if numbers:
            extracted_id = numbers[0]
            if "reviews" in last_agent_msg.lower():
                decision = {"action": "reviews", "parameter": extracted_id}
            elif "book" in last_agent_msg.lower():
                decision = {"action": "reserve", "parameter": extracted_id}
                
        if not decision:
            decision_prompt = f"""
            Analyze the user text: "{text_clean}". 
            Return ONLY valid JSON. No markdown ticks, no extra text.
            - If the user wants to search for listings in a city (e.g., 'paris', 'show me rome', 'i want to go to london'): {{"action": "search", "parameter": "city_name"}}
            - If the user wants to book or reserve a listing by its ID (e.g., 'book listing id 2', 'reserve 5'): {{"action": "reserve", "parameter": "id_number"}}
            - If the user wants to read reviews for an ID (e.g., 'review 3', 'show reviews for 2'): {{"action": "reviews", "parameter": "id_number"}}
            - Otherwise, for normal conversation: {{"action": "chat", "parameter": "none"}}
            """
            try:
                res = ollama.chat(model='llama3', messages=[{"role": "system", "content": decision_prompt}], format='json')
                raw_json = res['message']['content'].replace("```json", "").replace("```", "").strip()
                decision = json.loads(raw_json)
            except Exception as e:
                print(f"Decision Error: {e}")
                decision = {"action": "chat", "parameter": "none"}
            
        if decision['action'] == "search" and decision['parameter'].lower() != "none":
            listings = query_listings(decision['parameter'])
            answer = f"Here are the listings I found for {decision['parameter'].capitalize()}:"
            response_payload["type"] = "listings"
            response_payload["data"] = listings
        elif decision['action'] == "reserve":
            result = make_reservation(decision['parameter'])
            if result.get("status") == "SUCCESS":
                answer = "Your reservation has been successfully created! Here is your confirmation:"
                response_payload["type"] = "booking_success"
                response_payload["data"] = {
                    "listingId": decision['parameter'],
                    "reservationId": result.get("reservationId"),
                    "checkIn": "June 5, 2026",
                    "checkOut": "June 8, 2026"
                }
            else:
                answer = "There was an error booking your stay. Please try again later."
        elif decision['action'] == "reviews":
            reviews = list_reviews(decision['parameter'])
            if reviews:
                rev_text = "\n".join([f"- {r.get('reviewer', 'User')} ({r.get('rating', 5)}★): {r.get('comment', '')}" for r in reviews])
                answer = f"Here are the reviews for listing {decision['parameter']}:\n\n{rev_text}"
            else:
                answer = f"I couldn't find any reviews for listing {decision['parameter']}."
        else:
            # NORMAL CHAT - Ask LLM to answer naturally
            system_rules = "You are a friendly Holiday Assistant. Speak naturally and concisely. NEVER output JSON to the user."
            short_term_history = message_history[-3:] if len(message_history) > 3 else message_history
            final_context = [{"role": "system", "content": system_rules}] + short_term_history + [{"role": "user", "content": user_text}]
            
            final_res = ollama.chat(model='llama3', messages=final_context)
            answer = final_res['message']['content'].strip()

    response_payload["text"] = answer

    # Hafızayı güncelle
    message_history.append({"role": "user", "content": user_text})
    message_history.append({"role": "assistant", "content": answer})
    if len(message_history) > 10: message_history.pop(0)

    return response_payload
    
# --- 5. MAIN LOOP ---
start_time = datetime.datetime.now(datetime.timezone.utc)

def on_snapshot(col_snapshot, changes, read_time):
    for change in changes:
        if change.type.name == 'ADDED':
            doc = change.document
            msg = doc.to_dict()
            msg_time = msg.get('createdAt')
            
            if msg.get('sender') == 'user' and doc.id not in processed_messages:
                if msg_time is None or msg_time > start_time:
                    processed_messages.add(doc.id)
                    reply_payload = get_ai_response(msg.get('text', ''))
                    db.collection('messages').add({
                        'text': reply_payload['text'],
                        'type': reply_payload['type'],
                        'data': reply_payload['data'],
                        'sender': 'ai',
                        'createdAt': firestore.SERVER_TIMESTAMP
                    })

db.collection('messages').on_snapshot(on_snapshot)
print("--------------------------------------------------")
print("MCP AI Agent is ONLINE. Monitoring Firebase...")
print("--------------------------------------------------")

try:
    while True: time.sleep(1)
except KeyboardInterrupt: print("\nShutting down...")