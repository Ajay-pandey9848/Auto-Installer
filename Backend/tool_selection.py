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


# Validate selected tools for installation
def validate_selection(selected_tools, os_name=None):

    if os_name is None:
        os_name = get_operating_system()

    if not selected_tools:
        return {
            "valid": False,
            "message": "Please select at least one tool."
        }

    for tool in selected_tools:

        if tool not in TOOLS:
            return {
                "valid": False,
                "message": f"Unknown tool: {tool}"
            }

        if not is_tool_compatible(tool, os_name):
            return {
                "valid": False,
                "message": f"{tool} is not supported on {os_name}."
            }

    if not supports_auto_installation(os_name):
        return {
            "valid": False,
            "message": "Automatic installation is currently available only on Windows."
        }

    return {
        "valid": True,
        "message": "Tool selection is valid."
    }


# Test compatibility and validation
if __name__ == "__main__":

    print("Detected OS:", get_operating_system())

    print("\nCompatibility:")
    for tool in get_available_tools():
        print(tool, "-", is_tool_compatible(tool))

    print("\nValidation tests:")

    tests = [
        ("Valid selection", ["Python", "Git"], "Windows"),
        ("Empty selection", [], "Windows"),
        ("Unknown tool", ["Unknown"], "Windows"),
        ("macOS selection", ["Python"], "Darwin"),
        ("Unsupported OS", ["Git"], "Linux")
    ]

    for name, selection, system in tests:

        result = validate_selection(selection, system)

        print(name, ":", result["message"])