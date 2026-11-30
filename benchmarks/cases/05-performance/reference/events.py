def select_allowed(events, allowed):
    allowed = set(allowed)
    return [event for event in events if event in allowed]
