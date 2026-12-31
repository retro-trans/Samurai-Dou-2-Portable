# Samurai Dou 2 Portable — translation project

An English fan translation of **Way of the Samurai 2 Portable** for PSP. The supported disc is the Japanese ULJS-00217, revision 1.03. Other editions have not been verified.

## Contribute

Help check dialogue in context, especially jobs, branching choices and endings. For a bug report, include the build number, emulator or PSP model, location, time of day and the choices that led to the problem. A screenshot helps. Join the [Retro Trans Discord](https://discord.gg/nZBZfTDfCP).

## Play it

The [v0.8.0 English patch](https://github.com/retro-trans/Samurai-Dou-2-Portable/releases/tag/v0.8.0) supports the Japanese PSP disc. It includes English dialogue, menus, jobs, item descriptions, sword moves, results, credits and selected movie captions. You can [build it locally](#translate-it) from your disc.

### Apply

In [Retro Trans](https://github.com/retro-trans/retro-trans-tools/releases/latest), open **Automatic**, refresh the catalog, select your clean ISO, choose **Latest** and patch to a new ISO. For manual installation, download the xdelta from the release. The IPS32 alternative is available from a local build.

| Required input | Patch files for 0.8.0 |
| --- | --- |
| Japanese PSP ISO, ULJS-00217 v1.03, 567,377,920 bytes | `Samurai2-EN-0.8.0.ips32` or `Samurai2-EN-0.8.0.xdelta` |

Apply **one** patch to a clean, uncompressed ISO. The build script writes the English ISO and IPS32 directly. The separately tested xdelta can be applied with xdelta3 if you have that file. With the source named `input.iso`, run this in a directory without an existing output of the same name.

~~~powershell
xdelta3 -d -s input.iso Samurai2-EN-0.8.0.xdelta Samurai2-EN-0.8.0.iso
Get-FileHash Samurai2-EN-0.8.0.iso -Algorithm SHA256
~~~

| Image | SHA-256 |
| --- | --- |
| Original | `645a3f2c0c95f4ddbcf9b95d572cc430482121a04e00f2dd54ecd583bdbeb762` |
| Reference English build | `2c1182b3f46992e1fb3a3999d57bcf309fd0ec6af5d958c2a67975a586f0ebd8` |

### Optional English UI in PPSSPP

The ISO plays independently. For an English default name, new save descriptions, Challenge labels and Versus pause choices, install the generated `ULJS00217.ini` using the [PPSSPP guide](docs/english-ui.md). Back up your saves. Old slots keep their stored descriptions. A 0.1.5 story save loaded on 0.1.8.

## Check the translation

After building, generate a local inventory and look up the first rice-ball choice.

~~~powershell
py -3.11 tools/inventory.py --write
py -3.11 tools/find_text.py 1443:8537
py -3.11 tools/preview.py --write
~~~

The lookup shows the original line, English translation, scene, measured widths and missing glyphs. The preview writes a sample to `work/ui/preview.png`. Review meaning first, then character voice and clarity, then proofread the rendered text. Keep extracted Japanese scripts local.

## Translate it

Use Windows, Python 3.11 and FFmpeg with libx264, subtitles and drawtext support. Latin text and English captions use the bundled [Lato Bold](tools/fonts/Lato-Bold.ttf) under the [SIL Open Font License 1.1](tools/fonts/OFL.txt). Put exactly one clean source ISO in the repository root. Run from PowerShell.

~~~powershell
$env:PYTHONUTF8 = '1'
py -3.11 -m pip install numpy pillow
py -3.11 tools/build.py --write
py -3.11 tools/verify.py
py -3.11 tools/preview.py --write
~~~

The first build extracts the archive and builds the English image in `work/output/`. To edit the rice-ball choice, change value `8537` in [1443.en.json](work/translation/en/1443.en.json), preserve the formatting tokens and repeat the build. The build checks the edited data. The separate verifier expects the exact reference build and will reject a changed translation or different movie encode. See the [tool guide](docs/debug_tools.md) for details.

## What is here

| Path | Purpose |
| --- | --- |
| [work/translation/en/](work/translation/en/) | English strings, graphics labels and movie captions |
| [work/glossary/](work/glossary/) | Names and terminology |
| [tools/](tools/) | Archive, script, rendering and verification utilities |
| [docs/](docs/) | Coverage, test notes and editing guides |
| [CHANGELOG.md](CHANGELOG.md) | Changes by build |

## Using these tools

Run `py -3.11 tools/build.py` to validate translations and report archive allocations without writing a patched ISO. The [debug guide](docs/debug_tools.md) covers the local inventory, script format and optional testing tools. Emulator binaries, original game data and saves are excluded.

## Do not sell this

Supply your own game. Forks and further translations are welcome for noncommercial use with credit. The original tools use PolyForm Noncommercial 1.0.0. The translation, documentation and original patch contributions use CC BY-NC 4.0. See [the license and attribution terms](LICENSE.md).

## Credits

- **pow** — project lead.
- **Spike and Acquire** — original game.
- **OpenAI Codex** assisted with translation, editing, tools and emulator testing.
- The CPK reader and PPSSPP controls build on the Busou Shinki project tools. The build uses NumPy, Pillow, FFmpeg and Lato Bold and the original non-Latin glyphs. PPSSPP and xdelta3 were used for testing. See [staff credit research](docs/credits.md).

## Status

The inventory contains 7,134 English script and menu rows and 8,363 distinct town, tutorial and job strings. Automated checks cover all 5,977 archive entries. PPSSPP tests covered the opening, town interactions, shops, save and load, Challenge and Versus. Full human proofreading, every route and ending, multiplayer and physical PSP testing remain open. Some names are provisional, and Japanese logos, scenery and parts of the trailer remain. See [test results](docs/status.md) and the [changelog](CHANGELOG.md).
