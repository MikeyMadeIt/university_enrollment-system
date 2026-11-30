"""Local mouse-wheel support for Tkinter canvas-backed scrolling areas."""

class CanvasMouseWheel:
    """Route wheel events from a canvas and its content to that canvas only.

    Bindings are attached to widgets in the scrollable area, rather than using
    ``bind_all``. Nested canvases are left to their own scroller, and bindings
    are removed when the owning canvas is destroyed.
    """

    def __init__(self, canvas, content=None, *extra_widgets):
        self.canvas = canvas
        self._bindings = []
        self._watched = set()
        self.watch(canvas)
        if content is not None:
            self.watch_tree(content)
        for widget in extra_widgets:
            self.watch_tree(widget)
        self._destroy_binding = canvas.bind("<Destroy>", self._on_destroy, add="+")

    def watch_tree(self, widget):
        """Watch descendants, stopping at nested canvases."""
        self.watch(widget)
        for child in widget.winfo_children():
            if self._is_canvas(child) and child is not self.canvas:
                continue
            self.watch_tree(child)

    @staticmethod
    def _is_canvas(widget):
        """Avoid importing Tk so the helper can be unit-tested without a GUI runtime."""
        try:
            return widget.winfo_class() == "Canvas"
        except (AttributeError, RuntimeError):
            return False

    def watch(self, widget):
        """Attach this scroller to one widget, including dynamic content."""
        if widget in self._watched:
            return
        self._watched.add(widget)
        for sequence in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            function_id = widget.bind(sequence, self._on_wheel, add="+")
            self._bindings.append((widget, sequence, function_id))

    def unwatch_tree(self, widget):
        """Release tracked widgets before a view rebuilds its dynamic content."""
        descendants = []

        def collect(current):
            descendants.append(current)
            for child in current.winfo_children():
                if self._is_canvas(child) and child is not self.canvas:
                    continue
                collect(child)

        collect(widget)
        targets = set(descendants)
        remaining = []
        for bound_widget, sequence, function_id in self._bindings:
            if bound_widget in targets:
                if function_id:
                    try:
                        bound_widget.unbind(sequence, function_id)
                    except Exception:
                        pass
            else:
                remaining.append((bound_widget, sequence, function_id))
        self._bindings = remaining
        self._watched.difference_update(targets)

    def _on_wheel(self, event):
        if getattr(event, "num", None) == 4:
            units = -1
        elif getattr(event, "num", None) == 5:
            units = 1
        else:
            delta = getattr(event, "delta", 0)
            units = int(-delta / 120.0)
            # macOS and some touchpads report smaller deltas than Windows' 120.
            if units == 0 and delta:
                units = -1 if delta > 0 else 1

        if units:
            self.canvas.yview_scroll(units, "units")
        return "break"

    def _on_destroy(self, event):
        if event.widget is self.canvas:
            self.close()

    def close(self):
        """Remove the local bindings; safe to call more than once."""
        bindings, self._bindings = self._bindings, []
        for widget, sequence, function_id in bindings:
            if function_id:
                try:
                    widget.unbind(sequence, function_id)
                except Exception:
                    pass
        self._watched.clear()
