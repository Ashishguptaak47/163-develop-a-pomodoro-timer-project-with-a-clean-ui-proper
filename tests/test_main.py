import pytest
from pomodoro.timer import PomodoroEngine, SessionType

def test_initial_state():
    engine = PomodoroEngine(work_mins=25, short_break_mins=5, long_break_mins=15)
    assert engine.current_session == SessionType.WORK
    assert engine.time_left == 25 * 60
    assert not engine.is_running
    assert engine.completed_work_sessions == 0

def test_start_pause_toggle():
    engine = PomodoroEngine()
    assert engine.toggle() is True
    assert engine.is_running is True
    assert engine.toggle() is False
    assert engine.is_running is False

def test_tick_decrements_time():
    engine = PomodoroEngine(work_mins=25)
    engine.start()
    completed = engine.tick()
    assert not completed
    assert engine.time_left == (25 * 60) - 1

def test_session_transition_to_short_break():
    engine = PomodoroEngine(work_mins=1, short_break_mins=1)
    engine.time_left = 1
    engine.start()
    completed = engine.tick()
    assert completed
    assert engine.current_session == SessionType.SHORT_BREAK
    assert engine.completed_work_sessions == 1
    assert engine.time_left == 1 * 60
    assert not engine.is_running

def test_long_break_trigger():
    engine = PomodoroEngine(work_mins=1, short_break_mins=1, long_break_mins=15, long_break_interval=4)
    for i in range(4):
        engine.current_session = SessionType.WORK
        engine.time_left = 1
        engine.start()
        engine.tick()
        if i < 3:
            assert engine.current_session == SessionType.SHORT_BREAK
    assert engine.current_session == SessionType.LONG_BREAK
    assert engine.completed_work_sessions == 4

def test_skip_session():
    engine = PomodoroEngine(work_mins=25, short_break_mins=5)
    engine.skip()
    assert engine.current_session == SessionType.SHORT_BREAK
    assert engine.time_left == 5 * 60

def test_update_durations():
    engine = PomodoroEngine()
    engine.update_durations(30, 10, 20)
    assert engine.durations[SessionType.WORK] == 30 * 60
    assert engine.durations[SessionType.SHORT_BREAK] == 10 * 60
    assert engine.durations[SessionType.LONG_BREAK] == 20 * 60
    assert engine.time_left == 30 * 60
