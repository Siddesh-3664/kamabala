# Decisions

## 25 December 2026 — Practice events and Windows evidence

Expose the extra implements in Quick Race and isolate timed records by discipline. Use solo target practice with separate hit and attempt counts for Kane Halage. Its simulated plume, lateral tolerance and benchmark are provisional. Do not assign trophies for splash height alone. See AUTHENTICITY.md. Use a separate copy of the Mono development player to inspect current scripts without modifying the earlier executable. Blender validation and player screenshots cover different asset versions.

## 24 December 2026 - Paired drive and Hagga staging

Use a common yoke and independently fatigue each side. Surface variation is fixed by distance, independent of rendering frequency and opponent position. The two pulls are gameplay approximations. Scoring uses interpolated beam times, never the replay image. The late lane can finish independently after the player's clock stops.

The [Ikala pilot report](https://www.newindianexpress.com/states/karnataka/2024/Jan/31/karnatakas-traditional-sport-kambala-gets-starting-barrier-on-lines-of-horse-racing) informed the lifting gate and signal sequence. Gate proportions, three-second preparation and the SET input window are game design choices. Confirm the actual event protocol with organisers before treating it as canonical.

## 24 December 2026 - Offline league and race presentation

The fictional league is separate from the existing cup. Four teams meet twice over six heats. Wins earn three points and draws one. Teams tied for first share the title and the player advances one tier if eligible. The two other teams use the same rival pacing code. Appearance follows the roster ID. Replay reads the recorded movement and awards no points. The opening and automatic finish replay can be skipped.
D001: Android-first offline modular Unity URP, subject to compatibility verification.
D002: realistic 3D, not cartoon/vector.
D003: zero additional spend until M1.
D004: exact CPU, SSD and software versions unknown.
D005: no backend or multiplayer V1.
D006: Pin Unity 6.7 LTS 6000.7.0f1 (ea2b73bb28cf), with URP 17.7.0, Test Framework 1.9.0, and release-matched Android Build Support on G:. Use Android API 36 and Windows x64 Mono for the S00 smoke build and Unity batch mode for automation. Reuse existing Git, Git LFS, Blender, Python, and VS Code. See the [S00 toolchain plan](../evidence/S00/S00-T02/toolchain.md).
D007: Additional development budget is strictly INR 0. Existing Codex access and installed open/free tools are allowed within their limits. Paid assets, paid AI, plugins, APIs, subscriptions, credits, marketplace purchases, and publishing fees are excluded.
D008: Candidate water buffalo assets must identify Asian water buffalo anatomy and have a saved commercial-use license. PolyFork's water buffalo and Mint's Asian Water Buffalo are research leads only until the exact downloadable file and license text are archived and checked. African buffalo, American bison, generic cattle, stylized, low-poly, or unknown-license assets are rejected.
D009: S03 starts with a Blender Python quadruped proof of concept. It is an internal labelled prototype and cannot be treated as production art until anatomy, materials, animation, provenance, and Unity/device validation pass.
# D010 — Prototype renderer uses serialized built-in Standard materials
- The empty Unity scaffold had no URP package or configured pipeline; URP package resolution timed out.
- For the placeholder race slice only, serialize Standard materials under `Assets/Resources/PrototypeMaterials` so standalone builds do not depend on runtime `Shader.Find` for unreferenced shaders.
- Production renderer selection remains subject to Android profiling and realism acceptance; this decision does not approve placeholder visuals for release.
D011: Keep the v15 no-IK Blender buffalo rig as an internal baseline. IK on the current single-shell candidate produced visible deformation even after neutral ankle targets matched lower-bone endpoints; v14 weight masks added seams. Do not export those IK experiments. Rigging must resume after artist-reviewed weights/topology or a better-structured production mesh is available. Evidence: `evidence/S03/S03-T00/domestic-rig-ik-experiment-review.md`.
D012: Prototype race cadence uses a dependency-free deterministic timing judge: 0.72s beat, 0.11s perfect window, 0.22s good window. Timing affects a capped decaying pace bonus and limited stamina; constants and input feedback are prototype tuning assumptions pending playtesting. The implementation adds no package or paid dependency.
D013: Race phase and elapsed time live in a Unity-independent deterministic `RaceStateMachine`; input/rendering stay in `PrototypeRace`. The first mobile pause implementation freezes the race clock/countdown and pair animation on pause. This supports phase testing but does not yet replace the prototype with the complete fixed-step Domain/Application architecture.
D014: The first playable category is Hagga. Its prototype must use rope equipment, with the jockey running behind the buffalo pair and holding the rope; do not use a wooden yoke or Halage plank/block in this category. The current rope routing is a visual approximation from published descriptions and requires local expert review. Source review and provenance limits: `evidence/S04/S04-T02/equipment-reference.md`.
D015: Preserve the earlier Hagga pair prefab as fallback, but prefer the separate jockey-run-loop pair candidate in the playable prototype because the old upright pose did not convey Hagga running posture. This is reversible provisional integration, not art approval. The run loop has clasped hands, casual clothing, custom nearest-bone weights, and unreviewed hoof contact; Unity batchmode has a Null graphics device, so the pair preview was skipped. Do not mark animation or realistic-art acceptance complete until rendered pair and movement/contact review pass. Evidence: `evidence/S04/S04-T03/`.
D016: Reject JadeRealms Slate Water Buffalo for realistic production art because the package labels it stylized and its preview fails visual review; retain only as audit evidence. Treat Sketchfab kenchoo as an unverified research lead because direct access was blocked and exact asset/license could not be checked. Do not approve a model without direct file, license, species, and visual review. Reference photo by Anutosh Deb is CC0 and reference-only, not a shipped texture.
D017: Do not integrate asset listings based solely on search-result style labels. Reject wrong-species and low-poly models for realistic Kambala production art; exclude assets behind credit/VIP unlocks under the INR 0 constraint, and block unknown commercial rights. Current Mint CC0 buffalo meshes remain prototype candidates only after local visual review.
D018: Use Polyfork Water buffalo only for an isolated internal animation pipeline proof: its CC BY page allows commercial game use, but the asset is flat-shaded low-poly and cannot satisfy production art. Do not import it into the playable Unity build. Keep an attribution record for mesh redistribution; never use its .mjs generator as a redistributed source.
D019: Treat the imported foot-weight lower-envelope measurement as a coarse diagnostic only. Ground-near samples do not prove physical hoof contact; production gait needs authored contact markers, stance/no-skating review and validation on the custom Bubalus mesh.
D020: Persist single-player race starts, finishes, wins and best/last times locally with versioned PlayerPrefs JSON. This is offline-only prototype progression; no account/backend. Keep save migration coverage before release.
D021: Use the Poly Haven Grass Ground CC0 PBR maps only for the playable prototype's surrounding field: preserve source provenance, import albedo/normal/roughness, derive alpha smoothness in Unity Editor automation, and leave the muddy racecourse material independent. This fills grey bare-ground surroundings without approving the schematic palms, buffaloes, or scene as realistic production art. Source: https://polyhaven.com/a/grass_ground.
D022: Use a configurable 48° FOV and serialized gameplay camera offsets as the current prototype composition baseline, and distribute palm stations along the complete 150 m course. Windows review shows the player pair more legible, but the opposing pair and distant course remain small/sparse; continue review after realistic buffalo, crowd, barriers, and track-water work. This is not final camera or art approval. Evidence: `evidence/S06/S06-T04-camera-review/implementation-validation.md`.
D023: Keep the new voxel-fused Bubalus sculpt base as an isolated internal modeling iteration. It reduces obvious intersecting primitive seams, but its current render still looks synthetic and has no validated rig/animation; do not substitute it into the playable build or mark the realism milestone. Continue only with reference-backed refinement and local visual review. Evidence: `evidence/S03/S03-T07/sculptbase-v02-review.md`.
D024: Use the domestic South Kanara/Kanara buffalo as the regional species/breed target for Kambala Legends. The existing wild-range Assam reference is not the production morphotype. Published sample means are modeling constraints, not universal breed standards; photographic, movement, and local expert review remain required. Source record: `evidence/S03/S03-T07/south-kanara-v03-review.md`.
D025: Keep the v03 and v04 South Kanara Blender outputs as isolated proportion studies. v04 corrects framing and horn prominence relative to v03, but the render remains visibly toy-like/synthetic, with disconnected rounded masses and stylized facial details; neither version may enter Unity or pass art approval. Continue only after obtaining more useful licensed regional full-body reference or a human sculpting pass; retain custom Blender automation for reproducibility.
D026: No additional software installation is required by the current dependency audit. Reuse the installed Unity 6000.7.0f1, Blender 5.1.1, and configured Android toolchain; any future missing-tool installation must be free, necessary, version-pinned, and placed on G:. Current manifest has only built-in Unity modules and free IDE integrations. Audit: `docs/ZERO_BUDGET_DEPENDENCY_AUDIT.md`.
D027: Add the Samrudh Kottary Mangaluru 2023 and Rayabhari Vandar/Udupi 2010 Kambala photographs as licensed, private-project reference assets only (CC BY-SA 4.0; CC BY-SA 3.0/GFDL respectively). They may guide race posture, event equipment and wet-track context, but are not breed-specific anatomy references and must not be used as game textures. Preserve attribution and hash records; any adaptation must satisfy share-alike. See `evidence/S03/S03-T01/references/`.
D028: Keep v05 as an isolated South Kanara continuous-surface study. Its torso loft reduces sphere intersections, but three-view review still finds stylized anatomy and stiff legs; high mesh density is not production optimized. Do not rig, integrate, or promote it until the neutral model passes visual review. Evidence: `evidence/S03/S03-T07/south-kanara-v05-review.md`.
D029: For the existing Built-in Render Pipeline prototype course, use zero-cost mobile-targeted wet-mud and water PBR shaders with generated maps, world-space puddle variation, slow normal ripples, and pooled contact VFX. This is a low-cost surface approximation, not a fluid simulation or production art approval. Windows and Android ARM64 builds now succeed with zero errors; device performance and final visual quality remain open. Evidence: `evidence/S06/S06-T05/`.
D030: Drive prototype hoof-splash and ripple VFX from named animation events authored at the same gait phases as the Blender buffalo locomotion bank. Import validation checks all 31 events and the runtime receiver matches four named hoof bones; each buffalo gets a capped 80-droplet system and four pooled annulus rings. These authored cycle timings schedule VFX only; they do not validate biological foot contact or prevent skating. Visual and Android device acceptance remain open. Evidence: `evidence/S06/S06-T05/`.
D031: Keep the isolated dark-hide material study out of Unity. Albedo-only adjustments remained pale; the combined nonmetal, roughness and grain study produced a darker hide but still has artificial sheen and poorly separated feet. Preserve the original v15 rig/material until regional masks, texture export and visual review pass. Evidence: `evidence/S03/S03-T13/dark-coat-material-review.md`.
D032: Retain the S03-T14 regional PBR maps as a review candidate only. The 1K color, roughness and tangent-normal maps render on the source UVs, but anatomy, feet, sheen and motion still fail production review. No Unity promotion until those issues and imported UV/normal conventions are resolved. Evidence: `evidence/S03/S03-T14/regional-pbr-review.md`.
D033: Reject the S03-T15 hoof study for production. Its closed geometry still looks pointed and spread in the front view, with abrupt transitions to the pastern. Preserve the playable asset until anatomy and motion pass review. Evidence: `evidence/S03/S03-T15/hoof-study-review.md`.
D034: Use a separate versioned local career save for the three prototype Hagga events. Wins unlock the next event; event times and attempts do not replace existing race records. Treat the names and rival speeds as design assumptions pending local review. Evidence: `evidence/S05/career-validation-unity.log`.
D035: Keep the Slate Water Buffalo out of production. Its license permits commercial game use with restrictions on raw redistribution, but the rendered hide, horns and hooves still look synthetic and it has no rig. Evidence: `evidence/S03/S03-T09/slate-water-buffalo-review.md`.
D036: Use original synthesized sounds for the current prototype only. Hoof impacts follow the authored animation events and the course ambience loops with a saved volume setting. Listening and device interruption review remain open. Evidence: `evidence/S09/S09-T01/audio-review.md`.
D037: Grade the first surge press during the countdown. A press in the final 0.4 seconds gives a starting speed of 3 m/s. An early press starts at rest and no press starts at 1 m/s. These values are prototype tuning assumptions.
D038: Use a continuous earth ridge to separate the lanes and a rope between posts to mark the finish. The course edges, field grasses and distant ridges are procedural geometry. Visual review remains open for the full environment. Evidence is in evidence/S06/course-landscape-review.png.
D039: Use independent touch positions for race controls and offer three saved rendering budgets. The 30 and 60 FPS values are target frame rates. Device profiling remains necessary.
D040: Bake a normalized static spectator from the existing licensed neutral human candidate. Reuse its shared mesh for field placement. Clothing, repeated poses and crowd animation remain provisional.
D041: Use Noto Sans Kannada under the OFL for rendered Kannada UI labels. Preserve the font license and source. Dynamic messages still require localization.
D042: Collect opt-in local gameplay frame intervals with a 15-minute limit. Record Unity allocated memory at capture end and label the report with the selected quality setting. Device performance targets remain unverified until measured.
D043: Rival pacing uses bounded acceleration, a cruise phase, a finishing effort and stamina depletion. Difficulty increases the target cruise pace. The opponent follows its own course progress without adjusting to the player.
D044: Reject the CC0 water buffalo sculpture by noe-3d.at for production. Its preview shows stylized anatomy and a mounted boy. The source and review are retained under evidence/S03/S03-T16.
D045: Remove primitive animal and jockey fallbacks. Require an imported Hagga pair prefab and report a missing asset if neither candidate prefab exists. This does not approve the provisional art.
D046: Keep automated Windows playtest inputs and screenshot capture behind development build compilation. Skip persistence during the test. Use a visible graphics surface for screenshots and record a short frame-time sample.
D047: Store separate time-trial bests and five local achievement milestones in a versioned save. Existing finish, win, training and champion records can seed their corresponding milestones.
D048: Advance race simulation at 60 fixed steps per second and cap frame catch-up at 0.25 seconds. Validation compares 30, 60 and 120 Hz render schedules. Countdown and camera remain frame-driven.
D049: Extend the Kannada label set to help, training and achievement screens. Dynamic text and native-speaker review remain open.

D050: Use the CC0 MakeHuman base for a separately generated anatomical jockey and preserve earlier candidates. The fitted outfit and hand grip remain subject to local visual review. Evidence: evidence/S04/S04-T04-makehuman-jockey/.

D051: Keep the analytic gait candidate and its Unity validation separate from earlier buffalo assets. A longer stride study increased reach clamping and hindquarter distortion, so retain the shorter stride pending improved deformation and contact testing. The gameplay review uses the analytic pair and a post-animation two-link jockey grip solver. Evidence: evidence/S03/analytic-gait-export/ and evidence/S03/analytic-gait-study-v5/.

D052: Sample Blender actions directly when creating transitions. Reloaded NLA tracks had zero evaluated influence during the audit. Verify imported contact events against the authored phase schedule and clip duration. Evidence: evidence/S03/analytic-gait-export-v2/.
D053: Phase-lock the anatomical jockey to the leading buffalo and solve hand positions before refreshing the rope. The sampled grip and phase checks pass. Full-cycle physical contact remains open.
D054: Produce a non-development local candidate with the Kambala Legends package identity and ARM64 Android support. Local signing is for sideload review. No store publication is authorized or attempted.

D055: Match analytic gait playback to travel speed and apply estimated stance hoof anchoring. The world-space stance proxy improved in the Windows playtest, while peak motion and blended contact remain open. Evidence: evidence/S07/windows-playtest-20261216-021206/.

D056: Retain the existing buffalo source. The Mint Asian Water Buffalo download matches the registered source SHA-256. Reject the separate rig-transfer experiment because of hind-leg deformation. Evidence: evidence/S03/mint-asian-rig-transfer/.

D057: Use periodic world-space mud sampling and an original procedural sky. Keep the course and animal visuals under review until realistic art acceptance is met.

D058. Use a single active camera with four selectable views, dedicated start and finish shots, and bounded in-memory root motion replay. Reuse existing animation and splash systems on playback. Keep replay isolated from the simulation and score persistence.

D059. Derive the jockey staging leg rotations from the skinned mesh bind poses and anchor the analytic rig at the mud height. Validate the idle pose on both lanes from baked mesh vertices. Recalibrate offsets whenever the imported rig changes.
D060. Use a shared curved splash mesh and speed-sensitive particles for the provisional mud response. Reject automated playtests with runtime exceptions even when the race flow reports success.

D061. Drive jockey lower-body stride phase from distance travelled with a separate standing pose, planted ankle target and toe recovery. Keep the lead-buffalo phase for the upper-body animation. Restore base torso rotations before adding procedural lean to prevent cumulative pitch. Test planted intervals and head height together and check the actual player from two viewpoints.

D062. Use the published South Kanara sample as a scale reference. Preserve the 1.716 m jockey and uniformly enlarge the mounted animal by 23 percent. Keep the existing source mesh unchanged. Check measured shoulder height and foot placement after each import.
D063. Predict mid-stance travel before anchoring the hoof and interpolate displayed positions with the remaining simulation time. Retain full-race telemetry because steady travel alone misses changing-speed outliers.
D064. Suppress duplicate palm geometry outside the three managed LODs. Keep the imported original intact and reuse registered texture maps in the hide shader.

D065. Bake small head and torso gestures on the registered neutral person. Store the vertex offsets in the second UV channel. Use a shared clothing shader with per-person tints. Reject the arm-raise attempt because of skin distortion. Use distance-based mesh simplification and omit distant crowd shadows.
D066. Split the procedural banana groves into ten cullable meshes. Keep the field under visual review pending fuller vegetation and cultural review.

D067. Reposition the imported buffalo joints from measured limb cross sections and solve opposing front and rear bend directions. Preserve the v9 source and Unity backup under evidence/S03/silhouette-v10/previous. Use the resculpted v10 as the gameplay review candidate. Compare both surface strain and full-race hoof motion because improving one can worsen the other.

D068. Separate diagnostic screenshots and stance telemetry from the second timed race. Both use the same automatic inputs, starting stamina and camera changes. Capture frame metadata without dropping outliers. Keep manual player performance captures unchanged in duration.
D069. Add deterministic lateral pull as a function of course distance and speed for racing. Keep the dedicated balance drill separate. Steering changes lateral position and progressively affects speed as the marker leaves the center. Limit successful rhythm rewards to one per beat across input modes.

D070. Use a longer, narrower chase lens to reduce near-runner perspective enlargement without rescaling either licensed source mesh. Reduce the angular fan splash footprint and opacity while retaining pooled droplets and ripples. Accept these as visual improvements only after reviewing rendered day and night Windows captures; anatomy, contact and VFX realism remain open.

D071. Extend the development playtest to exercise a night time trial with the touch layout, hidden rival, two completed solo finishes and zero wins. A solo finish is not a win in the result state or log. Keep the interrupted G: drive run as failed evidence and use the clean rerun for verification. No third-party asset or code was added.

D072. Use the user-supplied Kambala videos only as reference until rights are verified. Preserve the earlier buffalo material/shader under evidence before trying a darker charcoal tint; keep the tint after inspecting day and night player captures. This does not approve the mesh or gait. Keep a real jockey's name and recognizable likeness out of the selectable roster without written rights; use original character IDs and provisional names. The reference-led plan is in docs/REFERENCE_MATCH_GOAL_PROMPT.md.

D073. Keep the existing 8 m prototype course footprint and pair paths while adding a continuous raised earthen center strip and wetter channel shading. The dimensions are a visual study, not a verified Hagga venue measurement. Keep the first invalid-mesh player capture as failed evidence; a successful compile did not detect its NaN vertices. Accept the corrected geometry for continued development after day/night rendered playtests, but retain water, anatomy, gait and cultural acceptance gates.
## S07 visual pass, 19 December 2026

Use the existing race and reference observations in evidence/S07/user-video-reference-20261219.md. Preserve the animal-specific tints beneath a shared wet charcoal response. Approximate the sky in the silty water using the scene fog colour and viewing angle. Replace the angular splash sheet with overlapping gravity-driven particles created by existing hoof events. Keep the mesh droplets and surface rings. Use a separate local random sequence for the wake. Only nearby spectator groups draw a second row, using the distant meshes without additional shadows. The lead grip and runner lean are visual rig changes. Leave timing, scoring, records and controls alone.

The approval gate remains open. Review night visibility, contact and arm reach through full strides, spray overdraw and crowd transitions on device. This pass makes no claim of a verified gait, local equipment approval or a 19/20 visual score.
## 19 December 2026 · S07 lane timing, lamps and paired fittings

- Score only an actual player crossing. Interpolate each lane at fixed steps and compare rounded milliseconds. If the player crosses first there is no invented rival time. A tie counts as a finish, requires replay for cup points and grants no win. This is provisional. Retain the old records because the schema cannot identify incorrect historic times.
- Use the two existing lamp rows, one nearest station projection per fragment and a shared lens mesh. No reflection camera. Reflections are approximate, with no dynamic occlusion.
- Keep the paired Blender study separate from the production Resources prefab. The rig, current Unity horns and runtime lead differ from the fitted rest pose. Verify anchors, replace the existing lower tie, review each stride and test the vertex tint shader before promotion. Colour, scale and equipment are provisional. Photos are observational references only.

## 19 December 2026 - S07 skinned pair and runner

Keep existing controllers, clips and hoof events. Swap skins only after matching names and bind transforms. The mobile version uses one shared buffalo mesh, four joint-driven contractions and roster tints. The second animal sculpt and tied cloth folds remain Blender-only. Use a separate head frame per halter, shared yoke, braided muzzle tie and one-handed lead. Check equipment and stance locally. Approximate surface displacement and churn using two lane vectors without changing traction.

## 19 December 2026 - S07 rail enclosure study

Use the same authored pavilion mesh on both banks and a distance-based gesture near either passing pair. Keep the centre bank open. New geometry is registered in licenses/ASSET_REGISTER.csv. The preview uses separate lighting and spray to assess composition. Synthetic claps sounded like crackling and remain outside Assets. See evidence/S07/venue12/README.md. Keep the Unity and phone gates open.

## S07 officials and captions - 19 December 2026

Use the reported three-start and two-finish layout as a venue example. Lamp colours and attire are provisional. Preserve the 150 m practice course. Separate captions from menu language. Keep the Tulu draft marked and leave audio silent until suitable speech takes are available. [Evidence, gaps and commands](../evidence/S07/officials13/README.md). M3 remains open.

## 19 December 2026 - Rival fairness and progression

Both lanes use TeamPace and RaceLaunchTiming. Rivals can only see their own state. Higher divisions change tap accuracy, steering cadence and surge choices. The fictional cup awards 3 points for a win and 1 for a loss against a combined field. A tie repeats. Promotion starts on entering the next cup. Keep the v1 save key with division zero for older saves. These are game rules pending independent cultural review.

## 19 December 2026 - Buffalo deformation and wet track

Rebuild each shape from neutral to prevent accumulated left-side deformation. Keep the original bind poses, head, tack and hoof endpoints. Use one 512px packed texture for grain, wet patches and mud flecks. Approximate water with three track rows per metre, two moving troughs and pooled per-hoof crests. Assess on hardware before accepting the geometry cost. See evidence/S07/hide15.

## 24 December 2026 - Combined review

Keep the Windows review player separate from the offline APK. Record build evidence independently of gameplay acceptance. Reserve the next gameplay review for a lower-cost model as requested.
