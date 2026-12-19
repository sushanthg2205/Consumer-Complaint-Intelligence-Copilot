"""Automatic product and issue detection for complaint queries."""

def detect_query_filters(question, products, issues):
    """
    Detect product and issue categories using explicit keywords.

    Returns None when a category cannot be identified
    unambiguously.
    """

    query = question.casefold()

    product_keywords = {
        "Checking or savings account": [
            "checking account",
            "savings account",
            "bank account",
            "checking or savings"
        ],
        "Credit card": [
            "credit card",
            "credit cards",
            "card billing",
            "card charges",
            "credit card bill"
        ],
        "Mortgage": [
            "mortgage",
            "home loan",
            "foreclosure",
            "escrow"
        ],
        "Personal loan": [
            "personal loan",
            "personal loans"
        ],
        "Vehicle loan": [
            "vehicle loan",
            "car loan",
            "auto loan",
            "vehicle repossession",
            "car repossession"
        ]
    }

    issue_keywords = {
        "Incorrect charges": [
            "incorrect charge",
            "incorrect charges",
            "incorrect credit card charges",
            "wrong charge",
            "wrong charges",
            "duplicate charge",
            "charged twice",
            "billing error",
            "card charges"
        ],

        "Incorrect balance": [
            "incorrect balance",
            "wrong balance",
            "inaccurate balance",
            "incorrect loan balance",
            "wrong loan balance",
            "inaccurate loan balance",
            "personal loan balance",
            "loan balance error",
            "balance error"
        ],

        "Repossession": [
            "repossession",
            "repossessed",
            "vehicle seized"
        ],

        "Foreclosure": [
            "foreclosure",
            "foreclosed"
        ],

        "Fraud or identity theft": [
            "fraud",
            "identity theft",
            "unauthorized transaction"
        ],

        "Payment processing": [
            "payment processing",
            "payment not processed",
            "payment not credited",
            "payment missing"
        ],

        "Fees and charges": [
            "fees and charges",
            "unexpected fees",
            "unexpected charges"
        ],

        "Late fees": [
            "late fee",
            "late fees"
        ],

        "Loan servicing": [
            "loan servicing",
            "loan service"
        ],

        "Credit reporting": [
            "credit reporting",
            "credit report"
        ],

        "Account access": [
            "account access",
            "cannot access account",
            "unable to access account"
        ],

        "Collection practices": [
            "debt collection",
            "collection practices",
            "debt collector"
        ],

        "Account management": [
            "account management",
            "managing my account"
        ],

        "Closing an account": [
            "close my account",
            "closing an account",
            "account closure"
        ],

        "Closing costs": [
            "closing costs"
        ],

        "Deposits and withdrawals": [
            "deposit",
            "withdrawal",
            "missing deposit",
            "missing withdrawal"
        ],

        "Escrow account": [
            "escrow account",
            "escrow payment"
        ],

        "Interest rate": [
            "interest rate"
        ],

        "APR or interest rate": [
            "apr",
            "annual percentage rate"
        ],

        "Loan balance": [
            "loan balance information",
            "loan balance details"
        ],

        "Loan modification": [
            "loan modification",
            "modify my loan"
        ],

        "Managing an account": [
            "managing an account"
        ],

        "Billing disputes": [
            "billing dispute",
            "billing disputes",
            "dispute a bill"
        ]
    }

    product_matches = [
        product
        for product, keywords in product_keywords.items()
        if product in products
        and any(keyword in query for keyword in keywords)
    ]

    issue_matches = [
        issue
        for issue, keywords in issue_keywords.items()
        if issue in issues
        and any(keyword in query for keyword in keywords)
    ]

    detected_product = (
        product_matches[0]
        if len(product_matches) == 1
        else None
    )

    detected_issue = (
        issue_matches[0]
        if len(issue_matches) == 1
        else None
    )

    return detected_product, detected_issue
