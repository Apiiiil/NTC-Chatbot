

import psycopg2
import ollama

CONN_PARAMS = dict(
    dbname="rag_db",
    user="postgres",
    password="1234",
    host="localhost",
    port="5432",
)

def chunk_text(text, chunk_size=100, overlap=20):
    words = text.split()
    chunks, i = [], 0
    while i < len(words):
        chunks.append(" ".join(words[i:i + chunk_size]))
        i += chunk_size - overlap
    return chunks

def embed(text: str):
    return ollama.embeddings(model="nomic-embed-text", prompt=text)["embedding"]

def to_pg_vector(vec: list) -> str:
    # ✅ pgvector needs "[n1,n2,...]" not a Python list
    return "[" + ",".join(map(str, vec)) + "]"


NEW_ROWS = [
    {
        "url": "https://esim.ntc.net.np",
        "page_title": "eSIM - Nepal Telecom",
        "section": "eSIM",
        "content_type": "faq",
        "question": "What is eSIM? How do I get Nepal Telecom eSIM? What devices support NTC eSIM?",
        "answer": (
            "eSIM (Embedded SIM) is a digital SIM built into your phone — no physical SIM card needed. "
            "Nepal Telecom launched eSIM in 2022. "
            "How to get NTC eSIM: "
            "1) Visit esim.ntc.net.np and log in with your NTC self-care account. "
            "2) Select your mobile number and request eSIM activation. "
            "3) A QR code is generated — scan it on your phone under Settings > Mobile Data > Add eSIM. "
            "4) Alternatively, visit any NTC office and request eSIM activation in person with your citizenship ID. "
            "Compatible devices: iPhone XS and later, iPhone SE 2nd generation and later, "
            "Google Pixel 3 and later, Samsung Galaxy S20 and later, and other eSIM-capable handsets. "
            "Benefits: no physical SIM to lose, enables dual SIM (two numbers on one phone), "
            "easy switching. Your existing NTC Namaste number stays the same — no number change needed."
        ),
        "raw_text": "",
        "links_on_page": "https://esim.ntc.net.np",
    },
    {
        "url": "https://www.ntc.net.np/services/4g-lte-network",
        "page_title": "4G LTE - Nepal Telecom",
        "section": "4G LTE Services",
        "content_type": "faq",
        "question": "Does Nepal Telecom provide 4G services? How do I activate 4G on NTC? What is NTC 4G LTE?",
        "answer": (
            "Yes, Nepal Telecom provides 4G LTE services. NTC launched 4G in 2017 and has since "
            "expanded coverage to most urban areas and many rural districts across Nepal. "
            "To use NTC 4G: "
            "(1) A 4G-capable SIM — upgrade your existing SIM free at any NTC office. "
            "(2) A 4G-compatible smartphone. "
            "(3) Be inside a 4G coverage area. "
            "APN for data: APN=internet. APN for MMS: APN=ntcmms. "
            "Subscribe to 4G data packs by dialling *1415#, using the NT App, or visiting ntc.net.np. "
            "NTC 4G supports VoLTE (HD voice calls). "
            "NTC 4G operates on Band 3 (1800 MHz), Band 8 (900 MHz), and Band 40 (2300 MHz)."
        ),
        "raw_text": "",
        "links_on_page": "https://www.ntc.net.np/services/4g-lte-network",
    },
    {
        "url": "https://www.ntc.net.np/recharge",
        "page_title": "Recharge - Nepal Telecom",
        "section": "Recharge",
        "content_type": "faq",
        "question": "How do I recharge my NTC number? How to top up Nepal Telecom? What are recharge methods?",
        "answer": (
            "Ways to recharge your Nepal Telecom number: "
            "1) Online: visit ntc.net.np/recharge, enter your number, pay via card or mobile banking. "
            "2) NT App: open the Nepal Telecom app, tap Recharge, enter amount and pay. "
            "3) Scratch card: buy from any NTC dealer, dial *400*PIN# and press Call. "
            "4) MPoS (Pinless Top-Up): visit an NTC-authorised retail agent with your number and amount. "
            "5) SMS: send recharge PIN to 1415. "
            "6) E-wallets: eSewa, Khalti, IME Pay, ConnectIPS, and all major bank apps support NTC recharge."
        ),
        "raw_text": "",
        "links_on_page": "https://www.ntc.net.np/recharge",
    },
    {
        "url": "https://www.ntc.net.np/faq",
        "page_title": "FAQ - Nepal Telecom",
        "section": "Balance Check",
        "content_type": "faq",
        "question": "How do I check my NTC balance? How to check Nepal Telecom prepaid balance?",
        "answer": (
            "Check your Nepal Telecom balance: "
            "GSM Namaste prepaid: dial *400# and press Call. "
            "Or open NT App → Balance Inquiry. "
            "CDMA Skyphone: dial *1# and press Call. "
            "PSTN landline: call 1498. "
            "FTTH internet: log in to ntc.net.np self-care portal or call 1498."
        ),
        "raw_text": "",
        "links_on_page": "https://www.ntc.net.np/faq",
    },
    {
        "url": "https://www.ntc.net.np/about-us/board-of-directors",
        "page_title": "Board of Directors - Nepal Telecom",
        "section": "Board of Directors",
        "content_type": "table",
        "question": "Who is the chairman of Nepal Telecom? Who are the board members of Nepal Telecom?",
        "answer": (
            "Chairman: Mrs. Laxmi Kumari Basnet — Secretary, Ministry of Communication and Information Technology. "
            "Member: Mrs. Reena Dangol — Acting Managing Director, Nepal Telecom. "
            "Member: Mr. Tanka Prasad Pandey — Joint Secretary, Ministry of Finance. "
            "Member: Mr. Subash Chandra Shiwakoti — Joint Secretary, MoCIT. "
            "Member: Mrs. Aruna Joshi — Joint Secretary, Ministry of Law, Justice and Parliamentary Affairs. "
            "Member: Mr. Lok Bahadur Katuwal — Employee Representative. "
            "Member: Mr. Manish Jung Joshi — Public Shareholder Representative. "
            "Company Secretary: Mr. Dwarika Prasad Poudel."
        ),
        "raw_text": "",
        "links_on_page": "https://www.ntc.net.np/about-us/board-of-directors",
    },
    {
        "url": "https://www.ntc.net.np/about-us/contact",
        "page_title": "Contact - Nepal Telecom",
        "section": "Customer Care",
        "content_type": "faq",
        "question": "What is the customer care number of Nepal Telecom? How to contact NTC support?",
        "answer": (
            "Nepal Telecom customer care: call 1498 (toll-free, 24 hours, 7 days a week). "
            "Handles all services: GSM, CDMA, PSTN, internet/FTTH, and VAS. "
            "Email: info@ntc.net.np. Website: www.ntc.net.np. "
            "Walk-in centres available in all major cities and district offices across Nepal. "
            "Head office: Bhadrakali, Kathmandu."
        ),
        "raw_text": "",
        "links_on_page": "https://www.ntc.net.np/about-us/contact",
    },
    {
        "url": "https://www.ntc.net.np/post/vowifi",
        "page_title": "VoWiFi - Nepal Telecom",
        "section": "VoWiFi",
        "content_type": "faq",
        "question": "What is VoWiFi? How to activate VoWiFi on Nepal Telecom? What is WiFi calling NTC?",
        "answer": (
            "VoWiFi (Voice over WiFi) lets you make and receive calls over WiFi instead of mobile signal. "
            "Useful in areas with weak NTC coverage (basements, remote areas, thick-walled buildings). "
            "Requirements: 4G-enabled NTC SIM, VoWiFi-supported smartphone, active WiFi connection. "
            "To activate: Settings → Mobile Network → WiFi Calling → Turn On. "
            "No extra charge — calls billed at standard NTC rates. "
            "Compatible: iPhone 6+, Samsung Galaxy S6+, most modern Android phones. "
            "NTC launched VoWiFi in 2021."
        ),
        "raw_text": "",
        "links_on_page": "https://www.ntc.net.np/post/vowifi",
    },
    {
        "url": "https://www.ntc.net.np/tariff/ftth-tariff",
        "page_title": "FTTH Tariff - Nepal Telecom",
        "section": "FTTH Packages",
        "content_type": "table",
        "question": "What are the FTTH internet packages of Nepal Telecom? What is the price of NTC fibre internet?",
        "answer": (
            "Nepal Telecom FTTH Individual Packages (monthly, approximate): "
            "25 Mbps / 60 GB FUP — Rs. 1,000/month. "
            "40 Mbps / 100 GB FUP — Rs. 1,300/month. "
            "60 Mbps / 150 GB FUP — Rs. 1,600/month. "
            "100 Mbps / 200 GB FUP — Rs. 2,000/month. "
            "200 Mbps / 300 GB FUP — Rs. 3,000/month. "
            "After FUP limit, speed reduces to 2–5 Mbps. "
            "xGPON packages up to 1 Gbps available. "
            "Combo packages add NTTV channels and VoIP telephone. "
            "Yearly packages offer discounts. Visit ntc.net.np/tariff/ftth-tariff for latest rates."
        ),
        "raw_text": "",
        "links_on_page": "https://www.ntc.net.np/tariff/ftth-tariff",
    },
    {
        "url": "https://www.ntc.net.np/",
        "page_title": "NT App - Nepal Telecom",
        "section": "NT App",
        "content_type": "faq",
        "question": "What is the NT App? How do I download the Nepal Telecom app? What can I do on NT App?",
        "answer": (
            "The NT App is Nepal Telecom's official mobile app. "
            "Download: search 'NT App' on Google Play Store (Android) or Apple App Store (iOS). "
            "Features: check balance and usage, subscribe/unsubscribe data packs and VAS, "
            "recharge your number or someone else's, send gift packages, pay bills, "
            "manage eSIM, manage FTTH service, and contact customer support."
        ),
        "raw_text": "",
        "links_on_page": "https://www.ntc.net.np/",
    },
    {
        "url": "https://www.ntc.net.np/user/register",
        "page_title": "Self Care - Nepal Telecom",
        "section": "Self Care Account",
        "content_type": "faq",
        "question": "How do I register for Nepal Telecom self-care account? How to create NTC online account?",
        "answer": (
            "To register for NTC self-care: "
            "1) Visit ntc.net.np/user/register. "
            "2) Enter your NTC mobile number. "
            "3) Verify with OTP sent to your number. "
            "4) Set your password. "
            "Features: check balance, subscribe data/VAS packs, pay bills, manage eSIM, recharge."
        ),
        "raw_text": "",
        "links_on_page": "https://www.ntc.net.np/user/register",
    },
    {
        "url": "https://www.ntc.net.np/services/international-roaming",
        "page_title": "International Roaming - Nepal Telecom",
        "section": "International Roaming",
        "content_type": "faq",
        "question": "How do I activate international roaming on Nepal Telecom? Does NTC support roaming abroad?",
        "answer": (
            "Yes, Nepal Telecom offers international roaming on Namaste GSM (prepaid and postpaid). "
            "To activate prepaid roaming: visit any NTC office, fill the roaming form, deposit security amount. "
            "To activate postpaid roaming: call 1498 or visit any NTC office. "
            "Roaming supported in 100+ countries via partner networks. "
            "Voice, SMS, and data charges vary by country. "
            "For cheaper international calls from Nepal: use access codes 1424, 1425, or 1445."
        ),
        "raw_text": "",
        "links_on_page": "https://www.ntc.net.np/services/international-roaming",
    },
    {
        "url": "https://www.ntc.net.np/tariff/gsm-data-tariff",
        "page_title": "GSM Data Tariff - Nepal Telecom",
        "section": "GSM Data Packages",
        "content_type": "table",
        "question": "What are the NTC data packages? What are the internet packs for Nepal Telecom GSM mobile?",
        "answer": (
            "Nepal Telecom GSM data packages (approximate — check ntc.net.np for latest): "
            "Daily: 50 MB — Rs. 10. 150 MB — Rs. 19. "
            "Weekly: 1 GB — Rs. 99. 3 GB — Rs. 199. "
            "Monthly: 3 GB — Rs. 299. 5 GB — Rs. 399. 10 GB — Rs. 649. "
            "20 GB — Rs. 999. 50 GB — Rs. 1,899. "
            "Subscribe via NT App, dial *1415#, SMS to 1415, or at ntc.net.np."
        ),
        "raw_text": "",
        "links_on_page": "https://www.ntc.net.np/tariff",
    },
    {
        "url": "https://www.ntc.net.np/about-us",
        "page_title": "About Nepal Telecom",
        "section": "Company Overview",
        "content_type": "faq",
        "question": "What is Nepal Telecom? Give an overview of NTC Nepal Doorsanchar Company.",
        "answer": (
            "Nepal Telecom (NT), officially Nepal Doorsanchar Company Limited, is the largest "
            "telecommunications service provider in Nepal. "
            "Government-owned public company established in 2004. "
            "Listed on Nepal Stock Exchange (NEPSE) under ticker 'NTC'. "
            "Headquarters: Bhadrakali, Kathmandu. "
            "Services: GSM/CDMA mobile, PSTN landline, ADSL/FTTH internet, eSIM, "
            "VoWiFi, VoLTE, NTTV, international roaming, and value-added services."
        ),
        "raw_text": "",
        "links_on_page": "https://www.ntc.net.np/about-us",
    },
]


