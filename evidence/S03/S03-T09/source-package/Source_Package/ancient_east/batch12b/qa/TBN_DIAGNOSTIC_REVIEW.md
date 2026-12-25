# Source / GLB tangent-frame review

This is an evidence-only revision of the frozen 1.0.0 water buffalo candidate. No asset source, GLB, texture, procedural input or reviewed image was modified. All 25 such payloads were compared byte-for-byte by SHA-256 against the retained pre-TBN ZIP. The read-only audits opened the sources with Blender automatic execution disabled and checked both input hashes again after calculation.

## Complete numerical frame parity

Every oriented triangle is matched by exact binary32 positions and cyclic corner order. Native MikkTSpace tangents are calculated only in memory, transformed by (x,z,-y), and compared to actual GLB accessors. B is reconstructed as cross(N,T) times W. No corner, component or zero tangent is excluded. Matching is exact; frame-vector comparisons use the stated floating-point tolerances rather than claiming bitwise equality.

| Tier | Triangles | Corners | Max T error | Max B error | Max N error | Minimum direction cosine | W mismatches |
|---|---:|---:|---:|---:|---:|---:|---:|
| GAME | 76,142 | 228,426 | 5.00679016e-05 | 9.02228973e-05 | 6.42240047e-05 | 0.999999995146 | 0 |
| HERO | 166,924 | 500,772 | 5.01275063e-05 | 0.000105528856 | 6.56247139e-05 | 0.999999993802 | 0 |

T/B/N component tolerances are 0.0003 / 0.0004 / 0.0002. Direction cosine must exceed 0.99999; unit-length and pairwise-orthogonality errors must stay below 0.0002. Direction cosines normalize the measured vectors; raw dot products are also recorded and are not misinterpreted as angles when the stored vectors have small length errors. Both tiers have zero unmatched triangles, zero nonfinite frame values, zero source/export zero tangents and zero handedness mismatches.

## Actual input digests

- GAME source: `6e424b6b2c690ae04d717de1f06f3ddb8b5486f901131e23d4c5d178de21d95d`
- GAME GLB: `f5946b79d4e2fbcf291e7dc55362c08941427b29bda15920ed4ebb6776c22504`
- HERO source: `a21620c236917db8bb6b6ab93c2852b2b8e70903e3de4164514a21b7a162769e`
- HERO GLB: `157a7e4214e24a7426d638d2084db8da697c2335453ea1a56cde7c5e31456bf7`

## Face-derivative diagnostics

The normal PNG uses a +Y-up tangent frame. The exporter preserves that frame while storing V as 1-v for the image origin; its +Y bitangent corresponds to negative dP/d(raw GLB V). A per-face Jacobian derivative is not itself the angle-averaged MikkTSpace vertex frame. With a sheared surface parameterization, projected face U and V can nearly align; a small change to the averaged tangent can put one face V derivative across its perpendicular half-plane. No sign was changed to force a diagnostic match.

- GAME: 8 diagnostic corners, 8 distinct exported vertices. The native source has the same 8 corners; source/GLB diagnostic-set differences = 0.
  UV 2x2 condition numbers: 2.841–84.021; 3x2 surface-parameterization condition numbers: 8.833–63.906; absolute projected U/V direction dots: 0.984783–0.999514.
  Angle-weighted incident projected-U diagnostic agrees with exported T to cosine ≥ 0.999903068. Seven bilinear samples of the actual embedded normal map per affected face give maximum tangent XY magnitude 0.028329. This sampled value describes the measured locations, not every texel of the asset.
- HERO: 16 diagnostic corners, 11 distinct exported vertices. The native source has the same 16 corners; source/GLB diagnostic-set differences = 0.
  UV 2x2 condition numbers: 2.881–2361.770; 3x2 surface-parameterization condition numbers: 4.440–194.452; absolute projected U/V direction dots: 0.898916–0.999944.
  Angle-weighted incident projected-U diagnostic agrees with exported T to cosine ≥ 0.999999929. Seven bilinear samples of the actual embedded normal map per affected face give maximum tangent XY magnitude 0.030001. This sampled value describes the measured locations, not every texel of the asset.

GAME diagnostic locations are paired lower-muzzle points, forehead/ear-root regions, and two rear-sole points. HERO includes lower muzzle, one lower chest/foreleg junction, one forehead-side point, and a rear-sole rim. Each JSON row includes exact coordinates, triangle UVs, incident faces, angle weights, UV/surface condition numbers, face and corner normal agreement, sampled normals, and projections into existing review images with image hashes. The weighted-neighbor calculation is a supporting diagnostic; the native Mikk frame is the authoritative parity reference.

Existing GAME and HERO head images and the GAME underside image were inspected at the corresponding visible regions. No corresponding export-only seam or flipped shading was observed. The source/fresh-GLB paired renders remain unchanged and their existing pixel comparison still passes. Projected coordinates do not establish visibility through occlusion; unseen points are supported by complete numerical frame parity, not claimed as individually proven by a screenshot. No extra render or design revision was made.

## Gate and preservation decision

Full source/export TBN parity passes in both tiers. The 8 / 16 per-face derivative disagreements are retained as explicit diagnostics, with zero source/export disagreement-set differences; they are not hidden, repaired, or treated as exported handedness failures. Existing nonmanifold, degenerate-UV, invalid-normal, opposing-corner-normal and self-intersection gates remain unchanged.

The previous candidate archive is retained outside the distributable as `draft_archive/Expansion_Ancient_Batch12B_1_pre_TBN_588d125e.zip` with SHA-256 `588d125e48f86e5eff90ccb582f4a584082f4f85ba2422cd7c8456aefa090ad2`. `final_tbn_addendum.json` records the unchanged payload digests.
