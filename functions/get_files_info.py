import os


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
            is_file = os.path.isfile(fullPath_abspath)
            file_size = os.path.getsize(fullPath_abspath)
            result += f"{item}: file_size={file_size} bytes, is_dir={not is_file}\n"
        return result
    except Exception as e:
        return f"Error: {str(e)}"
