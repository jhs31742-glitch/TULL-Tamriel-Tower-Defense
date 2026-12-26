# TTTD 1.0 SF18 · Development recovery / 개발 재구축

The current native source is in [Source/Native](../Source/Native), Papyrus in [Source/Scripts](../Source/Scripts), and the **editable runtime files** in [Package](Package). Use this tree for SF18. The older root assets and evidence are historical.

## Build / 재빌드

Windows x64, PowerShell, Visual Studio 2026 with Desktop development with C++, Windows SDK and CMake tools, Python 3.11+ with the Windows py launcher. Use a short checkout path. From the repository root run

```powershell
./SF18/rebuild.ps1 -OutDir C:/TTTD-out
```

The script builds the SDK libraries and release DLL from source, runs CTest and writes a new FOMOD. It does not start Skyrim, change MO2, or require a prior mod installation, SF17 ZIP or prebuilt CommonLib. Use a fresh output folder. Pass -CMake with the full cmake.exe path if automatic discovery fails.

- Source/Native의 게임 코드와 테스트를 사용합니다. 빌드 설정은 독립형으로 이식했습니다. 개발 UI, DEV 기능 및 상세 진단은 꺼져 있습니다.
- Package에서 테마별 UI와 설치 자료를 직접 수정할 수 있습니다. 의도적으로 자료를 변경한 뒤에는 -Edited 옵션을 사용하세요. 기본 모드는 변조나 누락을 검사합니다.
- The six Papyrus binaries, ESP records, meshes, textures, artwork and audio are preserved inputs. The build does not regenerate them from design projects. Recompile changed PSC files separately with a compatible Papyrus compiler and game script sources, then replace the corresponding PEX files. The game, SKSE runtime and PrismaUI runtime are not bundled.
- 원본 배포 파일별 SHA-256은 sha256.json에 기록했습니다. metadata-only.json은 컴퓨터명과 사용자명을 지운 PEX 및 제작 경로를 지운 PNG의 대체 해시입니다. 새 DLL과 ZIP은 원본 바이너리와 해시 일치를 요구하지 않습니다. 원본 SF18 ZIP SHA-256은 59c1d06f2d941be9fe1dd1d7d6ec19feb401195081fe2708c36bbcf00f1bf840 입니다.
- Verification covers package inputs, six installer overlays, archive readback and native tests. It cannot establish in-game compatibility on either SE or AE.

## SDK sources

SDK-source.zip includes only build inputs. License notices are inside the archive under sdk/LICENSE and licenses/. The CMake integration is in [Dependencies.cmake](../Source/Native/Dependencies.cmake).

| Component | Upstream version or commit |
|---|---|
| [CommonLibVR](https://github.com/alandtse/CommonLibVR/commit/8c4025b01fac2bea1bbe73a3a9da7b4fde338343) | 4.18.0 · SE and AE targets |
| [OpenVR headers](https://github.com/ValveSoftware/openvr/tree/ebdea152f8aac77e9a6db29682b81d762159df7e) | ebdea152 · no VR runtime target |
| [fmt](https://github.com/fmtlib/fmt/tree/12.1.0) | 12.1.0 |
| [spdlog](https://github.com/gabime/spdlog/tree/v1.17.0) | 1.17.0 |
| DirectXTK and rapidcsv headers | 24.2.0 and 8.92 |

Headers follow the original x64-windows-static-md dependency set. See also [release notices](Package/THIRD_PARTY_NOTICES.txt) and [AI disclosure](Package/AI_CONTENT_DISCLOSURE.txt).

## Authoring projects / 제작 도구와 프로젝트

- [Projects](Projects) contains editable Blender 4.5 scenes for the Dwemer and SF towers, wrenches, actions, carrier, miniature and SF hangar. These are working stages. Use the shipped NIF and DDS files in Package as the final appearance reference. Textures were packed into recovery copies where needed. Original local paths and render destinations were normalized.
- [Workshop-tools.zip](Workshop-tools.zip) · [File index](Workshop-index.txt) · [SHA-256](Production.sha256). Extract into a separate scratch directory. Includes the hologram and layout editors, Python and Blender scripts, record tools, UI experiments, assembly data and earlier packaging scripts. The adapter test uses the included editor engine.
- 제작 도구는 별도 작업 폴더에서 압축을 풀어 사용합니다. 두 편집기는 각각 Source/Tools/HologramEditor/index.html 및 Source/Tools/LayoutEditor/index.html에 있습니다. Node.js에서 HologramEditor/adapter.test.cjs를 실행하면 좌표 변환과 내보내기·불러오기를 점검할 수 있습니다.
- **Historical scripts are for reference.** Inspect each script before running. Many reference old working directories or overwrite their targets. Do not batch-run these files or point them at a live installation. Some require Blender, PyNifly, NumPy, Pillow, Nifly, Mutagen, Node or earlier project files. Machine-specific paths are examples. Legacy intermediate files, third-party tools, game data, external references and voice models are not a complete part of this archive.
- SF18 재빌드에는 위 제작 도구 묶음이 필요하지 않습니다. 과거 버전별 제작 과정을 처음부터 반복하는 용도와 구별하세요. 장면과 도구는 선별본이며 외부 자료를 사용하는 원본 장면 일부는 제외했습니다. 현재 기준은 Package의 게임용 에셋입니다.
