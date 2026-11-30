from types import SimpleNamespace

from ui.components.mousewheel import CanvasMouseWheel


class FakeCanvas:
    def __init__(self):
        self.callbacks = {}
        self.scrolled = []
        self.unbound = []
        self._next_id = 0

    def bind(self, sequence, callback, add=None):
        self._next_id += 1
        function_id = f"binding-{self._next_id}"
        self.callbacks[sequence] = callback
        return function_id

    def unbind(self, sequence, function_id):
        self.unbound.append((sequence, function_id))

    def yview_scroll(self, units, what):
        self.scrolled.append((units, what))


def test_mousewheel_supports_windows_delta_direction():
    canvas = FakeCanvas()
    scroller = CanvasMouseWheel(canvas)

    assert canvas.callbacks["<MouseWheel>"](SimpleNamespace(delta=120)) == "break"
    assert canvas.callbacks["<MouseWheel>"](SimpleNamespace(delta=-120)) == "break"
    assert canvas.scrolled == [(-1, "units"), (1, "units")]

    scroller.close()


def test_mousewheel_supports_linux_button_events():
    canvas = FakeCanvas()
    scroller = CanvasMouseWheel(canvas)

    assert canvas.callbacks["<Button-4>"](SimpleNamespace(num=4)) == "break"
    assert canvas.callbacks["<Button-5>"](SimpleNamespace(num=5)) == "break"
    assert canvas.scrolled == [(-1, "units"), (1, "units")]

    scroller.close()


def test_mousewheel_uses_small_touchpad_deltas():
    canvas = FakeCanvas()
    scroller = CanvasMouseWheel(canvas)

    canvas.callbacks["<MouseWheel>"](SimpleNamespace(delta=1))
    canvas.callbacks["<MouseWheel>"](SimpleNamespace(delta=-1))
    assert canvas.scrolled == [(-1, "units"), (1, "units")]

    scroller.close()
    assert canvas.unbound
