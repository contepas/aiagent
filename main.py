import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.get_files_info import get_files_info
from functions.run_python import run_python_file
from functions.write_file import write_file
from functions.get_file_content import get_file_content
from prompts import system_prompt
from call_function import available_functions

def call_function(function_call_part, verbose=False):
    if verbose:
        print(f"Calling function: {function_call_part.name}({function_call_part.args})")
    else:
        print(f" - Calling function: {function_call_part.name}")
    function_name = function_call_part.name
    args = function_call_part.args
    functions_dict = {
        "run_python_file": run_python_file,
        "write_file": write_file,
        "get_file_content": get_file_content,
        "get_files_info": get_files_info
    }
    if function_name in functions_dict:
        function_result = functions_dict[function_name](
            working_directory="./calculator",
            **args
        )
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"result": function_result},
                )
            ],
        )
    else:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )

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
    config=types.GenerateContentConfig(
        tools=[available_functions], system_instruction=system_prompt
    )
    response = client.models.generate_content(model = "gemini-2.0-flash-001", contents = messages, config = config)
    if response.function_calls:
        for function_call_part in response.function_calls:
            function_call_result = call_function(function_call_part, verbose="--verbose" in sys.argv)
            if function_call_result.parts[0].function_response.response:
                if "--verbose" in sys.argv:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
                else:
                    print(f"{function_call_result.parts[0].function_response.response}")
            else:
                raise SystemExit("No function response")
    else:
        print(response.text)
    if "--verbose" in sys.argv:
        print(f"User prompt: {request}")
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")


if __name__ == "__main__":
    main()
