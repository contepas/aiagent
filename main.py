import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.get_files_info import schema_get_files_info
from functions.get_files_info import available_functions
from functions.get_files_info import system_prompt
from functions.get_files_info import config


def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)
    if len(sys.argv) < 2:
        raise sys.exit("No prompt exception")
    request = sys.argv[1]
    messages = [
        types.Content(role="user", parts=[types.Part(text=request)])
    ]
    response = client.models.generate_content(model = "gemini-2.0-flash-001", contents = messages, config = config)
    if response.function_calls:
        for function_call_part in response.function_calls:
            print(f"Calling function: {function_call_part.name}({function_call_part.args})")
    else:
        print(response.text)
    if "--verbose" in sys.argv:
        print(f"User prompt: {request}")
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")


if __name__ == "__main__":
    main()
