# Candidate review: JadeRealms Slate Water Buffalo

Status: **REJECTED for the production game** after local package and preview inspection. Archive retained as audit evidence only; it was not imported into Unity.

Source asset page: https://3dmodelhub.io/models/ancient_east_water_buffalo/
Source terms: https://3dmodelhub.io/license/
Review date: 2026-12-14.

The page states that assets are free to download without sign-in or payment and may be used in commercial games/animations, while raw standalone resale/repackaging is restricted. This project would use the model inside the game. The page discloses a CC0 mesh/UV foundation, Realtime Ranchers' Water Buffalo by Lyndon Daniels, and also lists a CC0 Coastal Wind Cliff scan foundation. CC0 requires no attribution; the page does not require a credit for in-game use. The site says third-party textures retain separate terms and directs users to the source notices in the archive, so texture provenance is still an open check.

The package identifies the model as `stylized_ancient_east_CC0_derivative`; its GAME GLB is static, with 76,142 triangles, 3 materials, embedded images, and no rig or animation. The package preview is visibly stylized and fails the project's realistic-anatomy art direction. No scripts from the archive were executed and no Unity import was made. Archive SHA256: `E708C531DAD3CDA8BD902A6628012012CE05C3386802A5FC7CF91BD9083206A9`; retained at `evidence/S03/S03-T09/SlateWaterBuffalo-package.zip` with extracted source notices alongside it. Commercial game use is permitted by the JadeRealms site terms; standalone resale/repackaging is restricted, and third-party texture provenance remains a separate concern. License permission does not override the visual rejection.

No paid service or tool was used. The archive is retained in the evidence folder for audit; it is rejected on visual grounds and is not eligible for Unity integration. No dependencies were installed.

## Additional candidate triage (2026-12-14)

