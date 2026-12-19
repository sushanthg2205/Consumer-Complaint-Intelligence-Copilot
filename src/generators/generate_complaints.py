
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)

OUTPUT_FILE = Path("data/raw/consumer_complaints.csv")

PRODUCTS = {
    "Credit card": {
        "sub_products": [
            "General-purpose credit card",
            "Store credit card",
        ],
        "issues": [
            "Billing disputes",
            "Incorrect charges",
            "Late fees",
            "APR or interest rate",
            "Fraud or identity theft",
        ],
    },
    "Checking or savings account": {
        "sub_products": [
            "Checking account",
            "Savings account",
        ],
        "issues": [
            "Managing an account",
            "Deposits and withdrawals",
            "Account access",
            "Fees and charges",
            "Closing an account",
        ],
    },
    "Personal loan": {
        "sub_products": [
            "Personal loan",
            "Installment loan",
        ],
        "issues": [
            "Payment processing",
            "Loan servicing",
            "Incorrect balance",
            "Collection practices",
            "Interest rate",
        ],
    },
    "Mortgage": {
        "sub_products": [
            "Conventional mortgage",
            "FHA mortgage",
        ],
        "issues": [
            "Loan modification",
            "Payment processing",
            "Escrow account",
            "Foreclosure",
            "Closing costs",
        ],
    },
    "Vehicle loan": {
        "sub_products": [
            "Auto loan",
            "Vehicle financing",
        ],
        "issues": [
            "Payment processing",
            "Loan balance",
            "Repossession",
            "Account management",
            "Credit reporting",
        ],
    },
}

COMPANIES = [
    "Northstar Financial",
    "Summit National Bank",
    "Pioneer Credit Services",
    "Evergreen Lending",
    "Metro Consumer Finance",
    "Horizon Banking Group",
    "Liberty Financial Partners",
    "Crescent Capital",
    "Atlas Credit Corporation",
    "First Valley Bank",
]

STATES = [
    "CA", "TX", "FL", "NY", "IL", "PA", "OH", "GA",
    "NC", "MI", "NJ", "VA", "WA", "AZ", "MA",
]

CHANNELS = [
    "Web",
    "Phone",
    "Postal mail",
    "Referral",
]

