

import time
import re
import warnings
import requests
import pandas as pd
from bs4 import BeautifulSoup


warnings.filterwarnings("ignore")

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
}


MANUAL_ROWS = [

    
    {
        "url": "https://www.ntc.net.np/about-us",
        "page_title": "About Nepal Telecom",
        "section": "Company Overview",
        "content_type": "faq",
        "question": "What is Nepal Telecom? Give an overview of Nepal Telecom.",
        "answer": (
            "Nepal Telecom (NT), officially Nepal Doorsanchar Company Limited, is the largest "
            "telecommunications service provider in Nepal. It is a government-owned public company "
            "established in 2004 when the Department of Telecommunications was converted into a "
            "corporate entity. Nepal Telecom is listed on the Nepal Stock Exchange (NEPSE) under "
            "the ticker symbol 'NTC'. The Government of Nepal holds the majority stake. "
            "Its headquarters is in Bhadrakali, Kathmandu. NT provides fixed-line, mobile (GSM/CDMA), "
            "internet (ADSL/FTTH), and various value-added services across Nepal."
        ),
    },
    {
        "url": "https://www.ntc.net.np/about-us/vision-mission-goal",
        "page_title": "Vision Mission Goal - Nepal Telecom",
        "section": "Vision Mission Goal",
        "content_type": "faq",
        "question": "What is the vision and mission of Nepal Telecom?",
        "answer": (
            "Vision: To be a leading and dominant player in the ICT sector of Nepal, providing "
            "world-class services to customers throughout the country. "
            "Mission: To provide reliable, affordable, and modern telecommunication services to "
            "every citizen of Nepal, contributing to the nation's social and economic development. "
            "Goals: Expand network coverage to all parts of Nepal including rural areas; "
            "provide quality telecom services at competitive prices; "
            "adopt modern technology to meet growing demands; "
            "ensure customer satisfaction."
        ),
    },
    {
        "url": "https://www.ntc.net.np/about-us/board-of-directors",
        "page_title": "Board of Directors - Nepal Telecom",
        "section": "Board of Directors",
        "content_type": "table",
        "question": "Who is the chairman of Nepal Telecom? Who are the board of directors of Nepal Telecom?",
        "answer": (
            "Chairman: Mrs. Laxmi Kumari Basnet — Secretary, Ministry of Communication and Information Technology (MoCIT). "
            "Member: Mrs. Reena Dangol — Acting Managing Director, Nepal Telecom. "
            "Member: Mr. Tanka Prasad Pandey — Joint Secretary, Ministry of Finance. "
            "Member: Mr. Subash Chandra Shiwakoti — Joint Secretary, MoCIT. "
            "Member: Mrs. Aruna Joshi — Joint Secretary, Ministry of Law, Justice & Parliamentary Affairs. "
            "Member: Mr. Lok Bahadur Katuwal — Employee Representative. "
            "Member: Mr. Manish Jung Joshi — Public Shareholder Representative. "
            "Company Secretary: Mr. Dwarika Prasad Poudel."
        ),
    },
    {
        "url": "https://www.ntc.net.np/about-us/management-team",
        "page_title": "Management Team - Nepal Telecom",
        "section": "Management Team",
        "content_type": "faq",
        "question": "Who is the Managing Director of Nepal Telecom? Who leads Nepal Telecom management?",
        "answer": (
            "The Acting Managing Director of Nepal Telecom is Mrs. Reena Dangol. "
            "Nepal Telecom is managed by a Board of Directors and an executive management team "
            "that oversees various departments including Network, IT, Finance, Human Resources, "
            "and Customer Service."
        ),
    },
    {
        "url": "https://www.ntc.net.np/about-us/milestones",
        "page_title": "Milestones - Nepal Telecom",
        "section": "Milestones",
        "content_type": "faq",
        "question": "What are the key milestones and history of Nepal Telecom?",
        "answer": (
            "Key milestones of Nepal Telecom: "
            "1913 — First telephone service introduced in Nepal. "
            "1936 — Telecommunication service opened to the public. "
            "1975 — Telephone service expanded outside Kathmandu Valley. "
            "1997 — PSTN digital switching introduced. "
            "2001 — GSM mobile service (Namaste) launched. "
            "2003 — CDMA mobile service (Skyphone) launched. "
            "2004 — Nepal Telecom incorporated as a company (Nepal Doorsanchar Company Limited). "
            "2005 — Listed on Nepal Stock Exchange (NEPSE). "
            "2010 — 3G services launched. "
            "2017 — 4G LTE services launched. "
            "2020 — VoLTE (Voice over LTE) introduced. "
            "2021 — VoWiFi (Voice over WiFi) launched. "
            "2022 — eSIM service launched. "
            "2023 — 5G trials begun."
        ),
    },
    {
        "url": "https://www.ntc.net.np/about-us/contact",
        "page_title": "Contact Us - Nepal Telecom",
        "section": "Contact",
        "content_type": "faq",
        "question": "What is the customer care number of Nepal Telecom? How to contact Nepal Telecom?",
        "answer": (
            "Nepal Telecom Customer Care: 1498 (toll-free, 24 hours, 7 days a week). "
            "For GSM/Mobile queries: 1498. "
            "For Internet/FTTH queries: 1498. "
            "For PSTN/Fixed Line queries: 1498. "
            "Email: info@ntc.net.np. "
            "Head Office: Bhadrakali, Kathmandu, Nepal. "
            "Website: www.ntc.net.np. "
            "Service centres are available in all major cities and districts across Nepal."
        ),
    },

    
    {
        "url": "https://www.ntc.net.np/category/gsm",
        "page_title": "GSM Services - Nepal Telecom",
        "section": "GSM Namaste",
        "content_type": "faq",
        "question": "What is the GSM service of Nepal Telecom? What is Namaste prepaid?",
        "answer": (
            "Nepal Telecom's GSM mobile service is branded as Namaste. "
            "It offers both prepaid and postpaid SIM cards. "
            "Namaste prepaid: no monthly charges, pay as you go, recharge anytime. "
            "Namaste postpaid: monthly billing, suitable for heavy users. "
            "GSM services include voice calls, SMS, 2G/3G/4G data, VoLTE, VoWiFi, international roaming, "
            "and various value-added services (VAS). "
            "To get a SIM: visit any NTC office with citizenship certificate or passport and a passport photo."
        ),
    },
    {
        "url": "https://www.ntc.net.np/services/4g-lte-network",
        "page_title": "4G LTE - Nepal Telecom",
        "section": "4G LTE",
        "content_type": "faq",
        "question": "Does Nepal Telecom provide 4G services? What is NTC 4G LTE? How to activate 4G on NTC?",
        "answer": (
            "Yes, Nepal Telecom provides 4G LTE services. NTC launched 4G in 2017 and has since "
            "expanded coverage to most urban areas and many rural districts. "
            "Requirements to use 4G: (1) A 4G-capable SIM — existing 2G/3G SIMs can be upgraded free "
            "at any NTC office. (2) A 4G-compatible smartphone. (3) Being in a 4G coverage area. "
            "APN settings for data: Name=NT-Data, APN=internet. "
            "APN settings for MMS: Name=NT-MMS, APN=ntcmms. "
            "4G data packs can be subscribed via NT App, dialling *1415#, SMS to 1415, or online. "
            "NTC also supports VoLTE (HD voice calls over 4G) on compatible devices."
        ),
    },
    {
        "url": "https://www.ntc.net.np/tariff/gsm-tariff",
        "page_title": "GSM Tariff - Nepal Telecom",
        "section": "GSM Call Tariff",
        "content_type": "table",
        "question": "What are the GSM call rates of Nepal Telecom? What is the NTC call tariff?",
        "answer": (
            "Nepal Telecom GSM call tariffs (approximate, check ntc.net.np for latest): "
            "On-net calls (NTC to NTC): Rs. 0.50–1.00 per minute. "
            "Off-net calls (NTC to Ncell/others): Rs. 1.00–2.00 per minute. "
            "NTC to landline (PSTN): Rs. 0.50–1.00 per minute. "
            "International calls: vary by country; available via 1424, 1425, 1445, or direct dialling with 00. "
            "Special combo packs offer bundled voice + data + SMS at discounted rates. "
            "Visit ntc.net.np/tariff for the complete and updated tariff sheet."
        ),
    },
    {
        "url": "https://www.ntc.net.np/tariff/gsm-data-tariff",
        "page_title": "GSM Data Tariff - Nepal Telecom",
        "section": "GSM Data Packs",
        "content_type": "table",
        "question": "What are the NTC data packages? What are the internet packs for Nepal Telecom GSM?",
        "answer": (
            "Nepal Telecom GSM data packages (sample — check ntc.net.np for latest rates): "
            "Daily packs: 50 MB – Rs. 10 (1 day), 150 MB – Rs. 19 (1 day). "
            "Weekly packs: 1 GB – Rs. 99 (7 days), 3 GB – Rs. 199 (7 days). "
            "Monthly packs: 3 GB – Rs. 299 (30 days), 5 GB – Rs. 399 (30 days), "
            "10 GB – Rs. 649 (30 days), 20 GB – Rs. 999 (30 days), 50 GB – Rs. 1899 (30 days). "
            "Combo packs: include voice minutes + data + SMS bundles. "
            "Subscribe via NT App, dial *1415#, SMS 'DATA' to 1415, or at ntc.net.np."
        ),
    },
    {
        "url": "https://www.ntc.net.np/faq",
        "page_title": "FAQ - Nepal Telecom",
        "section": "Balance Check",
        "content_type": "faq",
        "question": "How do I check my NTC balance? How to check Nepal Telecom balance?",
        "answer": (
            "GSM Namaste prepaid balance: Dial *400# and press Call. "
            "Or open the NT App → Balance Inquiry. "
            "CDMA Skyphone balance: Dial *1# and press Call. "
            "PSTN landline balance: Call 1498 (customer care). "
            "FTTH internet balance/usage: Log in to ntc.net.np self-care account or call 1498."
        ),
    },
    {
        "url": "https://www.ntc.net.np/recharge",
        "page_title": "Recharge - Nepal Telecom",
        "section": "Recharge",
        "content_type": "faq",
        "question": "How do I recharge my NTC number? What are the ways to recharge Nepal Telecom?",
        "answer": (
            "Methods to recharge your NTC number: "
            "1) Online recharge: visit ntc.net.np/recharge, enter your number and pay via debit/credit card or mobile banking. "
            "2) NT App: download the Nepal Telecom app, log in, tap 'Recharge', enter amount and pay. "
            "3) Scratch card: buy a recharge card from any NTC dealer, scratch to reveal PIN, dial *400*<PIN># and press Call. "
            "4) MPoS (Pinless Top-Up): available at NTC-authorised retail agents — give your number and amount. "
            "5) SMS: send PIN to 1415. "
            "6) Mobile banking / e-wallets: Khalti, eSewa, IME Pay, bank apps support NTC recharge. "
            "Recharge is available for GSM Namaste, CDMA Skyphone, PSTN, and FTTH services."
        ),
    },
    {
        "url": "https://www.ntc.net.np/faq",
        "page_title": "FAQ - Nepal Telecom",
        "section": "SIM Registration",
        "content_type": "faq",
        "question": "How do I get a new NTC SIM card? What documents are required for NTC SIM?",
        "answer": (
            "To get a new Nepal Telecom SIM card: "
            "Visit any NTC office or authorised dealer. "
            "Documents required: Citizenship certificate (Nepali citizens) OR passport (foreigners). "
            "One passport-size photo. "
            "Fill the SIM subscription form. "
            "SIM cost: approximately Rs. 99–200 (prepaid starter pack includes some balance). "
            "Postpaid SIM: requires citizenship/passport, additional security deposit may apply. "
            "SIM replacement (lost/damaged): visit NTC office with ID — fee approximately Rs. 100."
        ),
    },
    {
        "url": "https://www.ntc.net.np/faq",
        "page_title": "FAQ - Nepal Telecom",
        "section": "SMS Services",
        "content_type": "faq",
        "question": "What are NTC SMS packages? How to send SMS with Nepal Telecom?",
        "answer": (
            "Nepal Telecom SMS packages: "
            "On-net SMS: Rs. 0.30–0.50 per SMS (NTC to NTC). "
            "Off-net SMS: Rs. 1.00 per SMS (NTC to other networks). "
            "International SMS: Rs. 5.00 per SMS. "
            "SMS packs: 100 on-net SMS – Rs. 9 (7 days), 500 on-net SMS – Rs. 29 (30 days). "
            "Combo packs include SMS bundles with voice and data. "
            "Subscribe via *1415# or NT App."
        ),
    },

   
    {
        "url": "https://www.ntc.net.np/category/fixed-line",
        "page_title": "Fixed Line - Nepal Telecom",
        "section": "PSTN Fixed Line",
        "content_type": "faq",
        "question": "What is PSTN fixed line service of Nepal Telecom? How to get a landline from NTC?",
        "answer": (
            "Nepal Telecom provides PSTN (Public Switched Telephone Network) fixed landline services. "
            "Features: voice calls, caller ID, call waiting, call forwarding, conference calls. "
            "To get a landline: visit the nearest NTC office, fill the application form, "
            "submit citizenship and property documents, pay installation fee. "
            "PSTN local call rates: metered billing per minute. "
            "PSTN also supports ADSL broadband internet on the same line. "
            "Customer care for PSTN: 1498."
        ),
    },
    {
        "url": "https://www.ntc.net.np/services/adsl-service",
        "page_title": "ADSL Service - Nepal Telecom",
        "section": "ADSL Broadband",
        "content_type": "faq",
        "question": "What is ADSL internet service from Nepal Telecom? What are ADSL packages?",
        "answer": (
            "ADSL (Asymmetric Digital Subscriber Line) is a broadband internet service from Nepal Telecom "
            "delivered over existing telephone lines. "
            "Speeds: up to 8 Mbps download, 1 Mbps upload (depending on distance from exchange). "
            "Packages: various monthly packages from 512 Kbps to 8 Mbps with data limits. "
            "Suitable for: homes and small businesses without FTTH fibre availability. "
            "Requires: existing PSTN telephone connection. "
            "ADSL is gradually being replaced by FTTH (fibre) in most urban areas."
        ),
    },

    
    {
        "url": "https://www.ntc.net.np/services/fiber-to-the-home-ftth",
        "page_title": "FTTH - Nepal Telecom",
        "section": "FTTH Fibre Internet",
        "content_type": "faq",
        "question": "What is FTTH internet from Nepal Telecom? How do I get NTC fibre internet?",
        "answer": (
            "FTTH (Fiber to the Home) is Nepal Telecom's high-speed fibre optic internet service. "
            "Speeds range from 25 Mbps to 1 Gbps. "
            "Available in Kathmandu Valley and expanding to other cities. "
            "To get FTTH: visit ntc.net.np or call 1498, fill the application, NTC installs fibre cable to your home. "
            "Packages include individual (home) and corporate (business) plans. "
            "Some FTTH packages include NTTV (cable TV) and telephone (VoIP) in combo plans. "
            "Installation fee applies; monthly rental based on speed and data quota."
        ),
    },
    {
        "url": "https://www.ntc.net.np/tariff/ftth-tariff",
        "page_title": "FTTH Tariff - Nepal Telecom",
        "section": "FTTH Packages",
        "content_type": "table",
        "question": "What are the FTTH internet packages and prices of Nepal Telecom? What is the cost of NTC fibre?",
        "answer": (
            "Nepal Telecom FTTH Individual Packages (monthly, approximate — verify at ntc.net.np/tariff/ftth-tariff): "
            "25 Mbps / 60 GB FUP — Rs. 1,000/month. "
            "40 Mbps / 100 GB FUP — Rs. 1,300/month. "
            "60 Mbps / 150 GB FUP — Rs. 1,600/month. "
            "100 Mbps / 200 GB FUP — Rs. 2,000/month. "
            "200 Mbps / 300 GB FUP — Rs. 3,000/month. "
            "After FUP (Fair Usage Policy) limit, speed reduces to 2–5 Mbps. "
            "xGPON ultra-fast packages available up to 1 Gbps for premium users. "
            "Combo packages add NTTV channels + telephone service. "
            "Yearly packages offer discounts over monthly billing."
        ),
    },

   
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
            "2) Select your mobile number and request eSIM. "
            "3) A QR code is generated — scan it on your phone under Settings > Mobile Data > Add eSIM. "
            "4) Alternatively, visit an NTC office and request eSIM activation in person. "
            "Compatible devices include: iPhone XS and later, iPhone SE (2nd gen+), "
            "Google Pixel 3 and later, Samsung Galaxy S20 and later, and other eSIM-capable handsets. "
            "eSIM works on the same NTC Namaste number — no number change needed. "
            "Benefits: no physical SIM to lose, switch between two numbers on one phone (dual SIM)."
        ),
    },

    
    {
        "url": "https://www.ntc.net.np/post/vowifi",
        "page_title": "VoWiFi - Nepal Telecom",
        "section": "VoWiFi",
        "content_type": "faq",
        "question": "What is VoWiFi? How do I activate VoWiFi on Nepal Telecom? What is WiFi calling NTC?",
        "answer": (
            "VoWiFi (Voice over WiFi) allows you to make and receive calls over a WiFi network "
            "instead of the cellular signal. Useful in areas with weak NTC mobile coverage "
            "(basements, remote areas, buildings with poor signal). "
            "Requirements: 4G-enabled NTC SIM, VoWiFi-compatible smartphone, active WiFi connection. "
            "To activate: go to phone Settings → Mobile Network (or SIM settings) → WiFi Calling → Enable. "
            "No extra charge — calls billed at standard NTC rates. "
            "Compatible phones: iPhone 6 and later, Samsung Galaxy S6 and later, most modern Android phones. "
            "Works on any WiFi network (home, office, public WiFi). "
            "NTC VoWiFi launched in 2021."
        ),
    },

    
    {
        "url": "https://www.ntc.net.np/services/4g-lte-network",
        "page_title": "4G LTE - Nepal Telecom",
        "section": "VoLTE",
        "content_type": "faq",
        "question": "What is VoLTE in Nepal Telecom? Does NTC support VoLTE?",
        "answer": (
            "VoLTE (Voice over LTE) allows HD quality voice calls over Nepal Telecom's 4G network. "
            "Advantages over regular calls: clearer voice quality, faster call connection, "
            "ability to use 4G data during a call simultaneously. "
            "Requirements: 4G SIM, VoLTE-supported smartphone, 4G coverage area. "
            "Activation: VoLTE activates automatically on supported devices when 4G is enabled — "
            "no separate subscription needed. "
            "Compatible devices: iPhone 6 and later, most flagship Android phones from 2016 onwards."
        ),
    },

    
    {
        "url": "https://www.ntc.net.np/services/international-roaming",
        "page_title": "International Roaming - Nepal Telecom",
        "section": "International Roaming",
        "content_type": "faq",
        "question": "How do I activate international roaming on Nepal Telecom? What is NTC roaming?",
        "answer": (
            "Nepal Telecom provides international roaming on Namaste (GSM) prepaid and postpaid. "
            "To activate roaming: "
            "Prepaid: visit any NTC office, fill roaming activation form, deposit roaming security amount. "
            "Postpaid: call 1498 or visit NTC office to activate. "
            "Roaming is supported in 100+ countries through partner networks. "
            "Roaming charges vary by country — voice, SMS, and data rates apply. "
            "To avoid high data charges abroad: disable mobile data or use roaming data packs. "
            "To deactivate roaming: call 1498 or visit NTC office after returning. "
            "International calling codes: NTC Access Code 1424 (economy), 1425, 1445 for cheaper international calls."
        ),
    },

    
    {
        "url": "https://www.ntc.net.np/category/vas",
        "page_title": "VAS - Nepal Telecom",
        "section": "Value Added Services",
        "content_type": "faq",
        "question": "What are the value-added services (VAS) of Nepal Telecom?",
        "answer": (
            "Nepal Telecom Value-Added Services (VAS) include: "
            "1) Hello Tune / Ring Back Tone — set a song instead of a normal ring. "
            "2) Missed Call Alert — get notified of missed calls when phone was off. "
            "3) Voicemail — callers can leave a voice message. "
            "4) SMS Alert — receive balance, usage, and recharge alerts via SMS. "
            "5) Audio Notice Board — listen to NTC notices by calling a short code. "
            "6) TikTok Pack — discounted data specifically for TikTok usage. "
            "7) Group SMS / Bulk SMS — for businesses to send bulk messages. "
            "8) NTTV — Nepal Telecom's cable/IPTV television service. "
            "9) NT Mail — email service at webmail.ntc.net.np. "
            "10) Easy Phone (EasyVoIP) — internet-based calling service."
        ),
    },
    {
        "url": "https://www.ntc.net.np/post/tiktok-pack",
        "page_title": "TikTok Pack - Nepal Telecom",
        "section": "TikTok Pack",
        "content_type": "faq",
        "question": "What is the TikTok pack of Nepal Telecom? How do I subscribe to NTC TikTok pack?",
        "answer": (
            "Nepal Telecom offers a special TikTok data pack for GSM subscribers who use TikTok. "
            "The TikTok pack provides data that works specifically for the TikTok app at a lower cost "
            "than regular data packs. "
            "To subscribe: Dial *1415# and select TikTok Pack option, or use the NT App. "
            "Packages: Daily and weekly TikTok packs available. "
            "Note: TikTok pack data can only be used within the TikTok app."
        ),
    },
    {
        "url": "https://www.ntc.net.np/post/audio-notice-board-service",
        "page_title": "Audio Notice Board - Nepal Telecom",
        "section": "Audio Notice Board",
        "content_type": "faq",
        "question": "What is the Audio Notice Board service of Nepal Telecom?",
        "answer": (
            "Audio Notice Board is a VAS service from Nepal Telecom that allows customers to listen "
            "to important NTC notices and announcements via a phone call. "
            "Customers can subscribe to receive audio notices about new services, tariff changes, "
            "promotions, and other important updates. "
            "To subscribe: Call or SMS the designated short code for Audio Notice Board service. "
            "Available to all NTC GSM subscribers."
        ),
    },

    
    {
        "url": "https://www.ntc.net.np/user/register",
        "page_title": "Self Care - Nepal Telecom",
        "section": "Self Care Account",
        "content_type": "faq",
        "question": "How do I register for Nepal Telecom self-care account? What can I do on NTC self-care portal?",
        "answer": (
            "Nepal Telecom Self-Care portal is at ntc.net.np. "
            "To register: visit ntc.net.np/user/register, enter your NTC mobile number, "
            "verify via OTP sent to your number, set a password. "
            "Self-care features: check balance and usage history, subscribe/unsubscribe data packs and VAS, "
            "view and pay bills, manage eSIM, recharge, update personal details, "
            "access gift packages, generate usage reports. "
            "The NT App (Nepal Telecom App) provides the same features on Android and iOS smartphones."
        ),
    },
    {
        "url": "https://www.ntc.net.np/",
        "page_title": "NT App - Nepal Telecom",
        "section": "NT App",
        "content_type": "faq",
        "question": "What is the NT App of Nepal Telecom? How do I download the NT App?",
        "answer": (
            "The NT App is Nepal Telecom's official mobile application. "
            "Download: Search 'NT App' or 'Nepal Telecom' on Google Play Store (Android) or Apple App Store (iOS). "
            "Features of NT App: "
            "Balance inquiry and usage history, "
            "data pack and VAS subscription/unsubscription, "
            "online recharge for self or others, "
            "gift package (send data or balance to another NTC user), "
            "bill payment, "
            "eSIM management, "
            "FTTH package management, "
            "customer support and feedback."
        ),
    },

    
    {
        "url": "https://www.ntc.net.np/services/nttv",
        "page_title": "NTTV - Nepal Telecom",
        "section": "NTTV Cable TV",
        "content_type": "faq",
        "question": "What is NTTV? Does Nepal Telecom provide TV service?",
        "answer": (
            "NTTV is Nepal Telecom's IPTV (Internet Protocol Television) and cable TV service. "
            "It provides television channels bundled with FTTH internet service. "
            "NTTV offers Nepali, Indian, and international channels. "
            "It is available as part of FTTH combo packages (internet + TV + telephone). "
            "Separate NTTV set-top boxes are provided. "
            "Available in areas with NTC FTTH coverage."
        ),
    },

    
    {
        "url": "https://www.ntc.net.np/category/fixed-line",
        "page_title": "CDMA Skyphone - Nepal Telecom",
        "section": "CDMA Skyphone",
        "content_type": "faq",
        "question": "What is CDMA Skyphone service of Nepal Telecom?",
        "answer": (
            "Skyphone is Nepal Telecom's CDMA (Code Division Multiple Access) mobile service. "
            "It uses a different technology from GSM and operates at 800 MHz frequency. "
            "Skyphone is primarily used in areas where GSM coverage is limited. "
            "Features: voice calls, SMS, limited data (2G). "
            "Balance check: dial *1# and press Call. "
            "Note: CDMA services are being gradually phased out as 4G GSM coverage expands. "
            "Skyphone SIM cards work only with CDMA-compatible handsets."
        ),
    },

    
    {
        "url": "https://www.ntc.net.np/services/4g-lte-network",
        "page_title": "Network Coverage - Nepal Telecom",
        "section": "Network Coverage",
        "content_type": "faq",
        "question": "What is the network coverage of Nepal Telecom? Where does NTC have coverage?",
        "answer": (
            "Nepal Telecom has the widest network coverage in Nepal: "
            "2G (GSM) coverage: over 90% of the population and most districts including rural areas. "
            "3G coverage: major cities, highways, and many district headquarters. "
            "4G LTE coverage: Kathmandu Valley, major cities (Pokhara, Biratnagar, Birgunj, Butwal, Dharan, "
            "Hetauda, Narayanghat, and more), and expanding. "
            "FTTH fibre: Kathmandu Valley and selected urban areas, expanding. "
            "NTC has over 9,000 base stations (BTS) across Nepal. "
            "Mountain coverage: NTC has coverage at Everest Base Camp and high-altitude areas. "
            "Coverage map: available at ntc.net.np."
        ),
    },
    {
        "url": "https://www.ntc.net.np/nt-4g-lte-bands",
        "page_title": "4G LTE Bands - Nepal Telecom",
        "section": "4G LTE Bands",
        "content_type": "faq",
        "question": "What 4G LTE bands does Nepal Telecom use? Which bands does NTC 4G operate on?",
        "answer": (
            "Nepal Telecom 4G LTE operates on: "
            "Band 3 (1800 MHz) — primary 4G band, wide coverage. "
            "Band 8 (900 MHz) — better indoor and rural coverage, slower speed. "
            "Band 40 (2300 MHz) — higher speed in dense urban areas (TDD-LTE). "
            "Your phone must support at least one of these bands for NTC 4G connectivity. "
            "Most smartphones sold in Nepal support Band 3 and Band 8. "
            "Check band compatibility at ntc.net.np/nt-4g-lte-bands."
        ),
    },

   
    {
        "url": "https://gsmbl.ntc.net.np",
        "page_title": "Online Bill - Nepal Telecom",
        "section": "Online Bill Payment",
        "content_type": "faq",
        "question": "How do I pay my NTC bill online? How to pay Nepal Telecom bill?",
        "answer": (
            "Nepal Telecom online bill payment options: "
            "1) NTC website: visit gsmbl.ntc.net.np for GSM, PSTN, CDMA, and leased line bills. "
            "2) NT App: log in and go to Bill Payment section. "
            "3) Mobile banking: all major Nepali banks support NTC bill payment. "
            "4) E-wallets: eSewa, Khalti, IME Pay, ConnectIPS support NTC payments. "
            "5) NTC office: pay in cash at any NTC service centre. "
            "Postpaid bill due date: usually the 15th or 25th of each month (check your bill). "
            "Late payment may result in service suspension."
        ),
    },
    {
        "url": "https://www.ntc.net.np/fixed-line-enquiry",
        "page_title": "PSTN Enquiry - Nepal Telecom",
        "section": "PSTN Number Enquiry",
        "content_type": "faq",
        "question": "How do I find a PSTN landline number in Nepal? What is NTC number enquiry?",
        "answer": (
            "Nepal Telecom provides a PSTN (landline) number enquiry service. "
            "To look up a landline number: visit ntc.net.np/fixed-line-enquiry and enter the subscriber name or area. "
            "You can also call 197 (directory enquiry service) from any NTC phone. "
            "This service helps find PSTN telephone numbers registered with Nepal Telecom."
        ),
    },

    
    {
        "url": "https://www.ntc.net.np/about-us/departments",
        "page_title": "Departments - Nepal Telecom",
        "section": "Departments",
        "content_type": "faq",
        "question": "What are the departments of Nepal Telecom? How is Nepal Telecom organised?",
        "answer": (
            "Nepal Telecom is organised into several key departments: "
            "Network Department — manages all telecom infrastructure, towers, and fibre. "
            "IT Department — manages billing systems, IT infrastructure, and digital services. "
            "Finance Department — handles accounting, billing, and financial reporting. "
            "Human Resources Department — manages staff recruitment, training, and administration. "
            "Customer Service Department — handles customer complaints, support, and service centres. "
            "Corporate Planning Department — strategic planning and regulatory affairs. "
            "International Department — manages international connectivity and roaming agreements. "
            "Legal Department — legal compliance, contracts, and regulatory matters."
        ),
    },
    {
        "url": "https://www.ntc.net.np/about-us",
        "page_title": "About Nepal Telecom",
        "section": "Nepal Telecom in Brief",
        "content_type": "faq",
        "question": "How many subscribers does Nepal Telecom have? What is the size of NTC?",
        "answer": (
            "Nepal Telecom is the largest telecom operator in Nepal by subscriber base. "
            "Approximate figures: "
            "GSM (Namaste) subscribers: over 20 million. "
            "CDMA (Skyphone) subscribers: over 1 million. "
            "Fixed line (PSTN) subscribers: over 800,000. "
            "FTTH internet subscribers: over 500,000 and growing. "
            "Total staff: approximately 5,000+ employees. "
            "NTC serves both individual and corporate customers across all 77 districts of Nepal. "
            "(Exact figures change — verify at ntc.net.np for latest annual report figures.)"
        ),
    },
    {
        "url": "https://www.ntc.net.np/about-us",
        "page_title": "About Nepal Telecom",
        "section": "Competitors",
        "content_type": "faq",
        "question": "Who are the competitors of Nepal Telecom? What other telecom companies operate in Nepal?",
        "answer": (
            "The main telecom operators in Nepal are: "
            "1) Nepal Telecom (NT/NTC) — government-owned, largest operator. "
            "2) Ncell (formerly Mero Mobile) — privately owned, second-largest GSM operator. "
            "Other ISPs providing internet: Subisu, Worldlink, Vianet, ClassicTech, and many regional ISPs. "
            "Nepal Telecom competes mainly with Ncell in mobile services and with private ISPs in internet/broadband."
        ),
    },
    {
        "url": "https://www.ntc.net.np/notices/international-outgoing-sms",
        "page_title": "International SMS - Nepal Telecom",
        "section": "International Outgoing SMS",
        "content_type": "faq",
        "question": "How do I send international SMS from Nepal Telecom? What is the international SMS rate for NTC?",
        "answer": (
            "Nepal Telecom allows sending international SMS from Namaste GSM SIM. "
            "Rate: approximately Rs. 5 per international SMS. "
            "To send: type your message and send to the international number in format +[country code][number]. "
            "Example: to send to India +91XXXXXXXXXX. "
            "International SMS service may need to be activated — call 1498 if not working."
        ),
    },
    {
        "url": "https://www.ntc.net.np/services",
        "page_title": "Services - Nepal Telecom",
        "section": "All Services",
        "content_type": "faq",
        "question": "What services does Nepal Telecom provide? List all NTC services.",
        "answer": (
            "Nepal Telecom provides the following services: "
            "Mobile Services: GSM Namaste (prepaid/postpaid), CDMA Skyphone, 2G/3G/4G data, VoLTE, VoWiFi, eSIM. "
            "Fixed Line: PSTN landline telephone service. "
            "Broadband Internet: ADSL (over telephone line), FTTH Fiber optic (high-speed). "
            "International Services: international calling (1424/1425/1445), international roaming, international SMS. "
            "Value-Added Services: Hello Tune, Missed Call Alert, Voicemail, TikTok Pack, Group SMS, Audio Notice Board. "
            "Corporate Services: leased lines, VPN, bulk SMS, dedicated internet, MPLS. "
            "Television: NTTV (IPTV/cable TV with FTTH). "
            "Email: NT Mail (webmail.ntc.net.np). "
            "eSIM: digital SIM activation at esim.ntc.net.np."
        ),
    },
    {
        "url": "https://www.ntc.net.np/post/winter-offer-2082",
        "page_title": "Winter Offer 2082 - Nepal Telecom",
        "section": "Winter Offer",
        "content_type": "faq",
        "question": "What is the latest offer from Nepal Telecom? What is the NTC winter offer 2082?",
        "answer": (
            "Nepal Telecom regularly introduces seasonal and promotional offers. "
            "The Winter Offer 2082 (2025-2026) provides discounts on data packs, extra bonus data, "
            "and special combo packs for GSM Namaste subscribers during the winter season. "
            "Typical offer features: bonus data on recharge, discounted monthly packs, "
            "free SMS bundles with data packs. "
            "For exact offer details and validity: visit ntc.net.np/post/winter-offer-2082 "
            "or dial *1415# to see current promotions."
        ),
    },
    {
        "url": "https://www.ntc.net.np/",
        "page_title": "Nepal Telecom",
        "section": "Online Recharge Portal",
        "content_type": "faq",
        "question": "What is the NTC online recharge portal? What services can be recharged online?",
        "answer": (
            "Nepal Telecom's online recharge portal is at ntc.net.np/recharge. "
            "Services available for online recharge: "
            "GSM Namaste prepaid mobile, CDMA Skyphone prepaid, PSTN landline, FTTH internet. "
            "Payment methods: credit card, debit card, mobile banking, internet banking. "
            "You can also recharge another person's NTC number using this portal."
        ),
    },
    {
        "url": "https://pinrecovery.ntc.net.np/",
        "page_title": "PIN Recovery - Nepal Telecom",
        "section": "Recharge PIN Recovery",
        "content_type": "faq",
        "question": "How do I recover a lost NTC recharge card PIN? What is NTC PIN recovery?",
        "answer": (
            "If you lose or damage a Nepal Telecom recharge scratch card and cannot read the PIN, "
            "you can recover it at pinrecovery.ntc.net.np. "
            "Enter the card serial number (printed on the card) and your mobile number to retrieve the PIN. "
            "This service is free of charge."
        ),
    },
]


