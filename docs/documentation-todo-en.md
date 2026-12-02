# Doku2D 1.0 documentation checklist

[TR](documentation-todo.md)

1. [x] **Publish separate English and Turkish documents.** Keep `README.md`
   and `READMEtr.md` in the root. Include a short engine introduction,
   installation commands and sample projects. End both with EN and TR links
   to the matching entry pages in `docs/`. When moving from `doc/` to `docs/`,
   update internal links, the generator's output path and GitHub checks.
2. [x] **Simplify first-time setup.** Begin the README and first tutorial with
   PyPI, `doku2d create` and `doku2d run`. Keep installing from source for
   engine development in its own section. Identify samples that require
   a repository checkout.
3. [x] **Update platform and distribution guides.** Show how to run, package
   and verify games for Windows, Linux, macOS and Android. Explain desktop
   `.dist` folders, test APKs, signed AABs and protected `.dpk` assets.
   Explain automatic debug signing and the developer's AAB upload key.
4. [x] **Separate the English and Turkish tutorials.** Publish the same
   sequence in `docs/tutorials/en/` and `docs/tutorials/tr/`. For example,
   `tutorial1.md` and `tutorialtr1.md` teach the same topic. Let the number
   of lessons follow the material. Build one small game and use the same
   runnable sources in both languages. Keep one objective per lesson,
   name the starting file for follow-on steps and show the required files,
   working directory, code and expected result in order. Use the last
   three lessons for Windows, Linux and Android builds. Keep the shader
   example in the effects guide.
5. [x] **Write bilingual guides for each engine module.** Link GUI, graphics,
   TileMap, animation, audio, AI and navigation, physics, dialogue, core,
   input, project tools and Android from the documentation index. Match
   documented features against the implementation. Start each guide with
   a developer question and a minimal working example. Explain new concepts
   where they first appear. Match coverage and clarity across languages.
6. [x] **Align the API guide and examples with 1.0.** Use `EntityScope` in
   the README and correct the old `Path2D` migration note. Generate both API
   references from the same classes, methods and properties. Add a linked
   index with entries such as `TileMap`. List inherited methods, properties
   and signals under the class, with links to their definitions.
7. [x] **Clean up stale code and documentation.** Update changed names,
   options and commands in code and both languages. Remove remnants of
   removed features and unused tools, examples and tests after checking
   their references, packaging, CI use and replacements. Keep tests for
   supported API and current behavior.
8. [x] **Verify paths and commands before release.** Follow the index links
   to tutorials, API and packaging guides in both languages. Try installation,
   the starter game and packaging in a clean environment.
9. [x] **Record completed work in `CHANGELOG.md`.** List documentation,
   API and template updates and removals of code, tools, examples and tests
   under the relevant release.

Work in this order. Inventory and cleanup, draft the guides, write both
languages, then verify commands and links.

The tutorial code ran on a clean RC4 installation. Collecting lights,
saving, resetting and loading were verified. The Windows build ran
outside the source directory. The Android test APK started in an x86-64
emulator and the ARM64 AAB signature was verified. The Linux build was
produced on Ubuntu 24.04 and launched outside the source directory in WSLg
with compatible Mesa libraries. The macOS desktop build was unverified.
