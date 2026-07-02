"""Streamlit chatbot UI for Loan AI"""

import streamlit as st
import requests
import json
from datetime import datetime
from typing import Optional
import logging

logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="Loan AI - Application Portal",
    page_icon="🏦",
    layout="wide"
)

# API base URL
API_BASE_URL = "http://localhost:8000/api/v1"

st.title("🏦 Loan AI - Intelligent Loan Approval System")
st.markdown("---")

# Initialize session state for navigation
if 'page' not in st.session_state:
    st.session_state.page = "📝 Submit Application"

# Sidebar navigation
page = st.sidebar.selectbox(
    "Select Page",
    ["📝 Submit Application", "📊 Check Status", "💼 Dashboard"],
    index=["📝 Submit Application", "📊 Check Status", "💼 Dashboard"].index(st.session_state.page)
)
st.session_state.page = page

# ============================================================================
# PAGE 1: SUBMIT APPLICATION
# ============================================================================

if page == "📝 Submit Application":
    st.header("Submit New Loan Application")

    with st.form("loan_application_form", clear_on_submit=True):
        col1, col2 = st.columns(2)

        # Applicant Information
        with col1:
            st.subheader("Applicant Information")
            applicant_id = st.text_input("Applicant ID", placeholder="e.g., APP-001")
            age = st.number_input("Age", min_value=18, max_value=85, value=35)
            income = st.number_input("Annual Income (USD)", min_value=20000, value=75000, step=1000)

        with col2:
            st.subheader("Employment Details")
            employment_type = st.selectbox(
                "Employment Type",
                ["full_time", "part_time", "self_employed", "retired", "student", "unemployed"]
            )
            employment_years = st.number_input("Years of Employment", min_value=0, value=5, step=1)

        # Loan Details
        st.subheader("Loan Details")
        col1, col2, col3 = st.columns(3)

        with col1:
            loan_amount = st.number_input("Loan Amount (USD)", min_value=5000, value=200000, step=5000)

        with col2:
            tenure_months = st.number_input("Tenure (months)", min_value=6, max_value=360, value=60, step=6)

        with col3:
            location = st.selectbox("Location", ["US", "Canada"])

        # Financial Metrics
        st.subheader("Financial Metrics")
        col1, col2 = st.columns(2)

        with col1:
            credit_score = st.number_input("Credit Score", min_value=300, max_value=850, value=720)

        with col2:
            existing_liabilities = st.number_input("Existing Liabilities (USD)", min_value=0, value=50000, step=5000)

        # Submit button
        submitted = st.form_submit_button("📤 Submit Application", use_container_width=True)

        if submitted:
            if not applicant_id:
                st.error("❌ Please enter Applicant ID")
            else:
                # Prepare application data
                application_data = {
                    "applicant_id": applicant_id,
                    "profile": {
                        "age": age,
                        "income": income,
                        "employment_type": employment_type,
                        "employment_years": employment_years
                    },
                    "loan_details": {
                        "loan_amount": loan_amount,
                        "tenure_months": tenure_months
                    },
                    "financial_metrics": {
                        "credit_score": credit_score,
                        "existing_liabilities": existing_liabilities
                    },
                    "location": location
                }

                try:
                    # Submit application
                    response = requests.post(
                        f"{API_BASE_URL}/applications/submit",
                        json=application_data,
                        timeout=10
                    )

                    if response.status_code == 200:
                        result = response.json()
                        st.session_state.submitted_app_id = result['application_id']
                        st.success(f"✅ Application Submitted Successfully!")
                        st.info(f"**Application ID:** {result['application_id']}")
                        st.write(f"**Status:** {result['status']}")
                        st.write("Please save your Application ID to check status later.")

                    else:
                        st.error(f"❌ Error: {response.text}")

                except requests.exceptions.RequestException as e:
                    st.error(f"❌ Connection error: {str(e)}")

    # Show evaluation button outside form if application was just submitted
    if hasattr(st.session_state, 'submitted_app_id'):
        st.divider()
        if st.button("🚀 Evaluate Application Now", use_container_width=True):
            st.session_state.eval_app_id = st.session_state.submitted_app_id
            st.session_state.page = "📊 Check Status"
            del st.session_state.submitted_app_id
            st.rerun()


# ============================================================================
# PAGE 2: CHECK STATUS
# ============================================================================

