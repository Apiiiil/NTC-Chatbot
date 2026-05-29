import psycopg2
import ollama

CONN = dict(dbname="rag_db", user="postgres", password="1234",
            host="localhost", port="5432")

def to_vec(vec: list) -> str:
    return "[" + ",".join(map(str, vec)) + "]"

def embed(text: str) -> str:
    return to_vec(ollama.embeddings(model="nomic-embed-text", prompt=text)["embedding"])

def chunk_text(text, chunk_size=100, overlap=20):
    words = text.split()
    chunks, i = [], 0
    while i < len(words):
        chunks.append(" ".join(words[i:i + chunk_size]))
        i += chunk_size - overlap
    return chunks


FIXES = [
    
    (
        "VoWiFi (Voice over Wi-Fi) is a modern communication technology",
        "What is VoWiFi? How do I activate VoWiFi on Nepal Telecom? What is WiFi calling?"
    ),
    
    (
        "Chairman Mrs. Laxmi Kumari Basnet Secretary Ministry of Communication",
        "Who is the chairman of Nepal Telecom? Who are the board of directors of Nepal Telecom?"
    ),
  
    (
        "eSIM launched 2022",
        "When did Nepal Telecom launch eSIM? What year was NTC eSIM launched?"
    ),
    
    (
        "SIM Subscription Process | SIM Activation Process | Nepal Telecom App",
        "How do I recharge my NTC number? What are the methods to recharge Nepal Telecom?"
    ),
   
    (
        "4G मोवाईल सेट सम्बन्धमा",
        "What are the 4G related frequently asked questions for Nepal Telecom?"
    ),
]

