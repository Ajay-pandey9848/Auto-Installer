
"""
AUTO INSTALLER - BACKEND SERVICE
Phase 1: System checks and software detection
"""

import platform
import shutil
import subprocess


# Supported development tools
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


def install_tool(name, dry_run=True):

    package_ids = {
        "Python": "Python.Python.3.13",
        "Visual Studio Code": "Microsoft.VisualStudioCode",
        "Git": "Git.Git",
        "Node.js": "OpenJS.NodeJS.LTS"
    }

    # Check supported software
    if name not in package_ids:
        return {
            "success": False,
            "message": "Unsupported tool"
        }

    # Check operating system
    if platform.system() != "Windows":
        return {
            "success": False,
            "message": "Installation supports Windows only"
        }

    # Check WinGet availability
    if not shutil.which("winget"):
        return {
            "success": False,
            "message": "Winget not found"
        }

    # Prepare installation command
    command = [
        "winget", "install",
        "--id", package_ids[name],
        "--exact",
        "--source", "winget",
        "--accept-package-agreements",
        "--accept-source-agreements"
    ]

    # Preview installation
    if dry_run:
        return {
            "success": True,
            "message": f"Installation preview for {name}"
        }

    # Skip already installed software
    tool_status = detect_tool(name)

    if tool_status["installed"]:
        return {
            "success": True,
            "skipped": True,
            "message": f"{name} is already installed."
        }

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=1800,
            check=False,
            shell=False
        )

        output = "\n".join(
            part for part in (result.stdout, result.stderr)
            if part
        ).strip()

        if result.returncode == 0:
            return {
                "success": True,
                "message": f"{name} installation completed",
                "details": output
            }

        return {
            "success": False,
            "message": f"{name} installation failed",
            "return_code": result.returncode,
            "details": output or "No error details available"
        }

    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "message": "Installation timed out after 30 minutes"
        }

    except OSError as error:
        return {
            "success": False,
            "message": str(error)
        }


    


# ---------------------------------
# 7. TEST BACKEND INDEPENDENTLY
# ---------------------------------

if __name__ == "__main__":

    import json

    report = get_setup_report()

    print("\nAUTO INSTALLER SYSTEM REPORT")
    print("=" * 35)

    print(json.dumps(report, indent=4))
