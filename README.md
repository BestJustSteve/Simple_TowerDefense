# Simple Tower Defense

[![Continuous Integration](https://github.com/BestJustSteve/Simple_TowerDefense/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/BestJustSteve/Simple_TowerDefense/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![Pygame](https://img.shields.io/badge/Pygame-2.6.1-green)
![Version](https://img.shields.io/badge/Version-0.3.0-orange)

A modular 2D tower defense strategy game built with Python and Pygame. Defend a battlefield, purchase and upgrade towers, and survive ten waves of enemies. The project emphasizes configuration-driven mechanics, object-oriented design, and automated testing.

## Development Status

- Version: 0.3.0
- Phase: 4 — Gameplay Expansion
- Status: Playable prototype; balance and presentation are still under development.

## Features

- Tile-based battlefield with JSON-defined paths and waypoint navigation.
- Five tower types with configurable costs, damage, range, cooldowns and special effects.
- Five enemy types with configurable health, movement, rewards, armor and healing.
- Mouse-based purchasing, placement validation and range previews.
- Automatic targeting of the leading enemy in range and homing projectiles.
- Splash damage, slowing, chain damage and long-range attacks.
- Three tower levels, upgrade costs and partial refunds when selling.
- Gold rewards, player lives and ten configurable waves.
- Victory and defeat conditions.
- GitHub Actions, Ruff, Pytest, coverage reporting and Dependabot.

## Installation

Prerequisites: Python 3.12, Git, and optionally Visual Studio Code.

```powershell
git clone https://github.com/BestJustSteve/Simple_TowerDefense.git
cd Simple_TowerDefense
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

If virtual environment creation stalls during pip setup, remove the incomplete `.venv` directory and run:

```powershell
python -m venv .venv --without-pip
.\.venv\Scripts\Activate.ps1
python -m ensurepip --upgrade
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

## Running the Game

From the repository root:

```powershell
python main.py
```

## How to Play

Start with 250 gold and 20 lives. Select a tower in the sidebar, then click an available grass tile. Green outlines indicate valid placements; red outlines indicate invalid placements or insufficient gold. Right-click to leave construction mode. Select an existing tower to inspect, upgrade or sell it. Start each wave using Space or the Start Wave button. Enemies that escape cost one life; defeated enemies award gold. Complete all ten waves with at least one life remaining to win.

## Controls

| Input | Action |
|---|---|
| 1–5 | Select Arrow, Cannon, Frost, Lightning or Sniper |
| Left mouse | Place a tower, inspect an existing tower or activate a button |
| Right mouse / C | Clear selection |
| U | Upgrade selected tower |
| S | Sell selected tower |
| Space | Start wave |
| Escape | Exit |

## Default Configuration

| Setting | Value |
|---|---|
| Resolution | 1280 × 720 |
| Target FPS | 60 |
| Grid | 26 × 16 |
| Tile size | 40 pixels |
| Starting gold | 250 |
| Starting lives | 20 |
| Waves | 10 |

## Towers

| Tower | Cost | Damage | Range (px) | Cooldown (s) | Effect |
|---|---:|---:|---:|---:|---|
| Arrow | 50 | 25 | 120 | 0.8 | Single target |
| Cannon | 100 | 45 | 140 | 1.8 | 65 px splash |
| Frost | 150 | 15 | 130 | 1.0 | 45% slow for 2 seconds |
| Lightning | 200 | 35 | 150 | 1.2 | Up to 3 targets, 90 px chain distance |
| Sniper | 250 | 100 | 300 | 2.5 | Long-range single target |

Tower upgrades are calculated from base statistics rather than compounded.

| Level | Damage | Range | Cooldown | Upgrade cost |
|---|---:|---:|---:|---|
| 1 | 100% | 100% | 100% | Base purchase |
| 2 | 150% | 110% | 90% | 75% of base cost, rounded up |
| 3 | 200% | 120% | 80% | 100% of base cost |

Damage rounds to the nearest integer, with halves rounded up. Selling returns 70% of total investment, rounded down. Special effect radii and durations do not increase with upgrades.

## Enemies

| Type | HP | Speed (px/s) | Reward | Ability |
|---|---:|---:|---:|---|
| Grunt | 100 | 100 | 10 | None |
| Runner | 65 | 180 | 12 | Fast movement |
| Tank | 350 | 55 | 30 | 25% armor |
| Healer | 180 | 85 | 25 | Heals nearby living allies, 15 HP/s |
| Boss | 1500 | 45 | 150 | 35% armor |

## Wave Definitions

| Wave | Grunt | Runner | Tank | Healer | Boss |
|---|---:|---:|---:|---:|---:|
| 1 | 5 | 0 | 0 | 0 | 0 |
| 2 | 7 | 3 | 0 | 0 | 0 |
| 3 | 8 | 5 | 0 | 0 | 0 |
| 4 | 8 | 5 | 2 | 0 | 0 |
| 5 | 10 | 6 | 3 | 1 | 0 |
| 6 | 12 | 8 | 4 | 2 | 0 |
| 7 | 12 | 10 | 5 | 2 | 0 |
| 8 | 15 | 12 | 6 | 3 | 0 |
| 9 | 18 | 15 | 8 | 4 | 0 |
| 10 | 20 | 15 | 10 | 5 | 1 |

## Project Structure

```text
Simple_TowerDefense/
├── .github/
│   ├── workflows/ci.yml
│   └── dependabot.yml
├── assets/
├── data/
│   ├── maps/level_01.json
│   ├── enemies.json
│   ├── towers.json
│   └── waves.json
├── src/simple_tower_defense/
│   ├── core/
│   │   ├── game_map.py
│   │   ├── tower_config.py
│   │   └── wave_config.py
│   ├── entities/
│   │   ├── enemy.py
│   │   ├── projectile.py
│   │   └── tower.py
│   ├── systems/
│   │   ├── placement.py
│   │   └── spawner.py
│   ├── ui/
│   ├── game.py
│   └── settings.py
├── tests/
├── .gitignore
├── main.py
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Configuration

- `data/maps/level_01.json`: battlefield and starting resources.
- `data/towers.json`: tower statistics and special effects.
- `data/enemies.json`: enemy archetypes.
- `data/waves.json`: wave composition and spawn intervals.

## Testing and Code Quality

```powershell
python -m pip check
python -m ruff check .
python -m ruff format . --check
python -m pytest -v
python -m pytest --cov --cov-report=term-missing --cov-report=html
```

Open HTML coverage on Windows with `Start-Process .\htmlcov\index.html`.

The test suite covers map geometry, enemy movement, spawning, tower configuration, targeting, placement, projectile impacts, combat economy and expanded gameplay effects. The expected suite size is 50 cases if the previous 41 tests are unchanged; use Pytest output as the authoritative count.

## Continuous Integration

GitHub Actions validates Python 3.12 on Windows and Ubuntu on pushes, pull requests to main and manual dispatch. It checks dependencies, linting, formatting, tests, coverage and package imports. SDL dummy drivers support headless testing. Dependabot proposes dependency and workflow updates for review.

## Development Workflow

Create a feature branch from main, implement changes and tests, validate locally, update documentation, commit and push, open a pull request, verify CI, then merge and synchronize main.

## Development Roadmap

- Phase 1: Project foundation and game loop.
- Phase 2: Map configuration, enemy movement and spawning.
- Phase 2.5: Continuous integration and dependency monitoring.
- Phase 3: Tower placement, targeting, projectile combat and economy.
- Phase 4: Multiple towers and enemies, special effects, upgrades, selling and finite waves.
- Phase 5: Main menu, pause/resume, speed controls, restart, settings and level selection.
- Phase 6: Sprites, animation, audio, additional maps, saves, packaging and release.

## Known Limitations

- One playable map; no level selection or restart yet.
- Game balance has not been extensively playtested.
- Basic geometric graphics; no audio or animation assets yet.
- Configuration files depend on the source repository layout.
- Targeting assumes a shared enemy path.
- Tower effect visuals and targeting modes remain limited.

## Changelog

### 0.3.0

- Added Cannon, Frost, Lightning and Sniper towers.
- Added Runner, Tank, Healer and Boss enemies.
- Added armor, slowing, healing, splash and chain attacks.
- Added tower upgrades and selling.
- Added ten JSON-configured waves and victory conditions.
- Updated sidebar controls and gameplay tests.

### 0.2.0

- Added Arrow Tower, placement previews, targeting and projectile combat.
- Added purchasing, gold rewards and combat integration tests.

### 0.1.0

- Established game architecture, maps, enemy movement and spawning.
- Added CI, code coverage and Dependabot.

## License

A project license has not yet been selected.