NEW_ROWS = [
    {
        "url": "https://esim.ntc.net.np",
        "page_title": "eSIM - Nepal Telecom",
        "section": "eSIM",
        "content_type": "faq",
        "question": "What is eSIM? How do I get Nepal Telecom eSIM? How to activate NTC eSIM?",
        "answer": (
            "eSIM (Embedded SIM) is a digital SIM built into your phone — no physical SIM card needed. "
            "Nepal Telecom launched eSIM in 2022. "
            "How to get NTC eSIM: "
            "Step 1 — Visit esim.ntc.net.np and log in with your NTC self-care account. "
            "Step 2 — Select your mobile number and request eSIM activation. "
            "Step 3 — A QR code is generated. Scan it on your phone: "
            "on iPhone go to Settings > Cellular > Add eSIM; "
            "on Android go to Settings > Mobile Network > Add eSIM. "
            "Step 4 — Alternatively, visit any NTC office in person with your citizenship ID "
            "and they will activate eSIM for you. "
            "Compatible devices: iPhone XS and later, iPhone SE 2nd generation and later, "
            "Google Pixel 3 and later, Samsung Galaxy S20 and later, and other eSIM-capable handsets. "
            "Benefits: no physical SIM to lose, dual SIM support (two numbers on one phone), "
            "your existing NTC Namaste number stays the same."
        ),
    },
    {
        "url": "https://www.ntc.net.np/services/4g-lte-network",
        "page_title": "4G LTE - Nepal Telecom",
        "section": "4G LTE",
        "content_type": "faq",
        "question": "Does Nepal Telecom provide 4G services? How to activate 4G on NTC? What is NTC 4G LTE?",
        "answer": (
            "Yes, Nepal Telecom provides 4G LTE services across Nepal. "
            "NTC launched 4G in 2017 and has expanded to most urban areas and many rural districts. "
            "To use NTC 4G: "
            "1) Get a 4G-capable SIM — upgrade your existing SIM free at any NTC office. "
            "2) Use a 4G-compatible smartphone. "
            "3) Be in a 4G coverage area. "
            "APN settings for data: APN = internet. "
            "APN settings for MMS: APN = ntcmms. "
            "Subscribe to 4G data packs by dialling *1415#, using the NT App, or visiting ntc.net.np. "
            "NTC 4G also supports VoLTE (HD voice calls over 4G network). "
            "4G bands used: Band 3 (1800 MHz), Band 8 (900 MHz), Band 40 (2300 MHz)."
        ),
    },
    {
        "url": "https://www.ntc.net.np/recharge",
        "page_title": "Recharge - Nepal Telecom",
        "section": "Recharge",
        "content_type": "faq",
        "question": "How do I recharge my NTC number? What are all ways to top up Nepal Telecom balance?",
        "answer": (
            "Ways to recharge your Nepal Telecom number: "
            "1) Online at ntc.net.np/recharge — enter number, pay by card or mobile banking. "
            "2) NT App — open the app, tap Recharge, enter amount and pay. "
            "3) Scratch card — buy from any NTC dealer, dial *400*PIN# and press Call. "
            "4) MPoS Pinless Top-Up — visit an NTC-authorised agent with your number and cash. "
            "5) SMS — send recharge PIN to 1415. "
            "6) E-wallets — eSewa, Khalti, IME Pay, ConnectIPS and major bank apps all support NTC recharge. "
            "Works for: GSM Namaste prepaid, CDMA Skyphone, PSTN landline, and FTTH internet."
        ),
    },
    {
        "url": "https://www.ntc.net.np/faq",
        "page_title": "FAQ - Nepal Telecom",
        "section": "Balance Check",
        "content_type": "faq",
        "question": "How do I check my NTC balance? How to check Nepal Telecom prepaid balance?",
        "answer": (
            "How to check your Nepal Telecom balance: "
            "GSM Namaste prepaid: dial *400# and press Call — balance shows on screen. "
            "You can also check via NT App under Balance Inquiry. "
            "CDMA Skyphone: dial *1# and press Call. "
            "PSTN landline: call customer care 1498. "
            "FTTH internet usage: log in to ntc.net.np self-care portal or call 1498."
        ),
    },
    {
        "url": "https://www.ntc.net.np/about-us/contact",
        "page_title": "Contact - Nepal Telecom",
        "section": "Customer Care",
        "content_type": "faq",
        "question": "What is the customer care number of Nepal Telecom? How to contact NTC support?",
        "answer": (
            "Nepal Telecom customer care number: 1498 (toll-free, 24 hours, 7 days). "
            "Covers all services: GSM mobile, CDMA, PSTN landline, FTTH internet, and VAS. "
            "Email: info@ntc.net.np. "
            "Website: www.ntc.net.np. "
            "Walk-in service centres are available across all major cities and district offices. "
            "Head office: Bhadrakali, Kathmandu, Nepal."
        ),
    },
    {
        "url": "https://www.ntc.net.np/tariff/ftth-tariff",
        "page_title": "FTTH Tariff - Nepal Telecom",
        "section": "FTTH Packages",
        "content_type": "table",
        "question": "What are the FTTH internet packages of Nepal Telecom? What is the price of NTC fibre broadband?",
        "answer": (
            "Nepal Telecom FTTH individual packages (monthly, approximate — verify at ntc.net.np): "
            "25 Mbps with 60 GB FUP — Rs. 1,000 per month. "
            "40 Mbps with 100 GB FUP — Rs. 1,300 per month. "
            "60 Mbps with 150 GB FUP — Rs. 1,600 per month. "
            "100 Mbps with 200 GB FUP — Rs. 2,000 per month. "
            "200 Mbps with 300 GB FUP — Rs. 3,000 per month. "
            "After the FUP limit, speed reduces to 2–5 Mbps. "
            "Ultra-fast xGPON packages up to 1 Gbps are also available. "
            "Combo packages bundle NTTV television channels and a VoIP telephone line. "
            "Yearly packages offer discounted rates."
        ),
    },
    {
        "url": "https://www.ntc.net.np/services/international-roaming",
        "page_title": "International Roaming - Nepal Telecom",
        "section": "International Roaming",
        "content_type": "faq",
        "question": "How do I activate international roaming on Nepal Telecom? Does NTC support roaming abroad?",
        "answer": (
            "Yes, Nepal Telecom provides international roaming on Namaste GSM (prepaid and postpaid). "
            "To activate prepaid roaming: visit any NTC office, fill the roaming activation form, "
            "and deposit a security amount. "
            "To activate postpaid roaming: call 1498 or visit any NTC office. "
            "Roaming is supported in 100+ countries through NTC partner networks. "
            "Voice, SMS, and data roaming charges vary by country. "
            "For cheaper international calls from Nepal: dial 1424, 1425, or 1445 before the number."
        ),
    },
    {
        "url": "https://www.ntc.net.np/user/register",
        "page_title": "Self Care - Nepal Telecom",
        "section": "Self Care",
        "content_type": "faq",
        "question": "How do I register for Nepal Telecom self-care account? How to create NTC online account?",
        "answer": (
            "To register for Nepal Telecom self-care: "
            "1) Visit ntc.net.np/user/register. "
            "2) Enter your NTC mobile number. "
            "3) Verify with the OTP sent to your number via SMS. "
            "4) Set your password and complete registration. "
            "Self-care features: view balance and usage, subscribe data and VAS packs, "
            "pay bills online, manage eSIM, recharge your number, and update personal details."
        ),
    },
]


