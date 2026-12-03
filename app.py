import streamlit as st
from src.rag import ask_ecorag, identify_waste
from PIL import Image

st.set_page_config(
    page_title="EcoRAG",
    page_icon="♻️",
    layout="wide",
    initial_sidebar_state="expanded"
)

if "history" not in st.session_state:
    st.session_state.history = []

if "questions" not in st.session_state:
    st.session_state.questions = 0

if "images" not in st.session_state:
    st.session_state.images = 0


st.markdown("""
<style>

:root {
/* Overriding Streamlit's own theme variable stops its default red
   from leaking into tab highlights, focus rings, sliders, etc. */
--primary-color: #245f4a;
--text-secondary: #46534b;
}

html, body, [class*="css"] {
font-family: Arial, sans-serif;
}

.stApp {
background: #f7f6f0;
color: #17251f;
}

/* SIDEBAR */

section[data-testid="stSidebar"] {
background: #edf4ee !important;
border-right: 1px solid #d8e1da;
}

section[data-testid="stSidebar"] * {
color: #17251f !important;
}

.sidebar-title {
font-size: 20px;
font-weight: 700;
margin-top: 10px;
margin-bottom: 4px;
}

.sidebar-subtitle {
font-size: 13px;
color: var(--text-secondary) !important;
margin-bottom: 40px;
}

.sidebar-heading {
font-size: 16px;
font-weight: 700;
margin-top: 30px;
margin-bottom: 22px;
}

.metric-box {
display: flex;
justify-content: space-between;
margin-bottom: 25px;
}

.metric-item {
width: 45%;
}

.metric-label {
font-size: 13px;
color: var(--text-secondary) !important;
}

.metric-value {
font-size: 32px;
margin-top: 8px;
color: #17251f !important;
}

.activity {
margin-top: 20px;
}

.activity-text {
color: var(--text-secondary) !important;
font-size: 13px;
}

.activity-entry {
border-top: 1px solid #d8e1da;
padding: 10px 0;
font-size: 13px;
}

.activity-entry .tag {
font-weight: 700;
color: #245f4a !important;
margin-right: 6px;
}


/* MAIN CONTENT */

.main-container {
max-width: 950px;
margin: auto;
}

.hero {
padding: 10px 0 20px 0;
}

.hero h1 {
font-size: 42px;
font-weight: 700;
margin-bottom: 8px;
color: #173b2d;
}

.hero p {
font-size: 16px;
line-height: 1.7;
color: var(--text-secondary);
max-width: 760px;
}


/* TABS */

.stTabs [data-baseweb="tab-list"] {
gap: 25px;
background: transparent !important;
border-bottom: none !important;
}

.stTabs [data-baseweb="tab"],
.stTabs [data-baseweb="tab"] * {
color: #245f4a !important;
background: transparent !important;
font-weight: 600 !important;
font-size: 14px !important;
border: none !important;
outline: none !important;
box-shadow: none !important;
}

.stTabs [data-baseweb="tab"] {
padding: 12px 0 !important;
}

.stTabs [data-baseweb="tab"]:focus,
.stTabs [data-baseweb="tab"]:focus-visible,
.stTabs [data-baseweb="tab"]:focus-within,
.stTabs [data-baseweb="tab"]:active {
outline: none !important;
outline-width: 0 !important;
box-shadow: none !important;
border-color: transparent !important;
}

.stTabs [data-baseweb="tab-list"]:focus,
.stTabs [data-baseweb="tab-list"]:focus-within {
outline: none !important;
box-shadow: none !important;
}

.stTabs [aria-selected="true"],
.stTabs [aria-selected="true"] * {
color: #245f4a !important;
font-weight: 700 !important;
}

.stTabs [data-baseweb="tab-highlight"] {
background-color: #f2c94c !important;
height: 3px !important;
}

.stTabs [data-baseweb="tab-border"] {
background-color: transparent !important;
height: 1px !important;
}


/* CARDS */

.card {
background: #ffffff;
border: 1px solid #dce3dd;
border-radius: 18px;
padding: 28px;
margin-top: 18px;
margin-bottom: 18px;
}

.card-title {
font-size: 19px;
font-weight: 700;
color: #17251f;
margin-bottom: 8px;
}

.card-text {
font-size: 14px;
color: var(--text-secondary);
}


/* TEXT AREA */

.stTextArea textarea {
background: #ffffff !important;
color: #17251f !important;
border: 1px solid #bfcac2 !important;
border-radius: 12px !important;
font-size: 15px !important;
}

.stTextArea textarea::placeholder {
color: var(--text-secondary) !important;
opacity: 0.85;
}

.stTextArea label {
color: var(--text-secondary) !important;
}


/* ALL BUTTONS */

.stButton > button {
background-color: #ffd43b !important;
color: #17251f !important;
border: 1px solid #d5ad12 !important;
border-radius: 10px !important;
min-height: 42px !important;
font-weight: 600 !important;
font-size: 14px !important;
}

.stButton > button p {
color: #17251f !important;
font-weight: 600 !important;
}

.stButton > button:hover {
background-color: #f5c400 !important;
color: #111111 !important;
border-color: #c49d00 !important;
}

.stButton > button:hover p {
color: #111111 !important;
}


/* GET GUIDANCE / IDENTIFY BUTTON */

div[data-testid="stButton"] button[kind="primary"] {
background-color: #246b50 !important;
color: white !important;
border: 1px solid #246b50 !important;
}

div[data-testid="stButton"] button[kind="primary"] p {
color: white !important;
}

div[data-testid="stButton"] button[kind="primary"]:hover {
background-color: #1c5841 !important;
color: white !important;
}


/* CLEAR HISTORY */

section[data-testid="stSidebar"] .stButton > button {
background-color: #ffffff !important;
color: #17251f !important;
border: 1px solid #cbd6cf !important;
}

section[data-testid="stSidebar"] .stButton > button p {
color: #17251f !important;
}


/* FILE UPLOADER */

[data-testid="stFileUploader"] {
background: #ffffff;
border-radius: 14px;
}

[data-testid="stFileUploader"] section {
border: 1px dashed #aebbb3 !important;
border-radius: 14px !important;
background: #ffffff !important;
}

[data-testid="stFileUploader"] * {
color: #17251f !important;
}

[data-testid="stFileUploader"] button,
[data-testid="stFileUploaderDropzone"] button,
[data-testid="stFileUploader"] [data-testid="stBaseButton-secondary"] {
background-color: #ffffff !important;
color: #17251f !important;
border: 1px solid #bfcac2 !important;
border-radius: 10px !important;
box-shadow: none !important;
}

[data-testid="stFileUploader"] button:hover,
[data-testid="stFileUploaderDropzone"] button:hover,
[data-testid="stFileUploader"] [data-testid="stBaseButton-secondary"]:hover {
background-color: #edf4ee !important;
border-color: #245f4a !important;
color: #17251f !important;
}


/* RESULT */

.result-card {
background: #ffffff;
border: 1px solid #dce3dd;
border-left: 5px solid #f2c94c;
border-radius: 14px;
padding: 22px;
margin-top: 20px;
}

.result-title {
font-size: 20px;
font-weight: 700;
color: #173b2d;
}

.result-text {
color: var(--text-secondary);
font-size: 14px;
}


/* STATS */

.stats-title {
font-size: 28px;
font-weight: 700;
color: #173b2d;
margin-top: 45px;
margin-bottom: 20px;
}

.stat-card {
background: #ffffff;
border: 1px solid #dce3dd;
border-radius: 15px;
padding: 22px;
}

.stat-number {
font-size: 30px;
font-weight: 700;
color: #245f4a;
}

.stat-label {
font-size: 13px;
color: var(--text-secondary);
margin-top: 5px;
}


/* FOOTER */

.footer {
text-align: center;
color: var(--text-secondary);
font-size: 12px;
padding: 50px 0 20px 0;
}

</style>
""", unsafe_allow_html=True)


