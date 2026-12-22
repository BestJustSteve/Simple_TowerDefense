# Phase 8.6 — Balance, performance and compatibility review

## Scope and tuning

The inexpensive Arrow tower has strong single-target throughput per invested
gold. An exploratory mixed-build probe that reserved gold for expensive towers
performed markedly worse than all-Arrow play. To avoid confounding the tuning
comparison with idle gold, the final comparison uses the same mixed policy
before and after: if its next scheduled tower is unaffordable, it buys an Arrow
if possible. The strategy is deliberately limited, not optimal play.

The following base damage/cooldown changes strengthen alternative tower roles
without modifying purchase prices, upgrade/specialization costs, sell refunds,
enemy stats, difficulty multipliers, map resources, wave files or route geometry.

| Tower | Old damage | New damage | Old cooldown | New cooldown | Nominal DPS before → after |
|---|---:|---:|---:|---:|---:|
| Cannon | 45 | 55 | 1.8 s | 1.5 s | 25.00 → 36.67 |
| Lightning | 35 | 42 | 1.2 s | 1.2 s | 29.17 → 35.00 |
| Sniper | 100 | 120 | 2.5 s | 2.5 s | 40.00 → 48.00 |
| Rapid | 12 | 15 | 0.25 s | 0.25 s | 48.00 → 60.00 |

Single-target DPS excludes armor, splash, chain, projectile travel, slowing,
healing, timing quantization and target availability. Arrow, Frost and Mortar
retain their existing values. No blanket nerf or additional difficulty scaling
is applied. Upgrade and specialization multipliers are unchanged, so the
adjusted base values apply to upgraded and previously saved towers as well.

## Automated gameplay probes

Run from the activated project environment. Probes use actual Game combat,
purchases, upgrades, wave bonuses, checkpoint and record logic, a separate
temporary save directory, a dummy display/audio driver and a fixed 0.05-second
simulation step. They build a maximum of 24 towers on tiles chosen by a
diminishing-return road coverage heuristic, then upgrade/specialize them.
The heuristic falls back to Arrow when the next mixed tower is unaffordable
or locked. There is no live input, frame rendering or human strategy.

```powershell
python tools/playtest_balance.py --strategy mixed
python tools/playtest_balance.py --difficulty Expert --strategy mixed
python tools/playtest_balance.py --difficulty Hard --strategy mixed
python tools/playtest_balance.py --difficulty Easy --strategy mixed
python tools/playtest_balance.py --strategy arrow
python tools/playtest_balance.py --mode Campaign
python tools/playtest_balance.py --mode Endless --level 10 --waves 20
```

### Controlled comparison: Expert Classic, mixed strategy

| Stage | Before tuning | Completed waves before | After tuning | Completed waves after | Lives after |
|---|---|---:|---|---:|---:|
| The First Stand | Defeat | 1 | Victory | 10 | 10/10 |
| Crossroads | Defeat | 1 | Victory | 10 | 8/10 |
| Serpentine | Defeat | 1 | Victory | 10 | 10/10 |
| Citadel | Defeat | 1 | Victory | 10 | 6/10 |
| Switchback | Defeat | 1 | Defeat | 5 | 0/10 |
| Mosswood Trail | Defeat | 1 | Victory | 10 | 3/10 |
| Dune Corridor | Defeat | 3 | Defeat | 4 | 0/12 |
| Frostline Pass | Defeat | 2 | Victory | 10 | 7/10 |
| Ashen Divide | Defeat | 4 | Defeat | 4 | 0/12 |
| Ember Bastion | Defeat | 4 | Defeat | 4 | 0/15 |

Mixed-probe Expert victories improved from 0/10 to 6/10. The baseline
all-Arrow Expert probe cleared nine maps but lost at Ember Bastion (five waves).
Normal mixed strategy cleared all ten maps without lost lives both before
and after tuning. No claim is made that the Expert failures are impossible;
the heuristic is fixed and does not adapt strategy to individual waves.
Manual balancing should prioritize Switchback and the three multi-route maps
where the mixed probe still lost.

### Final configuration coverage

