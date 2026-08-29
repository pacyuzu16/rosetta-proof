/**
 * Round half to even (banker's rounding), matching Python's built-in round()
 * for a single float argument. JavaScript's Math.round() rounds halves up,
 * so it cannot be used directly here.
 */
function roundHalfEven(value) {
  const floor = Math.floor(value);
  const diff = value - floor;
  if (diff > 0.5) return floor + 1;
  if (diff < 0.5) return floor;
  // Exactly .5 -> choose the even neighbour
  return floor % 2 === 0 ? floor : floor + 1;
}

/**
 * Total an invoice. Prices are integer cents; taxRate is a fraction.
 *
 * @param {number[]} unitCents - Unit prices in integer cents.
 * @param {number[]} qty - Quantities, parallel to unitCents.
 * @param {number} taxRate - Tax rate as a fraction (e.g. 0.0825).
 * @returns {{subtotal_cents: number, tax_cents: number, total_cents: number}}
 */
export function invoice_total(unitCents, qty, taxRate) {
  if (unitCents.length !== qty.length) {
    throw new Error("unit_cents and qty must be the same length");
  }
  let subtotal = 0;
  for (let i = 0; i < unitCents.length; i++) {
    const price = unitCents[i];
    const count = qty[i];
    if (count < 0) {
      throw new Error("quantity cannot be negative");
    }
    subtotal += price * count;
  }
  const tax = roundHalfEven(subtotal * taxRate);
  return {
    subtotal_cents: subtotal,
    tax_cents: tax,
    total_cents: subtotal + tax,
  };
}