# SIDEBAR

with st.sidebar:

    st.markdown("""
<div class="sidebar-title">♻️ EcoRAG</div>
<div class="sidebar-subtitle">AI-powered waste guidance</div>
""", unsafe_allow_html=True)

    st.markdown(
        '<div class="sidebar-heading">Session Overview</div>',
        unsafe_allow_html=True
    )

    st.markdown(f"""
<div class="metric-box">
<div class="metric-item">
<div class="metric-label">Questions</div>
<div class="metric-value">{st.session_state.questions}</div>
</div>
<div class="metric-item">
<div class="metric-label">Images</div>
<div class="metric-value">{st.session_state.images}</div>
</div>
</div>
""", unsafe_allow_html=True)

    st.markdown(
        '<div class="sidebar-heading">Recent Activity</div>',
        unsafe_allow_html=True
    )

    if not st.session_state.history:
        st.markdown(
            '<div class="activity-text">No activity yet.</div>',
            unsafe_allow_html=True
        )
    else:
        for entry in reversed(st.session_state.history[-6:]):
            tag = "Q" if entry["type"] == "question" else "I"
            st.markdown(f"""
<div class="activity-entry">
<span class="tag">{tag}</span>{entry["label"][:48]}
</div>
""", unsafe_allow_html=True)

    if st.button("Clear History", use_container_width=True):
        st.session_state.history = []
        st.session_state.questions = 0
        st.session_state.images = 0
        st.rerun()


# MAIN

