# Setup

**Requirements:** Python 3.10 or newer, Windows OS

**1. Clone the repository**
```bash
git clone https://github.com/perpetualpaiboon/rubiks-cube-game-dev
cd rubiks-cube-game-dev
```

**2. Create and activate a virtual environment**
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
```

**3. Install the dependencies**
```bash
pip install -r requirements.txt
```

**4. Run the game**
```bash
python main.py
```

**5. (Optional) Start with a chosen scramble**

| Option | What it does |
|---|---|
| `--scramble MOVES` | Starts with these moves already made, so you can quickly test a certain position |

```bash
python main.py --scramble "R U2 F'"
```

These solves don't count as best times.

**6. (Optional) Run the tests**
```bash
python -m pytest
```

**7. Saved files**

The game saves two files in `%APPDATA%\RubiksCubeGame`:

| File | What's in it | If you delete it |
|---|---|---|
| `best_times.json` | Your five fastest solves | Your best times are gone |
| `settings.json` | Whether the move keys are shown | The move keys are shown again |
