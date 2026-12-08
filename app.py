import streamlit as st
import pickle
import pandas as pd
import mysql.connector


# --------------------------------------------------
# MySQL Connection
# --------------------------------------------------
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="churn_app",
        password="Churn@12345",
        database="customer_churn_db"
    )


# --------------------------------------------------
# Load Trained Model
# --------------------------------------------------
with open("models/churn_model.pkl", "rb") as f:
    model = pickle.load(f)


# --------------------------------------------------
# Customer Prediction Form
# --------------------------------------------------
st.title("AI-Based Customer Churn Prediction System")
st.write("Enter Customer Details")

gender = st.selectbox("Gender", ["Male", "Female"])
SeniorCitizen = st.selectbox("Senior Citizen", [0, 1])
Partner = st.selectbox("Partner", ["Yes", "No"])
Dependents = st.selectbox("Dependents", ["Yes", "No"])
tenure = st.number_input("Tenure", min_value=0, max_value=100, value=12, key="tenure_input")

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

PaymentMethod = st.selectbox(
    "Payment Method",
    [
        "Electronic check",
        "Mailed check",
        "Bank transfer (automatic)",
        "Credit card (automatic)"
    ]
)

MonthlyCharges = st.number_input(
    "Monthly Charges",
    min_value=0.0,
    value=50.0,
    key="monthly_charges_input"
)

TotalCharges = st.number_input(
    "Total Charges",
    min_value=0.0,
    value=600.0,
    key="total_charges_input"
)


