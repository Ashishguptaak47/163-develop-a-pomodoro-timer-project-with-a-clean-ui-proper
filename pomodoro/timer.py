from enum import Enum
from typing import Callable, Optional

class SessionType(Enum):
    WORK = "Work"
    SHORT_BREAK = "Short Break"
    LONG_BREAK = "Long Break"

class PomodoroEngine:
    def __init__(
        self,
        work_mins: int = 25,
        short_break_mins: int = 5,
        long_break_mins: int = 15,
        long_break_interval: int = 4
    ):
        self.durations = {
            SessionType.WORK: work_mins * 60,
            SessionType.SHORT_BREAK: short_break_mins * 60,
            SessionType.LONG_BREAK: long_break_mins * 60,
        }
        self.long_break_interval = long_break_interval
        self.current_session = SessionType.WORK
        self.completed_work_sessions = 0
        self.time_left = self.durations[SessionType.WORK]
        self.is_running = False
        self.on_session_change: Optional[Callable[[SessionType], None]] = None

    def start(self):
        self.is_running = True

    def pause(self):
        self.is_running = False

    def toggle(self) -> bool:
        self.is_running = not self.is_running
        return self.is_running

    def reset(self):
        self.is_running = False
        self.time_left = self.durations[self.current_session]

    def skip(self):
        self.is_running = False
        self._advance_session()

    def tick(self) -> bool:
        """Decrements time_left by 1 second. Returns True if a session completed on this tick."""
        if not self.is_running:
            return False

        if self.time_left > 0:
            self.time_left -= 1
            if self.time_left == 0:
                self.is_running = False
                self._advance_session()
                return True
        return False

    def _advance_session(self):
        if self.current_session == SessionType.WORK:
            self.completed_work_sessions += 1
            if self.completed_work_sessions % self.long_break_interval == 0:
                self.current_session = SessionType.LONG_BREAK
            else:
                self.current_session = SessionType.SHORT_BREAK
        else:
            self.current_session = SessionType.WORK

        self.time_left = self.durations[self.current_session]
        if self.on_session_change:
            self.on_session_change(self.current_session)

    def update_durations(self, work_mins: int, short_break_mins: int, long_break_mins: int):
        self.durations[SessionType.WORK] = max(1, work_mins) * 60
        self.durations[SessionType.SHORT_BREAK] = max(1, short_break_mins) * 60
        self.durations[SessionType.LONG_BREAK] = max(1, long_break_mins) * 60
        self.reset()

    @property
    def total_duration(self) -> int:
        return self.durations[self.current_session]

    @property
    def progress_fraction(self) -> float:
        total = self.total_duration
        if total == 0:
            return 0.0
        return (total - self.time_left) / total
