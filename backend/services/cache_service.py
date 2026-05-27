saved_query = []

def load_cache():
    from database.models import Prompt
    global saved_query
    saved_query = [p.normalized_prompt for p in Prompt.query.filter(
        Prompt.normalized_prompt.isnot(None)).all()
     if len(p.normalized_prompt) > 2]