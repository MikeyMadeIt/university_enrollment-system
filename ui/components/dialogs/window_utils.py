"""Keep dialogs within the current display while allowing resizing."""


def fit_dialog(window, width, height, min_width=340, min_height=300):
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    width = min(width, max(320, screen_width - 24))
    height = min(height, max(320, screen_height - 40))
    x = max(0, (screen_width - width) // 2)
    y = max(0, (screen_height - height) // 2)
    window.geometry(f"{width}x{height}+{x}+{y}")
    window.minsize(min(width, min_width), min(height, min_height))
    window.resizable(True, True)
