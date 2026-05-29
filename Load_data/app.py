from search import search
import re
import ollama
import streamlit as st

st.set_page_config(
    page_title="NTC Assistant",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 1.5rem !important; }

section[data-testid="stSidebar"] {
    background: #003087 !important;
    min-width: 270px !important;
    max-width: 270px !important;
}
section[data-testid="stSidebar"] * { color: white !important; }

div[data-testid="stSidebar"] div[data-testid="stButton"] > button {
    background: rgba(255,255,255,0.08) !important;
    border: 1px solid rgba(255,255,255,0.2) !important;
    border-radius: 10px !important;
    color: white !important;
    text-align: left !important;
    width: 100% !important;
    padding: 8px 12px !important;
    margin-bottom: 4px !important;
    transition: 0.15s;
}
div[data-testid="stSidebar"] div[data-testid="stButton"] > button:hover {
    background: rgba(255,255,255,0.18) !important;
    border-color: rgba(255,255,255,0.5) !important;
}

/* Three bouncing dots only */
@keyframes bounce {
    0%, 80%, 100% { transform: translateY(0);   opacity: 0.4; }
    40%           { transform: translateY(-6px); opacity: 1;   }
}
.dots {
    display: flex;
    align-items: center;
    gap: 5px;
    padding: 10px 2px;
}
.dots span {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #003087;
    animation: bounce 1.2s ease-in-out infinite;
}
.dots span:nth-child(2) { animation-delay: 0.2s; }
.dots span:nth-child(3) { animation-delay: 0.4s; }

ul { margin-top: 0.3rem !important; margin-bottom: 0.3rem !important; }
li { margin-bottom: 0.25rem !important; }
</style>
""", unsafe_allow_html=True)

# ── Session state ─────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "pending_query" not in st.session_state:
    st.session_state.pending_query = None
if "query_cache" not in st.session_state:
    st.session_state.query_cache = {}

SAMPLES = [
    "How do I recharge my NTC number?",
    "Who is the chairman of Nepal Telecom?",
    "What are the FTTH internet packages?",
    "How do I check my NTC balance?",
    "Who are the members of Board of Directors of Nepal Telecom?",
    "How do I activate international roaming?",
    "What is the NTC customer care number?",
    "How do I register for a self-care account?",
]

DOTS_HTML = """
<div class="dots">
    <span></span><span></span><span></span>
