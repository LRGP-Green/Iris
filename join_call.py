import json

config =     {
        "type": "function",
        "function": {
            "name": "call_join_user",
            "description": "Join the call of the person who message you, or join the call of a specific user",
            "parameters": {
                "type": "object",
                "properties": {
                    "id": {
                        "type": "string",
                        "description": "The id of the target user",
                    },
                    "overideCallUser": {
                        "type": "boolean",
                        "description": "Join the call of the supplied user id instead of the person who sent the message",
                    },
                },
                    "required": ["id"],
                },

        },
    }

params = ["async"]
async def func(data,params, channel_id):

    result = {"STATUS":"FAILED"}

    if params["messageAuthor"].voice:
        await params["messageAuthor"].voice.channel.connect()
        result = {"STATUS":"SUCCESS", "MESSAGE":f"Successfully joined {params["messageAuthor"].voice.channel.name}."}

    return json.dumps(result)



    #print("DATA: ", data, "PARAMS:", params)#

    #username = await data["bot"].fetch_user(params["id"])

    #print(username)

    #return str(username)
