# Development tools configuration

TOOLS = [
    "Python",
    "Visual Studio Code",
    "Git",
    "Node.js"
]


def get_available_tools():
    return TOOLS.copy()


# Test the tool list
if __name__ == "__main__":

    print("Available Development Tools")
    print("---------------------------")

    for tool in get_available_tools():
        print(tool)