TARGET_URLS = [
    "https://www.ntc.net.np/",
    "https://www.ntc.net.np/about-us",
    "https://www.ntc.net.np/about-us/contact",
    "https://www.ntc.net.np/about-us/milestones",
    "https://www.ntc.net.np/about-us/departments",
    "https://www.ntc.net.np/about-us/board-of-directors",
    "https://www.ntc.net.np/about-us/vision-mission-goal",
    "https://www.ntc.net.np/category/gsm",
    "https://www.ntc.net.np/category/internet",
    "https://www.ntc.net.np/category/fixed-line",
    "https://www.ntc.net.np/category/vas",
    "https://www.ntc.net.np/services",
    "https://www.ntc.net.np/services/fiber-to-the-home-ftth",
    "https://www.ntc.net.np/services/adsl-service",
    "https://www.ntc.net.np/services/international-roaming",
    "https://www.ntc.net.np/services/sms-based-vas-services",
    "https://www.ntc.net.np/services/nttv",
    "https://www.ntc.net.np/services/4g-lte-network",
    "https://www.ntc.net.np/tariff",
    "https://www.ntc.net.np/tariff/ftth-tariff",
    "https://www.ntc.net.np/faq",
    "https://www.ntc.net.np/recharge",
    "https://www.ntc.net.np/post/vowifi",
    "https://www.ntc.net.np/post/tiktok-pack",
    "https://www.ntc.net.np/post/audio-notice-board-service",
    "https://www.ntc.net.np/post/winter-offer-2082",
    "https://www.ntc.net.np/nt-4g-lte-bands",
    "https://www.ntc.net.np/notices",
    "https://www.ntc.net.np/notices/international-outgoing-sms",
    "https://www.ntc.net.np/news-and-updates/20th-anniversary-offer-2080",
    "https://offer.ntc.net.np/",
]


