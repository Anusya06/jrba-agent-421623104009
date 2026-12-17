"""Helper functions for the Kurinji support agent. Bugs fixed with tests."""
import json, re

def parse_tool_call(text):
    """Return (name, arguments) from the first JSON object, including nested objects."""
    start=text.find('{')
    if start==-1:return None
    try:
        data, _ = json.JSONDecoder().raw_decode(text[start:])
        if not isinstance(data,dict) or 'name' not in data:return None
        return data['name'],data.get('arguments',{})
    except (ValueError,TypeError):return None

def trim_history(messages,max_messages):
    if not messages or max_messages<=0:return messages[:1] if messages else []
    if len(messages)<=max_messages:return list(messages)
    if max_messages==1:return [messages[0]]
    return [messages[0]]+list(messages[-(max_messages-1):])

def should_stop(step,max_steps,response):
    return not (response or {}).get('tool_calls') or step>=max_steps

def is_repeated_call(previous,current):
    if previous is None:return False
    return previous.get('name')==current.get('name') and previous.get('arguments',{})==current.get('arguments',{})

def estimate_tokens(text):
    return (len(text)+3)//4

def redact_phone(text):
    return re.sub(r"\b[6-9]\d{9}\b",lambda m:"XXXXXX"+m.group(0)[-4:],text)
