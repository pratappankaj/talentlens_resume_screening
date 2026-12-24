def rank_candidates(candidates):
    return sorted(candidates,key=lambda c:c['score'],reverse=True)
