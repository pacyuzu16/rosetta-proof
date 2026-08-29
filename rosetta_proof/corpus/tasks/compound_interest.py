def compound_interest(principal_cents, rate_bp, periods):
    """Compound at rate_bp basis points for n periods, staying in integer cents."""
    if periods < 0:
        raise ValueError("periods cannot be negative")
    if rate_bp < 0:
        raise ValueError("rate cannot be negative")
    if periods > 1000:
        raise ValueError("periods too large")
    amount = principal_cents
    for _ in range(periods):
        amount = amount + (amount * rate_bp) // 10000
    return amount
