
import tkinter as tk
from tkinter import messagebox

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import threading
import queue

from Backend.installer_service import (
    get_setup_report,
    install_selected_tools,
    install_tool
)

from Backend.tool_selection import (
    get_available_tools,
    validate_selection,
    get_operating_system,
    is_tool_compatible,
    supports_auto_installation
)


# Store selected tools
selected_tools = []

# Main application window
root = tk.Tk()
root.title("Auto Installer")
root.geometry("1000x650")
root.minsize(850, 550)
root.configure(bg="#F8F6FC")

# Colors
NAVY = "#17243E"
BLUE = "#3569E8"
LIGHT = "#EEF2FF"
WHITE = "#FFFFFF"
GREY = "#667085"
# Page colours
icon_colors = {
    "Welcome": "#2563EB",
    "System": "#16A34A",
    "Tools": "#EAB308",
    "Install": "#DC2626",
    "Project Guidelines": "#9333EA"
}
# Header
header = tk.Frame(root, bg=NAVY, height=65)
header.pack(fill="x")
header.pack_propagate(False)

tk.Label(
    header,
    text="A   AUTO INSTALLER",
    bg=NAVY,
    fg=WHITE,
    font=("Arial", 18, "bold")
).pack(side="left", padx=25, pady=15)

# Main layout
body = tk.Frame(root, bg="#F4F6FC")
body.pack(fill="both", expand=True)

# Sidebar
sidebar = tk.Frame(body, bg=LIGHT, width=210)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

# Content area
content = tk.Frame(body, bg=WHITE)
content.pack(
    side="left",
    fill="both",
    expand=True,
    padx=15,
    pady=15
)

