saved_query = []

def load_cache():
    from database.models import Prompt
    global saved_query
    saved_query = [p.general_prompt for p in Prompt.query.filter(
        Prompt.general_prompt.isnot(None)).all()
     if len(p.general_prompt) > 2]