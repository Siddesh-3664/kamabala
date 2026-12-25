# Zero-budget dependency and purchase audit

Audit date: 2026-12-14  
Constraint: additional development spend INR 0. Use existing Codex access only within current limits. No purchases, paid services, subscriptions, credits, paid assets, plugins, or APIs.

## Current project dependencies

| Component | Project evidence | Cost status / action |
|---|---|---|
| Unity Editor | Project pins 6000.7.0f1 in `docs/DECISIONS.md` | Already installed/used. No new editor install requested. Unity license eligibility is account/usage dependent; confirm it remains within an existing no-cost Personal entitlement before commercial production. |
| Unity packages | `game/Packages/manifest.json`, `packages-lock.json` | All listed Unity runtime modules are built-in. Rider and Visual Studio integrations are registry packages; no paid runtime plugin is declared. Keep optional IDE integrations only if installed IDEs are available. |
| Blender | Existing Blender 5.1.1 executable used by headless scripts | Already installed; v03/v04 generated without installing anything. |
| Android build toolchain | Existing Android ARM64 IL2CPP builds and SDK configuration documented in `docs/PROGRESS.md` | Reuse installed components on G:. No new SDK/NDK/JDK install unless a future build reports a missing component; any installation must stay on G:. |
| Assets | `licenses/ASSET_REGISTER.csv` and evidence provenance records | Use only verified zero-cost commercial licenses. Freecreat 17-credit access and paid Fab listings are excluded. Existing prototypes are not production approved. |
| Online services | Product spec / architecture | None required for V1. No backend, multiplayer service, or paid API. |
| Distribution | `docs/PRODUCT.md` | Store publication fees are excluded; release/distribution remains out of scope if a fee is required. |

## Findings

- No paid Unity runtime dependency was found in the current manifest/lockfile review.
- The `com.unity.ide.rider` package is an optional integration, not a license to the paid Rider IDE; the project also lists Visual Studio integration. Do not buy an IDE.
- `com.unity.modules.vectorgraphics` is present as a built-in Unity module, but it is not approval to use vector graphics in the 3D world. The art direction forbids vector world assets.
- No missing dependency was identified by this static audit; no installation was necessary. The target-device Android toolchain still depends on the already configured local SDK/NDK/JDK and device availability.
- Zero-cost asset listings remain subject to license, species, quality and attribution checks. “Free” alone is not clearance.
- Google Play / other store distribution can require fees; no such fee is budgeted or authorized under the current constraint.

## Install rule

Install only a dependency proven necessary by a concrete missing-tool error, only from an official/free source, and only into the G: project/tool location where supported. Record exact version, source, license, destination and verification. Never install paid trials or credit-gated tools. Current project state needs no new installation.
