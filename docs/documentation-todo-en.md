# Doku2D 1.0 documentation checklist

[TR](documentation-todo.md)

1. [x] Put English and Turkish documentation in separate files. Keep the root READMEs short and link to the two documentation indexes.
2. [x] Start with PyPI, `doku2d create` and `doku2d run`. Keep contributor installation and repository examples separate.
3. [x] Document each supported platform, standalone folders, debug APKs, signed AABs and protected assets.
4. [x] Write paired lessons that build one small game and use the same working Python checkpoints. Reserve the final three lessons for Windows, Linux and Android packaging.
5. [x] Write approachable module guides in both languages. Start with a developer question and a short example.
6. [x] Generate both API references from the engine. Add class links and list signatures, properties, signals and inherited members.
7. [x] Remove outdated guidance and unused scaffolding. Check references in examples, packaging and CI before removing shared files.
8. [x] Verify local links, a clean install, the lesson checkpoints and Windows, Linux and Android builds.
9. [x] Record the changes in both changelogs.

The lesson checkpoints opened with a clean RC4 install. Collecting a light,
saving, resetting and loading worked. The Windows executable opened outside the
source folder. The debug APK launched in an x86-64 emulator and the ARM64 AAB
signature passed verification.
The Linux package was built on Ubuntu 24.04 and opened outside the source
folder in WSLg with matching Mesa libraries. The macOS desktop build still needs verification.