st.markdown('<div class="main-container">', unsafe_allow_html=True)

st.markdown("""
<div class="hero">
<h1>EcoRAG</h1>
<p>
EcoRAG helps you understand how to dispose of everyday waste.
Ask a question or upload an image, and get practical guidance
based on environmental knowledge.
</p>
</div>
""", unsafe_allow_html=True)


tab1, tab2 = st.tabs([
    "Ask EcoRAG",
    "Identify Waste"
])


# ASK ECO RAG

with tab1:

    st.markdown("""
<div class="card">
<div class="card-title">
Ask about any waste item
</div>
<div class="card-text">
Describe an item and find out the correct way to dispose of it.
</div>
</div>
""", unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button(
            "Where should I throw a banana peel?",
            use_container_width=True
        ):
            st.session_state.question_input = "Where should I throw a banana peel?"

    with col2:
        if st.button(
            "How do I dispose of an old battery?",
            use_container_width=True
        ):
            st.session_state.question_input = "How do I dispose of an old battery?"

    with col3:
        if st.button(
            "Can pizza boxes be recycled?",
            use_container_width=True
        ):
            st.session_state.question_input = "Can pizza boxes be recycled?"

    question = st.text_area(
        "Your question",
        value=st.session_state.get("question_input", ""),
        height=100,
        placeholder="Example: How should I dispose of an old mobile phone?"
    )

    if st.button(
        "Get Guidance",
        type="primary",
        use_container_width=True
    ):

        if question.strip():

            with st.spinner("EcoRAG is thinking..."):

                try:
                    answer = ask_ecorag(question)

                    st.session_state.questions += 1

                    st.session_state.history.append({
                        "type": "question",
                        "label": question,
                        "answer": answer
                    })

                    st.markdown("""
<div class="result-card">
<div class="result-title">
🌱 EcoRAG Guidance
</div>
</div>
""", unsafe_allow_html=True)

                    st.write(answer)

                except Exception as e:

                    st.error(f"Unable to generate guidance: {e}")

        else:
            st.warning("Please enter a waste-related question.")


# IDENTIFY WASTE

with tab2:

    st.markdown("""
<div class="card">
<div class="card-title">
Identify a waste item
</div>
<div class="card-text">
Upload an image and EcoRAG will identify the waste item
and provide disposal guidance.
</div>
</div>
""", unsafe_allow_html=True)

    uploaded_image = st.file_uploader(
        "Upload an image",
        type=["jpg", "jpeg", "png"],
        label_visibility="visible"
    )

    if uploaded_image:

        st.image(
            uploaded_image,
            caption="Uploaded waste item",
            use_container_width=True
        )

        if st.button(
            "Identify Waste",
            type="primary",
            use_container_width=True
        ):

            with st.spinner("Analyzing image..."):

                try:

                    image = Image.open(uploaded_image)

                    identified_item = identify_waste(image)

                    st.markdown(f"""
                <div class="result-card">
                <div class="result-title">
                ♻️ Identified Waste
                </div>
                <div style="font-size:24px; font-weight:700; color:#245f4a; margin-top:12px;">
                {identified_item}
                </div>
                </div>
                """, unsafe_allow_html=True)

                    with st.spinner("Checking disposal guidance..."):

                        disposal_answer = ask_ecorag(
                            f"Where should I throw or dispose of {identified_item}?"
                        )

                    st.markdown("""
                <div class="result-card">
                <div class="result-title">
                🌱 EcoRAG Guidance
                </div>
                </div>
                """, unsafe_allow_html=True)

                    st.write(disposal_answer)

                    st.session_state.images += 1

                    st.session_state.history.append({
                        "type": "image",
                        "label": identified_item,
                        "answer": disposal_answer
                    })

                except Exception as e:

                    st.error(f"Unable to identify the image: {e}")


# STATS

st.markdown(
    '<div class="stats-title">Your Environmental Activity</div>',
    unsafe_allow_html=True
)

stat1, stat2, stat3 = st.columns(3)

with stat1:
    st.markdown(f"""
<div class="stat-card">
<div class="stat-number">{st.session_state.questions}</div>
<div class="stat-label">Questions Asked</div>
</div>
""", unsafe_allow_html=True)

with stat2:
    st.markdown(f"""
<div class="stat-card">
<div class="stat-number">{st.session_state.images}</div>
<div class="stat-label">Items Identified</div>
</div>
""", unsafe_allow_html=True)

with stat3:
    total = st.session_state.questions + st.session_state.images

    st.markdown(f"""
<div class="stat-card">
<div class="stat-number">{total}</div>
<div class="stat-label">Eco Actions</div>
</div>
""", unsafe_allow_html=True)


st.markdown("""
<div class="footer">
EcoRAG • AI for Sustainable Waste Management
</div>
""", unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)