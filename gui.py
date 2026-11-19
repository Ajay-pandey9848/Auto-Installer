import threading
import subprocess
import tkinter as tk
from tkinter import ttk, messagebox
from installer import TOOLS, check_selected_tool
# Create main window
window = tk.Tk()
window.title("Auto Installer")
window.geometry("450x420")

# Title
title = tk.Label(
    window,
    text="AUTO INSTALLER",
    font=("Arial", 20, "bold")
)
title.pack(pady=20)

# Software selection
tk.Label(window, text="Select software:").pack()

software = ttk.Combobox(
    window,
    values=["Git", "Python", "VS Code", "Visual Studio", "7-Zip"],
    state="readonly"
)
software.pack(pady=10)
software.current(0)

# Button functions


     

def run_installation(name, package_id):
    def worker():
        try:
            result = subprocess.run(
                [
                    "winget", "install",
                    "--id", package_id,
                    "--exact",
                    "--source", "winget"
                ],
                capture_output=True,
                text=True,
                errors="replace",
                timeout=900,
                check=False
            )

            if result.returncode == 0:
                success = True
                message = f"{name} installer completed successfully."
            else:
                success = False
                message = (
                    f"Installation failed.\n"
                    f"Error code: {result.returncode}"
                )

        except (OSError, subprocess.TimeoutExpired) as error:
            success = False
            message = str(error)

        
        def finish():
            progress.stop()
            status_label.config(
                text="Status: Installation finished",
                fg="green"
            )


            if success:
                status = check_selected_tool(package_id)

                if status == "Installed":
                    messagebox.showinfo(
                        "Installation Completed",
                        f"{name} installed and verified successfully!"
                    )
                else:
                    messagebox.showwarning(
                        "Verification Needed",
                        f"{name} installer completed, "
                        f"but verification returned: {status}"
                    )
            else:
                messagebox.showerror(
                    "Installation Failed",
                    message
                )

        window.after(0, finish)
       

    
    status_label.config(text="Status: Installing...", fg="blue")
    progress.start(10)
    threading.Thread(target=worker, daemon=True).start()

def install():
    selected = software.get()

    for name, package_id in TOOLS.values():
        if name == selected:

            status = check_selected_tool(package_id)

            if status == "Installed":
                messagebox.showinfo(
                    "Already Installed",
                    f"{selected} is already installed."
                )
                return

            if status != "Not installed":
                messagebox.showwarning(
                    "Status Uncertain",
                    f"Cannot confirm whether {selected} is installed.\n"
                    f"Status: {status}\n"
                    "Installation will not start."
                )
                return

            confirm = messagebox.askyesno(
                "Confirm Installation",
                f"Do you want to install {selected}?"
            )

            if not confirm:
                messagebox.showinfo(
                    "Cancelled",
                    "Installation cancelled."
                )
                return

        
            run_installation(name, package_id)

            return

    messagebox.showerror(
        "Error",
        "Software not found."
    )



def check():
    selected = software.get()

    for name, package_id in TOOLS.values():
        if name == selected:
            status = check_selected_tool(package_id)

            messagebox.showinfo(
                "Installation Status",
                f"{selected}: {status}"
            )
            return

    messagebox.showerror(
        "Error",
        "Software not found."
    )



def verify():
    selected = software.get()

    for name, package_id in TOOLS.values():
        if name == selected:
            status = check_selected_tool(package_id)

            if status == "Installed":
                messagebox.showinfo(
                    "Verification Successful",
                    f"{selected} is installed."
                )
            else:
                messagebox.showwarning(
                    "Verification Result",
                    f"{selected}: {status}"
                )
            return

    messagebox.showerror(
        "Error",
        "Software not found."
    )

# Installation progress bar
progress = ttk.Progressbar(
    window,
    orient="horizontal",
    length=250,
    mode="indeterminate"
)
progress.pack(pady=10)
progress.stop()
status_label = tk.Label(
    window,
    text="Status: Ready",
    font=("Arial", 10),
    fg="green"
)
status_label.pack(pady=5)



# Test button - outside the function


# Buttons
tk.Button(
    window, text="Install",
    command=install,
    width=20
).pack(pady=5)

tk.Button(
    window, text="Check Installed",
    command=check,
    width=20
).pack(pady=5)

tk.Button(
    window, text="Verify Installation",
    command=verify,
    width=20
).pack(pady=5)

# Start GUI
window.mainloop()