# 20 issue-specific narratives for every issue category.
NARRATIVES = {
    "Billing disputes": [
        "My monthly credit card statement includes a transaction I do not recognize.",
        "I contacted the company to dispute a billing error, but it remains unresolved.",
        "The amount shown on my credit card bill does not match my purchase records.",
        "I requested an investigation into an incorrect statement entry and have not received an update.",
        "A transaction I previously questioned is still appearing on my latest statement.",
        "The company has not provided a clear explanation for the amount billed to my account.",
        "My statement contains a charge that I believe was calculated incorrectly.",
        "I submitted a billing dispute, but the company continues to show the disputed amount.",
        "A payment adjustment is missing from my latest credit card statement.",
        "The billing period contains an amount that differs from my receipts.",
        "I asked the card issuer to review a statement error, but no correction was made.",
        "My credit card bill includes an item that appears on the wrong billing cycle.",
        "The company has not explained why my disputed balance remains on the statement.",
        "I received a statement with charges that do not agree with my transaction history.",
        "The billing department has not responded to my request for a statement review.",
        "An adjustment promised by customer service is absent from my latest bill.",
        "I cannot reconcile the total on my credit card statement with my purchases.",
        "The company continues to report a disputed billing amount without explaining it.",
        "I requested a corrected statement after finding an inaccurate transaction.",
        "My credit card billing records have not been corrected after multiple contacts.",
    ],

    "Incorrect charges": [
        "The company charged my credit card twice for the same purchase.",
        "An amount was charged to my account without my authorization.",
        "I am disputing a charge that does not match the amount of my purchase.",
        "My account shows a transaction for a purchase I did not make.",
        "The merchant refunded my purchase, but the original charge remains on my card.",
        "A transaction appears on my statement with an incorrect purchase amount.",
        "I was charged for a transaction that I had already cancelled.",
        "The company has not corrected an inaccurate charge despite my request.",
        "My card was charged for an item that was never delivered.",
        "The amount charged is higher than the price displayed when I purchased the item.",
        "A merchant processed the same card payment more than once.",
        "I see a charge from a merchant I did not give permission to bill me.",
        "The company charged my account after confirming that the order was cancelled.",
        "A reversed transaction is still included in my credit card balance.",
        "My statement includes a charge for a service I never received.",
        "The merchant has not corrected the difference between the quoted and charged price.",
        "I was billed for a purchase that the merchant confirmed was refunded.",
        "An additional charge appeared after my original purchase was completed.",
        "The card issuer has not removed a transaction I formally disputed.",
        "My account contains an incorrect charge that customer service has not resolved.",
    ],

    "Late fees": [
        "A late payment fee was added even though I submitted my payment on time.",
        "My statement includes a late fee that I believe should not have been charged.",
        "I made my payment before the due date, but the company still charged a penalty.",
        "The company has not explained how it calculated the late fee on my account.",
        "A late fee appeared after the company received my payment.",
        "I requested removal of an incorrect late fee but have not received a resolution.",
        "My online payment confirmation shows an on-time payment, but a penalty remains.",
        "The company applied a late charge to a payment that was processed before its deadline.",
        "I was charged a penalty while my automatic payment arrangement was active.",
        "The due date shown on my statement does not match the date used to calculate the fee.",
        "Customer service has not explained why an additional late fee was applied.",
        "A payment processing delay resulted in a fee that I am disputing.",
        "My account was charged multiple late fees despite my payment confirmation.",
        "The company has not corrected a late fee applied to the wrong billing period.",
        "I paid the required amount, but the lender still reports a late payment charge.",
        "A penalty was added even though the company confirmed receipt of my payment.",
        "I requested a review of the late charge and received no clear response.",
        "My account shows a late fee that is inconsistent with my payment records.",
        "The company has not removed the penalty after reviewing my payment evidence.",
        "I need an explanation of the late payment fee on my latest statement.",
    ],

    "APR or interest rate": [
        "The annual percentage rate on my credit card changed without a clear explanation.",
        "The interest charged on my statement does not match the terms I received.",
        "I need an explanation of how interest was calculated on my outstanding balance.",
        "My credit card interest rate increased unexpectedly.",
        "The company has not explained the interest amount appearing on my statement.",
        "The interest calculation seems inconsistent with the agreement for my account.",
        "My promotional interest rate ended earlier than I expected.",
        "The issuer has not explained the rate applied to my latest balance.",
        "The interest percentage on my statement differs from my account agreement.",
        "I requested a breakdown of the interest charged but received no details.",
        "The company applied a higher rate without explaining the change.",
        "My monthly interest amount increased even though my balance remained similar.",
        "The card issuer has not clarified how the annual rate affects my balance.",
        "I believe interest was calculated using an incorrect percentage.",
        "The interest charge does not match the calculation provided by customer service.",
        "My statement shows a rate that I do not recognize from my card agreement.",
        "I asked the company to review an unexpected interest adjustment.",
        "The issuer has not explained when my credit card rate was changed.",
        "I cannot reconcile the interest charge with my previous statement.",
        "The company has not corrected an interest calculation that I disputed.",
    ],

    "Fraud or identity theft": [
        "I reported transactions that I did not make, but the investigation remains unresolved.",
        "My credit card account shows suspicious purchases that I do not recognize.",
        "I contacted the company about possible identity theft and need an update.",
        "Unauthorized transactions appeared on my account after I reported suspicious activity.",
        "The company has not explained the outcome of its investigation into suspicious charges.",
        "I requested help securing my account after noticing unfamiliar transactions.",
        "Someone appears to have used my card without my permission.",
        "I reported an unfamiliar transaction, but it remains on my account.",
        "My account activity includes purchases that I cannot identify.",
        "The card issuer has not provided an update on my fraud report.",
        "I requested that unauthorized transactions be investigated and corrected.",
        "My replacement card account still shows activity I did not authorize.",
        "I am concerned that my personal information was used to open an account.",
        "The company has not clarified how it handled my identity theft complaint.",
        "I disputed purchases made without my knowledge or consent.",
        "My fraud claim remains pending despite several requests for information.",
        "The issuer has not explained why suspicious activity was allowed to continue.",
        "I need help correcting transactions associated with possible account fraud.",
        "My account was accessed without my approval and the company has not resolved it.",
        "I requested written confirmation of the investigation into unauthorized activity.",
    ],

    "Managing an account": [
        "I have repeatedly contacted customer service but my bank account service issue remains unresolved.",
        "The company has not completed the account maintenance request I submitted.",
        "I received conflicting information when asking for help with my bank account.",
        "My account details have not been updated after several requests.",
        "I need assistance resolving an ongoing problem with managing my account.",
        "The bank has not provided a clear response to my account service complaint.",
        "My request to update account information has not been completed.",
        "I was given different instructions by representatives about my account.",
        "The bank has not corrected inaccurate personal details on my account.",
        "I cannot get confirmation that my account maintenance request was processed.",
        "The company has not explained why my account status changed.",
        "My account records still contain information I asked the bank to correct.",
        "I submitted an account service request but have not received a response.",
        "The bank has not resolved an issue with the administration of my account.",
        "I requested help with a bank account change and received conflicting answers.",
        "My account service request remains pending without a clear explanation.",
        "The company has not provided the account information I requested.",
        "I contacted the bank about an account administration error.",
        "My account details remain incorrect after contacting customer support.",
        "The bank has not confirmed the changes I requested to my account.",
    ],

    "Deposits and withdrawals": [
        "A deposit I made has not appeared in my checking account.",
        "My account balance does not reflect a recent deposit.",
        "A withdrawal was deducted from my account for an incorrect amount.",
        "The company has not explained why my deposited funds are still unavailable.",
        "My account shows a withdrawal that does not match my transaction records.",
        "A recent transfer was processed, but the money has not appeared in my account.",
        "The bank has not credited a cash deposit to my savings account.",
        "I noticed an unexpected withdrawal that I did not authorize.",
        "My deposited check remains unavailable despite the expected processing period.",
        "The amount withdrawn from my account is greater than the amount I requested.",
        "A transfer between my accounts has not been completed.",
        "The bank has not explained why my deposit was reversed.",
        "My account statement does not include a deposit confirmation.",
        "I reported a missing withdrawal adjustment but have not received a response.",
        "Funds were removed from my account without a clear transaction description.",
        "My savings account balance was not updated after a deposit.",
        "I requested an investigation into a missing bank transfer.",
        "The bank has not corrected an incorrect withdrawal entry.",
        "A deposit was recorded for an amount different from the amount I submitted.",
        "My account continues to show an unresolved deposit or withdrawal discrepancy.",
    ],

    "Account access": [
        "I cannot log in to my bank account even after completing the password recovery process.",
        "My online banking access was restricted without a clear explanation.",
        "The company has not helped restore access to my account.",
        "I repeatedly receive an error when trying to access my online account.",
        "My account access remains blocked despite verifying my identity.",
        "I contacted support about my login problem but have not received a solution.",
        "The bank's website will not allow me to access my account information.",
        "My online banking credentials are rejected even after a password reset.",
        "The company has not explained why my account login was disabled.",
        "I cannot access my savings account through the mobile banking application.",
        "My account was locked and the bank has not restored access.",
        "I completed identity verification but still cannot sign in.",
        "The bank has not resolved repeated errors when I access online banking.",
        "I requested assistance unlocking my account but received no clear response.",
        "My banking application displays an access error every time I log in.",
        "The company has not explained the restriction placed on my online account.",
        "I cannot retrieve account statements because my login remains blocked.",
        "Customer service has not resolved my account authentication problem.",
        "I am unable to access my account despite following the bank's instructions.",
        "My request to restore online account access remains unresolved.",
    ],

    "Fees and charges": [
        "An unexpected maintenance fee was deducted from my checking account.",
        "My bank statement includes a fee that was not explained to me.",
        "The account charge appears incorrect and the bank has not corrected it.",
        "I requested details about an unexpected deduction but received no clear answer.",
        "The company charged a service fee that I do not believe applies to my account.",
        "My account has been charged repeatedly for a fee I previously questioned.",
        "The bank applied a monthly account fee that I was not expecting.",
        "I dispute a service charge that does not appear in my account agreement.",
        "An additional fee appeared after the bank processed my transaction.",
        "The company has not explained how it calculated the account maintenance charge.",
        "My account was charged for a service that I did not request.",
        "I asked the bank to reverse an incorrect fee but no adjustment was made.",
        "The statement includes two fees for what appears to be the same service.",
        "I received a charge that was not disclosed when I opened the account.",
        "The bank has not corrected a fee applied to the wrong account.",
        "My account balance decreased because of an unexplained bank charge.",
        "I requested a breakdown of fees but received incomplete information.",
        "The bank has not explained why the fee amount changed.",
        "A charge remains on my account after I asked for it to be removed.",
        "I cannot reconcile the bank fees with the account terms I received.",
    ],

    "Closing an account": [
        "I requested that my bank account be closed, but it is still active.",
        "The company has not completed my account closure request.",
        "I need confirmation that my savings account has been closed.",
        "The bank continues to send account statements after I requested closure.",
        "My account closure request has remained pending without an explanation.",
        "I contacted customer service several times about closing my account.",
        "The bank has not transferred the remaining funds after my closure request.",
        "I received another account fee after requesting that the account be closed.",
        "The company has not explained why my account closure was delayed.",
        "My online banking profile still shows an account I asked to close.",
        "I submitted the required closure documents but received no confirmation.",
        "The bank has not provided written confirmation of the account closure.",
        "My account remains open despite repeated requests to close it.",
        "I was told the account was closed, but transactions are still appearing.",
        "The company has not explained what is preventing my account from being closed.",
        "I requested closure of my checking account but the request was not processed.",
        "The bank has not returned the remaining balance following account closure.",
        "My savings account closure request has not been completed.",
        "Customer service has provided conflicting information about my closure request.",
        "I need an update about the status of my bank account closure.",
    ],

    "Payment processing": [
        "My payment was submitted, but it has not been applied to my account.",
        "I made a loan payment, but the outstanding balance has not changed.",
        "The company processed my payment later than expected.",
        "My payment confirmation does not match the amount shown in my account.",
        "I was charged again even though my previous payment was completed.",
        "The company has not explained why my loan payment is still pending.",
        "A scheduled payment was not processed on the expected date.",
        "My account shows a missed payment even though I have proof of payment.",
        "The lender received my payment but applied it to the wrong billing period.",
        "An electronic payment was deducted from my bank but is missing from my loan account.",
        "My payment was returned even though sufficient funds were available.",
        "The company has not corrected an incorrectly posted loan payment.",
        "I requested a payment history because my account shows an unexpected balance.",
        "My automatic loan payment was not withdrawn as scheduled.",
        "The lender applied only part of the payment I submitted.",
        "My payment was posted to the wrong loan account.",
        "I received a late notice even though my payment confirmation shows completion.",
        "The company has not explained a delay in posting my payment.",
        "My payment was processed twice and the extra amount has not been refunded.",
        "The loan account still shows an unpaid amount after my payment cleared.",
    ],

    "Loan servicing": [
        "I received conflicting information about the current balance of my personal loan.",
        "The loan servicing information does not match the records I maintain.",
        "I need clarification about how the company is handling my loan.",
        "The company has not provided a clear response to my loan servicing request.",
        "My loan account information has not been updated after contacting support.",
        "I requested an explanation of my loan account activity but received no details.",
        "The lender has not provided a complete payment history for my personal loan.",
        "I received inconsistent instructions about servicing my loan account.",
        "The company has not responded to my request for loan account documents.",
        "My loan servicing request remains open despite multiple follow-ups.",
        "The lender has not explained an unexpected change in my loan account.",
        "I asked for clarification about the way my loan is being administered.",
        "My personal loan records contain information that I believe is incorrect.",
        "The company has not updated the contact information on my loan account.",
        "I received a loan servicing notice that does not match my records.",
        "The lender has not provided a clear explanation of my account history.",
        "I requested help with a loan servicing problem but received no resolution.",
        "My loan account continues to show an issue I previously reported.",
        "The company has not addressed my questions about loan account administration.",
        "I need a clear response about the servicing of my personal loan.",
    ],

    "Incorrect balance": [
        "The outstanding loan balance is different from the amount in my records.",
        "I believe the company calculated my loan balance incorrectly.",
        "My account balance was not updated after I made a payment.",
        "The amount shown as outstanding does not reflect my previous payments.",
        "I requested a correction to my loan balance but the incorrect amount remains.",
        "The company has not explained the difference in my loan balance.",
        "My personal loan statement shows a balance higher than I expected.",
        "The lender has not included my recent payment in the outstanding balance.",
        "I dispute the remaining balance shown on my personal loan account.",
        "The loan balance does not match the payment history provided by the company.",
        "My account includes an amount that I believe was already paid.",
        "The lender has not corrected an error in my outstanding loan amount.",
        "I received two different balance figures from the loan servicing team.",
        "My latest statement contains an unexplained increase in my loan balance.",
        "I requested a breakdown of the balance but have not received one.",
        "The principal amount remaining on my loan appears to be incorrect.",
        "The lender's balance calculation does not account for an earlier adjustment.",
        "My loan balance remains inaccurate after I submitted payment evidence.",
        "The company has not clarified how it arrived at the amount currently due.",
        "I need the lender to review the incorrect balance on my personal loan.",
    ],

    "Loan balance": [
        "The outstanding balance on my vehicle loan does not match my records.",
        "My auto loan balance was not updated after I made a payment.",
        "The lender calculated my vehicle loan balance incorrectly.",
        "I noticed an unexpected increase in my outstanding vehicle loan balance.",
        "The company has not explained the difference in my auto loan balance.",
        "I requested a correction to my vehicle loan balance but the issue remains unresolved.",
        "My vehicle loan statement shows a balance that differs from the lender's earlier figures.",
        "A payment toward my auto loan is missing from the current balance.",
        "The lender has not accounted for an extra payment in my vehicle loan records.",
        "I dispute the outstanding amount shown on my vehicle financing account.",
        "My vehicle loan balance includes charges I do not understand.",
        "The company has not provided a breakdown of my remaining auto loan balance.",
        "The amount due on my vehicle loan does not reflect the payments I made.",
        "I received conflicting balance information from the vehicle loan department.",
        "My auto loan principal appears higher than the amount in my records.",
        "The lender has not corrected an incorrect vehicle loan balance calculation.",
        "I requested a review of the amount remaining on my auto loan.",
        "The vehicle financing statement contains an unexplained balance adjustment.",
        "My loan payoff amount does not match the account balance I was given.",
        "The company has not explained how it calculated the current vehicle loan balance.",
    ],

    "Collection practices": [
        "I received collection communications about a debt amount that I dispute.",
        "I requested details about the debt but have not received supporting information.",
        "The company continues contacting me about an amount I believe is incorrect.",
        "I asked the company to review its collection activity but have not received a response.",
        "I received collection notices despite questioning the accuracy of the balance.",
        "The collection communications do not match the information in my loan records.",
        "I requested written verification of the debt but have not received it.",
        "The company has not explained why collection activity continued after my dispute.",
        "I received repeated calls about a balance that I already questioned.",
        "The lender has not corrected the debt amount being used in collection communications.",
        "I asked the collector to explain the charges included in the amount claimed.",
        "My requests for information about the collection account remain unanswered.",
        "The company has not provided a clear breakdown of the amount being collected.",
        "I dispute the collection notice because the payment history appears inaccurate.",
        "I received collection correspondence that refers to an amount I do not recognize.",
        "The company has not addressed my complaint about its collection communications.",
        "I requested an investigation into the debt before further collection contact.",
        "The collection department has provided conflicting information about my account.",
        "I need clarification about the balance referenced in the collection notices.",
        "The company has not responded to my request to review the collection records.",
    ],

    "Interest rate": [
        "The interest rate on my personal loan is different from what I expected.",
        "I need an explanation of the interest applied to my loan balance.",
        "The interest calculation appears inconsistent with my loan agreement.",
        "My loan statement shows an interest amount that I cannot reconcile.",
        "The company has not explained why the interest rate changed.",
        "I requested a breakdown of my loan interest charges but have not received one.",
        "The lender applied an interest percentage that differs from my loan documents.",
        "My monthly loan interest charge increased without a clear explanation.",
        "I believe the company used an incorrect rate to calculate my loan interest.",
        "The interest amount on my personal loan statement appears inaccurate.",
        "I asked the lender to explain how the interest was calculated.",
        "My loan agreement and current interest statement show different figures.",
        "The company has not clarified the rate applied to my outstanding balance.",
        "I dispute an unexpected change in the interest charged on my loan.",
        "The lender has not corrected an interest calculation error.",
        "My loan payment breakdown includes interest charges I do not understand.",
        "I received conflicting information about the interest rate on my personal loan.",
        "The company has not explained the effective date of my interest rate change.",
        "I cannot match the loan interest charge with the rate in my agreement.",
        "I requested a review of the interest calculation on my personal loan.",
    ],

    "Loan modification": [
        "I requested a change to my mortgage terms but have not received an update.",
        "The company has not provided the status of my mortgage modification request.",
        "I need help understanding the mortgage modification process.",
        "I submitted the required documents for a mortgage modification but received no clear response.",
        "My request for revised mortgage payment terms remains pending.",
        "The company has not explained what is needed to complete my modification request.",
        "I have not received confirmation that my mortgage modification application was reviewed.",
        "The lender requested documents that I had already submitted.",
        "I received conflicting information about the status of my mortgage assistance application.",
        "My proposed mortgage payment adjustment has not been explained.",
        "The company has not provided a timeline for reviewing my modification request.",
        "I requested information about the terms offered for my mortgage modification.",
        "My mortgage modification application remains pending despite repeated follow-ups.",
        "The lender has not explained why my request for revised terms was declined.",
        "I need a clear breakdown of the proposed changes to my mortgage.",
        "The company has not acknowledged documents submitted for my loan modification.",
        "I requested an update about the review of my mortgage assistance request.",
        "The lender has not explained the conditions for changing my mortgage payments.",
        "My request to modify the mortgage terms has not been resolved.",
        "I have not received a clear decision about my mortgage modification application.",
    ],

    "Escrow account": [
        "My mortgage escrow balance appears to be incorrect.",
        "I received an unexpected increase in my monthly escrow payment.",
        "I need an explanation of how the company calculated my escrow balance.",
        "The escrow account does not reflect the payment information I received.",
        "My escrow statement contains an amount that I cannot reconcile.",
        "I contacted the mortgage company about an escrow error but have not received a resolution.",
        "The lender has not explained an unexpected escrow shortage.",
        "My monthly mortgage payment changed because of an unexplained escrow adjustment.",
        "The escrow analysis contains figures that do not match my records.",
        "I requested a breakdown of taxes and insurance included in my escrow payment.",
        "The company has not corrected an incorrect escrow balance.",
        "My escrow account does not show a payment that I previously made.",
        "I received an unexpected escrow refund amount and need clarification.",
        "The mortgage company has not explained the increase in my escrow requirement.",
        "I dispute the amount collected for property taxes in my escrow account.",
        "The escrow statement contains an insurance charge that I do not recognize.",
        "I requested a review of the calculations used for my mortgage escrow.",
        "The company has not clarified how my escrow surplus or shortage was determined.",
        "My escrow payment was adjusted without a clear explanation.",
        "I need the lender to review the inaccurate figures in my escrow statement.",
    ],

    "Foreclosure": [
        "I need clarification about the status of my mortgage assistance request.",
        "I am disputing information related to the status of my mortgage account.",
        "I requested mortgage assistance but have not received a clear response.",
        "The company has not explained the notices I received about my mortgage.",
        "I submitted documents related to my mortgage situation but have not received an update.",
        "I need the company to clarify the current status of its mortgage proceedings.",
        "The lender has not explained the foreclosure-related notice sent to my address.",
        "I requested information about options to address my overdue mortgage payments.",
        "The company has not confirmed whether my mortgage assistance documents were reviewed.",
        "I received conflicting information about the status of my mortgage proceedings.",
        "The lender has not responded to my request for a foreclosure status update.",
        "I need clarification about the steps described in the mortgage notice.",
        "My request for help with the mortgage account remains unanswered.",
        "The company has not explained how my recent payment affects the mortgage status.",
        "I requested copies of documents related to the mortgage proceedings.",
        "The lender has not clarified the current status of my mortgage review.",
        "I submitted a request for assistance but received another unexplained notice.",
        "The company has not addressed my questions about the mortgage account proceedings.",
        "I need a clear explanation of the notices sent about my home loan.",
        "The mortgage company has not provided an update on my pending assistance request.",
    ],

    "Closing costs": [
        "The mortgage closing costs do not match the estimate I received.",
        "I need an explanation of an unexpected mortgage closing charge.",
        "A closing fee appears to have been calculated incorrectly.",
        "The final closing statement contains charges that were not previously explained.",
        "I requested a breakdown of my closing costs but have not received one.",
        "The amount charged at closing differs from the figures provided earlier.",
        "My mortgage closing disclosure includes a fee I do not recognize.",
        "The lender has not explained why the final settlement amount increased.",
        "I found a difference between the estimated and actual closing charges.",
        "The company included an additional service fee in my closing statement.",
        "I requested clarification about a charge added shortly before closing.",
        "My final mortgage paperwork shows costs that were not discussed earlier.",
        "The lender has not corrected an inaccurate amount in the closing disclosure.",
        "I dispute a fee that appears to have been charged twice at closing.",
        "The company has not provided supporting details for the closing expenses.",
        "My closing statement includes a cost that differs from the initial estimate.",
        "I asked the mortgage company to review an unexplained settlement charge.",
        "The final amount due at closing was higher than the amount previously quoted.",
        "I received conflicting explanations about the mortgage closing fees.",
        "The lender has not provided a clear explanation of the final closing costs.",
    ],

    "Repossession": [
        "I received a vehicle repossession notice but the lender has not explained the reason.",
        "The lender arranged to repossess my vehicle while I was disputing the payment balance.",
        "I was not given a clear explanation of the steps taken before my vehicle was repossessed.",
        "I contacted the lender to understand why my vehicle was subject to repossession.",
        "The company has not explained how it decided to proceed with vehicle repossession.",
        "I dispute the repossession action because I believe my loan payments were current.",
        "I requested information about recovering my vehicle after the repossession.",
        "The lender has not provided a clear account of the repossession-related charges.",
        "I received conflicting information about the status of my vehicle after repossession.",
        "The company has not responded to my request for documents about the repossession.",
        "I believe the lender used incorrect account information when taking repossession action.",
        "I was not given a satisfactory response when I questioned the vehicle recovery process.",
        "The lender has not clarified whether my vehicle is still being held after repossession.",
        "I requested a review of the repossession decision but have not received an outcome.",
        "The company has not explained the amount I owe following the vehicle repossession.",
        "I dispute the notice stating that my vehicle may be repossessed.",
        "The lender has not explained what options were available before repossession occurred.",
        "I asked for the location and status of my repossessed vehicle but received no answer.",
        "The company has not addressed my concern about the handling of my vehicle recovery.",
        "I requested clarification about the process followed when my vehicle was repossessed.",
    ],

    "Account management": [
        "I cannot get a clear update about my vehicle loan account.",
        "My vehicle loan account information appears to be incorrect.",
        "I requested assistance with my account but have not received a resolution.",
        "The company has not updated my vehicle loan details after my request.",
        "I received conflicting information about the status of my auto loan.",
        "My account service request remains unresolved despite contacting the lender.",
        "The lender has not corrected the contact information on my vehicle loan.",
        "I requested an account statement but have not received the document.",
        "The vehicle finance company has not explained a change in my account status.",
        "My auto loan account records do not match the information I was given.",
        "I have not received confirmation that my vehicle loan account request was processed.",
        "The company has not responded to my questions about vehicle loan administration.",
        "My vehicle loan account still shows an error I previously reported.",
        "I requested help updating my account information but received no response.",
        "The lender has provided inconsistent information about my vehicle financing account.",
        "I cannot get a clear explanation of an administrative issue on my auto loan.",
        "The company has not corrected inaccurate details in my vehicle loan profile.",
        "I asked for clarification about the status of my vehicle financing account.",
        "My request for vehicle loan account assistance remains pending.",
        "The lender has not resolved an ongoing problem with my auto loan records.",
    ],

    "Credit reporting": [
        "My vehicle loan information appears incorrectly on my credit report.",
        "I disputed an account entry but it has not been corrected.",
        "The reported vehicle loan balance does not match my records.",
        "My credit report still shows inaccurate information about my auto loan.",
        "The company has not corrected a loan payment entry reported to the credit bureaus.",
        "I requested an investigation into incorrect vehicle loan reporting but received no update.",
        "My credit report shows a late payment that I believe is inaccurate.",
        "The lender has not updated the credit bureaus after correcting my loan account.",
        "An old vehicle loan balance continues to appear on my credit report.",
        "I requested correction of an incorrect auto loan account status.",
        "My credit history includes a vehicle loan entry that I do not recognize.",
        "The company has not explained the information it reported about my auto loan.",
        "A paid vehicle loan is still shown as having an outstanding balance.",
        "I disputed the reporting of a vehicle loan payment but received no resolution.",
        "The credit report contains an incorrect date associated with my auto loan.",
        "The lender has not corrected a vehicle loan account marked as delinquent.",
        "I requested an investigation into inaccurate information about my vehicle financing.",
        "My credit report does not reflect the payment arrangement I made with the lender.",
        "The company has not responded to my dispute about vehicle loan reporting.",
        "I need the lender to review an incorrect entry on my credit history.",
    ],
}

