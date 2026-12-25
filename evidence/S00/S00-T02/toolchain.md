# S00 setup plan and inventory

## Machine

- Windows 11 x64, Intel Core i5-11320H (4 cores, 8 threads), 16 GB RAM, NVIDIA GeForce RTX 2050 (4 GB VRAM), and Intel Iris Xe integrated graphics.
- G: is a healthy NTFS partition on the USB-connected disk. It had 224 GiB free at the start of the inventory.
- The Samsung S24 is the Android test target. A connected Android test device was not detected during the inventory.

## Tools

| Tool | Inventory result |
| --- | --- |
| Git / Git LFS | 2.52.0 / 3.7.1, available on PATH. The starter contains LFS attributes and has no Git metadata. |
| Blender | 5.1.1, executable verified in Program Files. |
| Python / VS Code | Python 3.14.4 and VS Code 1.146.0 are available. |
| Java | OpenJDK 21 and Oracle JDK 17 are present. Unity's Android toolchain uses the JDK bundled for the pinned Editor version. |
| Unity Editor / Hub | Old Unity folders and shortcuts exist. The Editor executable and Hub executable were absent at their recorded paths. |
| Android SDK / NDK / ADB | No usable SDK, NDK, or ADB found at the expected paths. The Android Studio shortcut target was missing. |

See [hardware and tool output](../S00-T01/system-inventory.log).

## Installation and foundation sequence

1. Install Unity **6.7 LTS 6000.7.0f1** (revision **ea2b73bb28cf**) and its Android Build Support on G:. Use the matching Android Build Support and tool versions from the Editor release manifest. Install SDK platform API 36 for S00. Use Mono for the S00 Windows smoke build. Windows IL2CPP requires the Visual C++ toolchain and Windows SDK. [Unity release](https://unity.com/releases/editor/whats-new/6000.7.0f1) · [Android dependencies](https://docs.unity.com/en-us/engine/6000.7/manual/platform-specific/android/getting-started/sdksetup/supported-dependency-versions) · [Windows requirements](https://docs.unity.com/en-us/engine/6000.7/manual/platform-specific/windows/requirements-and-compatibility)
2. Verify the Editor, bundled packages, and Android tools. Keep application files, downloads, staging, and project package caches on G:. Root the toolchain at **G:\Kamabala\Toolchain** and reuse the existing Git, Blender, Python, and VS Code.
3. During future S00 project work, initialize local Git and LFS, create the URP project in game/, record the pinned Editor packages (URP 17.7.0 and Test Framework 1.9.0), add an EditMode smoke test, and build Windows and Android development players. Install the APK on the S24 when it is connected and authorized. Stop at M0 for review. [URP package](https://docs.unity.com/en-us/engine/6000.7/manual/packages-list/packages-all/pack-core/com-unity-render-pipelines-universal) · [Test Framework package](https://docs.unity.com/en-us/engine/6000.7/manual/packages-list/packages-all/pack-core/com-unity-test-framework)
4. Use Unity batch mode for the S00 work. Unity CLI plus the Pipeline package supports local Editor automation and MCP on Unity 6.0 LTS or newer. The project can add that integration after verifying a live connection. [Unity CLI MCP documentation](https://docs.unity.com/en-us/unity-cli/replace-mcp-server-unity-cli)

## Licensing

Unity Personal is the zero-cost option subject to Unity's eligibility terms. Google's SDK terms apply to the Android toolchain. Blender's GPL governs Blender, while asset and reference provenance is recorded separately in the project register. [Unity eligibility](https://unity.com/pages/license-compliance) · [Android SDK terms](https://developer.android.com/studio/terms) · [Blender license](https://www.blender.org/about/license/)
