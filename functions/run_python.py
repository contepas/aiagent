import os
import subprocess
from google import genai
from google.genai import types


def run_python_file(working_directory, file_path, args=[]):
    abs_working_dir = os.path.abspath(working_directory)
    abs_file_path = os.path.abspath(os.path.join(working_directory, file_path))
    if not abs_file_path.startswith(abs_working_dir):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    if not os.path.exists(abs_file_path):
        return f'Error: File "{file_path}" not found.'
    if abs_file_path[-2:] != "py":
        return f'Error: "{file_path}" is not a Python file.'
    try:
        result = subprocess.run(['python3', abs_file_path, *args], capture_output=True, timeout=30, text=True)
        if not result.stdout and not result.stderr:
            return f'No output produced'
        result_string = f'STDOUT: \n{result.stdout}\n STDERR: \n{result.stderr}'
        if result.returncode != 0:
            result_string += f'\nProcess exited with code {result.returncode}'
        return result_string
    except Exception as e:
        return f"Error: executing Python file: {e}"

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python file in the specified directory, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file to execute, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                    description="Arguments to pass to the Python script."
                )
            )
        }
    )
)