SUB_ISSUES = {
    "Billing disputes": [
        "Incorrect information", "Unclear explanation", "Unresolved request"
    ],
    "Incorrect charges": [
        "Unexpected charge", "Duplicate charge", "Unauthorized transaction"
    ],
    "Late fees": [
        "Unexpected charge", "Incorrect fee", "Unclear explanation"
    ],
    "APR or interest rate": [
        "Incorrect calculation", "Unexpected rate change", "Unclear explanation"
    ],
    "Fraud or identity theft": [
        "Unauthorized transaction", "Unresolved investigation", "Account security"
    ],
    "Managing an account": [
        "Unresolved request", "Incorrect information", "Poor customer service"
    ],
    "Deposits and withdrawals": [
        "Missing deposit", "Incorrect withdrawal", "Delayed processing"
    ],
    "Account access": [
        "Restricted access", "Login problem", "Unresolved request"
    ],
    "Fees and charges": [
        "Unexpected charge", "Incorrect fee", "Unclear explanation"
    ],
    "Closing an account": [
        "Delayed closure", "Unresolved request", "Incorrect account status"
    ],
    "Payment processing": [
        "Delayed processing", "Payment not applied", "Incorrect payment amount"
    ],
    "Loan servicing": [
        "Incorrect information", "Unclear explanation", "Unresolved request"
    ],
    "Incorrect balance": [
        "Incorrect calculation", "Outdated balance", "Unresolved correction"
    ],
    "Loan balance": [
        "Incorrect calculation", "Outdated balance", "Unresolved correction"
    ],
    "Collection practices": [
        "Disputed debt", "Unclear explanation", "Collection communication"
    ],
    "Interest rate": [
        "Incorrect calculation", "Unexpected rate change", "Unclear explanation"
    ],
    "Loan modification": [
        "Delayed processing", "Unresolved request", "Unclear explanation"
    ],
    "Escrow account": [
        "Incorrect calculation", "Unexpected payment change", "Unclear explanation"
    ],
    "Foreclosure": [
        "Unclear explanation", "Unresolved request", "Incorrect information"
    ],
    "Closing costs": [
        "Unexpected charge", "Incorrect calculation", "Unclear explanation"
    ],
    "Repossession": [
        "Unclear explanation", "Disputed action", "Unresolved request"
    ],
    "Account management": [
        "Incorrect information", "Unresolved request", "Poor customer service"
    ],
    "Credit reporting": [
        "Incorrect information", "Unresolved correction", "Outdated balance"
    ],
}


