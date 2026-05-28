# 🧊 Rubik's Cube Game

## 📸 Game

A 3D Rubik's Cube you can scramble, solve, and race against your own best times. 

![Gameplay](docs/images/gameplay.gif)

---

## 💡 Why I Built This

I wanted to play with a Rubik's Cube again, but I had lost mine and didn't want to buy a new one. So I built one instead.

---

## 📋 Table of Contents

- [Game](#-game)
- [Why I Built This](#-why-i-built-this)
- [Features](#-features)
- [Controls](#-controls)
- [How It Works](#️-how-it-works)
- [Project Structure](#️-project-structure)
- [Setup](#-setup)
- [References](#-references)

---

## ✨ Features

- **Standard notation** - Every key matches the notation used by real cubers, like `R` for right and `U` for up.
- **Timer and move counter** - Take your time to study the scramble. The timer only starts when you make your first turn, and the game counts your moves.
- **Best times** - The game keeps your five fastest solves.

---

## 🎮 Controls

| Input | Action |
|---|---|
| Drag with the mouse | Look around |
| `R` `L` `U` `D` `F` `B` | Turn a face clockwise |
| `M` `E` `S` | Turn a middle layer |
| `X` `Y` `Z` | Rotate the whole cube |
| `W` + face letter | Wide move: turn the face and the middle layer next to it |
| `Shift` + letter | Turn the other way |
| `Ctrl+Z` / `Ctrl+Y` | Undo / redo |
| `Space` | New scramble |
| `Backspace` | Reset to a solved cube |
| `N` | Show or hide the notation chart |
| `Esc` | Menu with best times |
| `H` | Show or hide the move keys |

Every move and its keys:

![Notation chart](assets/notation.png)

---

## ⚙️ How It Works

- **Ursina draws the cube.** It creates the 3D Rubik's Cube you see on screen.
- **The logic is separate from the visuals.** For example, when you turn a side, the logic knows where each colored square is and calculates where it goes. Ursina only shows what the logic decides.

---

## 🗂️ Project Structure

```
rubiks-cube-game-dev/
├── main.py                 # Starts the game: opens the window and connects all the parts
├── cube.py                 # Cube state, moves, and solved check
├── game_session.py         # Scramble, reset, timer, move count, undo and redo
├── cube_view.py            # 3D cube, turn animation, and looking around
├── orientation.py          # Math for tilting the cube and settling the view
├── controls.py             # Keyboard and mouse input
├── game_screen.py          # Timer, messages, best time, and buttons
├── move_keys.py            # Clickable row of move keys
├── key_button.py           # Clickable button that shows its keyboard key
├── theme.py                # Colors shared by the whole game
├── menu.py                 # Menu with the best times
├── notation_chart.py       # Picture of every move and its keys
├── settings_store.py       # Loads and saves the settings
├── best_times_store.py     # Loads and saves the best times
├── assets/                 # Notation chart picture
├── docs/
│   ├── images/             # Screenshots
│   ├── setup.md            # Setup instructions
│   └── REFERENCES.md       # Documentation used
├── tests/                  # Automated tests
├── pytest.ini
└── requirements.txt
```

---

## 🚀 Setup

See [setup.md](docs/setup.md) for step-by-step instructions to set up the environment, run the game, and run the tests.

---

## 📚 References

See [REFERENCES.md](docs/REFERENCES.md) for all external documentation and resources used in this project.
