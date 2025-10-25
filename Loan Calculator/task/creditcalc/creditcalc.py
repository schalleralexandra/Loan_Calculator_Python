import math
import argparse
import sys
from typing import List, Tuple, Optional


def calculate_number_periods(principal: float, payment: float, interest: float) -> int:
    """Calculate the number of months needed to repay a loan."""
    # Monthly interest rate
    i = interest / (12 * 100)
    if i == 0:
        # Handle zero interest rate
        n = principal / payment
    else:
        # Using the formula: n = log(payment / (payment - i * principal)) / log(1 + i)
        n = math.log(payment / (payment - i * principal)) / math.log(1 + i)

    # Round up to nearest whole month
    n = math.ceil(n)

    return n

def calculate_annuity_payment(principal: float, periods: int, interest: float) -> int:
    """Calculate the fixed monthly annuity payment."""
    # Monthly interest rate
    i = interest / (12 * 100)
    if i == 0:
        # Handle zero interest rate
        payment = principal / periods
    else:
        # Using the formula: A = P * (i * (1 + i)^n) / ((1 + i)^n - 1)
        payment = principal * (i * math.pow(1 + i, periods)) / (math.pow(1 + i, periods) - 1)

    # round up to nearest whole dollar
    return math.ceil(payment)

def calculate_loan_principal(payment: float, periods: int, interest: float) -> float:
    """Calculate the loan principal amount."""
    # Monthly interest rate
    i = interest / (12 * 100)
    if i == 0:
        # Handle zero interest rate
        principal = payment * periods
    else:
        # Using the formula: P = A * ((1 + i)^n - 1) / (i * (1 + i)^n)
        principal = payment * (math.pow(1 + i, periods) - 1) / (i * math.pow(1 + i, periods))

    return principal

def calculate_differentiated_payments(principal: float, periods: int, interest: float) -> Tuple[List[int], int]:
    """Calculate differentiated payments for each month and total overpayment."""
    # Monthly interest rate
    i = interest / (12 * 100)
    base_payment = principal / periods
    payments = []
    total_paid = 0

    for month in range(1, periods + 1):
        interest_payment = i * (principal - (principal * (month - 1)) / periods)
        monthly_payment = base_payment + interest_payment
        rounded_payment = math.ceil(monthly_payment)
        payments.append(rounded_payment)
        total_paid += rounded_payment

    overpayment = total_paid - principal
    return payments, int(overpayment)

def format_periods(months: int) -> str:
    """Format the number of months into years and months in a readable format."""
    years = months // 12
    remaining_months = months % 12

    if years == 0:
        return f"{remaining_months} month{'s' if remaining_months != 1 else ''}"
    elif remaining_months == 0:
        return f"{years} year{'s' if years != 1 else ''}"
    else:
        return f"{years} year{'s' if years != 1 else ''} and {remaining_months} month{'s' if remaining_months != 1 else ''}"

def validate_positive_float(value: str) -> float:
    """Validate that the value is a positive float."""
    try:
        num = float(value)
        if num <= 0:
            return -1
        return num
    except ValueError:
        return -1


def validate_positive_integer(value: str) -> int:
    """Validate that the input is a positive integer."""
    try:
        num = int(value)
        if num <= 0:
            return -1
        return num
    except ValueError:
        return -1

def validate_payment_type(value: str) -> str:
    """Validate that the payment type is either 'annuity' or 'diff'."""
    if value not in ['annuity', 'diff']:
        return ""
    return value

def parse_arguments() -> Optional[argparse.Namespace]:
    """Parse command line arguments with custom error handling."""
    parser = argparse.ArgumentParser(description="Annuity Loan Calculator", add_help=False)

    # Define the command line arguments
    parser.add_argument("--type",
                        type=str,
                        help="the type of payment (annuity or diff)")
    parser.add_argument("--payment",
                        type=validate_positive_float,
                        help="the monthly payment amount")
    parser.add_argument("--principal",
                        type=validate_positive_float,
                        help="The loan principal amount")
    parser.add_argument("--periods",
                        type=validate_positive_integer,
                        help="The number of months needed to repay the loan")
    parser.add_argument("--interest",
                        type=validate_positive_float,
                        help="The annual interest rate (without the % sign)")

    try:
        # Parse arguments
        args = parser.parse_args()

        # Manual validation of type parameter
        if args.type is None or args.type not in ['annuity', 'diff']:
            return None

        # Check for any invalid values (-1 indicates validation failure)
        for param_name in ['payment', 'principal', 'periods', 'interest']:
            param_value = getattr(args, param_name)
            if param_value is not None and param_value == -1:
                return None

        return args

    except SystemExit:
        # argparse tries to exit when there is an error
        return None


def validate_parameters(args: argparse.Namespace) -> bool:
    """Validate all parameter combinations and constraints."""
    # Interest must always be provided
    if args.interest is None:
        return False


    # Count provided parameters (excluding type and interest)
    provided_params = sum(1 for param in [args.payment, args.principal, args.periods]
                          if param is not None)

    # For both annuity and diff payments, 2 parameters are required
    if provided_params != 2:
        return False

    # For diff payments, --payment cannot be provided
    if args.type == 'diff' and args.payment is not None:
        return False


    return True

def main():
    """Main function to run the loan calculator."""
    # Parse arguments with custom error handling
    args = parse_arguments()

    # If parsing failed or parameters are invalid, show error message and exit
    if args is None or not validate_parameters(args):
        print("Incorrect parameters")
        sys.exit(1)

    try:
        if args.type == 'diff':
            # Differentiated payments calculation
            payments, overpayment = calculate_differentiated_payments(args.principal, args.periods, args.interest)

            # Print monthly payments
            for month, payments in enumerate(payments, 1):
                print(f"Month {month}: payment is {payments}")

            print(f"\nOverpayment = {overpayment}")
        else:
            # Annuity payment calculation
            overpayment = 0

            if args.payment is None:
                # Calculate monthly payment
                payment = calculate_annuity_payment(args.principal, args.periods, args.interest)
                total_paid = payment * args.periods
                overpayment = total_paid - args.principal
                print(f"Your annuity payment = {payment}!")

            elif args.principal is None:
                # Calculate loan principal
                principal = calculate_loan_principal(args.payment, args.periods, args.interest)
                total_paid = args.payment * args.periods
                overpayment = total_paid - principal
                print(f"Your loan principal = {math.floor(principal)}!")

            elif args.periods is None:
                # Calculate number of periods
                periods = calculate_number_periods(args.principal, args.payment, args.interest)
                total_paid = args.payment * periods
                overpayment = total_paid - args.principal
                formatted_periods = format_periods(periods)
                print(f"It will take {formatted_periods} to repay this loan!")

            print(f"\nOverpayment = {math.ceil(overpayment)}")

    except ValueError as e:
        print(f"Error in calculation: {e}")
        sys.exit(1)
    except ZeroDivisionError:
        print("Error: Division by zero!")
        sys.exit(1)

if __name__ == "__main__":
    main()