export function summarize(nums, label) {
  const total = nums.reduce((a, b) => a + b, 0);
  return { label, total, mean: total / nums.length, pair: [Math.min(...nums), Math.max(...nums)] };
}
