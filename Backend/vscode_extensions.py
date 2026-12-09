import platform
import shutil
import subprocess
from pathlib import Path
import os


# Required VS Code extensions
REQUIRED_EXTENSIONS = [
    "ms-python.python"
]


def get_required_extensions():
    return REQUIRED_EXTENSIONS.copy()


def find_vscode():

    code_path = shutil.which("code")

    if code_path:
        return code_path

    if platform.system() == "Darwin":

        locations = [
            Path("/Applications/Visual Studio Code.app"),
            Path.home() / "Applications/Visual Studio Code.app"
        ]

        for location in locations:
            cli = location / "Contents/Resources/app/bin/code"

            if cli.is_file():
                return str(cli)

    elif platform.system() == "Windows":

        locations = [
            Path(os.environ.get("LOCALAPPDATA", ""))
            / "Programs/Microsoft VS Code/bin/code.cmd",

            Path(os.environ.get("ProgramFiles", "C:/Program Files"))
            / "Microsoft VS Code/bin/code.cmd"
        ]

        for location in locations:
            if location.is_file():
                return str(location)

    return None


def install_extensions(dry_run=True):

    extensions = get_required_extensions()

    if dry_run:
        return {
            "success": True,
            "message": "Extension installation preview",
            "extensions": extensions
        }

    code_path = find_vscode()

    if not code_path:
        return {
            "success": False,
            "message": "VS Code was not detected."
        }

    for extension in extensions:

        try:
            result = subprocess.run(
                [code_path, "--install-extension", extension],
                capture_output=True,
                text=True,
                timeout=300
            )

            if result.returncode != 0:
                return {
                    "success": False,
                    "message": f"Failed to install {extension}",
                    "details": result.stderr or result.stdout
                }

        except (OSError, subprocess.TimeoutExpired) as error:

            return {
                "success": False,
                "message": str(error)
            }

    return {
        "success": True,
        "message": "Required VS Code extensions installed."
    }


if __name__ == "__main__":

    print("Required extensions:")
    print(get_required_extensions())

    print("VS Code location:")
    print(find_vscode())

    print("Installation preview:")
    print(install_extensions(dry_run=True))