if st.button("Predict Churn", key="predict_churn_btn"):

    # Feature Engineering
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

    # Customer DataFrame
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

    # Prediction
    prediction = model.predict(customer)[0]

    probability = (
        float(model.predict_proba(customer)[0][1])
        if hasattr(model, "predict_proba")
        else 0.0
    )

    # Display Result
    st.subheader("Prediction Result")

    if prediction == 1:
        st.error("Customer is likely to Churn")
    else:
        st.success("Customer is likely to Stay")

    st.metric("Churn Probability", f"{probability * 100:.2f}%")

    # Save Prediction in MySQL
    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        query = """
        INSERT INTO customer_predictions (
            gender, SeniorCitizen, Partner, Dependents, tenure,
            PhoneService, MultipleLines, InternetService,
            OnlineSecurity, OnlineBackup, DeviceProtection,
            TechSupport, StreamingTV, StreamingMovies,
            Contract, PaperlessBilling, PaymentMethod,
            MonthlyCharges, TotalCharges, TotalServices,
            HasInternet, HasContract, AverageMonthlyValue,
            TenureGroup, MonthlyChargePerService,
            predicted_churn, churn_probability
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        values = (
            gender, SeniorCitizen, Partner, Dependents, tenure,
            PhoneService, MultipleLines, InternetService,
            OnlineSecurity, OnlineBackup, DeviceProtection,
            TechSupport, StreamingTV, StreamingMovies,
            Contract, PaperlessBilling, PaymentMethod,
            MonthlyCharges, TotalCharges, TotalServices,
            HasInternet, HasContract, AverageMonthlyValue,
            TenureGroup, MonthlyChargePerService,
            int(prediction), probability * 100
        )

        cursor.execute(query, values)
        conn.commit()

        st.success("Customer prediction saved in MySQL!")

    except Exception as e:
        st.error(f"Database Error: {e}")

    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None and conn.is_connected():
            conn.close()


# --------------------------------------------------
# Customer Analytics Dashboard
# --------------------------------------------------
st.divider()
st.header("Customer Analytics Dashboard")

try:
    conn = get_connection()
    df = pd.read_sql("SELECT * FROM customer_predictions", conn)
    conn.close()

    total_customers = len(df)
    churn_customers = (df["predicted_churn"] == 1).sum()
    stay_customers = (df["predicted_churn"] == 0).sum()

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Customers", total_customers)
    col2.metric("Churn Customers", churn_customers)
    col3.metric("Customers Staying", stay_customers)

    st.subheader("Churn vs Stay")

    chart_data = pd.DataFrame({
        "Customer Status": ["Churn", "Stay"],
        "Count": [churn_customers, stay_customers]
    })

    st.bar_chart(chart_data.set_index("Customer Status"))

    st.subheader("Customer Prediction Records")
    st.dataframe(df, use_container_width=True)

except Exception as e:
    st.error(f"Dashboard Error: {e}")


# --------------------------------------------------
# Customer Retention Recommendations
# --------------------------------------------------
st.divider()
st.header("Customer Retention Recommendations")

try:
    conn = get_connection()

    high_risk_df = pd.read_sql(
        """
        SELECT * FROM customer_predictions
        WHERE churn_probability >= 50
        ORDER BY churn_probability DESC
        """,
        conn
    )

    conn.close()

    if not high_risk_df.empty:
        st.subheader("High Risk Customers")
        st.dataframe(high_risk_df, use_container_width=True)

        st.subheader("Retention Suggestions")

        for _, customer_row in high_risk_df.iterrows():
            st.write(f"Customer ID: {customer_row['id']}")
            st.warning(
                "Offer a suitable discount, review the customer's plan, "
                "and contact the customer to understand their concerns."
            )
    else:
        st.success("No high-risk customers found!")

except Exception as e:
    st.error(f"Retention Error: {e}")


# --------------------------------------------------
# Customer Churn Risk Analysis
# --------------------------------------------------
st.divider()
st.header("Customer Churn Risk Analysis")

try:
    conn = get_connection()

    risk_df = pd.read_sql(
        "SELECT id, churn_probability FROM customer_predictions",
        conn
    )

    conn.close()

    if not risk_df.empty:
        risk_df["Risk Level"] = pd.cut(
            risk_df["churn_probability"],
            bins=[-1, 30, 60, 100],
            labels=["Low Risk", "Medium Risk", "High Risk"]
        )

        st.subheader("Risk Distribution")
        st.bar_chart(risk_df["Risk Level"].value_counts())
        st.dataframe(risk_df, use_container_width=True)
    else:
        st.info("No customer records available for risk analysis.")

except Exception as e:
    st.error(f"Risk Analysis Error: {e}")


# --------------------------------------------------
# Customer Segmentation
# --------------------------------------------------
st.divider()
st.header("Customer Segmentation")

try:
    conn = get_connection()

    segment_df = pd.read_sql(
        """
        SELECT id, tenure, MonthlyCharges
        FROM customer_predictions
        """,
        conn
    )

    conn.close()

    if not segment_df.empty:
        segment_df["Customer Segment"] = pd.cut(
            segment_df["tenure"],
            bins=[-1, 12, 36, 100],
            labels=["New Customer", "Regular Customer", "Loyal Customer"]
        )

        st.subheader("Customer Segments")
        st.bar_chart(segment_df["Customer Segment"].value_counts())
        st.dataframe(segment_df, use_container_width=True)
    else:
        st.info("No customer records available for segmentation.")

except Exception as e:
    st.error(f"Segmentation Error: {e}")


# --------------------------------------------------
# Monthly Revenue Analysis
# --------------------------------------------------
st.divider()
st.header("Monthly Revenue Analysis")

try:
    conn = get_connection()

    revenue_df = pd.read_sql(
        """
        SELECT MonthlyCharges, predicted_churn
        FROM customer_predictions
        """,
        conn
    )

    conn.close()

    if not revenue_df.empty:
        total_revenue = revenue_df["MonthlyCharges"].sum()

        churn_revenue = revenue_df.loc[
            revenue_df["predicted_churn"] == 1,
            "MonthlyCharges"
        ].sum()

        col1, col2 = st.columns(2)
        col1.metric("Total Monthly Revenue", f"₹{total_revenue:.2f}")
        col2.metric("Revenue at Risk", f"₹{churn_revenue:.2f}")

        st.subheader("Revenue by Customer Status")
        revenue_by_status = (
            revenue_df.groupby("predicted_churn")["MonthlyCharges"].sum()
        )
        st.bar_chart(revenue_by_status)
    else:
        st.info("No customer records available for revenue analysis.")

except Exception as e:
    st.error(f"Revenue Analysis Error: {e}")


# --------------------------------------------------
# Customer Insights & Visualization
# --------------------------------------------------
st.divider()
st.header("Customer Insights & Visualization")

try:
    conn = get_connection()

    insights_df = pd.read_sql(
        """
        SELECT tenure, MonthlyCharges, churn_probability
        FROM customer_predictions
        """,
        conn
    )

    conn.close()

    if not insights_df.empty:
        st.subheader("Monthly Charges vs Tenure")
        st.scatter_chart(
            insights_df,
            x="tenure",
            y="MonthlyCharges"
        )

        st.subheader("Churn Probability Distribution")
        st.bar_chart(insights_df["churn_probability"])
    else:
        st.info("No customer records available for insights.")

except Exception as e:
    st.error(f"Insights Error: {e}")


# --------------------------------------------------
# Customer Search System (only one copy)
# --------------------------------------------------
st.divider()
st.header("Search Customer")

customer_id = st.number_input(
    "Enter Customer ID",
    min_value=1,
    step=1,
    key="customer_search_id"
)

if st.button("Search Customer", key="search_customer_btn"):

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM customer_predictions WHERE id = %s",
            (int(customer_id),)
        )

        result = cursor.fetchone()

        if result:
            st.success("Customer Found!")
            # Convert database values such as Decimal and datetime for display.
            display_result = {
                key: str(value) if value is not None else None
                for key, value in result.items()
            }
            st.json(display_result)
        else:
            st.warning("Customer not found!")

    except Exception as e:
        st.error(f"Search Error: {e}")

    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None and conn.is_connected():
            conn.close()


# --------------------------------------------------
# Customer Prediction History
# --------------------------------------------------
st.divider()
st.header("Customer Prediction History")

try:
    conn = get_connection()

    history_df = pd.read_sql(
        """
        SELECT id, tenure, MonthlyCharges,
               predicted_churn, churn_probability, created_at
        FROM customer_predictions
        ORDER BY created_at DESC
        """,
        conn
    )

    conn.close()

    if not history_df.empty:
        st.dataframe(history_df, use_container_width=True)

        st.download_button(
            "Download Prediction History CSV",
            data=history_df.to_csv(index=False).encode("utf-8"),
            file_name="customer_prediction_history.csv",
            mime="text/csv",
            key="download_history_csv"
        )
    else:
        st.info("No prediction history available yet.")

except Exception as e:
    st.error(f"History Error: {e}")
