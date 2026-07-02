"""Application constants and thresholds"""

# Age Constraints
MIN_AGE = 18
MAX_AGE = 85

# Income Constraints (in dollars)
MIN_ANNUAL_INCOME = 20000
MAX_ANNUAL_INCOME = 5000000

# Loan Amount Constraints
MIN_LOAN_AMOUNT = 5000
MAX_LOAN_AMOUNT = 2000000

# Loan Tenure Constraints (in months)
MIN_TENURE = 6
MAX_TENURE = 360

# Credit Score Constraints
MIN_CREDIT_SCORE = 300
MAX_CREDIT_SCORE = 850

# Risk Score Thresholds (0-100)
LOW_RISK_THRESHOLD = 30
MEDIUM_RISK_THRESHOLD = 70
HIGH_RISK_THRESHOLD = 100

# Decision Confidence Thresholds (0-1)
APPROVAL_CONFIDENCE_THRESHOLD = 0.75
REJECTION_CONFIDENCE_THRESHOLD = 0.75
MANUAL_REVIEW_THRESHOLD = 0.60

# Debt-to-Income Ratio Thresholds
LOW_DTI_THRESHOLD = 0.35
MEDIUM_DTI_THRESHOLD = 0.50
HIGH_DTI_THRESHOLD = 1.0

# Credit Risk Categories
CREDIT_RISK_EXCELLENT = "excellent"  # 750+
CREDIT_RISK_GOOD = "good"  # 670-749
CREDIT_RISK_FAIR = "fair"  # 580-669
CREDIT_RISK_POOR = "poor"  # <580

# Employment Types
EMPLOYMENT_TYPES = [
    "full_time",
    "part_time",
    "self_employed",
    "retired",
    "student",
    "unemployed"
]

# Decision Outcomes
DECISION_APPROVED = "Approved"
DECISION_REJECTED = "Rejected"
DECISION_MANUAL_REVIEW = "Manual Review"

VALID_DECISIONS = [
    DECISION_APPROVED,
    DECISION_REJECTED,
    DECISION_MANUAL_REVIEW
]

# MCP Server Names
MCP_APPLICANT_DB = "ApplicantDB"
MCP_RISK_RULES_DB = "RiskRulesDB"
MCP_DECISION_SYNTHESIS = "DecisionSynthesis"
MCP_NOTIFICATION_SYSTEM = "NotificationSystem"

# Application Status
STATUS_SUBMITTED = "submitted"
STATUS_EVALUATING = "evaluating"
STATUS_APPROVED = "approved"
STATUS_REJECTED = "rejected"
STATUS_MANUAL_REVIEW = "manual_review"
STATUS_COMPLETED = "completed"

APPLICATION_STATUSES = [
    STATUS_SUBMITTED,
    STATUS_EVALUATING,
    STATUS_APPROVED,
    STATUS_REJECTED,
    STATUS_MANUAL_REVIEW,
    STATUS_COMPLETED
]
