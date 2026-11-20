

"""
Auto Installer Backend Package.

Contains backend services for:
- System information
- Software detection
- Tool selection validation
- Installation management
"""



from .installer_service import (
    get_system_info,
    check_tool,
    get_setup_report,
    install_tool
)

__all__ = [
    "get_system_info",
    "check_tool",
    "get_setup_report",
    "install_tool"
]
