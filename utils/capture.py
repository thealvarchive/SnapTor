import tkinter as tk
import pyautogui

MIN_SNIP_SIZE = 10


class SnipTool:
    def __init__(self, parent):
        self.final_image = None
        self.cancel_reason = None

        self.root = tk.Toplevel(parent)
        self.root.title("Snap Area")
        self.root.attributes("-alpha", 0.3)
        self.root.attributes("-fullscreen", True)
        self.root.attributes("-topmost", True)
        self.root.config(cursor="crosshair")
        self.root.protocol("WM_DELETE_WINDOW", self.on_escape)

        self.canvas = tk.Canvas(
            self.root,
            cursor="crosshair",
            bg="grey",
            highlightthickness=0,
        )
        self.canvas.pack(fill="both", expand=True)

        self.hint = self.canvas.create_text(
            self.root.winfo_screenwidth() // 2,
            40,
            text="Tarik untuk memilih area  •  Esc untuk batal",
            fill="white",
            font=("Segoe UI", 14, "bold"),
        )

        self.start_x = None
        self.start_y = None
        self.rect = None

        self.canvas.bind("<ButtonPress-1>", self.on_button_press)
        self.canvas.bind("<B1-Motion>", self.on_move_press)
        self.canvas.bind("<ButtonRelease-1>", self.on_button_release)
        self.root.bind("<Escape>", self.on_escape)

        self.root.grab_set()
        self.root.lift()
        self.root.focus_force()
        self.root.update()

    def on_button_press(self, event):
        self.start_x = event.x
        self.start_y = event.y
        self.rect = self.canvas.create_rectangle(
            self.start_x, self.start_y, 1, 1, outline="red", width=2
        )

    def on_move_press(self, event):
        if self.rect is not None:
            self.canvas.coords(
                self.rect, self.start_x, self.start_y, event.x, event.y
            )

    def on_button_release(self, event):
        if self.start_x is None or self.start_y is None:
            return

        end_x, end_y = event.x, event.y
        x1, y1 = min(self.start_x, end_x), min(self.start_y, end_y)
        x2, y2 = max(self.start_x, end_x), max(self.start_y, end_y)

        width = x2 - x1
        height = y2 - y1

        if width <= MIN_SNIP_SIZE or height <= MIN_SNIP_SIZE:
            self._reset_selection()
            self.canvas.itemconfigure(
                self.hint,
                text="Area terlalu kecil — tarik kotak lebih besar  •  Esc untuk batal",
            )
            return

        screen_x = self.root.winfo_rootx() + x1
        screen_y = self.root.winfo_rooty() + y1

        try:
            self.root.grab_release()
        except tk.TclError:
            pass

        self.root.withdraw()
        self.root.update_idletasks()
        self.final_image = pyautogui.screenshot(
            region=(screen_x, screen_y, width, height)
        )
        self._close()

    def on_escape(self, _event=None):
        self.cancel_reason = "escape"
        self._close()

    def _reset_selection(self):
        if self.rect is not None:
            self.canvas.delete(self.rect)
            self.rect = None
        self.start_x = None
        self.start_y = None

    def _close(self):
        try:
            self.root.grab_release()
        except tk.TclError:
            pass
        self.root.destroy()


def capture_screen_area(parent):
    snipper = SnipTool(parent)
    parent.wait_window(snipper.root)
    return snipper.final_image, snipper.cancel_reason
