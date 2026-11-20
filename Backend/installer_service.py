
import platform
import shutil
import subprocess

TOOLS = {
    "Python": {
        "id": "Python.Python.3.13",
        "command": "python",
        "version_arg": "--version"
    },
    "Visual Studio Code": {
        "id": "Microsoft.VisualStudioCode",
        "command": "code",
        "version_arg": "--version"
    },
    "Git": {
        "id": "Git.Git",
        "command": "git",
        "version_arg": "--version"
    },
    "Node.js": {
        "id": "OpenJS.NodeJS.LTS",
        "command": "node",
        "version_arg": "--version"
    },
    "7-Zip": {
        "id": "7zip.7zip",
        "command": "7z",
        "version_arg": "--help"
    }
}


def get_system_info():
    return {
        "display_name": platform.system() + " " + platform.release(),
        "architecture": platform.machine()
    }


def check_tool(name):
    if name not in TOOLS:
        raise ValueError(f"Unknown tool: {name}")

    config = TOOLS[name]
    command = config["command"]
    if name == "7-Zip":
        result = subprocess.run(
            [
                "winget", "list",
                "--id", "7zip.7zip",
                "--exact"
            ],
            capture_output=True,
            text=True,
            timeout=15,
            check=False
        )

        installed = (
            result.returncode == 0
            and "7zip.7zip" in result.stdout.lower()
        )

        return {
            "name": name,
            "installed": installed,
            "version": (
                "Installed (winget)"
                if installed else "Not detected"
            )
        }
    if not shutil.which(command):
        return {
            "name": name,
            "installed": False,
            "version": "Not detected"
        }

    try:
        result = subprocess.run(
          ["code.cmd" if name == "Visual Studio Code" else command, config["version_arg"]],
            capture_output=True,
            text=True,
            timeout=15,
            check=False
        )

        output = (result.stdout or result.stderr).strip()

        return {
            "name": name,
            "installed": result.returncode == 0,
            "version": (
                output.splitlines()[0]
                if output else "Unknown"
            )
        }

    except (OSError, subprocess.TimeoutExpired):
        return {
            "name": name,
            "installed": False,
            "version": "Detection failed"
        }


def get_setup_report():
    tool_results = [
        check_tool(name) for name in TOOLS
    ]

    detected = sum(
        1 for tool in tool_results
        if tool["installed"]
    )

    return {
        "system": get_system_info(),
        "tools": tool_results,
        "summary": {
            "detected_tools": detected,
            "total_tools": len(tool_results)
        }
    }


def install_tool(name, dry_run=True):
    if name not in TOOLS:
        return {
            "tool": name,
            "success": False,
            "message": "Unsupported tool"
        }

    if platform.system() != "Windows":
        return {
            "tool": name,
            "success": False,
            "message": "Installation currently supports Windows only"
        }

    if not shutil.which("winget"):
        return {
            "tool": name,
            "success": False,
            "message": "Windows Package Manager (winget) not found"
        }

    package_id = TOOLS[name]["id"]

    command = [
        "winget", "install",
        "--id", package_id,
        "--exact",
        "--source", "winget",
        "--accept-package-agreements",
        "--accept-source-agreements"
    ]

    # Preview without installing
    if dry_run:
        return {
            "tool": name,
            "success": True,
            "message": "Preview only; no installation performed",
            "command": subprocess.list2cmdline(command)
        }

    # Skip already installed tools
    tool_status = check_tool(name)

    if tool_status["installed"]:
        return {
            "tool": name,
            "success": True,
            "skipped": True,
            "message": (
                f"{name} is already installed. "
                f"Version: {tool_status['version']}"
            )
        }

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=1800,
            check=False
        )

        output = (
            result.stdout + "\n" + result.stderr
        ).strip()

        command_success = result.returncode == 0

        # Verify installation
        verification = check_tool(name)
        verified = verification["installed"]

        return {
            "tool": name,
            "success": command_success and verified,
            "verified": verified,
            "message": (
                f"{name} installation verified successfully."
                if command_success and verified
                else (
                    f"Installation could not be verified. "
                    f"Exit code: {result.returncode}. "
                    f"Details: {output[-1000:]}"
                )
            ),
            "exit_code": result.returncode
        }

    except subprocess.TimeoutExpired:
        return {
            "tool": name,
            "success": False,
            "message": "Installation timed out"
        }

    except OSError as error:
        return {
            "tool": name,
            "success": False,
            "message": str(error)
        }
