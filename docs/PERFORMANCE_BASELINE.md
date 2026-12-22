# Phase 7.8 performance and balance baseline

## Synthetic targeting benchmark

Run from the activated project environment:

```powershell
python tools/benchmark_combat.py --enemies 250 --towers 100 --iterations 100
python tools/benchmark_combat.py --enemies 250 --towers 100 --iterations 100 --layout clustered
```

The synthetic workload uses deterministic seed 78, 250 stationary targets, 100 range
queries and exact circle filtering. The index build is included on every indexed
iteration. Target results are compared before timing. Candidate counts include
broad-phase false positives and linear fallback.

Development sandbox sample (Linux x86_64, Python 3.12.16, 50 iterations):

| Layout | Method | Candidates per iteration | Mean ms | P95 ms |
| --- | --- | ---: | ---: | ---: |
| Four lanes | Full scan | 25,000 | 4.846 | 5.222 |
| Four lanes | Adaptive index | 6,540 | 2.603 | 2.943 |
| Clustered | Full scan | 25,000 | 4.286 | 4.685 |
| Clustered | Adaptive index | 18,525 | 3.443 | 3.923 |

The four-lane candidate reduction was 73.84%. The measured timings are not
guaranteed on other machines or layouts. This is not a complete game frame,
renderer, Pygame benchmark, or CI timing assertion. Python and SDL version,
hardware, distribution and tower range influence results.

## Balance review

Run `python tools/balance_report.py --waves 1 10 25 50 100` from the activated
environment. The report reads the checked-out configuration, not hard-coded
balance data. It computes nominal single-target DPS and DPS per 100 invested gold
for level 1, level 3 and both specializations, including upgrade costs. Endless
pressure includes raw health and initial shields before armor, healing, and range
coverage. See the report output for your exact checkout.

The reconstructed development configuration suggests inexpensive Arrow towers
have high nominal single-target return, Rapid trades efficiency for throughput,
and specialty towers depend heavily on splash, chain, slow and range coverage.
Nominal DPS alone is not a justification to nerf support or ranged towers.
No economy, damage, cooldown, enemy scaling or difficulty values were changed
in this patch. Actual playtest results should guide later adjustments.

## Manual stress matrix

Import `examples/Four_Lane_Stress_Test.json` using the custom map editor. It
contains four disjoint routes and three 250-enemy Classic waves at 0.1-second
intervals before difficulty scaling. Use the available starting gold to construct
many towers. Press F3 to inspect the previous 120 measured playing frames; test at
1x and 3x simulation speeds, at different window sizes and fullscreen.

Also test original maps, the Twin Crossing Challenge, high-wave Endless runs,
Campaign progression, all tower targeting options, and the full checkpoint
regression suite. The imported stress scenario shares the existing single
checkpoint slot; finish or back up any current run before starting a new one.

For each comparison record hardware/OS, resolution, mode, wave, tower count,
enemy count, speed, FPS, mean update/render times and p95 update/render times.
Do not compare measurements made on different gameplay workloads as if they were
controlled experiments. If a numerical balance change is warranted, document the
old/new value, affected role and observed playtest result before release.
