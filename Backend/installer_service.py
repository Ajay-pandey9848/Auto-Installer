
"""
AUTO INSTALLER - BACKEND SERVICE
Phase 1: System checks and software detection
"""

import platform
import shutil
import subprocess



TOOL_CONFIG = {
    "Python": {
        "commands": [
            ["python", "--version"],
            ["python3", "--version"]
        ],
        "executables": ["python", "python3", "py"]
    },

    "Visual Studio Code": {
        "commands": [["code", "--version"]],
        "executables": ["code"]
    },

    "Git": {
        "commands": [["git", "--version"]],
        "executables": ["git"]
    },

    "Node.js": {
        "commands": [["node", "--version"]],
        "executables": ["node"]
    }
}


# ---------------------------------
# 1. SYSTEM INFORMATION
# ---------------------------------

def get_system_info():

    system_name = platform.system()
    release = platform.release()

    return {
        "system": system_name,
        "display_name": f"{system_name} {release}",
        "release": release,
        "architecture": platform.architecture()[0],
        "machine": platform.machine(),
        "python_version": platform.python_version()
    }


# ---------------------------------
# 2. CHECK SOFTWARE VERSION
# ---------------------------------

def get_version(command):

    if not shutil.which(command[0]):
        return None

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
            shell=False
        )

        if result.returncode == 0:
            output = (result.stdout or result.stderr).strip()

            if output:
                return output.splitlines()[0]

    except (OSError, subprocess.TimeoutExpired):
        pass

    return None


# ---------------------------------
# 3. DETECT INDIVIDUAL TOOL
# ---------------------------------

def detect_tool(tool_name):

    config = TOOL_CONFIG.get(tool_name)

    if config is None:
        return {
            "name": tool_name,
            "installed": False,
            "version": None,
            "status": "Unsupported tool"
        }

    executable_path = None

    for executable in config["executables"]:

        executable_path = shutil.which(executable)

        if executable_path:
            break

    if not executable_path:
        return {
            "name": tool_name,
            "installed": False,
            "version": None,
            "status": "Not detected"
        }

    version = None

    for command in config["commands"]:

        version = get_version(command)

        if version:
            break

    return {
        "name": tool_name,
        "installed": True,
        "version": version or "Version unavailable",
        "status": "Detected"
    }


# ---------------------------------
# 4. DETECT ALL TOOLS
# ---------------------------------

def detect_all_tools():

    results = []

    for tool_name in TOOL_CONFIG:

        results.append(detect_tool(tool_name))

    return results


# ---------------------------------
# 5. VALIDATE TOOL SELECTION
# ---------------------------------

def validate_tool_selection(selected_tools):

    if not selected_tools:

        return {
            "valid": False,
            "message": "Please select at least one tool."
        }

    invalid_tools = [
        tool for tool in selected_tools
        if tool not in TOOL_CONFIG
    ]

    if invalid_tools:

        return {
            "valid": False,
            "message": "Unsupported tools: " + ", ".join(invalid_tools)
        }

    return {
        "valid": True,
        "message": "Tool selection is valid.",
        "selected": list(selected_tools)
    }


# ---------------------------------
# 6. COMPLETE SYSTEM REPORT
# ---------------------------------

def get_setup_report():

    tools = detect_all_tools()

    installed = sum(
        1 for tool in tools
        if tool["installed"]
    )

    return {
        "system": get_system_info(),

        "tools": tools,

        "summary": {
            "total_tools": len(tools),
            "detected_tools": installed,
            "missing_tools": len(tools) - installed
        }
    }

# Software installation functionality



# Windows installation packages
WINGET_PACKAGES = {
    "Python": "Python.Python.3.11",
    "Visual Studio Code": "Microsoft.VisualStudioCode",
    "Git": "Git.Git",
    "Node.js": "OpenJS.NodeJS.LTS"
}

# macOS installation packages
BREW_PACKAGES = {
    "Python": "python@3.11",
    "Visual Studio Code": "visual-studio-code",
    "Git": "git",
    "Node.js": "node"
}


def find_homebrew():
    brew = shutil.which("brew")

    if brew:
        return brew

    from pathlib import Path

    for location in [
        "/opt/homebrew/bin/brew",
        "/usr/local/bin/brew"
    ]:
        if Path(location).is_file():
            return location

    return None


def get_install_command(name, os_name=None):

    if os_name is None:
        os_name = platform.system()

    if name not in WINGET_PACKAGES:
        return None

    if os_name == "Windows":
        winget = shutil.which("winget")

        if not winget:
            return None

        return [
            winget,
            "install",
            "--id",
            WINGET_PACKAGES[name],
            "--exact",
            "--source",
            "winget",
            "--accept-package-agreements",
            "--accept-source-agreements"
        ]

    if os_name == "Darwin":
        brew = find_homebrew()

        if not brew:
            return None

        command = [brew, "install"]

        if name == "Visual Studio Code":
            command.append("--cask")

        command.append(BREW_PACKAGES[name])

        return command

    return None


def install_tool(name, dry_run=True):

    def response(success, message, **extra):
        return {
            "name": name,
            "success": success,
            "message": message,
            "status": message,
            **extra
        }

    if name not in WINGET_PACKAGES:
        return response(False, "Unsupported tool")

    os_name = platform.system()

    if os_name not in ["Windows", "Darwin"]:
        return response(False, "Unsupported operating system")

    if dry_run:
        command = get_install_command(name)

        return response(
            command is not None,
            "Installation preview" if command else
            "Required package manager not found",
            command=command
        )

    detection = detect_tool(name)

    if name == "Visual Studio Code":
        from Backend.vscode_extensions import find_vscode
        installed = bool(find_vscode())
    else:
        installed = detection["installed"]

    if not installed:

        command = get_install_command(name)

        if command is None:
            return response(
                False,
                "WinGet or Homebrew is required."
            )

        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=1800,
                check=False
            )

            if result.returncode != 0:
                return response(
                    False,
                    f"{name} installation failed",
                    details=result.stderr or result.stdout
                )

        except (OSError, subprocess.TimeoutExpired) as error:
            return response(False, str(error))

    # Install Python extension with VS Code
    if name == "Visual Studio Code":

        from Backend.vscode_extensions import install_extensions

        extension_result = install_extensions(dry_run=False)

        if not extension_result["success"]:
            return response(
                False,
                extension_result["message"]
            )

        return response(
            True,
            "VS Code and Python extension are ready."
        )

    if installed:
        return response(
            True,
            f"{name} is already installed.",
            skipped=True
        )

    return response(
        True,
        f"{name} installation command completed."
    )


def install_selected_tools(selected_tools):

    validation = validate_tool_selection(selected_tools)

    if not validation["valid"]:
        return {
            "success": False,
            "message": validation["message"],
            "results": []
        }

    results = []

    for tool in selected_tools:
        results.append(
            install_tool(tool, dry_run=False)
        )

    successful = sum(
        1 for result in results if result["success"]
    )

    return {
        "success": successful == len(results),
        "message": f"{successful}/{len(results)} tools completed.",
        "results": results
    }


if __name__ == "__main__":

    import json

    print(json.dumps(get_setup_report(), indent=4))
