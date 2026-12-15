
import streamlit as st
import plotly.express as px
from datetime import datetime
from urllib.parse import urlsplit

from api_client import check_api_health, scan_url


# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="Link Guardian",
    page_icon="🛡️",
    layout="wide"
)


# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>

.stApp {
    background:
        radial-gradient(circle at 15% 10%, #102b50 0%, transparent 35%),
        linear-gradient(135deg, #07111f, #0b1728 55%, #101d32);
    color: #f1f5f9;
}

[data-testid="stSidebar"] {
    display: none;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1250px;
}

h1, h2, h3 {
    color: #f8fafc;
}

p {
    color: #aabbd0;
}

div.stButton > button {
    background: linear-gradient(90deg, #0878e8, #00b4d8);
    color: white;
    border: none;
    border-radius: 9px;
    padding: 0.55rem 1.5rem;
    font-weight: 600;
    width: 100%;
}

div.stButton > button:hover {
    border: 1px solid #5bc8ff;
    color: white;
}

[data-testid="stMetric"] {
    background: rgba(18, 39, 65, 0.75);
    border: 1px solid #263e5b;
    padding: 18px;
    border-radius: 12px;
}

.result-card {
    background: rgba(18, 39, 65, 0.8);
    border: 1px solid #294766;
    padding: 22px;
    border-radius: 14px;
    margin-top: 15px;
}

.warning-card {
    background: rgba(120, 75, 15, 0.18);
    border: 1px solid #946b32;
    padding: 16px;
    border-radius: 10px;
    margin-top: 15px;
}

.footer {
    text-align: center;
    color: #71849c;
    padding: 25px;
}

</style>
""", unsafe_allow_html=True)


# ---------------- SESSION STATE ----------------

if "history" not in st.session_state:
    st.session_state.history = []

if "last_result" not in st.session_state:
    st.session_state.last_result = None


# ---------------- HEADER ----------------

st.markdown("# 🛡️ LINK GUARDIAN")

st.markdown(
    "### AI-Powered Phishing Website Detection System"
)

st.caption(
    "Analyze suspicious URLs using Machine Learning."
)

st.divider()


# ---------------- API STATUS ----------------

health = check_api_health()

if health and health.get("model_loaded"):

    st.success("● Backend Connected | ML Model Active")

elif health:

    st.warning("Backend is running, but the ML model is unavailable.")

else:

    st.error("Backend is offline. Please start the FastAPI server.")


st.markdown("""
<div class="warning-card">
<b>Security Notice:</b>
Link Guardian provides ML-based URL predictions, not guaranteed
website verification. A legitimate website may be incorrectly
flagged, and a phishing website may go undetected.
Do not enter passwords or personal information on unfamiliar websites.
</div>
""", unsafe_allow_html=True)


# ---------------- NAVIGATION ----------------

page = st.radio(
    "Navigation",
    [
        "Dashboard",
        "URL Scanner",
        "Analytics",
        "Scan History"
    ],
    horizontal=True,
    label_visibility="collapsed"
)

st.divider()


# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.subheader("Welcome to Link Guardian")

    st.write(
        "Your intelligent website security assistant. "
        "Analyze URLs and identify potentially suspicious websites."
    )

    total_scans = len(st.session_state.history)

    phishing_count = sum(
        item["prediction"] == "Phishing"
        for item in st.session_state.history
    )

    legitimate_count = total_scans - phishing_count

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Scans", total_scans)
    col2.metric("Potential Phishing", phishing_count)
    col3.metric("Classified Legitimate", legitimate_count)

    st.markdown("### What Link Guardian Offers")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        <div class="result-card">
        <h3>🔍 URL Scanner</h3>
        <p>Analyze URL characteristics using a trained
        Machine Learning model.</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="result-card">
        <h3>📊 Security Analytics</h3>
        <p>Explore scanning activity and URL classification statistics.</p>
        </div>
        """, unsafe_allow_html=True)


# ---------------- URL SCANNER ----------------

elif page == "URL Scanner":

    st.subheader("Website Security Scanner")

    st.write(
        "Enter a website URL below to analyze its characteristics."
    )

    url = st.text_input(
        "Website URL",
        placeholder="https://example.com"
    )

    if st.button("🔍 Scan Website"):

        cleaned_url = url.strip()

        if not cleaned_url:

            st.warning("Please enter a website URL.")

        else:

            parsed_url = urlsplit(
                cleaned_url if "://" in cleaned_url
                else "https://" + cleaned_url
            )

            if (
                parsed_url.scheme not in ("http", "https")
                or not parsed_url.hostname
                or "." not in parsed_url.hostname
            ):

                st.warning("Please enter a valid website URL.")

            elif not health or not health.get("model_loaded"):

                st.error("Backend or ML model is unavailable.")

            else:

                with st.spinner("Analyzing URL with Machine Learning..."):

                    result = scan_url(cleaned_url)

                if not isinstance(result, dict) or "error" in result:

                    error_message = (
                        result.get("error", "Unexpected API response.")
                        if isinstance(result, dict)
                        else "Unexpected API response."
                    )

                    st.error(f"Scan failed: {error_message}")

                else:

                    st.session_state.last_result = result

                    st.session_state.history.insert(
                        0,
                        {
                            **result,
                            "time": datetime.now().strftime(
                                "%d %b %Y, %I:%M:%S %p"
                            )
                        }
                    )

    result = st.session_state.last_result

    if result:

        st.divider()

        st.subheader("Scan Result")

        if result["prediction"] == "Phishing":

            st.error("⚠️ Potential Phishing Website")

            st.write(
                "The model identified suspicious URL characteristics. "
                "Avoid entering sensitive information unless you "
                "independently verify the website."
            )

        else:

            st.success("Website Classified as Legitimate")

            st.write(
                "The model classified this URL as legitimate. "
                "This does not guarantee that the website is safe."
            )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Model Prediction",
            result["prediction"]
        )

        col2.metric(
            "Model Confidence",
            f"{result['confidence'] * 100:.2f}%"
        )

        col3.metric(
            "Estimated Risk",
            result["risk_level"]
        )

        st.markdown("**Scanned URL**")

        st.code(result["url"])

        st.caption(
            "Model confidence represents the model's prediction score. "
            "It is not a verified probability of website safety."
        )


# ---------------- ANALYTICS ----------------

elif page == "Analytics":

    st.subheader("Scanning Analytics")

    history = st.session_state.history

    if not history:

        st.info("No scan records available yet. Scan some URLs first.")

    else:

        total = len(history)

        phishing = sum(
            item["prediction"] == "Phishing"
            for item in history
        )

        legitimate = total - phishing

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Scans", total)
        col2.metric("Potential Phishing", phishing)
        col3.metric("Classified Legitimate", legitimate)

        chart_data = {
            "Category": ["Phishing", "Legitimate"],
            "Count": [phishing, legitimate]
        }

        fig = px.pie(
            chart_data,
            names="Category",
            values="Count",
            hole=0.55,
            title="URL Classification Distribution"
        )

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="white"
        )

        st.plotly_chart(fig, use_container_width=True)


# ---------------- SCAN HISTORY ----------------

elif page == "Scan History":

    st.subheader("Recent Scan History")

    history = st.session_state.history

    if not history:

        st.info("No scan history available.")

    else:

        if st.button("Clear Scan History"):

            st.session_state.history = []
            st.session_state.last_result = None
            st.rerun()

        for item in history:

            with st.container(border=True):

                col1, col2 = st.columns([3, 1])

                with col1:

                    st.write(f"**{item['url']}**")

                    st.caption(item["time"])

                with col2:

                    if item["prediction"] == "Phishing":

                        st.error("Phishing")

                    else:

                        st.success("Legitimate")

                st.caption(
                    f"Model Confidence: {item['confidence'] * 100:.2f}%"
                )


# ---------------- FOOTER ----------------

st.markdown("---")

st.markdown(
    '<div class="footer">'
    '🛡️ Link Guardian | AI-Based Phishing URL Detection'
    '</div>',
    unsafe_allow_html=True
)
