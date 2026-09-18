saved_query = []

def load_cache():
    from database.models import Exchange

    global saved_query
    saved_query = set(p.normalized_prompt for p in Exchange.query.filter(
        Exchange.normalized_prompt.isnot(None) & Exchange.status == "message").all()
     if len(p.normalized_prompt) > 2)