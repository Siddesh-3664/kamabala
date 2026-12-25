"""Measure sole displacement against authored stance travel in a study blend."""
import bpy
import json
import sys
from pathlib import Path

out = Path(sys.argv[sys.argv.index("--") + 1])
arm = bpy.data.objects["Bubalus_Rig_CANDIDATE_PROTO"]
body = bpy.data.objects["Domestic water buffalo | textured candidate"]
scene = bpy.context.scene
legs = ("front_L", "front_R", "hind_L", "hind_R")
profiles = {
    "Walk_Contact": (25, .66, .16, (0,.75,.5,.25)),
    "Trot_Cycle": (17, .56, .25, (0,.5,.5,0)),
    "Run_Gallop": (13, .42, .38, (.48,.59,0,.10)),
    "Sprint_Gallop": (10, .34, .46, (.47,.56,0,.085)),
}
if "v7" in sys.argv[sys.argv.index("--") + 2:]:
    profiles = {
        "Walk_Contact": (25, .66, .22, (0,.75,.5,.25)),
        "Trot_Cycle": (17, .56, .33, (0,.5,.5,0)),
        "Run_Gallop": (13, .42, .52, (.48,.59,0,.10)),
        "Sprint_Gallop": (10, .34, .60, (.47,.56,0,.085)),
    }
if "v9" in sys.argv[sys.argv.index("--") + 2:]:
    profiles = {
        "Walk_Contact": (25, .66, .16, (0,.75,.5,.25)),
        "Trot_Cycle": (17, .56, .25, (0,.5,.5,0)),
        "Run_Gallop": (13, .42, .72, (.48,.59,0,.10)),
        "Sprint_Gallop": (10, .34, .80, (.47,.56,0,.085)),
    }
sole = {leg: [] for leg in legs}
for v in body.data.vertices:
    p = v.co
    if p.z < .10 and abs(p.y) > .15:
        leg = ("front" if p.x > 0 else "hind") + ("_L" if p.y < 0 else "_R")
        sole[leg].append(v.index)
report = {}
tracks = arm.animation_data.nla_tracks
for name, (frames, duty, stride, offsets) in profiles.items():
    for track in tracks:
        track.mute = True
    arm.animation_data.action = next(t for t in tracks if t.name == name).strips[0].action
    samples = {leg: [] for leg in legs}
    for frame in range(1, frames):
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        evaluated = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh = evaluated.to_mesh()
        for leg in legs:
            points = [mesh.vertices[i].co for i in sole[leg]]
            samples[leg].append(tuple(sum(p[k] for p in points)/len(points) for k in range(3)))
        evaluated.to_mesh_clear()
    feet = {}
    for leg, offset in zip(legs, offsets):
        errors = []
        for i in range(frames-1):
            phase = (i/(frames-1)-offset) % 1
            next_phase = ((i+1)/(frames-1)-offset) % 1
            if phase < duty and next_phase < duty and next_phase > phase:
                a = samples[leg][i]
                b = samples[leg][(i+1) % (frames-1)]
                expected = -stride / duty / (frames-1)
                errors.append(abs((b[0]-a[0])-expected))
        feet[leg] = {"stanceIntervals": len(errors),
                     "meanLongitudinalErrorM": sum(errors)/len(errors) if errors else None,
                     "maxLongitudinalErrorM": max(errors) if errors else None}
    report[name] = {"nominalTravelPerCycleM": stride/duty, "feet": feet}
out.write_text(json.dumps({"method": "Mean of fixed sole vertices in armature-local mesh coordinates. "
    "Compares sampled stance displacement with the authored linear target. "
    "This excludes runtime root movement and is not a device test.", "profiles": report}, indent=2))
