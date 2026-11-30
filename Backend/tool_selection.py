import platform

# Available development tools
TOOLS = [
    "Python",
    "Visual Studio Code",
    "Git",
    "Node.js"
]

# Operating system compatibility
TOOL_COMPATIBILITY = {
    "Python": ["Windows", "Darwin"],
    "Visual Studio Code": ["Windows", "Darwin"],
    "Git": ["Windows", "Darwin"],
    "Node.js": ["Windows", "Darwin"]
}


def get_available_tools():
    return TOOLS.copy()


def get_operating_system():
    return platform.system()


def is_tool_compatible(tool_name, os_name=None):

    if os_name is None:
        os_name = get_operating_system()

    supported_systems = TOOL_COMPATIBILITY.get(
        tool_name, []
    )

    return os_name in supported_systems


def get_compatible_tools(os_name=None):

    return [
        tool for tool in TOOLS
        if is_tool_compatible(tool, os_name)
    ]


def supports_auto_installation(os_name=None):

    if os_name is None:
        os_name = get_operating_system()

    return os_name == "Windows"


# Test compatibility
if __name__ == "__main__":

    print("Detected OS:", get_operating_system())
    print("---------------------------")

    for tool in get_available_tools():

        if is_tool_compatible(tool):
            print(tool, "- Compatible")
        else:
            print(tool, "- Not supported")

    print("---------------------------")

    if supports_auto_installation():
        print("Automatic installation: Supported")
    else:
        print("Automatic installation: Not supported")