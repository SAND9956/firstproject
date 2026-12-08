import streamlit as st
import pickle
import numpy as np
import pandas as pd

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------
st.set_page_config(
    page_title="Churn Radar",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------------------------------
# AESTHETIC THEME: dark aurora + glass cards (pure CSS)
# --------------------------------------------------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root {
    --bg: #0A0B1E;
    --text: #EDEFFF;
    --muted: #9AA0C8;
    --glass: rgba(255,255,255,.045);
    --glass-strong: rgba(255,255,255,.075);
    --edge: rgba(255,255,255,.10);
    --violet: #8B5CF6;
    --cyan: #22D3EE;
    --pink: #F472B6;
    --grad: linear-gradient(120deg, #8B5CF6 0%, #5B8DEF 55%, #22D3EE 100%);
}

/* Preserve Streamlit native controls and icon fonts. */
.hero-title, .hero-sub, .glass, .brand, .team-card, .result, .tip, .form-section {
    font-family: 'Plus Jakarta Sans', system-ui, sans-serif;
}
header[data-testid="stHeader"] { background: transparent; }

/* Do not hide the toolbar or override native sidebar positioning. */
[data-testid="stSidebarCollapseButton"],
[data-testid="stSidebarCollapsedControl"],
[data-testid="stExpandSidebarButton"],
[data-testid="collapsedControl"] {
    opacity: 1 !important;
    visibility: visible !important;
    color: #EDEFFF !important;
}
[data-testid="stSidebarCollapseButton"] button,
[data-testid="stSidebarCollapsedControl"] button,
[data-testid="stExpandSidebarButton"] button,
[data-testid="collapsedControl"] button {
    color: #EDEFFF !important;
    background-color: #252044 !important;
    border-radius: 8px;
}
.block-container { padding-top: 4.5rem; padding-bottom: 4rem; max-width: 1120px; }

/* aurora background */
.stApp {
    color: var(--text);
    background:
        radial-gradient(900px 520px at 8% -8%,  rgba(139,92,246,.38), transparent 60%),
        radial-gradient(800px 520px at 100% 6%, rgba(34,211,238,.22), transparent 60%),
        radial-gradient(900px 600px at 55% 108%, rgba(244,114,182,.18), transparent 60%),
        var(--bg);
    background-attachment: fixed;
}

/* ---------- sidebar ---------- */
[data-testid="stSidebar"] {
    background: #10112B;
    border-right: 1px solid var(--edge);
}
[data-testid="stSidebar"] .brand,
[data-testid="stSidebar"] [role="radiogroup"] label p { color: var(--text); }
[data-testid="stSidebar"] hr { border-color: var(--edge); }

.brand { display: flex; align-items: center; gap: 12px; }
.brand-dot {
    width: 38px; height: 38px; border-radius: 12px; background: var(--grad);
    display: grid; place-items: center; font-size: 19px;
    box-shadow: 0 6px 24px rgba(139,92,246,.55);
}
.brand-name { font-size: 20px; font-weight: 800; letter-spacing: -.02em; }
.brand-sub  { font-size: 12.5px; color: var(--muted); }

[data-testid="stSidebar"] [role="radiogroup"] { gap: 6px; }
[data-testid="stSidebar"] [role="radiogroup"] label {
    padding: 11px 16px; border-radius: 12px; width: 100%;
    border: 1px solid transparent; transition: all .18s;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover { background: var(--glass-strong); }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background: linear-gradient(120deg, rgba(139,92,246,.35), rgba(34,211,238,.18));
    border-color: rgba(139,92,246,.55);
}
/* Keep native radio indicators for accessible navigation. */

/* ---------- headings ---------- */
.hero-title {
    font-size: 46px; line-height: 1.08; font-weight: 800; letter-spacing: -.035em; margin: 0;
    background: linear-gradient(120deg, #FFFFFF 10%, #C4B5FD 55%, #67E8F9 100%);
    -webkit-background-clip: text; background-clip: text; color: transparent;
}
.hero-sub { color: var(--muted); font-size: 17px; line-height: 1.6; margin: 14px 0 28px; max-width: 60ch; }
h2, h3 { color: var(--text) !important; letter-spacing: -.02em; }

/* ---------- glass cards ---------- */
.glass {
    background: var(--glass);
    border: 1px solid var(--edge);
    border-radius: 20px;
    padding: 24px 26px;
    backdrop-filter: blur(14px);
    box-shadow: 0 10px 40px rgba(0,0,0,.25);
    height: 100%;
}
.glass h4 { margin: 0 0 8px; font-size: 17px; font-weight: 700; color: var(--text); }
.glass p  { margin: 0; color: var(--muted); font-size: 15px; line-height: 1.6; }

.stat-label { color: var(--muted); font-size: 13.5px; }
.stat-value { font-size: 26px; font-weight: 800; margin-top: 4px; letter-spacing: -.02em; }
.glow-dot {
    display: inline-block; width: 9px; height: 9px; border-radius: 50%;
    background: #34D399; box-shadow: 0 0 12px #34D399; margin-right: 8px;
}

.flow { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }
.flow-icon {
    width: 42px; height: 42px; border-radius: 12px; display: grid; place-items: center;
    font-size: 20px; margin-bottom: 14px;
    background: linear-gradient(135deg, rgba(139,92,246,.35), rgba(34,211,238,.2));
    border: 1px solid var(--edge);
}

/* ---------- form ---------- */
[data-testid="stForm"] {
    background: var(--glass);
    border: 1px solid var(--edge);
    border-radius: 24px;
    padding: 30px 32px;
    backdrop-filter: blur(14px);
    box-shadow: 0 10px 40px rgba(0,0,0,.25);
}
[data-testid="stForm"] label p { color: #CDD1F5; font-weight: 500; font-size: 13.5px; }

.form-section { display: flex; align-items: center; gap: 12px; margin: 4px 0 4px; }
.form-section .ico {
    width: 34px; height: 34px; border-radius: 10px; display: grid; place-items: center;
    background: linear-gradient(135deg, rgba(139,92,246,.4), rgba(34,211,238,.22));
    border: 1px solid var(--edge); font-size: 16px;
}
.form-section .t { font-size: 18px; font-weight: 700; letter-spacing: -.01em; }
.form-hint { color: var(--muted); font-size: 13.5px; margin: 0 0 14px 46px; }

[data-baseweb="select"] > div,
[data-baseweb="input"] > div,
[data-testid="stNumberInput"] input {
    background: rgba(255,255,255,.05) !important;
    border: 1px solid var(--edge) !important;
    border-radius: 12px !important;
    color: var(--text) !important;
    transition: border-color .15s, box-shadow .15s;
}
[data-baseweb="select"] > div:hover,
[data-baseweb="input"] > div:hover { border-color: rgba(139,92,246,.6) !important; }
[data-baseweb="select"] > div:focus-within,
[data-baseweb="input"] > div:focus-within {
    border-color: var(--violet) !important;
    box-shadow: 0 0 0 3px rgba(139,92,246,.28) !important;
}
[data-baseweb="select"] svg { fill: var(--muted); }

/* dropdown menu */
div[data-baseweb="popover"] > div, ul[role="listbox"] {
    background: #14163A !important;
    border: 1px solid var(--edge); border-radius: 12px;
}
li[role="option"] { color: var(--text) !important; }
li[role="option"]:hover, li[aria-selected="true"] { background: rgba(139,92,246,.28) !important; }

hr { border-color: var(--edge) !important; }

/* ---------- buttons ---------- */
div.stButton > button, [data-testid="stFormSubmitButton"] > button {
    background: var(--grad); color: #fff; border: none;
    border-radius: 14px; padding: 14px 30px; font-weight: 700; font-size: 15.5px;
    box-shadow: 0 8px 28px rgba(99,102,241,.45);
    transition: transform .15s, box-shadow .15s, filter .15s;
}
div.stButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover {
    color: #fff; transform: translateY(-2px); filter: brightness(1.08);
    box-shadow: 0 12px 34px rgba(99,102,241,.6);
}
div.stButton > button:focus-visible, [data-testid="stFormSubmitButton"] > button:focus-visible {
    outline: 3px solid rgba(34,211,238,.6); outline-offset: 3px;
}

/* ---------- result ---------- */
.result {
    display: grid; grid-template-columns: 250px 1fr; gap: 34px; align-items: center;
    background: var(--glass); border: 1px solid var(--edge);
    border-radius: 24px; padding: 32px 36px; margin-top: 8px;
    backdrop-filter: blur(14px); box-shadow: 0 10px 40px rgba(0,0,0,.25);
}
.gauge {
    width: 220px; height: 220px; border-radius: 50%;
    display: grid; place-items: center;
    animation: sweep .9s ease-out;
}
.gauge-inner {
    width: 166px; height: 166px; border-radius: 50%; background: #0F1030;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    box-shadow: inset 0 0 30px rgba(0,0,0,.5);
}
.gauge-num { font-size: 42px; font-weight: 800; line-height: 1; letter-spacing: -.03em; }
.gauge-cap { font-size: 12.5px; color: var(--muted); margin-top: 6px; }

@keyframes sweep { from { transform: rotate(-90deg); opacity: 0; } to { transform: rotate(0); opacity: 1; } }
@media (prefers-reduced-motion: reduce) { .gauge { animation: none; } }

.badge { display: inline-block; padding: 6px 14px; border-radius: 999px; font-size: 13.5px; font-weight: 700; border: 1px solid; }
.badge.low  { background: rgba(52,211,153,.14);  color: #6EE7B7; border-color: rgba(52,211,153,.4); }
.badge.mid  { background: rgba(251,191,36,.14);  color: #FCD34D; border-color: rgba(251,191,36,.4); }
.badge.high { background: rgba(251,113,133,.14); color: #FDA4AF; border-color: rgba(251,113,133,.45); }

.verdict { font-size: 30px; font-weight: 800; margin: 14px 0 8px; letter-spacing: -.025em; }
.verdict-sub { color: var(--muted); font-size: 15.5px; line-height: 1.6; max-width: 50ch; }

.tip {
    background: var(--glass); border: 1px solid var(--edge); border-left: 3px solid var(--cyan);
    border-radius: 14px; padding: 15px 20px; margin-bottom: 12px;
    color: #D6D9F7; font-size: 15px; line-height: 1.55;
}
.tip b { color: #FFFFFF; }

/* ---------- team (three equal cards) ---------- */
.team-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); grid-auto-rows: 1fr; align-items: stretch; gap: 16px; }
.about-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; align-items: stretch; }
.about-grid .glass { box-sizing: border-box; }
.team-card {
    display: flex; flex-direction: column; align-items: center; text-align: center;
    background: var(--glass); border: 1px solid var(--edge); border-radius: 22px;
    padding: 30px 20px; min-height: 350px; min-width: 0; box-sizing: border-box; overflow-wrap: anywhere; backdrop-filter: blur(14px);
    box-shadow: 0 10px 40px rgba(0,0,0,.25);
}
.avatar-lg {
    width: 96px; height: 96px; border-radius: 50%; background: var(--grad);
    display: grid; place-items: center; font-size: 36px; font-weight: 800; color: #fff;
    margin-bottom: 16px;
    box-shadow: 0 0 0 6px rgba(255,255,255,.07), 0 10px 36px rgba(139,92,246,.6);
}
.lead-role {
    display: inline-block; padding: 6px 14px; border-radius: 999px; font-size: 13px; font-weight: 700;
    background: rgba(139,92,246,.2); color: #DDD6FE; border: 1px solid rgba(139,92,246,.6);
}
.lead-name { font-size: 20px; font-weight: 800; letter-spacing: -.02em; margin: 12px 0 8px; }
.team-card p { color: var(--muted); font-size: 14.5px; line-height: 1.6; margin: 0 0 14px; }
.chips { display: flex; flex-wrap: wrap; gap: 8px; }
.team-card .chips { margin-top: auto; justify-content: center; align-content: start; min-height: 70px; }
.team-card .lead-name { min-height: 3em; display: grid; place-items: center; }
.team-card .avatar-lg { flex-shrink: 0; }
.team-card .lead-role { text-align: center; }
.chip {
    padding: 6px 12px; border-radius: 10px; font-size: 13px; font-weight: 500;
    background: var(--glass-strong); border: 1px solid var(--edge); color: #D6D9F7;
}

@media (max-width: 760px) {
    .block-container { padding-top: 4rem; padding-left: 1rem; padding-right: 1rem; }
    .team-grid, .about-grid { grid-template-columns: 1fr; }
    .hero-title { font-size: 34px; }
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


def top_factors(model, n=8):
    """Return the model's top global feature importances, or None if unavailable."""
    try:
        est = model.steps[-1][1]
        names = [x.split("__")[-1] for x in model[:-1].get_feature_names_out()]
        if hasattr(est, "feature_importances_"):
            vals = est.feature_importances_
        elif hasattr(est, "coef_"):
            vals = np.abs(est.coef_[0])
        else:
            return None
        return pd.Series(vals, index=names).sort_values(ascending=False).head(n)
    except Exception:
        return None


# --------------------------------------------------
# NAVIGATION
# --------------------------------------------------
PAGES = ["Overview", "Predict churn", "About"]

if "page" not in st.session_state:
    st.session_state["page"] = PAGES[0]


def go_to(name: str):
    st.session_state["page"] = name


with st.sidebar:
    st.markdown(
        '<div class="brand"><div class="brand-dot">✨</div>'
        '<div><div class="brand-name">Churn Radar</div>'
        '<div class="brand-sub">Customer retention AI</div></div></div>',
        unsafe_allow_html=True,
    )
    st.write("")
    st.divider()
    st.radio("Menu", PAGES, key="page", label_visibility="collapsed")
    st.divider()
    st.caption("Powered by a trained scikit-learn model.")

page = st.session_state["page"]


def hero(title: str, subtitle: str):
    st.markdown(
        f'<h1 class="hero-title">{title}</h1><p class="hero-sub">{subtitle}</p>',
        unsafe_allow_html=True,
    )


def section(icon: str, title: str, hint: str):
    st.markdown(
        f'<div class="form-section"><div class="ico">{icon}</div><div class="t">{title}</div></div>'
        f'<div class="form-hint">{hint}</div>',
        unsafe_allow_html=True,
    )


# --------------------------------------------------
# OVERVIEW
# --------------------------------------------------
if page == "Overview":
    hero(
        "Know who is about to leave, before they do.",
        "Enter a customer's plan and billing details. The model estimates how likely "
        "they are to cancel and suggests what to do about it.",
    )

    c1, c2, c3 = st.columns(3)
    c1.markdown(
        '<div class="glass"><div class="stat-label">Model status</div>'
        '<div class="stat-value"><span class="glow-dot"></span>Online</div></div>',
        unsafe_allow_html=True,
    )
    c2.markdown(
        '<div class="glass"><div class="stat-label">Inputs needed</div>'
        '<div class="stat-value">19 fields</div></div>',
        unsafe_allow_html=True,
    )
    c3.markdown(
        '<div class="glass"><div class="stat-label">You get</div>'
        '<div class="stat-value">Risk score + tips</div></div>',
        unsafe_allow_html=True,
    )

    st.write("")
    st.write("")
    st.subheader("How it works")
    st.markdown(
        """
<div class="flow">
  <div class="glass"><div class="flow-icon">🧑</div><h4>Describe the customer</h4>
  <p>Fill in personal details, the services they use and how they pay.</p></div>
  <div class="glass"><div class="flow-icon">📡</div><h4>Get a risk score</h4>
  <p>The model returns a churn probability with a low, medium or high risk level.</p></div>
  <div class="glass"><div class="flow-icon">🎯</div><h4>Act on it</h4>
  <p>Read the suggested retention steps based on this customer's profile.</p></div>
</div>
""",
        unsafe_allow_html=True,
    )

    st.write("")
    st.write("")
    st.button("Predict a customer", on_click=go_to, args=("Predict churn",))

# --------------------------------------------------
# PREDICT
# --------------------------------------------------
elif page == "Predict churn":
    hero(
        "Predict churn",
        "Fill in the customer's details, then select Predict churn at the bottom.",
    )

    with st.form("customer_prediction_form"):

        section("🧑", "Customer profile", "Who the customer is.")
        c1, c2, c3, c4 = st.columns(4)
        gender = c1.selectbox("Gender", ["Male", "Female"])
        SeniorCitizen = c2.selectbox(
            "Senior citizen", [0, 1], format_func=lambda x: "Yes" if x else "No"
        )
        Partner = c3.selectbox("Partner", ["Yes", "No"])
        Dependents = c4.selectbox("Dependents", ["Yes", "No"])

        tenure = st.number_input("Tenure (months)", min_value=0, max_value=100, value=12)

        st.divider()
        section("📶", "Services", "What the customer currently subscribes to.")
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
        section("💳", "Billing", "Contract terms and what they pay.")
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

        st.write("")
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
            level, css, color = "Low risk", "low", "#34D399"
        elif pct < 60:
            level, css, color = "Medium risk", "mid", "#FBBF24"
        else:
            level, css, color = "High risk", "high", "#FB7185"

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
  <div class="gauge" style="background: conic-gradient({color} {pct * 3.6}deg, rgba(255,255,255,.09) 0deg);
       box-shadow: 0 0 50px {color}55;">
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

        # ---------------- charts ----------------
        st.write("")
        st.subheader("Risk breakdown")
        ch1, ch2 = st.columns(2)
        with ch1:
            st.caption("Stay vs leave probability (%)")
            st.bar_chart(pd.DataFrame({"%": [100 - pct, pct]}, index=["Stay", "Leave"]))
        with ch2:
            st.caption("Top factors the model relies on (global importance)")
            factors = top_factors(model)
            if factors is not None:
                st.bar_chart(factors, horizontal=True)
            else:
                st.caption("Feature importance isn't available for this model.")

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
            st.write("")
            st.subheader("Suggested next steps")
            for t in tips[:4]:
                st.markdown(f'<div class="tip">{t}</div>', unsafe_allow_html=True)
        elif not churn:
            st.info("No action needed right now. Check this customer again if their plan or billing changes.")

# --------------------------------------------------
# ABOUT
# --------------------------------------------------
elif page == "About":
    hero(
        "About this project",
        "A machine learning app that flags customers who may cancel, so a team can step in before they do.",
    )

    st.markdown(
        '<div class="about-grid">'
        '<div class="glass"><h4>Technology Stack</h4>'
        '<p>Built using Python, Streamlit, Pandas and Scikit-learn for customer churn prediction.</p></div>'
        '<div class="glass"><h4>Project Objective</h4>'
        '<p>Identify customers at risk of leaving and help businesses improve customer retention.</p></div>'
        '</div>',
        unsafe_allow_html=True,
    )

    st.write("")
    st.write("")
    st.subheader("Meet the developers")
    st.write("")

    TEAM = [
        (
            "S",
            "Sandeep Kumar Yadav",
            "Lead Developer",
            "Led project development, designed the machine learning pipeline, and built the customer churn prediction interface.",
            ["ML pipeline", "Model training", "Streamlit"],
        ),
        (
            "A",
            "Aditya Yadav",
            "Developer",
            "Contributed to project development through data preparation, model prediction testing, and evaluation of prediction results.",
            ["Data preparation", "Model testing", "Evaluation"],
        ),
        (
            "A",
            "Abhinav Yadav",
            "Developer",
            "Contributed to project development through interface testing, technical documentation, and support for the application.",
            ["UI testing", "Documentation", "Project support"],
        ),
    ]

    cards = ""
    for initial, name, role, desc, skills in TEAM:
        chips = "".join(f'<span class="chip">{s}</span>' for s in skills)
        cards += (
            '<div class="team-card">'
            f'<div class="avatar-lg">{initial}</div>'
            f'<span class="lead-role">{role}</span>'
            f'<div class="lead-name">{name}</div>'
            f"<p>{desc}</p>"
            f'<div class="chips">{chips}</div>'
            "</div>"
        )

    st.markdown(f'<div class="team-grid">{cards}</div>', unsafe_allow_html=True)