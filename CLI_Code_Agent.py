from groq import Groq
from dotenv import load_dotenv
import os
import subprocess
import json
load_dotenv()

client = Groq(
    api_key = os.getenv("api_key")
)
chat_history = [
    {
        "role": "system", "content": "For every general question, respond in a maximum of 10 words. Whenever the user asks you to create or modify files, Use cli_agent for terminal commands and write_file for creating or modifying file contents.. Never just provide code.you are running on windows cmd never use linux commands like cat, touch, or heredocs use windows commands only"
    }
]
tool = [
    {
        "type": "function",
        "function": {
            "name": "cli_agent",
            "description": "make coding project",
            "parameters": {
                "type":"object",
                "properties": {
                    "cmd": {
                        "type": "string",
                        "description": "you make software/website or coding project"
                    }
                },
                "required": ["cmd"]
            }
        }
    },
    {
        "type": "function",
        "function":{
            "name": "write_file",
            "description":"Create or overwrite a file with the given content",
            "parameters": {
                "type": "object",
                "properties": {
                    "filename":{
                        "type": "string",
                        "description": "name or path of file"
                    },
                    "content": {
                        "type": "string",
                        "description": "complete content to write into file"
                    }
                },
                
                "required": ["filename", "content"]
            }
        }
         
    }
]

def cli_agent(cmd: str):
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=15)
    return f"Output: {result.stdout}\nError: {result.stderr}\nExit code: {result.returncode}"
def write_file(filename: str, content: str):
    with open(filename, "w", encoding="utf-8") as f:
        f.write(content)
        print("write_file called")
    return f"{filename} created successfully"
def main():
    while True:
        query = input("Query: ").strip()
        if query == "exit":
            break
        chat_history.append({
            "role": "user", "content": query
        })
        response = client.chat.completions.create(
            model= "openai/gpt-oss-120b",
            messages=chat_history,
            tools=tool,
            tool_choice= "auto"
        )
        ai_reply = response.choices[0].message
        chat_history.append(ai_reply.model_dump(exclude_none= True))
        while ai_reply.tool_calls:
            for tool_call in ai_reply.tool_calls:
                fun_name = tool_call.function.name
                fun_arg = json.loads(tool_call.function.arguments)
                if fun_name == "cli_agent":
                    result = cli_agent(**fun_arg)
                elif fun_name == "write_file":
                    print("ARGUMENTS:", fun_arg)
                    result = write_file(**fun_arg)
                chat_history.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result
                    })
                    
            response = client.chat.completions.create(
                        model="openai/gpt-oss-120b",
                        messages=chat_history,
                        tools=tool,
                        tool_choice="auto"
                    )
            ai_reply = response.choices[0].message
            chat_history.append(ai_reply.model_dump(exclude_none =True))
        print(f"AI: {ai_reply.content}")
if __name__ == "__main__":
    main()