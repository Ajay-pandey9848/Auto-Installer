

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
    detect_tool,
    detect_all_tools,
    validate_tool_selection,
    get_setup_report
)

__all__ = [
    "get_system_info",
    "detect_tool",
    "detect_all_tools",
    "validate_tool_selection",
    "get_setup_report"
]
