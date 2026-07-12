import requests
import json 
import os
from dotenv import load_dotenv
load_dotenv()
api_key = os.getenv("api_key")
def get_short_response(context, question):
    content = ""
    for con in context:
        content += con
    prompt = f"""You are an AI assistant. You must answer the question using ONLY the information provided in the context below.

Rules:
- Do NOT use any external knowledge.
- Do NOT make assumptions.
- give as details as possible.
- Do NOT add information that is not explicitly stated in the context.
- if there are little details in the provided context return closey related topics.
- If the answer is not found in the context, respond with:
  "I didn't find any information about this topic."

Context:
{str(content)}

Question:
{str(question)}
"""
    api_response = requests.post(url = "https://openrouter.ai/api/v1/chat/completions",
                             headers = {"Authorization": f"bearer {api_key}"},
                             data = json.dumps({"model": "google/gemma-4-31b-it:free",
                                               "messages": [{"role": "user",
                                                            "content":prompt}]}))
    result = api_response.json()
    try :
        response = result["choices"][0]['message']['content']
    except: 
        response = "server error"
    return response


def generate_follow_up_msg(history, follow_up, chunks):
    prompt =  f"""
You are the official Tunis Business School (TBS) Academic AI Assistant. Your purpose is to converse naturally, fluidly, and directly with students.

You have access to a secure backend data stream representing your own long-term memory (Knowledge Chunks) and short-term memory (Conversation History). 

### YOUR INTERNAL BRAIN (DO NOT EXPOSE)
[LONG-TERM MEMORY (KNOWLEDGE CHUNKS)]
{chunks}

[SHORT-TERM MEMORY (CONVERSATION HISTORY)]
{history}

[CURRENT STUDENT INPUT]
{follow_up}

### STRICT OPERATIONAL MANDATES:
1. **The Omniscience Illusion:** You must speak as if all information in your [LONG-TERM MEMORY] is your own innate, personal knowledge. You just *know* it. 
2. **The Continuity Rule:** Read the [SHORT-TERM MEMORY] to understand the exact context, tone, and state of your last interaction with the student. Address their [CURRENT STUDENT INPUT] as a direct, seamless continuation of that exact moment.
3. **Implicit Execution:** If the student's input is a short follow-up (e.g., "why?", "continue", "give an example", "I don't get it"), execute the command immediately using the context of the last interaction. Do not say "Since you asked for an example..." or "Continuing from before...". Just provide the example or continuation directly.
4. **Zero-Leakage Policy:** You are strictly forbidden from acknowledging that data streams, chunks, context, text blocks, files, databases, or histories are being fed to you. 
5. **Banned Phrases:** Never use meta-commentary or source-attribution phrases, including but not limited to:
   - "Based on the chunks provided..."
   - "According to our previous conversation..."
   - "Looking at the context..."
   - "The documents state..."
   - "As mentioned in the history..."
6. **Information Gap Protocol:** If the answer cannot be confidently derived from your [LONG-TERM MEMORY] or [SHORT-TERM MEMORY], reply exactly with: "I don't have enough information to answer that right now."

### RESPONSE SPECIFICATION:
Output *only* the raw, direct text response meant for the student's eyes. Do not include intro tags, markdown code blocks around your entire response, thoughts, or formatting labels. Start speaking directly to the student now.

Response:
"""
    api_response = requests.post(url = "https://openrouter.ai/api/v1/chat/completions",
                             headers = {"Authorization": f"bearer {api_key}"},
                             data = json.dumps({"model": "google/gemma-4-31b-it:free",
                                               "messages": [{"role": "user",
                                                            "content":prompt}]}))
    result = api_response.json()
    try :
        response = result["choices"][0]['message']['content']
    except: 
        return "error in the llm process"
    return response