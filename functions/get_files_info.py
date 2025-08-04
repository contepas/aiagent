import os
from google import genai
from google.genai import types

def get_files_info(working_directory, directory=None):
    try:
        if not isinstance(directory, str):
            return f'Error: no directory was given'
        fullPath = os.path.join(working_directory, directory)
        working_directory_abspath = os.path.abspath(working_directory)
        fullPath_abspath = os.path.abspath(fullPath)
        if ".." in directory or not fullPath_abspath.startswith(working_directory_abspath):
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        if not os.path.isdir(fullPath_abspath):
            return f'Error: "{directory}" is not a directory' 
        dir_content = os.listdir(fullPath_abspath)
        result = ""
        for item in dir_content:
            item_path = f"{fullPath_abspath}/{item}"
            is_file = os.path.isfile(item_path)
            file_size = os.path.getsize(item_path)
            result += f"{item}: file_size={file_size} bytes, is_dir={not is_file}\n"
        return result
    except Exception as e:
        return f"Error: {str(e)}"

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, list files in the working directory itself.",
            )
        }
    )
)

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
    ]
)

system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
"""

config=types.GenerateContentConfig(
    tools=[available_functions], system_instruction=system_prompt
)