| Mode and difficulty | Probe outcome |
|---|---|
| Classic Easy | 10/10 victories, no lost lives |
| Classic Normal | 10/10 victories, no lost lives |
| Classic Hard | 10/10 victories, some lost lives |
| Classic Expert | 6/10 victories using the mixed policy |
| Campaign Normal | All ten sequential stages won, no lost lives |
| Endless Normal (Ember Bastion) | 20 waves completed, 25/30 lives remaining at the configured probe limit |

The Endless probe stopped at the requested limit, not because the player won
Endless. It recorded 1,113 kills. All 100 configured built-in Classic/Campaign
waves are covered by the full successful Normal run. Other strategies,
difficulty combinations, much longer Endless runs and custom scenarios have
not been exhaustively playtested. The existing 157-enemy Endless cap and
health scaling are unchanged.

## Performance

The Phase 8.6 renderer caches exact orthogonal enemy sprite rotations (maximum
32 entries) and exact integer-radius translucent range overlays (maximum eight).
Nonorthogonal sprites still use ordinary rotation. Target acquisition calculates
its squared range once per call instead of once per candidate. Target ordering,
tie-breaking, impact calculations and simulation order remain unchanged.

```powershell
python tools/benchmark_render.py --enemies 250 --towers 100 --frames 120
python tools/benchmark_combat.py --enemies 250 --towers 100 --iterations 50
python tools/benchmark_combat.py --enemies 250 --towers 100 --iterations 50 --layout clustered
```

Development sandbox observations (Linux x86_64, Python 3.12.16, Pygame 2.6.1):
the render benchmark alternates cached and uncached exact rendering on the
same stationary Ember Bastion scene, with 250 enemies, 100 towers, animated
ambient particles and a selected Sniper range overlay. Each method receives
120 measured frames following five warmup frames.

| Renderer | Mean render ms | P95 render ms |
|---|---:|---:|
| Uncached rotations and range overlay | 28.644 | 47.192 |
| Cached rotations and range overlay | 27.675 | 46.375 |

This sample shows approximately 3.4% lower mean render time; difference is
small compared with timing variation. These are dummy-display CPU render
measurements, not whole-game FPS or representative Windows performance.
There is no CI timing threshold.

The existing synthetic targeting benchmark returned identical indexed and
full-scan target selections:

| Layout | Full scan candidates | Indexed candidates | Full scan mean ms | Indexed mean ms |
|---|---:|---:|---:|---:|
| Four lanes | 25,000 | 6,540 | 7.383 | 3.625 |
| Clustered | 25,000 | 18,525 | 7.485 | 5.388 |

These results confirm the existing adaptive index remains useful for the
tested workloads; the benchmark does not attribute its existing improvement
to the Phase 8.6 changes.

## Compatibility and regression validation

- Baseline tower prices, upgrade and specialization costs and refund formula
  are unchanged; existing specialized checkpoints retain their investment.
- Existing saved towers use the tuned combat values on restoration. There is
  no per-version balance snapshot or schema migration.
- Existing map JSON files, custom map identifiers, wave files, enemy profiles,
  difficulty profiles, progress records and achievement criteria are untouched.
- Exact rotation and range overlay pixel parity, targeting selection parity,
  bounded cache sizes, old specialized checkpoint reconstruction, probe
  isolation and all ten map/wave bounds are covered by 32 new regression cases.
- Development verification: 457 tests passed, Ruff lint and formatting passed,
  release metadata 2.0.0 verified and source-mode release smoke test passed.

## Manual release gate

Use an isolated test save directory and import
`examples/Four_Lane_Stress_Test.json`. Check FPS, update/render times via F3,
1x/3x speed, zoomed window sizes and fullscreen. Play the aforementioned Expert
maps using different placements and tower combinations. Check specialized
tower upgrade/sale, wide range visuals, all environmental themes, custom map
and wave editing, checkpoint restoration and Normal Campaign. Play beyond
wave 20 in Endless if practical. Do not treat this sandbox measurement as
evidence of Windows executable performance. Build and test the packaged
Windows application during Phase 8.7.