# Available tools from tool configuration
tools = get_available_tools()
# Navigation function
def show_page(page):

    # Clear previous content
    for widget in content.winfo_children():
        widget.destroy()

    # Colourful page heading
    tk.Label(
        content,
        text=page,
        font=("Arial", 24, "bold"),
        bg=WHITE,
        fg=icon_colors[page]
    ).pack(pady=(45, 12))

    # Page descriptions
    messages = {
        "Welcome": "Get your computer ready for coding.",
        "System": "Check your operating system.",
        "Tools": "Choose your development tools.",
        "Install": "Install your selected tools.",

    }

    if page != "Project Guidelines":
            tk.Label(
                content,
                text=messages[page],
                font=("Arial", 13),
                bg=WHITE,
                fg=NAVY
            ).pack(pady=10)

    # WELCOME PAGE
    if page == "Welcome":

        cards = tk.Frame(content, bg=WHITE)
        cards.pack(pady=45)

        features = [
            ("⬇", "Install tools", "Set up required software.",
             "#DBEAFE", "#2563EB"),

            ("🎓", "Course setup", "Add VS Code extensions.",
             "#DCFCE7", "#16A34A"),

            ("📚", "Learn to submit", "Follow a student tutorial.",
             "#F3E8FF", "#9333EA")
        ]

        for icon, title, subtitle, card_bg, accent in features:
            card = tk.Frame(
                cards,
                bg=card_bg,
                width=190,
                height=120
            )
            card.pack(side="left", padx=10)
            card.pack_propagate(False)



            tk.Label(
                card,
                text=f"{icon}  {title}",
                bg=card_bg,
                fg=accent,
                font=("Arial", 12, "bold")
            ).pack(pady=(25, 8))

            tk.Label(
                card,
                text=subtitle,
                bg=card_bg,
                fg=accent,
                font=("Arial", 9)
            ).pack()

        tk.Button(
            content,
            text="Get Started",
            bg="#16A34A",
            fg=WHITE,
            font=("Arial", 12, "bold"),
            command=lambda: show_page("System")
        ).pack(pady=25)

    # SYSTEM PAGE
    elif page == "System":


                # Get real system information from backend
        report = get_setup_report()

        system_info = report["system"]
        tool_summary = report["summary"]

        tk.Label(
            content,
            text=f"Detected OS: {system_info['display_name']}",
            font=("Arial", 12, "bold"),
            bg=WHITE,
            fg="#2563EB"
        ).pack(pady=8)

        tk.Label(
            content,
            text=f"Architecture: {system_info['architecture']}",
            font=("Arial", 11),
            bg=WHITE,
            fg="#9333EA"
        ).pack(pady=5)

        tk.Label(
            content,
            text=f"Tools detected: {tool_summary['detected_tools']} / {tool_summary['total_tools']}",
            font=("Arial", 12, "bold"),
            bg=WHITE,
            fg="#D97706"
        ).pack(pady=10)

        for tool in report["tools"]:
            if tool["installed"]:
                status_text = f"✓ {tool['name']}: {tool['version']}"
                status_color = "#16803C"
            else:
                status_text = f"✗ {tool['name']}: Not detected"
                status_color = "#B42318"

            tk.Label(
                content,
                text=status_text,
                font=("Arial", 10),
                bg=WHITE,
                fg=status_color
            ).pack(pady=3)

            

        system_choice = tk.StringVar(
            value="Windows 10/11"
        )

        for system in [
            "Windows 10/11",
            "macOS 13 or later"
        ]:
            tk.Radiobutton(
                content,
                text=system,
                variable=system_choice,
                value=system,
                bg=WHITE,
                font=("Arial", 12)
            ).pack(pady=8)

        admin = tk.IntVar()
        internet = tk.IntVar()

        tk.Checkbutton(
            content,
            text="I have permission to install software",
            variable=admin,
            bg=WHITE
        ).pack(pady=8)

        tk.Checkbutton(
            content,
            text="I have a stable internet connection",
            variable=internet,
            bg=WHITE
        ).pack(pady=8)

        def system_continue():

            if not admin.get():
                messagebox.showwarning(
                    "Permission required",
                    "Please confirm that you have permission."
                )
                return

            if not internet.get():
                messagebox.showwarning(
                    "Internet required",
                    "Please confirm your internet connection."
                )
                return

            show_page("Tools")

        tk.Button(
            content,
            text="Continue",
            bg=BLUE,
            fg=WHITE,
            font=("Arial", 12, "bold"),
            command=system_continue
        ).pack(pady=25)

       # TOOLS PAGE
    elif page == "Tools":

        tk.Label(
            content,
            text="Select your development tools",
            font=("Arial", 16, "bold"),
            bg=WHITE,
            fg=NAVY
        ).pack(pady=10)

        current_os = get_operating_system()

        os_display = "macOS" if current_os == "Darwin" else current_os

        tk.Label(
            content,
            text=f"Detected OS: {os_display}",
            font=("Arial", 12, "bold"),
            bg=WHITE,
            fg=NAVY
        ).pack(pady=5)

        if supports_auto_installation():
            install_message = "Automatic installation supports this OS"
            install_color = "#16803C"
        else:
            install_message = "Automatic installation is not supported on this OS"
            install_color = "#B42318"

        tk.Label(
            content,
            text=install_message,
            font=("Arial", 11),
            bg=WHITE,
            fg=install_color
        ).pack(pady=5)

        tool_vars = {}

        for tool in tools:

            compatible = is_tool_compatible(tool, current_os)

            tool_vars[tool] = tk.BooleanVar(
                value=(compatible and tool in selected_tools)
            )

            if compatible:
                status_text = "Compatible"
                status_color = "#16803C"
            else:
                status_text = "Not supported"
                status_color = "#B42318"

            tk.Checkbutton(
                content,
                text=f"{tool} - {status_text}",
                variable=tool_vars[tool],
                font=("Arial", 12),
                bg=WHITE,
                fg=status_color,
                state="normal" if compatible else "disabled"
            ).pack(pady=8)

        def continue_to_install():

            global selected_tools

            chosen_tools = [
                tool for tool in tools
                if tool_vars[tool].get()
            ]

            result = validate_selection(chosen_tools)

            if not result["valid"]:
                messagebox.showwarning(
                    "Selection Error",
                    result["message"]
                )
                return

            selected_tools = chosen_tools

            show_page("Install")

        tk.Button(
            content,
            text="Continue",
            bg=BLUE,
            fg=WHITE,
            font=("Arial", 12, "bold"),
            command=continue_to_install
        ).pack(pady=15)
    # INSTALL PAGE
    elif page == "Install":

        if not selected_tools:

            tk.Label(
                content,
                text="No tools selected yet.",
                bg=WHITE,
                fg=GREY,
                font=("Arial", 13)
            ).pack(pady=30)

            tk.Button(
                content,
                text="Go to Tools",
                bg=BLUE,
                fg=WHITE,
                command=lambda: show_page("Tools")
            ).pack(pady=15)

            return

        tk.Label(
            content,
            text="Ready to install",
            font=("Arial", 16, "bold"),
            bg=WHITE,
            fg=NAVY
        ).pack(pady=15)

        tk.Label(
            content,
            text="Your installation dashboard",
            font=("Arial", 12),
            bg=WHITE,
            fg=GREY
        ).pack(pady=8)

        for item in selected_tools:

            tk.Label(
                content,
                text="✓  " + item,
                font=("Arial", 12),
                bg=WHITE,
                fg=NAVY
            ).pack(pady=6)

        status = tk.Label(
            content,
            text="Status: Waiting to start",
            font=("Arial", 12, "bold"),
            bg=WHITE,
            fg=BLUE
        )
        status.pack(pady=15)

        progress = tk.DoubleVar(value=0)

        progress_bar = tk.Scale(
            content,
            variable=progress,
            from_=0,
            to=100,
            orient="horizontal",
            length=350,
            showvalue=True,
            state="disabled",
            bg=WHITE,
            highlightthickness=0
        )
        progress_bar.pack(pady=8)
                          
        def start_installation():
            result = validate_selection(selected_tools)

            if not result["valid"]:
                messagebox.showwarning(
                    "Installation Error",
                    result["message"]
                )
                return

            if not messagebox.askyesno(
                "Confirm Installation",
                "Do you want to install the selected tools?"
            ):
                return

            tools = list(selected_tools)
            total = len(tools)
            updates = queue.Queue()

            progress.set(0)
            status.config(text="Starting installation...")

            def worker():
                results = []

                for index, tool in enumerate(tools):
                    try:
                        result = install_tool(
                            tool,
                            dry_run=False
                        )
                    except Exception as error:
                        result = {
                            "success": False,
                            "message": str(error)
                        }

                    results.append(result)

                    print(f"{tool}: {result['message']}")

                    percentage = int(
                        (index + 1) / total * 100
                    )

                    updates.put(
                        (percentage, result["message"])
                    )

                updates.put(("done", results))

            def check_updates():
                try:
                    while True:
                        value, message = updates.get_nowait()

                        if value == "done":
                            failed = sum(
                                not result["success"]
                                for result in message
                            )

                            if status.winfo_exists():
                                status.config(
                                    text="Installation process finished."
                                )

                            messagebox.showinfo(
                                "Installation Results",
                                f"Processed: {total}\n"
                                f"Successful or skipped: {total - failed}\n"
                                f"Failed: {failed}"
                            )
                            return

                        if status.winfo_exists():
                            progress.set(value)
                            status.config(text=message)

                except queue.Empty:
                    pass

                root.after(100, check_updates)

            threading.Thread(
                target=worker,
                daemon=True
            ).start()

            root.after(100, check_updates)

            install_button = tk.Button(
            content,
            text="Start Installation",
            bg=BLUE,
            fg=WHITE,
            font=("Arial", 12, "bold"),
            command=start_installation
        )

        install_button.pack(pady=15)



    
    # PROJECT GUIDELINES PAGE
    elif page == "Project Guidelines":

        tk.Label(
            content,
            text="Follow these guidelines to use the Auto Installer correctly",
            font=("Arial", 16, "bold"),
            bg=WHITE,
            fg=NAVY
        ).pack(pady=20)

        instructions = [
            "Step 1: Check your operating system.",
            "Step 2: Select your development tools.",
            "Step 3: Open the Install page.",
            "Step 4: Start the real software installation.",
            "Step 5: Check the progress and completion status."
        ]

        for instruction in instructions:

            tk.Label(
                content,
                text=instruction,
                font=("Arial", 11),
                bg="#F0F3FA",
                fg=NAVY,
                width=55,
                pady=10
            ).pack(pady=6)

# Sidebar navigation buttons
pages = [
    "Welcome",
    "System",
    "Tools",
    "Install",
    "Project Guidelines"
]




for page in pages:

    button_frame = tk.Frame(sidebar, bg=LIGHT)
    button_frame.pack(fill="x", padx=10, pady=8)

    tk.Label(
        button_frame,
        text="●",
        font=("Arial", 16, "bold"),
        fg=icon_colors[page],
        bg=LIGHT
    ).pack(side="left", padx=(8, 12))

    tk.Button(
        button_frame,
        text=page,
        font=("Arial", 12, "bold"),
        bg=WHITE,
        fg=icon_colors[page],
        activebackground=LIGHT,
        activeforeground=icon_colors[page],
        relief="flat",
        bd=0,
        cursor="hand2",
        anchor="w",
        command=lambda p=page: show_page(p)
    ).pack(side="left", fill="x", expand=True, ipady=9)


# Open welcome page
show_page("Welcome")

# Run application
root.mainloop()