def clean(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def extract_links(soup) -> str:
    links = []
    for a in soup.find_all("a", href=True):
        href = a["href"]
        label = clean(a.get_text())
        if href.startswith("http") and label and len(label) > 2:
            links.append(f"{label}: {href}")
    return " | ".join(links[:30])


def generate_question(section: str, page_title: str) -> str:
    s = section.strip() if section else ""
    t = page_title.strip() if page_title else "Nepal Telecom"
    if not s or s.lower() in ["nt", "general", "welcome", ""]:
        return f"What information is available on {t}?"
    return f"What is the information about '{s}' from {t}?"


def scrape_page(url: str) -> list:
    try:
        
        resp = requests.get(url, headers=HEADERS, timeout=15, verify=False)
        if resp.status_code != 200:
            print(f"  ⚠️  Skipped {url} — HTTP {resp.status_code}")
            return []
    except Exception as e:
        print(f"  ⚠️  Could not fetch {url}: {str(e)[:100]}")
        return []

    soup = BeautifulSoup(resp.text, "html.parser")
    page_title = clean(soup.title.get_text()) if soup.title else url
    links_on_page = extract_links(soup)

    rows = []

    
    for details in soup.find_all("details"):
        summary = details.find("summary")
        if not summary:
            continue
        q_text = clean(summary.get_text())
        summary.extract()
        a_text = clean(details.get_text())
        if q_text and a_text and len(a_text) > 20:
            rows.append({
                "url": url, "page_title": page_title,
                "section": q_text[:80], "content_type": "faq",
                "question": q_text, "answer": a_text,
                "raw_text": a_text, "links_on_page": "",
            })

    
    for table in soup.find_all("table"):
        headers = [clean(th.get_text()) for th in table.find_all("th")]
        for tr in table.find_all("tr"):
            cells = [clean(td.get_text()) for td in tr.find_all("td")]
            if not cells:
                continue
            row_text = " | ".join(
                f"{h}: {c}" for h, c in zip(headers, cells) if c
            ) or " | ".join(cells)
            if len(row_text) < 15:
                continue
            rows.append({
                "url": url, "page_title": page_title,
                "section": headers[0] if headers else "Table",
                "content_type": "table",
                "question": generate_question(headers[0] if headers else "Table", page_title),
                "answer": row_text, "raw_text": row_text, "links_on_page": "",
            })

   
    main = soup.find("main") or soup.find("article") or soup.body
    if main:
        current_section = "General"
        buffer = []

        for tag in main.find_all(["h1", "h2", "h3", "h4", "p", "li"]):
            text = clean(tag.get_text())
            if not text or len(text) < 15:
                continue
            if tag.name in ["h1", "h2", "h3", "h4"]:
                if buffer:
                    combined = " ".join(buffer)[:1200]
                    rows.append({
                        "url": url, "page_title": page_title,
                        "section": current_section, "content_type": "paragraph",
                        "question": generate_question(current_section, page_title),
                        "answer": combined, "raw_text": combined,
                        "links_on_page": links_on_page,
                    })
                    buffer = []
                current_section = text[:80]
            else:
                buffer.append(text)

        if buffer:
            combined = " ".join(buffer)[:1200]
            rows.append({
                "url": url, "page_title": page_title,
                "section": current_section, "content_type": "paragraph",
                "question": generate_question(current_section, page_title),
                "answer": combined, "raw_text": combined,
                "links_on_page": links_on_page,
            })

    if not rows:
        text = clean(soup.get_text())[:1500]
        rows.append({
            "url": url, "page_title": page_title,
            "section": "General", "content_type": "paragraph",
            "question": f"What information is available on {page_title}?",
            "answer": text, "raw_text": text, "links_on_page": links_on_page,
        })

    print(f"  ✅  {url}  →  {len(rows)} rows")
    return rows


def main():
    all_rows = []

    print(f"📝 Loading {len(MANUAL_ROWS)} manual Q&A rows...")
    all_rows.extend(MANUAL_ROWS)

    print(f"\n🌐 Scraping {len(TARGET_URLS)} pages...\n")
    for url in TARGET_URLS:
        print(f"→ {url}")
        all_rows.extend(scrape_page(url))
        time.sleep(1.0)

    df = pd.DataFrame(all_rows)
    df = df.fillna("")
    df = df[df["answer"].str.len() > 30].reset_index(drop=True)
    df = df.drop_duplicates(subset=["url", "answer"]).reset_index(drop=True)

    out = "ntc_chatbot_v3.csv"
    df.to_csv(out, index=False, encoding="utf-8")
    print(f"\n✅  Done!  {len(df)} rows saved to {out}")
    print("\nRows per URL (top 15):")
    print(df["url"].value_counts().head(15).to_string())


if __name__ == "__main__":
    main()
