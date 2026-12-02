"""Pilot: old coarse invalidation, retained as RED baseline only."""
def classify(before, after):
    status = 'RETEST' if before != after else 'REUSE'
    return {'core':status,'q60':status,'unknown':[]}
