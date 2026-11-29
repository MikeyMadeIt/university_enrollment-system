"""Keep dialogs within the current display while allowing resizing."""


def fit_dialog(window, width, height, min_width=340, min_height=300):
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    width = min(width, max(280, screen_width - 24))
    height = min(height, max(260, screen_height - 40))
    parent = window.master.winfo_toplevel()
    try:
        parent.update_idletasks()
        parent_x, parent_y = parent.winfo_rootx(), parent.winfo_rooty()
        parent_width, parent_height = parent.winfo_width(), parent.winfo_height()
    except Exception:
        parent_x = parent_y = 0
        parent_width, parent_height = screen_width, screen_height
    if parent_width <= 1 or parent_height <= 1:
        parent_x = parent_y = 0
        parent_width, parent_height = screen_width, screen_height
    x = parent_x + (parent_width - width) // 2
    y = parent_y + (parent_height - height) // 2
    x = min(max(12, x), max(12, screen_width - width - 12))
    y = min(max(12, y), max(12, screen_height - height - 12))
    window.geometry(f"{width}x{height}+{x}+{y}")
    window.minsize(min(width, min_width), min(height, min_height))
    window.resizable(True, True)
