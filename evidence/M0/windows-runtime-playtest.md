# Windows runtime review — offline race results

Date: 2026-12-14. Build reviewed: `game/Builds/Windows/KambalaLegendsPrototype.exe`.

## Observed playthrough

- Launched the development player and let the prototype race reach the finish without input. The displayed result was `FINISH • RIVAL WINS`, 15.26s, `NEW PERSONAL BEST`, and `RACES 1 WINS 0`. That initial transient screenshot was displayed during the live review but was not retained as a project file.
- Used `RACE AGAIN`; the race restarted and result screen showed a new PB of 15.25s, `RACES 2 WINS 0`.
- Closed the player and relaunched the same executable. The next finished race showed `PERSONAL BEST 15.25s`, without the new-PB banner, and `RACES 3 WINS 0`.
- The relaunched player's `Player.log` line: `RACE_RESULT_SAVED; won=False; time=15.254; personalBest=15.254; starts=3; finishes=3; wins=0`.
- The inspected `Player.log` had zero matches for `Exception:`, `NullReferenceException`, `MissingReferenceException`, or missing-shader errors.

## Screenshots

- `windows-runtime-records-result.jpg` — 1536 × 864; finish UI, new PB, RACES 2 / WINS 0.
- `windows-runtime-records-after-relaunch.jpg` — 1536 × 864; finish UI after full process relaunch, saved PB 15.25s, RACES 3 / WINS 0.

The player remains open at the results screen for the user to inspect. This is a Windows prototype check only; it does not establish Android touch usability, device performance, or production visual quality. The game world still uses visibly provisional assets and fails the realistic-art acceptance gate.
