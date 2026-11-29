"""Shared QCU component styling for the existing Tkinter interface."""

import tkinter as tk
from tkinter import ttk


BLUE = "#07549C"
BLUE_DARK = "#06447D"
ORANGE = "#FF6800"
PAGE = "#F1F3F5"
WHITE = "#FFFFFF"
TEXT = "#333333"
MUTED = "#555555"
BORDER = "#D5DDE5"


def configure_styles(root):
    """Set a consistent table and dropdown style without replacing QCU colors."""
    style = ttk.Style(root)
    style.configure("QCU.Treeview", font=("Arial", 10), rowheight=30,
                     background=WHITE, fieldbackground=WHITE, foreground=TEXT,
                     borderwidth=0, relief="flat")
    style.configure("QCU.Treeview.Heading", font=("Arial", 10, "bold"),
                     background="#EAF1F8", foreground=BLUE,
                     borderwidth=0, relief="flat", padding=(8, 7))
    style.map("QCU.Treeview", background=[("selected", "#D8E8F7")],
              foreground=[("selected", "#173B5A")])
    style.configure("TCombobox", padding=(6, 4))


def style_treeview(tree, alignments):
    """Apply the shared table style and keep headers aligned to their values."""
    tree.configure(style="QCU.Treeview")
    for column, anchor in alignments.items():
        tree.heading(column, anchor=anchor)
        tree.column(column, anchor=anchor)


def polish_controls(container):
    """Normalize Tk button heights and input borders while preserving colors."""
    for widget in container.winfo_children():
        if isinstance(widget, tk.Button):
            widget.configure(pady=6)
        elif isinstance(widget, tk.Entry):
            widget.configure(relief="flat", bd=0, highlightthickness=1,
                             highlightbackground=BORDER, highlightcolor=BLUE)
            if widget.winfo_manager() == "pack":
                try:
                    widget.pack_configure(ipady=5)
                except tk.TclError:
                    pass
        polish_controls(widget)
