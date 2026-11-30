import discord

from ollama import chat
from ollama import ChatResponse
import json
"""
response: ChatResponse = chat(model='gemma4:31b-cloud', messages=[
  {
    'role': 'user',
    'content': 'Why is the sky blue?',
  },
])
print(response['message']['content'])
# or access fields directly from the response object
print(response.message.content)
"""


def sanitize_for_json(obj):
    """Recursively converts Discord objects and non-serializable types into simple primitives."""
    if isinstance(obj, dict):
        return {k: sanitize_for_json(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [sanitize_for_json(item) for item in obj]
    elif isinstance(obj, (discord.Member, discord.User)):
        return obj.name  # or str(obj.id)
    elif isinstance(obj, (discord.Guild, discord.TextChannel, discord.VoiceChannel)):
        return obj.name
    elif not isinstance(obj, (str, int, float, bool, type(None))):
        return str(obj)
    return obj


class OpenAI:
    def __init__(self,api_key):
        self.api_key = api_key
        self.responses = __responseCreator__()


class __responseCreator__:
    def __init__(self):
        pass
    def create(self, model="gpt-5.5", input = [],tools = []):
        #print(input)
        clean_input = sanitize_for_json(input)

        if tools == []:
            tools = None

        response: ChatResponse = chat(model='gemma4:31b-cloud', messages=clean_input, tools = tools)

        output_text = response['message']['content']

        tool_calls = response.message.tool_calls or []


        #print( response['message'])
        return __response__(output_text = output_text,tool_calls=tool_calls,raw_response=response)

class __response__:
    def __init__(self, output_text = "test", tool_calls = None, raw_response = None):
        self.output_text = output_text
        self.raw_response = raw_response
        self.tool_calls = tool_calls or []
