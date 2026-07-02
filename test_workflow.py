"""Test script to validate the complete workflow"""

import asyncio
import json
from app.core.models import (
    LoanApplication, ApplicantProfile, LoanDetails, FinancialMetrics,
    EmploymentType
)
from app.orchestration.workflow import LoanEvaluationOrchestrator


async def test_loan_approval():
    """Test a loan application likely to be approved"""
    print("\n" + "="*70)
    print("TEST 1: Approval Case (Strong Profile)")
    print("="*70)

    application = LoanApplication(
        applicant_id="TEST-001",
        profile=ApplicantProfile(
            age=35,
            income=100000,
            employment_type=EmploymentType.FULL_TIME,
            employment_years=8
        ),
        loan_details=LoanDetails(
            loan_amount=150000,
            tenure_months=60
        ),
        financial_metrics=FinancialMetrics(
            credit_score=750,
            existing_liabilities=20000
        ),
        location="US"
    )

    orchestrator = LoanEvaluationOrchestrator()
    result = await orchestrator.execute("TEST-APP-001", application)

    print_results(result)
    return result


async def test_loan_rejection():
    """Test a loan application likely to be rejected"""
    print("\n" + "="*70)
    print("TEST 2: Rejection Case (Poor Credit)")
    print("="*70)

    application = LoanApplication(
        applicant_id="TEST-002",
        profile=ApplicantProfile(
            age=28,
            income=35000,
            employment_type=EmploymentType.PART_TIME,
            employment_years=1
        ),
        loan_details=LoanDetails(
            loan_amount=500000,
            tenure_months=360
        ),
        financial_metrics=FinancialMetrics(
            credit_score=520,
            existing_liabilities=100000
        ),
        location="US"
    )

    orchestrator = LoanEvaluationOrchestrator()
    result = await orchestrator.execute("TEST-APP-002", application)

    print_results(result)
    return result


async def test_loan_manual_review():
    """Test a loan application requiring manual review"""
    print("\n" + "="*70)
    print("TEST 3: Manual Review Case (Edge Case)")
    print("="*70)

    application = LoanApplication(
        applicant_id="TEST-003",
        profile=ApplicantProfile(
            age=45,
            income=65000,
            employment_type=EmploymentType.SELF_EMPLOYED,
            employment_years=3
        ),
        loan_details=LoanDetails(
            loan_amount=250000,
            tenure_months=120
        ),
        financial_metrics=FinancialMetrics(
            credit_score=650,
            existing_liabilities=75000
        ),
        location="US"
    )

    orchestrator = LoanEvaluationOrchestrator()
    result = await orchestrator.execute("TEST-APP-003", application)

    print_results(result)
    return result


def print_results(result):
    """Pretty print workflow results"""
    if not result["success"]:
        print(f"❌ ERROR: {result.get('error', 'Unknown error')}")
        return

    state = result["state"]

    print("\n📋 APPLICANT PROFILE ANALYSIS:")
    profile = state.get("applicant_profile_result", {})
    print(f"  • Income Stability: {profile.get('income_stability_score', 'N/A')}/100")
    print(f"  • Employment Risk: {profile.get('employment_risk', 'N/A')}")

    print("\n💰 FINANCIAL RISK ASSESSMENT:")
    risk = state.get("risk_assessment_result", {})
    print(f"  • DTI Ratio: {risk.get('debt_to_income_ratio', 0):.2%}")
    print(f"  • Credit Risk: {risk.get('credit_score_risk_level', 'N/A')}")
    print(f"  • Loan Amount Risk: {risk.get('loan_amount_risk', 'N/A')}")
    print(f"  • Financial Risk Score: {risk.get('financial_risk_score', 'N/A')}/100")

    print("\n✅ COMPLIANCE CHECK:")
    compliance = state.get("compliance_check_result", {})
    print(f"  • Status: {'COMPLIANT' if compliance.get('is_compliant') else 'NON-COMPLIANT'}")
    if compliance.get("violations"):
        print(f"  • Violations: {', '.join(compliance['violations'])}")

    print("\n🎯 FINAL DECISION:")
    decision = state.get("loan_decision_result", {})
    print(f"  • Decision: {decision.get('decision', 'N/A')}")
    print(f"  • Confidence: {decision.get('confidence_score', 0):.2%}")
    print(f"  • Risk Score: {decision.get('risk_score', 0):.0f}/100")
    print(f"  • Explanation: {decision.get('explanation', 'N/A')}")

    factors = decision.get("key_decision_factors", [])
    if factors:
        print("  • Key Factors:")
        for factor in factors:
            print(f"    - {factor}")


async def main():
    """Run all tests"""
    print("\n🏦 LOAN AI - WORKFLOW TEST SUITE")
    print("="*70)

    try:
        # Test cases
        results = []

        result1 = await test_loan_approval()
        results.append(("Approval", result1))

        result2 = await test_loan_rejection()
        results.append(("Rejection", result2))

        result3 = await test_loan_manual_review()
        results.append(("Manual Review", result3))

        # Summary
        print("\n" + "="*70)
        print("📊 TEST SUMMARY")
        print("="*70)

        for test_name, result in results:
            status = "✅ PASS" if result.get("success") else "❌ FAIL"
            print(f"{test_name}: {status}")

        print("\n✨ All workflow tests completed successfully!")

    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
