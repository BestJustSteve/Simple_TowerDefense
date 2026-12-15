
# Simple Tower Defense


[![Continuous Integration](https://github.com/BestJustSteve/Simple_TowerDefense/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/BestJustSteve/Simple_TowerDefense/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![Pygame](https://img.shields.io/badge/Pygame-2.6.1-green)
![Tests](https://img.shields.io/badge/Tests-41-blue)
![Version](https://img.shields.io/badge/Version-0.2.0-orange)
![Status](https://img.shields.io/badge/Status-Active_Development-brightgreen)

A modular, 2D tower defense strategy game built with Python and Pygame. The project emphasizes object-oriented programming, maintainable architecture, configurable game mechanics, and automated unit testing.

## Development Status

- Version: 0.2.0
- Status: Active Development
- Current Phase: Phase 3 - Tower Mechanics and Combat
- Playable Prototype: Available

## Features

### Core Engine

- Object-oriented game architecture
- Modular Python package structure
- Real-time game loop
- Delta-time-based movement
- Configurable display settings
- 60 FPS target frame rate
- Heads-up display (HUD)

### Map System

- JSON-based map configuration
- 26 x 16 tile-based battlefield
- Configurable map dimensions and tile sizes
- Enemy spawn and exit tiles
- Waypoint-based enemy paths
- Map configuration validation
- Grid-to-pixel and pixel-to-grid conversion
- Buildable tile detection

### Enemy System

- Individual enemy entities
- Waypoint-based movement
- Frame-rate-independent movement
- Configurable health and movement speed
- Enemy health bars
- Damage and health management
- Enemy death detection
- Configurable enemy rewards
- Exit detection

### Wave System

- Manual wave activation
- Timed enemy spawning
- Progressive enemy counts
- Active and pending enemy counters
- Automatic wave completion detection

### Player System

- Starting gold and lives
- Enemy reward processing
- Life reduction when enemies reach the exit
- Game-over detection and display
- Configurable starting gold and lives
- Tower purchasing and gold deduction
- Purchasing affordability validation
- Gold rewards for defeating enemies
- Protection against duplicate enemy rewards
- Life reduction when enemies reach the exit
- Game-over detection and display
- Progressive wave difficulty

### Code Quality

- Python type hints
- Modular architecture
- Automated unit testing with Pytest
- Code coverage reporting with Pytest-Cov
- Code formatting and linting with Ruff
- Isolated Python virtual environment
- GitHub Actions continuous integration
- Automated Windows and Linux validation
- Automated dependency monitoring with Dependabot
- Feature branch and pull request development workflow

### Tower System

- JSON-based tower configurations
- Immutable tower configuration objects
- Configurable tower purchase costs
- Configurable attack damage
- Configurable attack range
- Configurable attack cooldowns
- Automatic enemy target acquisition
- Path-progress-based targeting priority
- Rotating tower barrels
- Attack range visualization

### Tower Placement

- Mouse-based tower construction
- Grid-based tower placement
- Buildable tile validation
- Occupied tile detection
- Enemy path protection
- Gold-based purchasing restrictions
- Valid and invalid placement previews
- Persistent construction mode
- Tower selection and cancellation

### Combat System

- Projectile-based tower attacks
- Homing projectile movement
- Frame-rate-independent projectile movement
- Projectile impact detection
- Enemy health reduction
- Attack cooldown management
- Automatic projectile cleanup
- Enemy death processing
- Gold rewards for defeated enemies

### User Interface

- Interactive tower purchase buttons
- Tower statistics display
- Tower count indicator
- Active projectile counter
- Construction mode visualization
- Keyboard shortcuts for tower selection
- Existing tower range inspection

## Technologies

| Technology | Purpose |
|------------|---------|
| Python 3.12 | Primary programming language |
| Pygame 2.6.1 | Rendering and game mechanics |
| Pytest 9.2.0 | Automated unit testing |
| Ruff 0.17.7 | Code formatting and linting |
| JSON | Game data and map configuration |
| Git | Version control |
| GitHub | Source code hosting |
| Visual Studio Code | Development environment |
| Pytest-Cov | Automated code coverage analysis |
| GitHub Actions | Continuous integration and automated validation |
| Dependabot | Automated dependency update management |

## Project Structure

```text
Simple_TowerDefense/
├── .github/
│   └── workflows/
├── assets/
│   ├── fonts/
│   ├── images/
│   └── sounds/
├── data/
│   └── maps/
│       └── level_01.json
├── src/
│   └── simple_tower_defense/
│       ├── core/
│       │   ├── __init__.py
│       │   └── game_map.py
│       ├── entities/
│       │   ├── __init__.py
│       │   └── enemy.py
│       ├── systems/
│       │   ├── __init__.py
│       │   └── spawner.py
│       ├── ui/
│       │   └── __init__.py
│       ├── __init__.py
│       ├── game.py
│       └── settings.py
├── tests/
│   ├── __init__.py
│   ├── test_enemy.py
│   └── test_game_map.py
├── .gitignore
├── main.py
├── pyproject.toml
├── README.md
└── requirements.txt
```

## Installation

### Prerequisites

- Python 3.12 or later
- Git
- Visual Studio Code (recommended)

### Windows Setup

Navigate to the project directory and create a virtual environment:

```powershell
python -m venv .venv
```

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Upgrade pip:

```powershell
python -m pip install --upgrade pip
```

Install the project and development dependencies:

```powershell
python -m pip install -e ".[dev]"
```

### Virtual Environment Troubleshooting

If virtual environment creation hangs during pip installation, use:

```powershell
python -m venv .venv --without-pip
.\.venv\Scripts\Activate.ps1
python -m ensurepip --upgrade
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

## Running the Game

From the project root directory:

```powershell
python main.py
```

## Controls

| Input | Action |
|-------|--------|
| Space | Start the next wave |
| Left Mouse Button | Activate the Start Wave button |
| Escape | Exit the game |

## Default Game Configuration

| Setting | Value |
|---------|-------|
| Screen resolution | 1280 x 720 |
| Target frame rate | 60 FPS |
| Grid columns | 26 |
| Grid rows | 16 |
| Tile size | 40 pixels |
| Starting gold | 250 |
| Starting lives | 20 |
| Default enemy health | 100 |
| Default enemy speed | 100 pixels/sec |
| Default enemy reward | 10 gold |
| Enemy spawn interval | 1.5 seconds |
| Initial wave size | 5 enemies |
| Wave difficulty increase | 2 additional enemies per wave |

## Running Unit Tests

Run all automated tests:

```powershell
python -m pytest -v
```

Run map-specific tests:

```powershell
python -m pytest tests/test_game_map.py -v
```

Run enemy-specific tests:

```powershell
python -m pytest tests/test_enemy.py -v
```

The current test suite contains 11 unit tests covering:

- Map initialization
- Path tile generation
- Buildable tile validation
- Coordinate conversion
- Enemy initialization
- Enemy movement
- Waypoint navigation
- Exit detection
- Damage handling
- Enemy death
- Dead enemy movement prevention

## Code Quality

Check for linting issues:

```powershell
python -m ruff check .
```

Automatically correct supported linting issues:

```powershell
python -m ruff check . --fix
```

Format source code:

```powershell
python -m ruff format .
```

Verify formatting without modifying files:

```powershell
python -m ruff format . --check
```

## Development Roadmap

### Phase 1 - Project Foundation

- [x] Initialize Git repository
- [x] Configure Python virtual environment
- [x] Configure development dependencies
- [x] Establish modular project architecture
- [x] Implement core game engine
- [x] Implement initial game window
- [x] Implement heads-up display

### Phase 2 - Map Design and Enemy Movement

- [x] Implement JSON map configuration
- [x] Implement map validation
- [x] Implement tile-based map rendering
- [x] Implement waypoint-based enemy movement
- [x] Implement enemy health and damage management
- [x] Implement enemy spawning
- [x] Implement wave progression
- [x] Implement player life management
- [x] Implement game-over conditions
- [x] Create automated unit tests

### Phase 3 - Tower Mechanics

- [ ] Implement tower entities
- [ ] Implement mouse-based tower placement
- [ ] Implement tower selection interface
- [ ] Implement tower purchasing
- [ ] Implement attack range visualization
- [ ] Implement enemy targeting
- [ ] Implement projectile entities
- [ ] Implement attack cooldowns
- [ ] Implement enemy damage from towers
- [ ] Implement gold rewards from combat

### Phase 4 - Gameplay Expansion

- [ ] Multiple tower types
- [ ] Multiple enemy types
- [ ] Tower upgrades
- [ ] Tower selling
- [ ] Configurable wave definitions
- [ ] Enemy special abilities
- [ ] Difficulty balancing
- [ ] Victory conditions
- [ ] Multiple playable levels

### Phase 5 - User Interface

- [ ] Main menu
- [ ] Pause and resume
- [ ] Game speed controls
- [ ] Level selection
- [ ] Settings menu
- [ ] Restart functionality
- [ ] Victory and defeat screens

### Phase 6 - Polish and Publication

- [ ] Game sprites and textures
- [ ] Enemy animations
- [ ] Tower animations
- [ ] Sound effects
- [ ] Background music
- [ ] Save and load functionality
- [ ] Expanded automated test coverage
- [ ] GitHub Actions continuous integration
- [ ] Standalone executable distribution
- [ ] Official GitHub release

## Known Limitations

The game is currently an early-stage prototype.

- Towers cannot yet be placed or purchased.
- Combat mechanics are not yet implemented.
- Enemies cannot currently be defeated through normal gameplay.
- Only one map and one enemy type are available.
- Wave configurations are currently generated programmatically.
- Graphics use basic geometric shapes.
- Map files currently require the source repository layout.
- Restarting requires closing and reopening the application.

These limitations will be addressed throughout subsequent development phases.

## Architecture Principles

The project follows several software engineering principles:

- Separation of concerns
- Object-oriented programming
- Single responsibility principle
- Configuration-driven design
- Reusable and maintainable components
- Automated testing
- Cross-platform path management
- Incremental feature development

## License

A project license has not yet been selected.
