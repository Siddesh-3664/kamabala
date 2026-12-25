# Prototype import candidate only

This folder contains the FBX and maps derived from the CC0 Domestic Water Buffalo published by Mint at https://mint.gg/free-3d-models/domestic-water-buffalo. The publisher states the model and embedded textures are CC0 1.0, allowing commercial use and modification without attribution. The exact downloaded GLB, SHA-256 and license record are retained under `evidence/S03/S03-T00/`.

This Unity copy is an internal prototype/import test. Its Blender bone-heat weights are automatic and not artist-cleaned; the animation has not passed hoof-contact, realism or Kambala suitability review. Do not treat it as final production art.

Re-export from the preserved v15 Blender proof with `tools/blender/export_domestic_buffalo_unity_candidate.py`. Unity import, material packing and prefab creation are automated by `Assets/Editor/BuffaloCandidatePipeline.cs`.