| Candidate | Public evidence | Decision |
|---|---|---|
| [Grab3D Buffalo](https://grab3d.com/models/animals/buffalo/) | Publisher describes it as American buffalo/bison, static, ~800k triangles (light version ~400k), CC0. | Rejected: wrong species; excessive detail for current mobile target. Not downloaded. |
| [3DAssets.dev water buffalo](https://3dassets.dev/assets/farm-livestock-and-barnyard-water-buffalo-bc929bba) | Species-specific adult water buffalo; 1,514 triangles, faceted low-poly study, static; CC0. | Rejected for the production visual requirement. Not downloaded. |
| [Freecreat animated Asian water buffalo](https://www.freecreat.com/detail/24299.html) | Listing says animated and lists GLB/FBX/BLEND; download requires 17 Creat Coins/VIP, creator retains rights, commercial use depends on creator license. | Excluded: credit/VIP gate conflicts with INR 0 and asset rights are unverified. Not downloaded. |
| [Sketchfab water buffalo by noguyin](https://sketchfab.com/3d-models/water-buffalo-5a4c3796ea7e46ed8df88c60bddde1db) | Search result says downloadable and CC Attribution; exact page could not be opened for species, geometry, preview, or license text verification. | Unverified lead only; not downloaded or approved. |

The Mint Asian Water Buffalo (19,444 triangles, CC0) and Mint Domestic Water Buffalo (19,900 triangles, CC0) were already locally inspected and are still the best rights-verified options found, but neither passed the project's visual review for final Kambala race art. Their published specs identify both as static meshes with no rig or animation. Search-result labels such as “realistic” are not acceptance evidence; local visual/anatomy review remains required.

## Fresh buffalo lead verification (2026-12-14)

The [Sketchfab Water Buffalo by kenchoo](https://sketchfab.com/3d-models/water-buffalo-124c4dec50a144489158eda878017f8c) search result now exposes the model's author description (“my version of asian buffalo”), 30.2k triangles, 15.2k vertices, downloadable status, and “CC Attribution Creative Commons Attribution.” This is the most promising newly confirmed free lead and its license class permits commercial adaptation with attribution. The direct model page remains inaccessible in the current research view, and the unauthenticated public download API returned HTTP 403. Therefore exact license deed/version, visual model inspection, mesh/texture details, and downloadable source file remain unverified. It is a research lead only, not integrated or approved. If access becomes available, record attribution as “Water Buffalo by kenchoo via Sketchfab,” link the model and license, and describe modifications.

## Recheck (2026-12-14, later session)

Search indexing now exposes additional Sketchfab page facts: 970 downloads, the author name `kenchoo`, species description “My version of asian buffalo,” 30.2k triangles / 15.2k vertices, and a CC Attribution label. Direct `Invoke-WebRequest` of both the model page and public v3 download endpoint still returns HTTP 403 in this environment. No file or preview image was obtained. This confirms it remains worth retrying through an authorized browser download, but it does not satisfy the project requirement for exact downloadable file, deed/version, attribution record, and local visual inspection. No account, token, paid service, credit, or alternate animal was used.

This lead does not override the visual gate: the existing Mint model has a locally rendered review at `evidence/S03/S03-T00/asian-water-buffalo-review.png`; the render appears crude and fails the user's stated realism bar even though its publisher markets it as realistic. No more credits, paid services, or downloads were used for this fresh review.

## Additional indexed lead and regional target correction (2026-12-14)

Search indexing exposed the [Sketchfab River Buffalo by Nyilonelycompany](https://sketchfab.com/3d-models/river-buffalo-f312bcedd06943ecbe1078fe7ced7625) with 64k triangles and 21 listed animations. The listing redirects acquisition to Fab and marks the asset NoAI; a paid purchase route is incompatible with the INR 0 requirement, so it is excluded without purchase/download. A separate Fab “Asian Wild Water Buffalo” listing is also a paid wild subspecies and is not the domestic South Kanara target. Search results for an “Asian Buffalo Male” primarily refer to visibly low-poly packs and are rejected for production quality. The research keeps the kenchoo Sketchfab lead as unverified because direct source/license/file access still fails; no candidate in this update was downloaded or integrated.

Project target correction: Kambala Legends is targeting domestic South Kanara/Kanara buffalo, *Bubalus bubalis*, not a wild Assam/Kaziranga buffalo. Published morphology and measured proportions are recorded in `evidence/S03/S03-T07/south-kanara-v03-review.md`. The v03/v04 custom outputs are proportion studies and explicitly fail the realism gate. No newly audited public listing clears both the exact regional animal and realistic visual-quality bars with a verified zero-cost commercial license.

## Follow-up source sweep (2026-12-15)

| Lead | Evidence found | Decision |
|---|---|---|
| [Sketchfab River Buffalo by Nyilonelycompany](https://sketchfab.com/3d-models/river-buffalo-3c4895de69c44cbd9169bc0ad05e1400) | Search-indexed page identifies domesticated Asian river buffalo, 64.4k tris and 21 animations, but explicitly directs users to a Fab purchase and marks it NoAI. | Excluded: paid route conflicts with INR 0; do not purchase or download. |
| [Blendkit African Buffalo](https://www.blendkit.com/get-blendkit/25624c75-b4e0-425d-8f9f-e763295df7fb/) | Free listing is explicitly African buffalo. | Rejected: wrong species. |
| [Paprika3D free animal/farm/animated catalogs](https://paprika3d.com/docs/models/animals) | Listed free catalog pages contain no buffalo result on text search; service also suggests installing an MCP via npx. | No candidate found; no MCP/package installed. |
| [Open3DModel Asian Buffalo](https://free3d.com/3d-model/asian-buffalo-6002.html) | Search listing identifies an Asian buffalo model priced at $20. | Excluded: paid. |
| [Wikimedia Commons “Wasserbüffel und Knabe” STL](https://commons.wikimedia.org/wiki/File:Wasserb%C3%BCffel_und_Knabe_-_3D_model_by_noe-3d.at_-_Sketchfab.stl) | CC0 STL of a sculptural buffalo-with-boy subject; sculpture, no usable texture/rig, not an animal scan. | Rejected as a production animal mesh. |
| [Wikimedia Commons 1909 Kambla Buffalo race](https://commons.wikimedia.org/wiki/File:Kambla_Buffalo_race.jpg) | Historic image tagged PD-US expired; Commons page states non-US files must also be public domain in source country, but current record only surfaced the US tag. | Rights not sufficiently confirmed; not downloaded or used. |

The two Kambala photos that did clear an explicit license check are reference-only: Samrudh Kottary's Mangaluru 2023 image (CC BY-SA 4.0) and Rayabhari's Vandar/Udupi 2010 image (CC BY-SA 3.0/GFDL). They are archived with unmodified originals, hashes and attribution under `evidence/S03/S03-T01/references/`. No new realistic, zero-cost, downloadable South Kanara buffalo model cleared this sweep.

The `kenchoo` Sketchfab page was also attempted in the existing Chrome session on 2026-12-15; it returned a CloudFront HTTP 403 “request blocked” page. The temporary tab was closed, restoring the user's prior browser tab. No sign-in, token, bypass, download or account action was attempted. This confirms the same access blocker across search/web fetch and the local browser; the lead still cannot pass the required exact-file and visual review.

## Follow-up zero-budget candidate sweep (2026-12-15)

The [Polyfork Water buffalo](https://polyfork.dev/asset/water-buffalo-base) is a new freely downloadable lead with commercial use allowed and an attribution-free game-use claim; the source also describes the shared mesh under CC BY 4.0. The listing explicitly identifies it as low-poly, 2,862 triangles, with simple part pivots/animations. It is excluded from production because the project forbids low-poly animal visuals; it was not downloaded or integrated. The [Mint Asian Water Buffalo](https://mint.gg/free-3d-models/asian-water-buffalo) result is the same 19,444-triangle static CC0 file already inspected locally at `evidence/S03/S03-T00/candidate-inspection.md`, not a newly available model. Other high-detail Asian-buffalo image-search results point to commercial marketplace listings; no paid route or credit service was used. No new candidate meets the visual gate and zero-budget constraint, so custom regional modeling remains necessary.
