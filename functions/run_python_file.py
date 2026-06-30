import os
import subprocess
from google.genai import types



def run_python_file(
    working_directory: str,
    file_path: str,
    args: list[str] | None = None
) -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)

        absolute_file = os.path.normpath(
            os.path.join(working_dir_abs, file_path)
        )

        # 1. path safety check
        valid_target = (
            os.path.commonpath([working_dir_abs, absolute_file])
            == working_dir_abs
        )

        if not valid_target:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        # 2. file must exist and be a file
        if not os.path.isfile(absolute_file):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        # 3. must be python file
        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        # 4. build command
        command = ["python", absolute_file]

        if args:
            command.extend(args)

        # 5. run process
        result = subprocess.run(
            command,
            cwd=working_dir_abs,
            capture_output=True,
            text=True,
            timeout=30
        )

        # 6. build output
        output_parts = []

        if result.returncode != 0:
            output_parts.append(f"Process exited with code {result.returncode}")

        if not result.stdout.strip() and not result.stderr.strip():
            output_parts.append("No output produced")

        if result.stdout:
            output_parts.append(f"STDOUT:\n{result.stdout.strip()}")

        if result.stderr:
            output_parts.append(f"STDERR:\n{result.stderr.strip()}")

        return "\n".join(output_parts)

    except Exception as e:
        return f"Error: executing Python file: {e}"

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python file with optional arguments",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Python file to execute",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="Optional command-line arguments",
            ),
        },
        required=["file_path"],
    ),
)