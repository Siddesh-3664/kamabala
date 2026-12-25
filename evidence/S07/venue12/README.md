# S07 venue review, 19 December 2026

The [night](festival-night.png) and [day](festival-day.png) images are Cycles stills at frame 8. [Festival.blend](Festival.blend) is the staged night study. Its spray and surface are tied to this view and frame. Do not present the stills or a timeline playback as captured Android gameplay. The Blender study has ten canopies and 240 spectators on a section of the course. The full Unity course has 16 and 384 placements with culling. Both share the original canopy design and existing project spectator meshes. Lighting, vegetation and droplets differ between renderers.

## Visual decisions

The first spray resembled angular gravel. Overlapping volume clusters obscured the runner and resembled smoke. The final still uses tapered low jets and smaller ballistic drops. The initial bank seam was closed and the faceted hedge replaced with foliage. The daylight trees, repeated crowd, glossy animals and rigid garments still look synthetic. Review full-speed movement and the hoof wake on hardware before acceptance. Do not use these dimensions as official sporting rules.

## Reproduction and checks

From project root, outputs below are in evidence/S07/venue12. No new commercial assets. Commands exited 0 unless stated.

- python tools/blender/venue_module.py evidence/S07/venue12/RailPavilion.bytes. Copied to game/Assets/Resources. python tools/blender/check_venue_module.py game/Assets/Resources/RailPavilion.bytes verified 1406 vertices, 1544 triangles, finite coordinates, nondegenerate faces and lamp clusters. See geometry.log.
- Blender 5.1.1 -b --factory-startup --disable-autoexec INPUT --python-exit-code 1 -P tools/blender/SCRIPT -- G:/Kamabala/kambala-legends/evidence/S07/venue12. Input evidence/S07/stride11/HaggaStride.blend with venue_review.py produced VenueStudy.blend. Use that with venue_finish.py to produce Festival.blend. See render.log and finish.log. Blender reported a thumbnail write failure. Reopening Festival.blend found no missing images and confirmed one shared pavilion mesh across ten instances, see reopen.log.
- ./tools/build/test_finish.ps1 passed ten timing checks in race-tests.log. python evidence/S07/venue12/probe.py passed 13 standalone Direct3D entry point probes, including the instanced crowd variants, in probe.log.
- From game, Unity DotNetSdk dotnet.exe sdk/10.0.303/Roslyn/bincore/csc.dll @Library/Bee/artifacts/ID.dag/Assembly-CSharp.rsp Assets/Scripts/RacingFit.cs Assets/Scripts/RailPavilion.cs -out:Logs/VenueID.dll -refout:Logs/VenueID.ref.dll. Omit either extra file once included in refreshed response files. Android 1300b0aP, Windows 1900b0aP and Editor 1300b0aE exited 0 with warnings. Assembly-CSharp-Editor compiled with @Logs/venue-editor.rsp and the runtime reference pointed to Logs/Venue1300b0aE.ref.dll. See ID.log and Editor.log.
- python tools/audio/rail_applause.py evidence/S07/venue12/RailApplause.wav produced a six-second synthetic experiment. It passed level checks but was rejected on listening. No crowd clip entered the game.
- Unity Editor validation, including the new CrowdValidation checks, was compiled only. The previously observed batch licensing issue remains unresolved. No new APK or phone measurements.
