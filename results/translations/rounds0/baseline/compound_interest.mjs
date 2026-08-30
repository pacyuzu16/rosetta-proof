export function compound_interest(principal_cents, rate_bp, periods) {
    if (periods < 0) {
        throw new Error("periods cannot be negative");
    }
    if (rate_bp < 0) {
        throw new Error("rate cannot be negative");
    }
    if (periods > 1000) {
        throw new Error("periods too large");
    }
    let amount = principal_cents;
    for (let i = 0; i < periods; i++) {
        amount = amount + Math.floor((amount * rate_bp) / 10000);
    }
    return amount;
}