def main():
    print("Connecting to database...")
    conn = psycopg2.connect(**CONN_PARAMS)
    cur = conn.cursor()

    cur.execute("SELECT question FROM documents")
    existing = {r[0] for r in cur.fetchall()}

    inserted_docs = 0
    inserted_chunks = 0

    for row in NEW_ROWS:
        q = row["question"]

        if q in existing:
            print(f"  ⏭️  Already exists: {q[:60]}...")
            continue

        cur.execute("""
            INSERT INTO documents (url, page_title, section, content_type, question, answer, raw_text, links_on_page)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            row["url"], row["page_title"], row["section"], row["content_type"],
            row["question"], row["answer"], row["raw_text"], row["links_on_page"],
        ))
        inserted_docs += 1

        full_text = f"Question: {q}\nAnswer: {row['answer']}"
        for chunk in chunk_text(full_text):
            vec_str = to_pg_vector(embed(chunk))
            cur.execute("""
                INSERT INTO doc_chunks (question, answer, chunk, embedding)
                VALUES (%s, %s, %s, %s)
            """, (q, row["answer"], chunk, vec_str))
            inserted_chunks += 1

        conn.commit()
        print(f"  ✅  {q[:70]}...")

    cur.close()
    conn.close()
    print(f"\nDone! {inserted_docs} documents, {inserted_chunks} chunks inserted.")


if __name__ == "__main__":
    main()
