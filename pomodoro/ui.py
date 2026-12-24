import tkinter as tk
from tkinter import ttk, messagebox
try:
    from plyer import notification
    HAS_PLYER = True
except ImportError:
    HAS_PLYER = False

from .timer import PomodoroEngine, SessionType

# Theme Palette (Catppuccin-inspired)
BG_COLOR = "#1e1e2e"
CARD_BG = "#252538"
TEXT_COLOR = "#cdd6f4"
TEXT_MUTED = "#a6adc8"
SESSION_COLORS = {
    SessionType.WORK: "#f38ba8",       # Vibrant Red/Pink
    SessionType.SHORT_BREAK: "#a6e3a1",# Soft Green
    SessionType.LONG_BREAK: "#89b4fa"   # Calming Blue
}

class PomodoroUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Pomodoro Timer")
        self.geometry("440x560")
        self.resizable(False, False)
        self.configure(bg=BG_COLOR)

        self.engine = PomodoroEngine()
        self.engine.on_session_change = self._on_session_changed

        self._init_styles()
        self._build_ui()
        self._update_loop()

    def _init_styles(self):
        style = ttk.Style()
        style.theme_use('default')
        style.configure('TFrame', background=BG_COLOR)
        style.configure('Card.TFrame', background=CARD_BG, relief='flat')
        style.configure('TLabel', background=BG_COLOR, foreground=TEXT_COLOR, font=("Segoe UI", 11))
        style.configure('Header.TLabel', font=("Segoe UI", 18, "bold"))
        style.configure('Subtitle.TLabel', foreground=TEXT_MUTED, font=("Segoe UI", 10))

    def _build_ui(self):
        # Main Container
        self.main_container = ttk.Frame(self, padding=20)
        self.main_container.pack(fill=tk.BOTH, expand=True)

        # Header / Session Indicator
        self.session_label = tk.Label(
            self.main_container,
            text=self.engine.current_session.value,
            font=("Segoe UI", 20, "bold"),
            bg=BG_COLOR,
            fg=SESSION_COLORS[self.engine.current_session]
        )
        self.session_label.pack(pady=(10, 0))

        self.cycle_label = ttk.Label(
            self.main_container,
            text=f"Completed Sessions: 0",
            style='Subtitle.TLabel'
        )
        self.cycle_label.pack(pady=(0, 15))

        # Progress Ring & Canvas Countdown
        self.canvas_size = 240
        self.canvas = tk.Canvas(
            self.main_container,
            width=self.canvas_size,
            height=self.canvas_size,
            bg=BG_COLOR,
            highlightthickness=0
        )
        self.canvas.pack(pady=10)

        # Timer Controls Frame
        controls_frame = ttk.Frame(self.main_container)
        controls_frame.pack(pady=20)

        self.toggle_btn = tk.Button(
            controls_frame,
            text="START",
            font=("Segoe UI", 12, "bold"),
            bg=SESSION_COLORS[self.engine.current_session],
            fg=BG_COLOR,
            activebackground=TEXT_COLOR,
            bd=0,
            padx=20,
            pady=8,
            cursor="hand2",
            command=self._toggle_timer
        )
        self.toggle_btn.grid(row=0, column=0, padx=8)

        self.reset_btn = tk.Button(
            controls_frame,
            text="RESET",
            font=("Segoe UI", 11),
            bg=CARD_BG,
            fg=TEXT_COLOR,
            activebackground=BG_COLOR,
            bd=0,
            padx=15,
            pady=8,
            cursor="hand2",
            command=self._reset_timer
        )
        self.reset_btn.grid(row=0, column=1, padx=8)

        self.skip_btn = tk.Button(
            controls_frame,
            text="SKIP",
            font=("Segoe UI", 11),
            bg=CARD_BG,
            fg=TEXT_COLOR,
            activebackground=BG_COLOR,
            bd=0,
            padx=15,
            pady=8,
            cursor="hand2",
            command=self._skip_session
        )
        self.skip_btn.grid(row=0, column=2, padx=8)

        # Settings Quick Control
        settings_btn = tk.Button(
            self.main_container,
            text="⚙ Settings",
            font=("Segoe UI", 9),
            bg=BG_COLOR,
            fg=TEXT_MUTED,
            bd=0,
            cursor="hand2",
            command=self._open_settings
        )
        settings_btn.pack(side=tk.BOTTOM, pady=5)

        self._render_canvas()

    def _render_canvas(self):
        self.canvas.delete("all")
        width = self.canvas_size
        padding = 15
        color = SESSION_COLORS[self.engine.current_session]

        # Background Ring
        self.canvas.create_oval(
            padding, padding, width - padding, width - padding,
            outline=CARD_BG, width=12
        )

        # Progress Arc
        extent = -360 * self.engine.progress_fraction
        self.canvas.create_arc(
            padding, padding, width - padding, width - padding,
            start=90, extent=extent, style=tk.ARC,
            outline=color, width=12
        )

        # Time Text
        mins, secs = divmod(self.engine.time_left, 60)
        time_str = f"{mins:02d}:{secs:02d}"
        self.canvas.create_text(
            width / 2, width / 2,
            text=time_str,
            fill=TEXT_COLOR,
            font=("Segoe UI", 38, "bold")
        )

    def _toggle_timer(self):
        is_running = self.engine.toggle()
        self.toggle_btn.config(
            text="PAUSE" if is_running else "START",
            bg=TEXT_MUTED if is_running else SESSION_COLORS[self.engine.current_session]
        )

    def _reset_timer(self):
        self.engine.reset()
        self.toggle_btn.config(
            text="START",
            bg=SESSION_COLORS[self.engine.current_session]
        )
        self._render_canvas()

    def _skip_session(self):
        self.engine.skip()
        self.toggle_btn.config(
            text="START",
            bg=SESSION_COLORS[self.engine.current_session]
        )
        self._render_canvas()

    def _on_session_changed(self, new_session: SessionType):
        color = SESSION_COLORS[new_session]
        self.session_label.config(text=new_session.value, fg=color)
        self.toggle_btn.config(text="START", bg=color)
        self.cycle_label.config(
            text=f"Completed Sessions: {self.engine.completed_work_sessions}"
        )
        self._notify_user(new_session)

    def _notify_user(self, session: SessionType):
        msg = f"Session completed! Starting {session.value}."
        if HAS_PLYER:
            try:
                notification.notify(
                    title="Pomodoro Timer",
                    message=msg,
                    timeout=5
                )
            except Exception:
                pass
        self.bell()

    def _update_loop(self):
        if self.engine.tick():
            self._render_canvas()
        elif self.engine.is_running:
            self._render_canvas()

        self.after(1000, self._update_loop)

    def _open_settings(self):
        win = tk.Toplevel(self)
        win.title("Timer Settings")
        win.geometry("280x250")
        win.configure(bg=BG_COLOR)
        win.transient(self)
        win.grab_set()

        def make_entry(parent, label_text, default_val):
            frame = ttk.Frame(parent)
            frame.pack(fill=tk.X, pady=5, padx=15)
            lbl = ttk.Label(frame, text=label_text)
            lbl.pack(side=tk.LEFT)
            entry = ttk.Entry(frame, width=8)
            entry.insert(0, str(default_val))
            entry.pack(side=tk.RIGHT)
            return entry

        work_e = make_entry(win, "Work (mins):", self.engine.durations[SessionType.WORK] // 60)
        sbreak_e = make_entry(win, "Short Break (mins):", self.engine.durations[SessionType.SHORT_BREAK] // 60)
        lbreak_e = make_entry(win, "Long Break (mins):", self.engine.durations[SessionType.LONG_BREAK] // 60)

        def save():
            try:
                w = int(work_e.get())
                sb = int(sbreak_e.get())
                lb = int(lbreak_e.get())
                self.engine.update_durations(w, sb, lb)
                self._reset_timer()
                win.destroy()
            except ValueError:
                messagebox.showerror("Invalid Input", "Please enter valid positive integers.", parent=win)

        save_btn = tk.Button(
            win,
            text="Save",
            font=("Segoe UI", 10, "bold"),
            bg=SESSION_COLORS[SessionType.WORK],
            fg=BG_COLOR,
            bd=0,
            padx=15,
            pady=5,
            command=save
        )
        save_btn.pack(pady=15)
