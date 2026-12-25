# Green ground and coastal coconut palm candidates

Date: 2026-12-14. No paid downloads, plugins, APIs, AI credits, or subscriptions were used.

## Grass003

- Source: [ambientCG Grass 003](https://ambientcg.com/view?id=Grass003).
- The source page states that ambientCG assets use CC0 1.0 and may be used commercially without attribution.
- Download: `Grass003_1K-JPG.zip`, 10,727,999 bytes; SHA-256 `BC729E396334117C92F46A6A0B2BDB17AE21758F5CB61AD01B911F63EFE2D613`.
- Used maps: Color `6BEECBFE11D1C7E75784E5357D2DDD300024988E4028EB8A21838824CA80DA2B`, DirectX Normal `0143C6AB5EF2F798CC9EDFF56C217EDD6880FA8B100A42227DB1084C414DE492`, Roughness `43EC4AEB883C3F105C32221F393471352DC55791D89B8C0E693C81334B93C9BB`.
- Unity derives smoothness from roughness through Editor automation and uses the green candidate material for the surrounding field. Source archive and extracted proof copy remain in this folder.

## Coconut palm

- Source: [Innerscene Coconut Palm with Curved Trunk, 15 m](https://www.innerscene.com/tools/library/3d-parts/coconut-palm-with-curved-trunk-15-m-3ac10ffa).
- The publisher describes it as an original Innerscene model released to the public domain under CC0; commercial use, modifications and redistribution are allowed without credit. This is a real-scale *Cocos nucifera* coconut palm, not a buffalo asset.
- Download: 4,716,640 bytes; SHA-256 `0B580FBE641AD2A8512018C39D118FCA509D4FC0E37612961DEB9E6A7D58A521`.
- Blender 5.1.1 imported four mesh groups, eight material color maps and measured bounds 8.864 x 8.571 x 15.282m, totalling 82,904 triangles. Source review `.blend`, render and JSON are alongside this record.
- Blender generated an FBX with three mesh LODs: 82,904, 37,768, and 17,630 triangles per tree. Unity 6000.7.0f1 imported 16 meshes, eight materials and eight extracted albedo textures; reconstructed the eight Unity materials; validated four renderers per LOD and 15.28m height; and saved `Assets/Resources/Environment/CoconutPalmCandidate_LOD.prefab` with an LODGroup.
- The standalone Windows review loaded 20 palm instances and completed a full 15.260 second race without any runtime exception or shader error matches. The screenshot inspection showed full-size coconut palm trunks and crowns with the green field. An Android ARM64 IL2CPP review APK subsequently built with zero Unity errors and passed package/signature checks; no Android device is attached, so device rendering and performance remain unverified. This is an environment candidate review, not final regional art or mobile-performance approval.

## Reproduction and outputs

- Blender scripts: `tools/blender/review_free_coconut_palm.py`, `tools/blender/create_coconut_palm_lods.py`.
- LOD report: `coconut-palm-lod-report.json`.
- Unity Editor pipeline: `game/Assets/Editor/CoconutPalmPipeline.cs`.
- Unity import log: `unity-coconut-palm-import.log`.
- Windows build log: `unity-coconut-palm-windows-build.log`.
- Full validation record: `implementation-validation.md`.
