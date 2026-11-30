import json

config =     {
        "type": "function",
        "function": {
            "name": "call_leave",
            "description": "Leave the call of the person who message you, or leave the call of a specific user",
            "parameters": {
                "type": "object",
                "properties": {
                    "id": {
                        "type": "string",
                        "description": "The id of the target user",
                    },
                    "overideCallUser": {
                        "type": "boolean",
                        "description": "Leave the call of the supplied user id instead of the person who sent the message",
                    },
                },
                    "required": ["id"],
                },

        },
    }

params = ["async"]
async def func(data,params, channel_id):

    result = {"STATUS":"FAILED"}

    guild = params["messageAuthor"].guild

    if guild and guild.voice_client:
        channel_name = guild.voice_client.channel.name
        await guild.voice_client.disconnect()
        result = {"STATUS":"SUCCESS", "MESSAGE":f"Successfully left {channel_name}."}

    return json.dumps(result)



    #print("DATA: ", data, "PARAMS:", params)#

    #username = await data["bot"].fetch_user(params["id"])

    #print(username)

    #return str(username)
