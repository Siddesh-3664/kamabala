# Windows runtime smoke test

Date: 2026-12-14  
Build: `game/Builds/Windows/BuffaloLocomotionPreview/KambalaLegendsBuffaloLocomotionPreview.exe`

## Observed

- The standalone opened into the race scene, loaded both Hagga pair Resources prefabs, and displayed the countdown/race HUD.
- The full race ran to a result screen without intervention. The result was `RIVAL WINS`, race time 15.254 seconds. The visible result screen displayed the saved player records.
- Player log: `%USERPROFILE%/AppData/LocalLow/DefaultCompany/game/Player.log`; it recorded two `HAGGA_PAIR_RUNTIME_RESOURCE=FOUND` entries (`animators=3`, `renderers=5`, `persistedRopeMeshes=2`) and `RACE_RESULT_SAVED; won=False; time=15.254; ... starts=6; finishes=6; wins=1`.
- Inspected the log for `Exception`, `NullReference`, `MissingReference`, and `error`; no matches were found.
- The launch and race completion verify that the Windows build starts and reaches a result. This was not a controlled animation review; no natural gait, hoof contact, race balance or visual quality pass is claimed.

## Visible quality issues

During the running view the buffalo pair and jockey occupied a small part of the wide camera view. The field, palms and track still read as sparse prototype scenery; the field looked pale and flat from this camera. The player and rival visibly appeared as paired buffalo with a jockey, but this confirms composition only, not realistic art or animation.

The preview uses the same local PlayerPrefs data store as the game and recorded one additional test race. It did not reset or overwrite the saved personal best. An Android device was not available.