</div>
"""

# ── Sidebar ───────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 📡 NTC Assistant")
    st.divider()
    st.markdown("### 💡 Try asking:")

    for q in SAMPLES:
        if st.button(q, key=q):
            st.session_state.pending_query = q
            st.rerun()

    st.divider()
    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.session_state.query_cache = {}
        st.session_state.pending_query = None
        st.rerun()

# ── Header ────────────────────────────────────────────────
st.title("📡 Nepal Telecom Chatbot")
st.caption("Ask me anything about NTC services, packages, and support.")
st.divider()


# ── Format helpers ────────────────────────────────────────

def should_be_list(text: str) -> bool:
    """
    Returns True if the text looks like a list that should use bullet points.
    Works on partial (mid-stream) text too.
    """
    lines = [l.strip() for l in text.splitlines() if l.strip()]

    # Single line — check pipe separation
    if len(lines) == 1:
        return " | " in text and len(text.split(" | ")) >= 2

    # Multiple lines — check patterns
    bullet_lines = sum(1 for l in lines if re.match(r'^[-*•]\s+', l))
    numbered_lines = sum(1 for l in lines if re.match(r'^\d+[.)]\s*', l))
    # Lines like "Chairman: Mrs X" or "25 Mbps - Rs. 1,000"
    structured = sum(1 for l in lines if
                     re.match(r'^[A-Z][^.!?]{2,40}:', l) or
                     (re.search(r'\s-\s', l) and len(l) < 120))

    return bullet_lines >= 1 or numbered_lines >= 2 or structured >= 2


def convert_to_bullets(text: str) -> str:
    """Convert any list-like text into clean markdown bullet lines."""

    # Pipe separated on single line
    if " | " in text and "\n" not in text:
        items = [i.strip() for i in text.split(" | ") if i.strip()]
        return "\n".join(f"- {i}" for i in items)

    lines = [l.strip() for l in text.splitlines() if l.strip()]
    result = []
    for line in lines:
        # Already a bullet
        if re.match(r'^[-*•]\s+', line):
            result.append(line if line.startswith("- ") else "- " + line[2:])
        # Numbered line → bullet
        elif re.match(r'^\d+[.)]\s*', line):
            result.append("- " + re.sub(r'^\d+[.)]\s*', '', line))
        # Structured line (keep as-is but prefix with bullet)
        else:
            result.append(f"- {line}")
    return "\n".join(result)


def render_text(text: str, cursor: bool = False) -> str:
    """
    Smart formatter:
    - If text is a list → convert to bullet points
    - If text is a paragraph → leave as-is
    Appends ▌ cursor when streaming.
    """
    text = text.strip()
    if not text:
        return ""

    if should_be_list(text):
        formatted = convert_to_bullets(text)
    else:
        formatted = text

    return formatted + ("▌" if cursor else "")


# ── Prompt builder ────────────────────────────────────────

def build_prompt(question: str, context: str):
    system = (
        "You are a Nepal Telecom customer support assistant.\n\n"
        "Rules:\n"
        "1. Answer ONLY from the provided context.\n"
        "2. Do NOT write Q:, A:, CONTEXT:, or repeat the question.\n"
        "3. Copy all names EXACTLY as written — do not change spelling or script.\n"
        "4. For lists of people, members, packages, or steps:\n"
        "   Start each item on its own line beginning with '- '\n"
        "   Example: - Chairman: Mrs. X\n"
        "5. For single-fact or short answers, write one plain sentence.\n"
        "6. If the answer is not in the context say:\n"
        "   I don't have that information. Please visit ntc.net.np or call 1498."
    )
    user = f"CONTEXT:\n{context}\n\nQUESTION:\n{question}"
    return [
        {"role": "system", "content": system},
        {"role": "user",   "content": user},
    ]


# ── Answer generator ──────────────────────────────────────

def generate_answer(question: str, placeholder) -> str:
    """
    Streams answer into placeholder (single st.empty()).
    Dots animation is already shown in placeholder before this is called.
    First token replaces the dots. One slot only — no duplicate possible.
    """
    context = search(question, limit=3)
    if not context.strip():
        context = "No relevant information found."

    messages = build_prompt(question, context)
    collected = ""

    stream = ollama.chat(
        model="llama3.2:3b",
        messages=messages,
        stream=True,
        options={
            "temperature": 0.05,
            "top_p":       0.8,
            "top_k":       20,
            "repeat_penalty": 1.15,
            "num_predict": 400,
            "stop": ["QUESTION:", "Q:", "CONTEXT:", "User:"],
        },
    )

    for chunk in stream:
        token = chunk.get("message", {}).get("content", "")
        if token:
            collected += token
            # Live update: smart format with cursor
            placeholder.markdown(render_text(collected, cursor=True))

    collected = collected.strip()
    if not collected:
        collected = (
            "I don't have that information. "
            "Please visit ntc.net.np or call 1498."
        )

    # Final render: no cursor
    final = render_text(collected, cursor=False)
    placeholder.markdown(final)
    return final


# ── Render completed history ──────────────────────────────
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ── Handle pending query ──────────────────────────────────
new_query = None
if st.session_state.pending_query:
    new_query = st.session_state.pending_query
    st.session_state.pending_query = None

if new_query:
    with st.chat_message("user"):
        st.markdown(new_query)
    st.session_state.messages.append({"role": "user", "content": new_query})

    cache_key = new_query.strip().lower()

    with st.chat_message("assistant"):
        if cache_key in st.session_state.query_cache:
            answer = st.session_state.query_cache[cache_key]
            st.markdown(answer)
        else:
            # ONE placeholder — dots first, answer streams into same slot
            placeholder = st.empty()
            placeholder.markdown(DOTS_HTML, unsafe_allow_html=True)
            answer = generate_answer(new_query, placeholder)
            st.session_state.query_cache[cache_key] = answer

    st.session_state.messages.append({"role": "assistant", "content": answer})

# ── Chat input ────────────────────────────────────────────
user_input = st.chat_input("Ask about NTC services...")
if user_input:
    st.session_state.pending_query = user_input
    st.rerun()
