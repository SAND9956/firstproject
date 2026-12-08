# BACKUP CODE

import streamlit as st
import pickle
import pandas as pd

# Load trained model
with open("models/churn_model.pkl", "rb") as f:
    model = pickle.load(f)

st.title("AI-Based Customer Churn Prediction System")

st.write("Enter Customer Details")

gender = st.selectbox("Gender", ["Male", "Female"])
SeniorCitizen = st.selectbox("Senior Citizen", [0, 1])
Partner = st.selectbox("Partner", ["Yes", "No"])
Dependents = st.selectbox("Dependents", ["Yes", "No"])
tenure = st.number_input("Tenure", 0, 100, 12)

PhoneService = st.selectbox("Phone Service", ["Yes", "No"])
MultipleLines = st.selectbox("Multiple Lines", ["Yes", "No", "No phone service"])
InternetService = st.selectbox("Internet Service", ["DSL", "Fiber optic", "No"])
OnlineSecurity = st.selectbox("Online Security", ["Yes", "No", "No internet service"])
OnlineBackup = st.selectbox("Online Backup", ["Yes", "No", "No internet service"])
DeviceProtection = st.selectbox("Device Protection", ["Yes", "No", "No internet service"])
TechSupport = st.selectbox("Tech Support", ["Yes", "No", "No internet service"])
StreamingTV = st.selectbox("Streaming TV", ["Yes", "No", "No internet service"])
StreamingMovies = st.selectbox("Streaming Movies", ["Yes", "No", "No internet service"])
Contract = st.selectbox("Contract", ["Month-to-month", "One year", "Two year"])
PaperlessBilling = st.selectbox("Paperless Billing", ["Yes", "No"])
PaymentMethod = st.selectbox("Payment Method", [
    "Electronic check",
    "Mailed check",
    "Bank transfer (automatic)",
    "Credit card (automatic)"
])

MonthlyCharges = st.number_input("Monthly Charges", min_value=0.0, value=50.0)
TotalCharges = st.number_input("Total Charges", min_value=0.0, value=600.0)

if st.button("Predict Churn"):

    TotalServices = sum([
        PhoneService == "Yes",
        MultipleLines == "Yes",
        OnlineSecurity == "Yes",
        OnlineBackup == "Yes",
        DeviceProtection == "Yes",
        TechSupport == "Yes",
        StreamingTV == "Yes",
        StreamingMovies == "Yes"
    ])

    HasInternet = int(InternetService != "No")
    HasContract = int(Contract != "Month-to-month")

    AverageMonthlyValue = TotalCharges / max(tenure, 1)
    TenureGroup = (
        "New" if tenure <= 12
        else "Medium" if tenure <= 36
        else "Long"
    )

    MonthlyChargePerService = MonthlyCharges / max(TotalServices, 1)

    customer = pd.DataFrame([{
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
        "MonthlyChargePerService": MonthlyChargePerService
    }])

    prediction = model.predict(customer)[0]

    st.subheader("Prediction Result")

    if prediction == 1:
        st.error("Customer is likely to Churn")
    else:
        st.success("Customer is likely to Stay")

    if hasattr(model, "predict_proba"):
        probability = model.predict_proba(customer)[0][1]
        st.metric("Churn Probability", f"{probability * 100:.2f}%")