import streamlit as st
import pickle
import pandas as pd

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------
st.set_page_config(
    page_title="Churn Radar",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------------------------------
# DESIGN SYSTEM (pure CSS, no React / no extra libraries)
# Palette: Ink #14213D | Paper #F3F5F9 | Surface #FFFFFF
#          Teal #0F766E | Amber #B45309 | Red #B91C1C
# --------------------------------------------------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&display=swap');

:root {
    --ink: #14213D;
    --ink-soft: #4B5877;
    --paper: #F3F5F9;
    --surface: #FFFFFF;
    --line: #DDE2EC;
    --teal: #0F766E;
    --teal-dark: #0B5F58;
    --teal-tint: #E3F3F1;
    --amber: #B45309;
    --amber-tint: #FEF1DC;
    --red: #B91C1C;
    --red-tint: #FDE8E8;
    --green: #15803D;
    --green-tint: #E3F5E9;
}

html, body, .stApp, [class*="st-"] {
    font-family: 'IBM Plex Sans', system-ui, sans-serif;
}

/* hide default chrome */
#MainMenu, footer, header[data-testid="stHeader"] { visibility: hidden; height: 0; }
.block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 1180px; }

.stApp { background: var(--paper); color: var(--ink); }

/* ---------- sidebar ---------- */
[data-testid="stSidebar"] { background: var(--ink); }
[data-testid="stSidebar"] * { color: #E6EAF4; }
[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,.14); }
.brand { font-size: 22px; font-weight: 700; letter-spacing: -.01em; color: #fff; }
.brand-sub { font-size: 13px; color: #A9B4CF; margin-top: 2px; }

[data-testid="stSidebar"] [role="radiogroup"] { gap: 6px; }
[data-testid="stSidebar"] [role="radiogroup"] label {
    padding: 10px 14px; border-radius: 8px; width: 100%;
    transition: background .15s;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover { background: rgba(255,255,255,.08); }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background: var(--teal);
}
[data-testid="stSidebar"] [role="radiogroup"] label > div:first-child { display: none; }

/* ---------- typography ---------- */
.page-title { font-size: 34px; font-weight: 700; letter-spacing: -.02em; color: var(--ink); margin: 0; }
.page-sub { font-size: 16px; color: var(--ink-soft); margin: 6px 0 26px; max-width: 62ch; line-height: 1.5; }
h2, h3 { color: var(--ink) !important; letter-spacing: -.01em; }

/* ---------- panels ---------- */
.panel {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 10px;
    padding: 22px 24px;
}
.panel h4 { margin: 0 0 6px; font-size: 17px; color: var(--ink); }
.panel p  { margin: 0; color: var(--ink-soft); line-height: 1.55; font-size: 15px; }

.stat {
    background: var(--surface);
    border: 1px solid var(--line);
    border-left: 4px solid var(--teal);
    border-radius: 10px;
    padding: 18px 22px;
}
.stat-label { color: var(--ink-soft); font-size: 14px; }
.stat-value { color: var(--ink); font-size: 26px; font-weight: 700; margin-top: 2px; }

.flow { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }
.flow .panel { border-top: 3px solid var(--teal); }

/* ---------- form ---------- */
[data-testid="stForm"] {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: 26px 28px;
}
[data-testid="stForm"] label p { color: var(--ink); font-weight: 500; font-size: 14px; }
[data-baseweb="select"] > div, [data-baseweb="input"] > div, [data-testid="stNumberInput"] input {
    background: var(--paper) !important;
    border-color: var(--line) !important;
    color: var(--ink) !important;
    border-radius: 8px !important;
}
.form-section {
    font-size: 18px; font-weight: 600; color: var(--ink);
    margin: 6px 0 2px;
}
.form-hint { color: var(--ink-soft); font-size: 14px; margin-bottom: 12px; }

/* ---------- buttons ---------- */
div.stButton > button, [data-testid="stFormSubmitButton"] > button {
    background: var(--teal); color: #fff; border: none;
    border-radius: 8px; padding: 12px 26px; font-weight: 600; font-size: 15px;
    transition: background .15s;
}
div.stButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover {
    background: var(--teal-dark); color: #fff;
}
div.stButton > button:focus-visible, [data-testid="stFormSubmitButton"] > button:focus-visible {
    outline: 3px solid #7CC4BC; outline-offset: 2px;
}

/* ---------- result: risk gauge ---------- */
.result {
    display: grid; grid-template-columns: 240px 1fr; gap: 32px; align-items: center;
    background: var(--surface); border: 1px solid var(--line);
    border-radius: 12px; padding: 28px 30px; margin-top: 8px;
}
.gauge {
    width: 210px; height: 210px; border-radius: 50%;
    display: grid; place-items: center;
    animation: sweep .9s ease-out;
}
.gauge-inner {
    width: 154px; height: 154px; border-radius: 50%; background: var(--surface);
    display: flex; flex-direction: column; align-items: center; justify-content: center;
}
.gauge-num { font-size: 40px; font-weight: 700; color: var(--ink); line-height: 1; }
.gauge-cap { font-size: 13px; color: var(--ink-soft); margin-top: 4px; }

@keyframes sweep { from { transform: rotate(-90deg); opacity: 0; } to { transform: rotate(0); opacity: 1; } }
@media (prefers-reduced-motion: reduce) { .gauge { animation: none; } }

.badge { display: inline-block; padding: 5px 12px; border-radius: 999px; font-size: 14px; font-weight: 600; }
.badge.low  { background: var(--green-tint); color: var(--green); }
.badge.mid  { background: var(--amber-tint); color: var(--amber); }
.badge.high { background: var(--red-tint);   color: var(--red); }

.verdict { font-size: 26px; font-weight: 700; color: var(--ink); margin: 12px 0 6px; letter-spacing: -.01em; }
.verdict-sub { color: var(--ink-soft); font-size: 15px; line-height: 1.55; max-width: 52ch; }

.tips { margin-top: 18px; }
.tip {
    background: var(--surface); border: 1px solid var(--line);
    border-radius: 10px; padding: 14px 18px; margin-bottom: 10px;
    color: var(--ink); font-size: 15px; line-height: 1.5;
}
.tip b { color: var(--teal-dark); }

@media (max-width: 760px) {
    .result { grid-template-columns: 1fr; justify-items: center; text-align: center; }
    .flow { grid-template-columns: 1fr; }
}
</style>
""",
    unsafe_allow_html=True,
)

# --------------------------------------------------
# LOAD MODEL
# --------------------------------------------------
@st.cache_resource
def load_model():
    with open("models/churn_model.pkl", "rb") as f:
        return pickle.load(f)


model = load_model()

# --------------------------------------------------
# NAVIGATION (state-driven so buttons can switch pages)
# --------------------------------------------------
PAGES = ["Overview", "Predict churn", "About"]

if "page" not in st.session_state:
    st.session_state["page"] = PAGES[0]


def go_to(name: str):
    st.session_state["page"] = name


with st.sidebar:
    st.markdown(
        '<div class="brand">Churn Radar</div>'
        '<div class="brand-sub">Customer retention predictions</div>',
        unsafe_allow_html=True,
    )
    st.divider()
    st.radio("Menu", PAGES, key="page", label_visibility="collapsed")
    st.divider()
    st.caption("Powered by a trained scikit-learn model.")

page = st.session_state["page"]


def header(title: str, subtitle: str):
    st.markdown(
        f'<h1 class="page-title">{title}</h1><p class="page-sub">{subtitle}</p>',
        unsafe_allow_html=True,
    )


# --------------------------------------------------
# OVERVIEW
# --------------------------------------------------
if page == "Overview":
    header(
        "Know who is about to leave",
        "Enter a customer's plan and billing details. The model estimates how likely "
        "they are to cancel and suggests what to do about it.",
    )

    c1, c2, c3 = st.columns(3)
    c1.markdown(
        '<div class="stat"><div class="stat-label">Model status</div>'
        '<div class="stat-value">Loaded</div></div>',
        unsafe_allow_html=True,
    )
    c2.markdown(
        '<div class="stat"><div class="stat-label">Inputs needed</div>'
        '<div class="stat-value">19 fields</div></div>',
        unsafe_allow_html=True,
    )
    c3.markdown(
        '<div class="stat"><div class="stat-label">Output</div>'
        '<div class="stat-value">Churn probability</div></div>',
        unsafe_allow_html=True,
    )

    st.write("")
    st.subheader("How it works")
    st.markdown(
        """
<div class="flow">
  <div class="panel"><h4>Describe the customer</h4>
  <p>Fill in personal details, the services they use and how they pay.</p></div>
  <div class="panel"><h4>Get a risk score</h4>
  <p>The model returns a churn probability and a low, medium or high risk level.</p></div>
  <div class="panel"><h4>Act on it</h4>
  <p>Read the suggested retention steps based on this customer's profile.</p></div>
</div>
""",
        unsafe_allow_html=True,
    )

    st.write("")
    st.button("Predict a customer", on_click=go_to, args=("Predict churn",))

# --------------------------------------------------
# PREDICT
# --------------------------------------------------
elif page == "Predict churn":
    header(
        "Predict churn",
        "Fill in the customer's details, then select Predict churn at the bottom.",
    )

    with st.form("customer_prediction_form"):

        st.markdown(
            '<div class="form-section">Customer profile</div>'
            '<div class="form-hint">Who the customer is.</div>',
            unsafe_allow_html=True,
        )
        c1, c2, c3, c4 = st.columns(4)
        gender = c1.selectbox("Gender", ["Male", "Female"])
        SeniorCitizen = c2.selectbox(
            "Senior citizen", [0, 1], format_func=lambda x: "Yes" if x else "No"
        )
        Partner = c3.selectbox("Partner", ["Yes", "No"])
        Dependents = c4.selectbox("Dependents", ["Yes", "No"])

        tenure = st.number_input("Tenure (months)", min_value=0, max_value=100, value=12)

        st.divider()
        st.markdown(
            '<div class="form-section">Services</div>'
            '<div class="form-hint">What the customer currently subscribes to.</div>',
            unsafe_allow_html=True,
        )
        c1, c2, c3 = st.columns(3)
        PhoneService = c1.selectbox("Phone service", ["Yes", "No"])
        MultipleLines = c2.selectbox("Multiple lines", ["Yes", "No", "No phone service"])
        InternetService = c3.selectbox("Internet service", ["DSL", "Fiber optic", "No"])

        c1, c2, c3 = st.columns(3)
        OnlineSecurity = c1.selectbox("Online security", ["Yes", "No", "No internet service"])
        OnlineBackup = c2.selectbox("Online backup", ["Yes", "No", "No internet service"])
        DeviceProtection = c3.selectbox("Device protection", ["Yes", "No", "No internet service"])

        c1, c2, c3 = st.columns(3)
        TechSupport = c1.selectbox("Tech support", ["Yes", "No", "No internet service"])
        StreamingTV = c2.selectbox("Streaming TV", ["Yes", "No", "No internet service"])
        StreamingMovies = c3.selectbox("Streaming movies", ["Yes", "No", "No internet service"])

        st.divider()
        st.markdown(
            '<div class="form-section">Billing</div>'
            '<div class="form-hint">Contract terms and what they pay.</div>',
            unsafe_allow_html=True,
        )
        c1, c2 = st.columns(2)
        Contract = c1.selectbox("Contract", ["Month-to-month", "One year", "Two year"])
        PaperlessBilling = c2.selectbox("Paperless billing", ["Yes", "No"])

        PaymentMethod = st.selectbox(
            "Payment method",
            [
                "Electronic check",
                "Mailed check",
                "Bank transfer (automatic)",
                "Credit card (automatic)",
            ],
        )

        c1, c2 = st.columns(2)
        MonthlyCharges = c1.number_input("Monthly charges", min_value=0.0, value=50.0)
        TotalCharges = c2.number_input("Total charges", min_value=0.0, value=600.0)

        submitted = st.form_submit_button("Predict churn", use_container_width=True)

    # ---------------- prediction logic (unchanged) ----------------
    if submitted:

        TotalServices = sum(
            [
                PhoneService == "Yes",
                MultipleLines == "Yes",
                OnlineSecurity == "Yes",
                OnlineBackup == "Yes",
                DeviceProtection == "Yes",
                TechSupport == "Yes",
                StreamingTV == "Yes",
                StreamingMovies == "Yes",
            ]
        )

        HasInternet = int(InternetService != "No")
        HasContract = int(Contract != "Month-to-month")
        AverageMonthlyValue = TotalCharges / max(tenure, 1)

        TenureGroup = "New" if tenure <= 12 else "Medium" if tenure <= 36 else "Long"
        MonthlyChargePerService = MonthlyCharges / max(TotalServices, 1)

        customer = pd.DataFrame(
            [
                {
                    "gender": gender,
                    "SeniorCitizen": SeniorCitizen,
                    "Partner": Partner,
                    "Dependents": Dependents,
                    "tenure": tenure,
                    "PhoneService": PhoneService,
                    "MultipleLines": MultipleLines,
                    "InternetService": InternetService,
                    "OnlineSecurity": OnlineSecurity,
                    "OnlineBackup": OnlineBackup,
                    "DeviceProtection": DeviceProtection,
                    "TechSupport": TechSupport,
                    "StreamingTV": StreamingTV,
                    "StreamingMovies": StreamingMovies,
                    "Contract": Contract,
                    "PaperlessBilling": PaperlessBilling,
                    "PaymentMethod": PaymentMethod,
                    "MonthlyCharges": MonthlyCharges,
                    "TotalCharges": TotalCharges,
                    "TotalServices": TotalServices,
                    "HasInternet": HasInternet,
                    "HasContract": HasContract,
                    "AverageMonthlyValue": AverageMonthlyValue,
                    "TenureGroup": TenureGroup,
                    "MonthlyChargePerService": MonthlyChargePerService,
                }
            ]
        )

        prediction = model.predict(customer)[0]
        probability = (
            float(model.predict_proba(customer)[0][1])
            if hasattr(model, "predict_proba")
            else None
        )

        # ---------------- result display ----------------
        st.write("")
        st.subheader("Result")

        churn = prediction == 1
        pct = probability * 100 if probability is not None else (100 if churn else 0)

        if pct < 30:
            level, css, color = "Low risk", "low", "#15803D"
        elif pct < 60:
            level, css, color = "Medium risk", "mid", "#B45309"
        else:
            level, css, color = "High risk", "high", "#B91C1C"

        verdict = "Likely to leave" if churn else "Likely to stay"
        sub = (
            "This customer's profile matches those who cancel. Reach out soon."
            if churn
            else "This customer's profile matches those who stay. Keep the service steady."
        )
        cap = "churn probability" if probability is not None else "model verdict"
        num = f"{pct:.0f}%" if probability is not None else ("Churn" if churn else "Stay")

        st.markdown(
            f"""
<div class="result">
  <div class="gauge" style="background: conic-gradient({color} {pct * 3.6}deg, #E6EAF2 0deg);">
    <div class="gauge-inner">
      <div class="gauge-num">{num}</div>
      <div class="gauge-cap">{cap}</div>
    </div>
  </div>
  <div>
    <span class="badge {css}">{level}</span>
    <div class="verdict">{verdict}</div>
    <div class="verdict-sub">{sub}</div>
  </div>
</div>
""",
            unsafe_allow_html=True,
        )

        # ---------------- retention suggestions ----------------
        tips = []
        if Contract == "Month-to-month":
            tips.append("<b>Offer a longer contract.</b> Month-to-month customers can cancel at any time. A discount for a one or two year plan locks in loyalty.")
        if InternetService != "No" and OnlineSecurity == "No":
            tips.append("<b>Add online security.</b> A free trial gives them one more reason to stay.")
        if InternetService != "No" and TechSupport == "No":
            tips.append("<b>Include tech support.</b> Customers without support leave more often.")
        if PaymentMethod == "Electronic check":
            tips.append("<b>Move them to automatic payment.</b> Bank transfer or card autopay reduces billing friction.")
        if InternetService == "Fiber optic" and MonthlyCharges > 80:
            tips.append("<b>Review their price.</b> High monthly charges on fiber are a common reason to switch.")
        if tenure <= 12:
            tips.append("<b>Check in early.</b> New customers are the most likely to leave in the first year.")

        if churn and tips:
            st.markdown('<div class="tips">', unsafe_allow_html=True)
            st.subheader("Suggested next steps")
            for t in tips[:4]:
                st.markdown(f'<div class="tip">{t}</div>', unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)
        elif not churn:
            st.info("No action needed right now. Check this customer again if their plan or billing changes.")

# --------------------------------------------------
# ABOUT
# --------------------------------------------------
elif page == "About":
    header(
        "About this project",
        "A machine learning app that flags customers who may cancel, so a team can step in before they do.",
    )

    c1, c2 = st.columns(2)
    c1.markdown(
        """
<div class="panel"><h4>Built with</h4>
<p>Python, Streamlit, Pandas and Scikit-learn.</p></div>
""",
        unsafe_allow_html=True,
    )
    c2.markdown(
        """
<div class="panel"><h4>Goal</h4>
<p>Spot likely churn early and help businesses keep more of their customers.</p></div>
""",
        unsafe_allow_html=True,
    )