def validate_mappings():
    all_issues = {
        issue
        for product_info in PRODUCTS.values()
        for issue in product_info["issues"]
    }

    missing_narratives = all_issues - set(NARRATIVES)
    missing_sub_issues = all_issues - set(SUB_ISSUES)

    if missing_narratives or missing_sub_issues:
        raise ValueError(
            "Missing mappings. Narratives: {}. Sub-issues: {}".format(
                missing_narratives,
                missing_sub_issues,
            )
        )

    for issue in sorted(all_issues):
        templates = NARRATIVES[issue]

        if len(templates) < 20:
            raise ValueError(
                "Issue {} has fewer than 20 templates.".format(issue)
            )

        if len(templates) != len(set(templates)):
            raise ValueError(
                "Duplicate narrative templates found for {}.".format(issue)
            )


def generate_complaint(index):
    product = random.choice(list(PRODUCTS.keys()))
    product_info = PRODUCTS[product]

    issue = random.choice(product_info["issues"])
    narrative = random.choice(NARRATIVES[issue])

    received_date = date(2024, 1, 1) + timedelta(
        days=random.randint(0, 730)
    )

    return {
        "complaint_id": "CMP{:06d}".format(index),
        "date_received": received_date.isoformat(),
        "product": product,
        "sub_product": random.choice(product_info["sub_products"]),
        "issue": issue,
        "sub_issue": random.choice(SUB_ISSUES[issue]),
        "company": random.choice(COMPANIES),
        "state": random.choice(STATES),
        "submitted_via": random.choice(CHANNELS),
        "timely_response": random.choice(["Yes", "No"]),
        "consumer_disputed": random.choice(["Yes", "No"]),
        "complaint_text": narrative,
    }


def main():
    validate_mappings()

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "complaint_id",
        "date_received",
        "product",
        "sub_product",
        "issue",
        "sub_issue",
        "company",
        "state",
        "submitted_via",
        "timely_response",
        "consumer_disputed",
        "complaint_text",
    ]

    records = [
        generate_complaint(i)
        for i in range(1, 1001)
    ]

    with OUTPUT_FILE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    unique_narratives = len({
        record["complaint_text"]
        for record in records
    })

    print("=" * 55)
    print("CONSUMER COMPLAINT DATA GENERATION COMPLETE")
    print("=" * 55)
    print("Records generated:", len(records))
    print("Unique complaint narratives:", unique_narratives)
    print("Output file:", OUTPUT_FILE)
    print("Products:", len(PRODUCTS))
    print("Companies:", len(COMPANIES))
    print("Issue-specific narrative mapping: Enabled")
    print("Narrative templates per issue: 20")
    print("Data type: Synthetic demonstration data")


if __name__ == "__main__":
    main()
