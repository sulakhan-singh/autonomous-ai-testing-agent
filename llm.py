"""Optional structured model adapter. Set OPENAI_API_KEY and OPENAI_MODEL to enable."""
import json
import os
from urllib.request import Request, urlopen

def model_json(instruction, payload):
    key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL")
    if not key or not model:
        return None
    body = json.dumps({"model": model, "response_format": {"type": "json_object"},
        "messages": [{"role": "system", "content": instruction + " Return a JSON object."},
                     {"role": "user", "content": json.dumps(payload)}]}).encode()
    request = Request("https://api.openai.com/v1/chat/completions", data=body,
                      headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
    with urlopen(request, timeout=60) as response:
        result = json.load(response)
    return json.loads(result["choices"][0]["message"]["content"])

