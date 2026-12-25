# Windows standalone startup smoke

- Build log: `windows-hagga-build.log` reports `WINDOWS_BUILD_RESULT=Succeeded; errors=0`.
- Started `game/Builds/Windows/KambalaLegendsPrototype.exe` with `-batchmode -nographics` and a dedicated log file.
- Player log reached scene `Start`, built the 3,775-vertex / 7,200-triangle track, and instantiated both Hagga pair prefabs with `animators=3`, `renderers=5`, `persistedRopeMeshes=2`, `woodYoke=NONE`.
- No exception or missing-resource markers occurred in startup log.
- The null-graphics player did not honor `-quit` and remained running after 30 seconds; that test process was stopped. This verifies scene startup/resource wiring only, not rendered gameplay or controls.
