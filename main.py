import os
from collections import defaultdict

import discord
from discord.ext import commands
import json


from AI_ENGINE import OpenAI


import time

from dotenv import load_dotenv

import asyncio




# Put keys here or use. :3


load_dotenv()



DISCORD_TOKEN = os.environ["DISCORD_TOKEN"]
OPENAI_API_KEY = "OPENAI_API_KEY"

client = OpenAI(api_key=OPENAI_API_KEY)

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

# Stores recent conversation for each channel.

with open("memory.json") as f:
    # 1. Load the JSON data as a standard dict
    data = json.load(f)

    # 2. Initialize defaultdict with `dict` as the factory, then load the data
    memory = defaultdict(list, data)

SYSTEM_PROMPT = (
    "You are a friendly Discord bot. "
    "Keep replies short, natural, and conversational."
    "Respond if someone says Iris in the beginning of a prompt or message."
)

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")



def debug_log(message, channel_id):

    print("DEBUG:", message["message"])

    with open(os.path.join("logs", f"{time.time()}.txt") , "w") as f:
        f.write(message["message"])

    # In a real app, you would fetch real API data here
    return json.dumps({"STATUS":"SUCCESS"})


async def change_profile_picture(message, channel_id):

    print("TARGET_FILE:", message["image"])

    with open(os.path.join("profilePictures",message["image"]), 'rb') as image:
        await bot.user.edit(avatar=image.read())

    # In a real app, you would fetch real API data here
    return json.dumps({"STATUS":"SUCCESS"})
    #return json.dumps({"STATUS":"FAIL NOT IMPLEMENTED"})


def get_profile_picture_options(options, channel_id):
    print(options)

    # In a real app, you would fetch real API data here
    return json.dumps({"STATUS":"SUCCESS", "IMAGES":os.listdir("profilePictures")})

available_functions = {
    "debug_log": debug_log,
    "change_profile_picture": change_profile_picture,
    "get_profile_picture_options": get_profile_picture_options,
}

tools = [
    {
        "type": "function",
        "function": {
            "name": "debug_log",
            "description": "Logs a debug message to system logs.",
            "parameters": {
                "type": "object",
                "properties": {
                    "message": {
                        "type": "string",
                        "description": "The log message or system event description to record.",
                    },
                },
                "required": ["message"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "change_profile_picture",
            "description": "Sets profile picture to a specific image",
            "parameters": {
                "type": "object",
                "properties": {
                    "image": {
                        "type": "string",
                        "description": "The name of the profile picture, including the extension",
                    },
                },
                "required": ["message"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_profile_picture_options",
            "description": "Gets profile picture options",
            "parameters": {}
        },
    }
]

import os
import sys
import importlib.util

tools_dir = "tools"
loaded_tools = {}

funcData = {"bot":bot}

for folder in os.listdir(tools_dir):
    folder_path = os.path.join(tools_dir, folder)

    # Check if it's a directory
    if os.path.isdir(folder_path):
        tool_file = os.path.join(folder_path, "tool.py")

        # Check if tool.py exists inside this folder
        if os.path.isfile(tool_file):
            # Use the folder name as the module name (e.g., "exampleTool")
            module_name = folder

            spec = importlib.util.spec_from_file_location(module_name, tool_file)
            if spec and spec.loader:
                module = importlib.util.module_from_spec(spec)
                sys.modules[module_name] = module
                spec.loader.exec_module(module)

                # Store in dictionary so you can access them easily
                loaded_tools[module_name] = module

                if "async" in module.params:
                    #Function contains ASYNCchannel_id
                    async def async_wrapper(x, channel_id):
                        return await module.func(funcData, x, channel_id)

                    available_functions[module.config["function"]["name"]] = async_wrapper
                else:
                    #Normal python function
                    available_functions[module.config["function"]["name"]] = lambda x, channel_id: module.func(funcData, x, channel_id)

                tools.append(module.config)

                #module.func({"test":"test"},{})

# Now loaded_tools["exampleTool"] holds your loaded tool.py module!
@bot.event
async def on_message(message):

    print(message)
    if message.author.bot:
        return

    print(message.author)

    # Only respond if mentioned or starts with "Iris"

    print("TESTING:", bot.user in message.mentions, message.content.lower().startswith("iris"))
    if bot.user in message.mentions or message.content.lower().startswith("iris"):

        print(message.author)
        channel_id = str(message.channel.id)

        memory[channel_id].append({
            "role": "user",
            "content": f"Message from '{message.author}': {message.content}"
        })

        # Keep only the last 20 messages.
        #memory[channel_id] = memory[channel_id][-20:]

        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        messages.extend(memory[channel_id])

        try:
            response = client.responses.create(available_functions,
                #model="gpt-5.5",
                input=messages,
                tools=tools
            )

            response_message = response.output_text
            tool_calls = response.tool_calls


            if tool_calls:
                # 1. Append the raw response message object to history (preserves proper Pydantic ToolCall format)
                if hasattr(response, 'message'):
                    messages.append(response.message)
                else:
                    messages.append({
                        "role": "assistant",
                        "content": response.output_text or "",
                        "tool_calls": [
                            {
                                "function": {
                                    "name": tc.function.name,
                                    "arguments": tc.function.arguments if isinstance(tc.function.arguments, dict) else {}
                                }
                            }
                            for tc in tool_calls
                        ]
                    })


                for tool_call in tool_calls:
                    print(tool_call.function)
                    function_name = tool_call.function.name

                    if function_name in available_functions:
                            func = available_functions[function_name]
                            # Handle async and sync tool functions properly
                            if asyncio.iscoroutinefunction(func):

                                args = tool_call.function.arguments

                                args["messageAuthor"] = message.author
                                function_response = await  func(args, channel_id)
                            else:
                                function_response = func(tool_call.function.arguments, channel_id)

                            # Feed function response back to OpenAI
                            messages.append(
                                {
                                    "role": "tool",
                                    "name": function_name,
                                    "content": function_response,
                                }
                            )

                second_response = client.responses.create(
                    model="gpt-4o-mini",
                    input=messages,
                )
                reply = second_response.output_text
            else:

                reply = response.output_text

        except Exception as e:
            reply = f"Error: {e}"
            raise (e)

        memory[channel_id].append({
            "role": "assistant",
            "content": reply
        })

        if reply == "":
            reply = "IRIS RETURNED WITH AN EMPTY MESSAGE >~<"
        await message.reply(reply)

    print(memory)

    with open("memory.json", "w") as f:
        json.dump(memory,f, indent=4)

    await bot.process_commands(message)

@bot.command()
async def ping(ctx):
    await ctx.send("Pong!")

bot.run(DISCORD_TOKEN)
