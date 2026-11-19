import ctypes
import platform
import shutil
import subprocess


TOOLS = {
    "1": ("Git", "Git.Git"),
    "2": ("Python", "Python.Python.3.13"),
    "3": ("VS Code", "Microsoft.VisualStudioCode"),
    "4": ("Visual Studio", "Microsoft.VisualStudio.2022.Community"),
    "5": ("7-Zip", "7zip.7zip")
}



def check_system():
    print("Operating system:", platform.system())


def check_installed():
    print("\nChecking installed software...")

    for name, package_id in TOOLS.values():
        result = subprocess.run(
            ["winget", "list", "--id", package_id,
             "--exact", "--source", "winget"],
            capture_output=True,
            text=True,
            errors="replace"
        )

        if result.returncode == 0:
            print(f"{name}: Found")
        else:
            print(f"{name}: Not confirmed")


def install_tool():
    print("\nAvailable tools:")

    for number, (name, _) in TOOLS.items():
        print(f"{number}. {name}")

    choice = input("\nSelect tool (1-5): ").strip()

    if choice not in TOOLS:
        print("Invalid selection.")
        return

    name, package_id = TOOLS[choice]

    # Check whether the selected software is already installed
    result = subprocess.run(
        [
            "winget", "list",
            "--id", package_id,
            "--exact",
            "--source", "winget"
        ],
        capture_output=True,
        text=True,
        errors="replace"
    )

    if result.returncode == 0 and package_id.lower() in result.stdout.lower():
        print(f"\n{name} is already installed.")
        print("No installation needed.")
        return

    print(f"\nSelected: {name}")
    print(f"Package: {package_id}")

    confirm = input("Install this tool? (yes/no): ")

    if confirm.strip().lower() != "yes":
        print("Installation cancelled.")
        return

    while True:
        print(f"\nPreparing to install {name}...")

        # Safe test mode - no software will be installed
        test_mode = False

        try:
            if test_mode:
                print("TEST MODE: Simulating installation failure.")
                return_code = 1
            else:
                result = subprocess.run(
                    [
                        "winget", "install",
                        "--id", package_id,
                        "--exact",
                        "--source", "winget"
                    ],
                    check=False
                )
                return_code = result.returncode

            if return_code == 0:
                print(f"\n{name}: Installer completed.")
                break

            print(f"\n{name}: Installation failed.")
            print(f"Error code: {return_code}")

        except OSError as error:
            print(f"Could not start installer: {error}")

        retry = input("\nRetry installation? (yes/no): ")

        if retry.strip().lower() != "yes":
            print("Installation stopped.")
            break



def verify_installation():
    print("\n--- VERIFY INSTALLATION ---")

    commands = {
        "Git": ["git", "--version"],
        "Python": ["python", "--version"],
        "VS Code": ["code", "--version"]
    }

    for name, command in commands.items():
        print(f"\nChecking {name}...")

        executable = shutil.which(command[0])

        if executable is None and name == "VS Code":
            executable = shutil.which("code.cmd")

        if executable is None:
            print(f"{name}: Command not found in PATH")
            continue

        try:
            result = subprocess.run(
                [executable] + command[1:],
                capture_output=True,
                text=True,
                timeout=15,
                errors="replace"
            )

            if result.returncode == 0:
                print(f"{name}: VERIFIED")
                output = result.stdout.strip()
                print(output.splitlines()[0] if output else "Command succeeded")
            else:
                print(f"{name}: Verification failed")
                print(result.stderr.strip())

        except (OSError, subprocess.TimeoutExpired) as error:
            print(f"{name}: Could not verify - {error}")

def verify_7zip():
    print("\nChecking 7-Zip installation...")

    result = subprocess.run(
        ["winget", "list", "--id", "7zip.7zip", "--exact"],
        capture_output=True,
        text=True,
        errors="replace"
    )

    if result.returncode == 0 and "7zip.7zip" in result.stdout.lower():
        print("7-Zip: VERIFIED")
    else:
        print("7-Zip: Not confirmed")

def check_selected_tool(package_id):
    """Check whether a selected package is installed."""

    try:
        result = subprocess.run(
            [
                "winget", "list",
                "--id", package_id,
                "--exact",
                "--source", "winget"
            ],
            capture_output=True,
            text=True,
            errors="replace",
            timeout=30
        )

        if (
            result.returncode == 0
            and package_id.lower() in result.stdout.lower()
        ):
            return "Installed"

        if "No installed package found" in result.stdout:
            return "Not installed"

        return "Could not confirm installation status"

    except (OSError, subprocess.TimeoutExpired) as error:
        return f"Error: {error}"

def main():
    print("=== AUTO INSTALLER BACKEND ===")

    check_system()
    if platform.system() != "Windows":
        print("This prototype supports Windows only.")
        return

    if not shutil.which("winget"):
        print("Windows Package Manager is unavailable.")
        return

    while True:
      
        print("1. Check installed tools")
        print("2. Install a tool")
        print("3. Verify installation")
        print("4. Exit")
 
        choice = input("\nChoose an option: ").strip()

     
      
        if choice == "1":
            check_installed()

        elif choice == "2":
            install_tool()

        elif choice == "3":
            verify_installation()
            verify_7zip()

        elif choice == "4":
            print("Goodbye!")
            break

        else:
            print("Invalid option.")


if __name__ == "__main__":
    main()