elif page == "📊 Check Status":
    st.header("Check Application Status")

    col1, col2 = st.columns([3, 1])

    with col1:
        application_id = st.text_input("Enter Application ID", placeholder="e.g., APP-001ABC123456")

    with col2:
        st.write("")
        st.write("")
        check_button = st.button("🔍 Check Status", use_container_width=True)

    if check_button or (hasattr(st.session_state, 'eval_app_id') and st.session_state.get('eval_app_id')):
        app_id = application_id or st.session_state.get('eval_app_id')

        if app_id:
            try:
                # Fetch application details
                response = requests.get(f"{API_BASE_URL}/applications/{app_id}", timeout=10)

                if response.status_code == 200:
                    app_data = response.json()

                    # Display application info
                    st.subheader(f"Application {app_id}")
                    col1, col2, col3, col4 = st.columns(4)

                    with col1:
                        st.metric("Status", app_data.get("status", "Unknown").upper())

                    with col2:
                        decision = app_data.get("decision")
                        if decision:
                            st.metric("Decision", decision.get("decision", "Pending"))

                    with col3:
                        if decision:
                            confidence = decision.get("confidence_score", 0)
                            st.metric("Confidence", f"{confidence*100:.1f}%")

                    with col4:
                        if decision:
                            risk = decision.get("risk_score", 0)
                            st.metric("Risk Score", f"{risk:.1f}/100")

                    # Tabs for different sections
                    tab1, tab2, tab3, tab4 = st.tabs(
                        ["Decision", "Applicant Profile", "Financial Risk", "Compliance"]
                    )

                    with tab1:
                        if decision:
                            st.subheader("Loan Decision")
                            st.write(f"**Decision:** {decision['decision']}")
                            st.write(f"**Explanation:** {decision['explanation']}")
                            st.write(f"**Risk Score:** {decision['risk_score']:.1f}/100")
                            st.write("**Key Decision Factors:**")
                            for factor in decision.get("key_decision_factors", []):
                                st.write(f"  • {factor}")

                    with tab2:
                        if app_data.get("applicant_profile"):
                            profile = app_data["applicant_profile"]
                            st.subheader("Applicant Profile Analysis")
                            st.metric("Income Stability Score", f"{profile['income_stability_score']:.0f}/100")
                            st.metric("Employment Risk", profile.get("employment_risk", "Unknown"))
                            st.write(f"**Credit History:** {profile['credit_history_summary']}")
                            if profile.get("completeness_flags"):
                                st.warning(f"**Flags:** {', '.join(profile['completeness_flags'])}")

                    with tab3:
                        if app_data.get("risk_assessment"):
                            risk = app_data["risk_assessment"]
                            st.subheader("Financial Risk Assessment")
                            col1, col2 = st.columns(2)
                            with col1:
                                st.metric("DTI Ratio", f"{risk['debt_to_income_ratio']:.2%}")
                                st.metric("Credit Risk Level", risk.get("credit_score_risk_level", "Unknown"))
                            with col2:
                                st.metric("Loan Amount Risk", risk.get("loan_amount_risk", "Unknown"))
                                st.metric("Financial Risk Score", f"{risk['financial_risk_score']:.0f}/100")

                    with tab4:
                        if app_data.get("compliance_check"):
                            compliance = app_data["compliance_check"]
                            st.subheader("Compliance Check")
                            status_color = "🟢" if compliance["is_compliant"] else "🔴"
                            st.write(f"{status_color} **Status:** {'Compliant' if compliance['is_compliant'] else 'Non-Compliant'}")
                            if compliance.get("violations"):
                                st.error(f"**Violations:** {', '.join(compliance['violations'])}")
                            if compliance.get("regulatory_flags"):
                                st.info(f"**Flags:** {', '.join(compliance['regulatory_flags'])}")

                    # Evaluate if not already evaluated
                    if app_data.get("status") == "submitted":
                        st.divider()
                        if st.button("🚀 Evaluate Application", use_container_width=True):
                            try:
                                eval_response = requests.post(
                                    f"{API_BASE_URL}/applications/{app_id}/evaluate",
                                    timeout=60
                                )
                                if eval_response.status_code == 200:
                                    st.success("✅ Evaluation completed! Refreshing...")
                                    st.rerun()
                                else:
                                    st.error(f"❌ Evaluation failed: {eval_response.text}")
                            except requests.exceptions.Timeout:
                                st.warning("⏱️ Evaluation is taking longer than expected. Please check back shortly.")

                elif response.status_code == 404:
                    st.error(f"❌ Application {app_id} not found. Please check the ID.")
                else:
                    st.error(f"❌ Error: {response.text}")

            except requests.exceptions.RequestException as e:
                st.error(f"❌ Connection error: {str(e)}")


# ============================================================================
# PAGE 3: DASHBOARD
# ============================================================================

elif page == "💼 Dashboard":
    st.header("Dashboard")

    try:
        # Fetch all applications
        response = requests.get(f"{API_BASE_URL}/applications", timeout=10)

        if response.status_code == 200:
            data = response.json()
            total = data.get("total_count", 0)

            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric("Total Applications", total)

            with col2:
                approved = sum(1 for app in data.get("applications", []) if app.get("final_decision") == "Approved")
                st.metric("Approved", approved)

            with col3:
                rejected = sum(1 for app in data.get("applications", []) if app.get("final_decision") == "Rejected")
                st.metric("Rejected", rejected)

            with col4:
                pending = sum(1 for app in data.get("applications", []) if app.get("status") == "submitted")
                st.metric("Pending", pending)

            st.divider()

            # Applications table
            st.subheader("Recent Applications")
            if data.get("applications"):
                for app in data["applications"][:10]:
                    col1, col2, col3, col4, col5 = st.columns([2, 2, 2, 2, 1])

                    with col1:
                        st.write(f"**{app['application_id']}**")

                    with col2:
                        st.write(app.get("status", "Unknown"))

                    with col3:
                        decision = app.get("final_decision", "Pending")
                        if decision == "Approved":
                            st.write("🟢 " + decision)
                        elif decision == "Rejected":
                            st.write("🔴 " + decision)
                        else:
                            st.write("🟡 " + (decision or "Pending"))

                    with col4:
                        risk = app.get("risk_score")
                        if risk is not None:
                            st.write(f"Risk: {risk:.0f}/100")
                        else:
                            st.write("—")

                    with col5:
                        if st.button("View", key=f"view_{app['application_id']}"):
                            st.session_state.eval_app_id = app['application_id']
                            st.session_state.page = "📊 Check Status"
                            st.rerun()

            else:
                st.info("No applications yet")

        else:
            st.error(f"❌ Error: {response.text}")

    except requests.exceptions.RequestException as e:
        st.error(f"❌ Connection error: {str(e)}")

    st.divider()
    st.info("💡 **Tip:** Make sure the FastAPI server is running on http://localhost:8000")
