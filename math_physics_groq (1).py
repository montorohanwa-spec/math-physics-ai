import streamlit as st
from groq import Groq

# --- CONFIGURATION ---
st.set_page_config(
    page_title="EduBot - Math & Physics",
    page_icon="📐",
    layout="centered"
)

# --- SECURE API KEY HANDLING ---
# This looks for the key in the Cloud Secrets.
try:
    API_KEY = st.secrets["GROQ_API_KEY"]
except:
    # If you are running locally, it warns you.
    st.error("⚠️ API Key not found! Please set it in Streamlit Secrets.")
    st.stop()

# --- HELPER FUNCTION (To clean the text output) ---
def parse_groq_stream(stream):
    for chunk in stream:
        if chunk.choices:
            if chunk.choices[0].delta.content is not None:
                yield chunk.choices[0].delta.content

# --- INITIALIZE CLIENT ---
client = Groq(api_key=API_KEY)

# --- SYSTEM PROMPT (The Brain) ---
system_instruction = """
You are a friendly but strict AI Tutor for Mathematics and Physics.

1. **SCOPE:** You ONLY answer questions about Math and Physics. 
2. **REFUSAL:** If a user asks about anything else (coding, history, writing), politely refuse.
3. **FORMATTING:** Use LaTeX formatting for all math equations. Example: use $E=mc^2$ instead of E=mc^2.
4. **PEDAGOGY:** Do not just give the answer. Explain the steps clearly.
5. **ENGAGEMENT:** After every answer, ask a follow-up question to check understanding.
"""

# --- SESSION STATE ---
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": system_instruction}
    ]

# --- SIDEBAR UI ---
with st.sidebar:
    st.header("🧠 EduBot Settings")
    st.write("This tutor is restricted to **Mathematics** and **Physics**.")
    st.divider()
    if st.button("🗑️ Reset Conversation", use_container_width=True):
        st.session_state.messages = []
        # Re-inject the system prompt after clearing
        st.session_state.messages.append({"role": "system", "content": system_instruction})
        st.rerun()

# --- MAIN CHAT INTERFACE ---
st.title("🎓 Math & Physics Tutor")
st.caption("Real-time AI Feedback • Powered by Groq")

# Display chat messages
for message in st.session_state.messages:
    if message["role"] != "system":
        avatar = "🧑‍🎓" if message["role"] == "user" else "🤖"
        with st.chat_message(message["role"], avatar=avatar):
            st.markdown(message["content"])

# --- CHAT INPUT & LOGIC ---
if prompt := st.chat_input("Type your math or physics question here..."):
    
    # 1. Show User Message
    with st.chat_message("user", avatar="🧑‍🎓"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # 2. Generate Response
    with st.chat_message("assistant", avatar="🤖"):
        try:
            stream = client.chat.completions.create(
                model="llama-3.3-70b-versatile", 
                messages=st.session_state.messages,
                stream=True,
                temperature=0.6 
            )
            
            # Use the Helper Function to fix the JSON issue
            response = st.write_stream(parse_groq_stream(stream))
            
            st.session_state.messages.append({"role": "assistant", "content": response})
        
        except Exception as e:
            st.error(f"Connection Error: {e}")