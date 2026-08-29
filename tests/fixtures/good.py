def summarize(nums, label):
    total = sum(nums)
    return {"label": label, "total": total, "mean": total / len(nums), "pair": (min(nums), max(nums))}
