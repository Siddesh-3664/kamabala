# Improvement plan

Work one milestone at a time. Compare the running Unity scene with reference photographs and keep before/after evidence. A compile or Blender render alone is not visual acceptance.

| Order | Milestone | Acceptance checks | Suggested model |
| --- | --- | --- | --- |
| 1 | Jockey body, shorts, posture and grip | Inspect rear and side views through a full stride; check clothing deformation, planted feet and rope contact. | GPT-6.3 Astra for rigging; Sol for bounded fixes |
| 2 | Buffalo anatomy, gait, pair and equipment | Compare multiple reference angles; inspect full-speed and slow-motion strides, foot sliding and clipping. | Astra |
| 3 | Water, spray and track | Inspect hoof contact, wake, reflection and spray in day and night scenes. | Astra for shaders; Sol for targeted fixes |
| 4 | Environment, lighting, crowd and cameras | Compare course layout and event atmosphere against references; inspect both camera angles. | Astra; Terra for visual inspection where available |
| 5 | Rhythm cue, hoof and race audio | Listen in the actual game, check timing and volume; use original or appropriately licensed audio. | Astra for design; Sol for integration |
| 6 | Android optimization and release validation | Build and play on a real mid-range phone; measure frame time, temperature, memory and visual quality. | Astra for profiling; Sol for routine checks |

## Token-saving workflow

Read this file, VISUAL_AUDIO_IMPROVEMENTS.md and only the source files relevant to the current milestone. Use Sol for straightforward edits and repeatable checks when available; use Astra for complex animation, shaders and cross-system debugging. Use Terra for GUI or image review if available. Model availability and limits depend on the user's picker; do not claim a model switch unless actually performed. Save concise findings in PROGRESS.md after each verified milestone. Preserve prior assets and record whether a result was tested in Blender, Unity Editor, Windows player or Android.

## Current checkpoint

The 25 December review in PROGRESS.md supersedes earlier Windows test status. Reimport the revised meshes and shader in Unity, then repeat the four-event sweep and compare the new captures with evidence/S07/Events17. Check the runner's hand and both feet from the side and the banner spray from rear and side.

Phases 1–4 now have a Hagga implementation in source. Use the latest paired-drive and staging entry in PROGRESS.md before running the older league checklist. The model, discipline, UI, licensing and hardware gates are still open.

The league, team studio, camera sequences and redesigned interface are newer than the successful Windows build below. Use the 24 December league checklist in PROGRESS.md for the next review.

The combined Windows review build succeeded. Milestones 1 through 5 have partial implementation and await gameplay, visual and listening review. Milestone 6 requires Android hardware. See PROGRESS.md for outstanding work and package status.
