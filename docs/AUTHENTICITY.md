# Kambala reference and verification tracker

## 25 December 2026 — discipline checks

| Decision | Evidence | Implementation and review boundary |
| --- | --- | --- |
| Race families | [South First event report](https://thesouthfirst.com/featured/kambala-slushy-muddy-water-buffalo-race-from-coastal-karnataka-makes-grand-debut-in-bengaluru/) | Quick Race offers rope, plough, racing plank and splash plank. Hagga, Negilu and Adda Halage use elapsed time. Senior and junior eligibility is unimplemented. |
| Splash qualification | [December 2025 association meeting report](https://www.mangaloretoday.com/mainnewsprint/Kambala-introduces-strict-new-rules-prizes-only-if-water-hits-target.html) | Kane Halage is solo target practice. No speed win or timed personal best. The simulation judges a centred spray threshold at the banner. It does not measure particle collisions. |
| Target dimensions | South First reports feet. [Venur results](https://www.nammakudlaenglish.com/venur-permuda-surya-chandra-joddu-karre-kambala-concludes-successfully-results-announced/) use kolu. | The units cannot safely be interchanged. The 2.12 m practice target at 100 m, centring tolerance and single pass are design settings. Confirm with a venue drawing and referee. |
| Authority | [Association recognition](https://timesofindia.indiatimes.com/city/mangaluru/ktaka-state-kambala-association-gets-govt-recognition/articleshow/124430795.cms) and [rulebook announcement](https://www.newindianexpress.com/states/karnataka/2025/Oct/12/karnataka-kambala-association-seeks-rs-2-crore-for-25-coastal-events-plans-rules-to-ensure-buffalo-safety) | No current approved rulebook or official sign-off obtained. Confirm event length, timing reference, start and recall protocol, permissible equipment, junior eligibility, attempts and dead heats before labelling competition official. |

Career, league and cup retain Hagga only. Existing player records stay under their original key. Negilu and Adda records have separate keys. Kane stores attempts and hits only.

19 December 2026 · Offline Android · S07 / M3 open

Use 98% as an aspiration. No validated authenticity percentage exists. Track observable differences with matched views and let local athletes, organisers and Kannada and Tulu speakers flag errors. A critical rule or equipment error blocks approval even if the scene looks convincing.

## Reference index

The 15 user photographs are numbered in message order. Study only. No photos, watermarks, faces, clips or audio have been imported. The photos show different venues and possibly different disciplines.

| Photos | What to compare | Acceptance check |
|---|---|---|
| 1, 5, 7, 12 | Lashed timber, upper stay, decorated brow, plumes, lower coloured tie and asymmetric head heights | Compare front, oblique and low views. Check yoke clearance, cheek route, eyes, slack and hand contact at launch and stride extremes. |
| 3, 9 | Long muzzle, folded ears, varied horn sweep, dark wet coat and shoulder outline | Inspect both sides under neutral light. Preserve variation between animals. Check contact under full extension. |
| 4, 15 | Runner offset to one side, one hand near the load, other arm extended, head wrap and short waist cloth | Verify with continuous Hagga footage before shifting the root. Check bare feet, mud entry, line tension, barrier clearance and full-speed recovery. |
| 2, 6, 8 | Floodlit stands, reflective lanes, railings, canopy, crowd depth and loudspeakers | Compare water before and after passage. Distinguish a painted-wall venue from the earth course. Verify Kannada signage with speakers. |
| 10, 14 | Rounded bund, long parallel lanes, open field, wiring and reflected floodlights | Retain earth profile for village venue. Inspect elevated start, side and chase at night. Do not infer dimensions from perspective. |
| 11, 13 | Paired high fans of suspended mud, front reflections, droplets breaking away | Confirm equipment and discipline before using a tall plume. Ordinary Hagga hoof spray needs separate evidence. |

## Sporting evidence

- [The Week, interview with Kambada](https://www.theweek.in/news/sports/2020/02/18/kambala-jockey-srinivas-gowda-a-good-find-says-sai.html) reports laser timing, millisecond gaps and track variation. Keep the current 150 m course as a game setting. The simulated beam uses the team root. Exact detection point, official ties, timing origin and event length still need confirmation.
- [South First, organiser accounts](https://thesouthfirst.com/featured/kambala-slushy-muddy-water-buffalo-race-from-coastal-karnataka-makes-grand-debut-in-bengaluru/) distinguishes senior and junior rope and plough divisions, Adda Halage and Kane Halage. Validate plank scoring, banner height and eligibility for each venue. Never use a speed-only result as the splash contest.
- [Regional committee reporting](https://timesofindia.indiatimes.com/city/mangaluru/kambala-samiti-sets-new-rules-for-event-timings/articleshow/112820137.cms) describes event time limits. These are separate from sprint times. Verify staging, handlers, starter signal, recalls and disqualifications with officials.
- [Prior observations including HISTORY TV18](../evidence/S07/user-video-reference-20261219.md). Additional footage identified for review, [Mangaluru 2025 final](https://www.youtube.com/watch?v=3-lQD4sJt6A) and [Mysuru event](https://www.youtube.com/watch?v=nYwFymxj8aM). Only the listings were checked for these two. Review uninterrupted starts and finishes with visible equipment before deriving animation timings.

## Implementation queue

| Gate | Current evidence | Remaining acceptance work |
|---|---|---|
| S07 timing | Per-lane crossing tests including late player and equal times | Verify results, restart, cup rerun, PB, training and replay in Unity. Previous saves may include false bests and have no lane provenance. Preserve them. |
| S07 pair | [Front](../evidence/S07/regalia/front.png) and [quarter](../evidence/S07/regalia/quarter.png) Blender fitting | Verify the [moving study](../evidence/S07/stride11/TeamStride0001-0144.mp4) against Unity. Confirm both heads turn, the old tie is hidden, the yoke stays seated and the runner clears the hooves. Refine eyelids, horn roots, coat, musculature, hooves and individual variation. |
| S07 venue | Eight existing lights, new lens mesh and projected glints | Render day/night on device. Check false glints, occlusion, wake, actual reflections, frame cost and continuity under camera cuts. Add officials, handlers, covered stands, night staging, weather and reactions. |
| S07 controls | Fixed clock, launch window, lateral balance and shared stamina | Confirm start protocol. Model separate pulls, fatigue, coordination and traction. Match opponent constraints, tune for touch and verify winnability. |
| S08–09 | Partial Kannada labels, English, synthetic ambience | Native review, Tulu and Kannada announcements, calls and commentary, reactive cheering, event-specific vocabulary and accessible UI. |
| S10–12 | Roster, drills, fatigue, three events, cup, rewards and rope tint | Separate animal and runner development, names, physique, horns, clothing, gear, distinct elite opponents, rankings and validated additional disciplines. |
| S13–15 | Historical builds only | Verify licensing and build. Run offline install, suspend, resume, save migration and 15-minute repeated races, S24 60 FPS and midrange 30 FPS targets. Require local review, player testing, licence audit and removal of all provisional assets. No release approval. |

Resume at S07. Restore Unity licensing, run OfflineCandidateBuild.Validate, review matched captures and verify a physical Android run before advancing the milestone.

### S07 venue update

[Covered rail review](../evidence/S07/venue12/README.md) addresses photos 2, 6, 8 and 14. Check 16 covered sections, warm globes, PA horns, passing reactions and wet spray in Unity. The same spectator silhouette still repeats. Officials, varied spectator clothing and gestures, real crowd sound and locally reviewed announcements remain open.

## S07 officials and captions - 19 December 2026

Use the reported three-start and two-finish layout as a venue example. Lamp colours and attire are provisional. Preserve the 150 m practice course. Separate captions from menu language. Keep the Tulu draft marked and leave audio silent until suitable speech takes are available. [Evidence, gaps and commands](../evidence/S07/officials13/README.md). M3 remains open.