def main():
    print("Connecting to database...")
    conn = psycopg2.connect(**CONN)
    cur = conn.cursor()

    
    print("\n── Part 1: Fixing bad questions on existing rows ──")
    for answer_fragment, new_question in FIXES:
        
        cur.execute(
            "SELECT id, question, answer, chunk FROM doc_chunks WHERE answer ILIKE %s",
            (f"%{answer_fragment}%",)
        )
        rows = cur.fetchall()
        if not rows:
            print(f"  ⚠️  Not found in doc_chunks: {answer_fragment[:60]}...")
            continue

        for row_id, old_q, answer, chunk in rows:
            
            new_chunk = f"Question: {new_question}\nAnswer: {answer}"
            new_emb = embed(new_chunk[:500])  # embed first 500 chars

            cur.execute("""
                UPDATE doc_chunks
                SET question = %s, chunk = %s, embedding = %s
                WHERE id = %s
            """, (new_question, new_chunk[:1000], new_emb, row_id))

        
        cur.execute(
            "UPDATE documents SET question = %s WHERE answer ILIKE %s",
            (new_question, f"%{answer_fragment}%")
        )
        conn.commit()
        print(f"  ✅ Fixed {len(rows)} chunk(s): {new_question[:70]}...")

    
    print("\n── Part 2: Inserting missing rows ──")
    cur.execute("SELECT question FROM documents")
    existing_questions = {r[0] for r in cur.fetchall()}

    for row in NEW_ROWS:
        q = row["question"]

        
        if q in existing_questions:
            print(f"  ⏭️  Already exists: {q[:60]}...")
            continue

        # Insert into documents
        cur.execute("""
            INSERT INTO documents
                (url, page_title, section, content_type, question, answer, raw_text, links_on_page)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            row["url"], row["page_title"], row["section"], row["content_type"],
            q, row["answer"], "", row.get("url", ""),
        ))

        # Chunk and embed
        full_text = f"Question: {q}\nAnswer: {row['answer']}"
        for chunk in chunk_text(full_text):
            cur.execute("""
                INSERT INTO doc_chunks (question, answer, chunk, embedding)
                VALUES (%s, %s, %s, %s)
            """, (q, row["answer"], chunk, embed(chunk)))

        conn.commit()
        print(f"  ✅ Inserted: {q[:70]}...")

    
    print("\n── Part 3: Verification ──")
    for kw in ["eSIM", "VoWiFi", "chairman", "recharge", "4G LTE"]:
        cur.execute(
            "SELECT COUNT(*) FROM doc_chunks WHERE answer ILIKE %s OR question ILIKE %s",
            (f"%{kw}%", f"%{kw}%")
        )
        count = cur.fetchone()[0]
        status = "✅" if count > 0 else "❌ STILL MISSING"
        print(f"  {status}  '{kw}': {count} chunks")

    cur.close()
    conn.close()
    print("\n✅ Done! Restart Streamlit: streamlit run app.py")


if __name__ == "__main__":
    main()
