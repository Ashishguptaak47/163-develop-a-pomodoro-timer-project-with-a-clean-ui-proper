# Modern Pomodoro Timer

A clean, modern, customizable desktop Pomodoro Timer built with Python and Tkinter.

## Features
- 🎨 **Minimalist Dark UI**: Color-coded sessions (Work, Short Break, Long Break) with dynamic visual progress ring.
- ⏱️ **Flexible Logic**: Configurable duration for Work, Short Break, and Long Break sessions.
- 🔄 **Auto Cycling**: Automatically handles transitions between focus periods and breaks after every 4 Pomodoros.
- 🔔 **Notifications**: Visual and system alerts upon session completion.
- 🧪 **Tested Core**: Decoupled timer logic engine covered by unit tests.

## Project Structure
```
. 
├── main.py
├── pomodoro/
│   ├── __init__.py
│   ├── timer.py
│   └── ui.py
├── requirements.txt
├── .gitignore
└── tests/
    └── test_main.py
```

## Setup and Running

1. Install dependencies:
   ```bash
pip install -r requirements.txt
   ```

2. Run the application:
   ```bash
python main.py
   ```

3. Run tests:
   ```bash
pytest
   ```
