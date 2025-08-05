import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types

from prompts import system_prompt
from call_function import call_function, available_functions


def main():
    load_dotenv()

    args = []
    for arg in sys.argv[1:]:
        if not arg.startswith("--"):
            args.append(arg)
    if not args:
        print("AI Code Assistant")
        print('\nUsage: python main.py "your prompt here" [--verbose]')
        print('Example: python main.py "How do I fix the calculator?"')
        sys.exit(1)

    verbose = "--verbose" in sys.argv
    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)
    user_prompt = " ".join(args)

    if verbose:
        print(f"User prompt: {user_prompt}")

    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)])
    ]
    generate_content(client, messages, verbose)


# Generates content using the Gemini API.
def generate_content(client, messages, verbose):
    config=types.GenerateContentConfig(
        tools=[available_functions], 
        system_instruction=system_prompt,
        temperature=0.1 # Lower temperature for more deterministic responses
    )

    for iteration in range(20):
        try:
            response = client.models.generate_content(
                model = "gemini-2.0-flash-001", contents = messages, config = config
            )
            for candidate in response.candidates:
                messages.append(candidate.content)

            if verbose:
                print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
                print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
            
            if not response.function_calls:
                if response.text:
                    print("Final response:")
                    print(response.text)
                break
            
            function_responses = []
            for function_call_part in response.function_calls:
                function_call_result = call_function(function_call_part, verbose)
                if (not function_call_result.parts 
                    or not function_call_result.parts[0].function_response.response):
                    raise Exception("No function call response")
                if verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
                function_responses.append(function_call_result.parts[0])
            if not function_responses:
                raise Exception("No function responses generated")
            tool_content = types.Content(role="tool", parts=function_responses)
            messages.append(tool_content)
        except Exception as e:
            print(f"Error occurred: {e}")
            break


if __name__ == "__main__":
    main()
