def invoice_total(unit_cents, qty, tax_rate):
    """Total an invoice. Prices are integer cents; tax_rate is a fraction."""
    if len(unit_cents) != len(qty):
        raise ValueError("unit_cents and qty must be the same length")
    subtotal = 0
    for price, count in zip(unit_cents, qty):
        if count < 0:
            raise ValueError("quantity cannot be negative")
        subtotal += price * count
    tax = round(subtotal * tax_rate)
    return {"subtotal_cents": subtotal, "tax_cents": tax, "total_cents": subtotal + tax}
