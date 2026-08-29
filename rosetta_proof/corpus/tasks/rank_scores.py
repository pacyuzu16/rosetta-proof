def rank_scores(names, scores):
    """Competition ranking: ties share a rank and the next rank skips ahead."""
    if len(names) != len(scores):
        raise ValueError("names and scores must be the same length")
    order = sorted(range(len(names)), key=lambda i: (-scores[i], names[i]))
    out = []
    prev_score, prev_rank = None, 0
    for pos, i in enumerate(order, start=1):
        if scores[i] == prev_score:
            rank = prev_rank
        else:
            rank = pos
            prev_rank, prev_score = rank, scores[i]
        out.append({"name": names[i], "score": scores[i], "rank": rank})
    return out
