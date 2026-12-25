# Hagga equipment reference notes

Checked 2026-12-14. This is research for an internal prototype; no source photo or video was downloaded, edited, or included in the game.

## Rule observations

- The Kambala categories reference describes Hagga as rope-only equipment tied directly to the buffalo pair, with no wooden implements. It says the jockey holds the rope: https://thekambala.com/race-categories/
- The Indian Express explainer says Hagga uses a rope tying the pair together and distinguishes Hagga/Negilu jockeys running behind from the plank categories where the jockey is dragged: https://indianexpress.com/article/explained/explained-culture/bengaluru-kambala-races-karnataka-explained-9042992/
- South First's event report also describes the jockey holding the rope to which the pair is tied: https://thesouthfirst.com/featured/kambala-slushy-muddy-water-buffalo-race-makes-grand-debut-in-bengaluru/

These sources support the equipment choice only; they do not establish detailed rope routing, rope material/color, grip technique, or the exact stance for every event. Those details remain subject to a local Kambala reviewer.

## Prototype implementation

- The incorrect wooden crossbar was removed from Hagga gameplay assembly.
- A procedural three-strand tubular rope mesh joins the two buffalo head rig anchors; a second rope mesh links that join to the midpoint of the jockey's animated `Hand_L`/`Hand_R` anchors.
- Each rope mesh has 1,152 triangles; the pair prefab contains 2,304 rope triangles. Unity stores the meshes as local `.asset` files. Runtime clones the saved meshes per pair before animation updates so the shared source mesh is not modified.
- The rope material is local and generated with the Unity Standard physically based shader; no marketplace dependency, downloaded rope texture, or paid material is used.
- This geometry is a readable rope-only prototype interpretation, not an expert-approved historical or technical reproduction. The imported human remains a standing casual-clothes test model, so the pose and visual realism are not accepted as final.

## Generated files

- Pair resource prefab: `game/Assets/Resources/PrototypeHaggaPairCandidate.prefab`
- Generated tie/lead meshes: `game/Assets/Art/Equipment/HaggaPrototype/Hagga_PairTie.asset`, `Hagga_JockeyLead.asset`
- Generated material: `game/Assets/Resources/PrototypeMaterials/HaggaRope.mat`
- Preview: `hagga-pair-equipment-preview.png`; sampled content check and bounds: `preview-validation.txt`
- Unity build/import/geometry evidence: `build-and-validate.log`
- Full course composition using the new Resources pair: `race-course-hagga-preview.png`, `race-course-preview.log`

The Mint buffalo and human prefab provenance and CC0 claims are recorded in their separate asset registers. The generated equipment has no external-source license dependency.
