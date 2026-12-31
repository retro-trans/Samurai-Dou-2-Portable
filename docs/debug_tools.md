# Debugging ULJS-00217

Run from the repository root in PowerShell with Python 3.11, NumPy, Pillow and FFmpeg. Start with the [build instructions](../README.md#translate-it). The two draft exporters below require unpublished working files and can overwrite edited translations. Skip them for a normal build. Keep a single clean source ISO in the root. Files in work/source are local only. The existing CPK reader and headless PPSSPP control scripts were adapted from the local Busou Shinki project. Emulator commands require the project-specific debugger-enabled PPSSPPHeadless.exe in work/emulator/headless/ and its assets, supplied separately. Use a muted profile.

| Command | Purpose |
|---|---|
| py tools/build.py | Verify source hash, cache archive if absent, validate translations and report allocations without writing an ISO |
| py tools/inventory.py --write | Recreate local source records, archive manifest, PMFs and coverage.json |
| py tools/find_text.py 1443:8537 | Inspect a row by ID or search a quoted phrase |
| py tools/sx.py | Validate TH00 blocks and references |
| py tools/preview.py --write | Render a native 480 by 272 choice sample from the built ISO and check the font atlas. See the font test below |
| Local drafts only — py tools/strip_jp.py --write | Export the local menu draft and network strings to ui.en.json |
| Local drafts only — py tools/opening.py --write | Export four local scene drafts with source-matched repeats and width checks |
| py tools/build.py --write | Generate ISO and IPS32, apply patch to clean input and verify contents |
| py tools/emu.py start work/output/Samurai2-EN-0.8.0.iso | Boot isolated headless PPSSPP with sound disabled |
| py tools/ppsspp_ctl.py status | Confirm disc and version on port 46387 |
| py tools/ppsspp_ctl.py press start | Skip movie |
| py tools/ppsspp_ctl.py script tools/create.txt | From the stable Press START screen, enter setup at SD2_SPEED=300 |
| py tools/ppsspp_ctl.py shot work/ui/check.png | Capture current framebuffer |
| py tools/emu.py stop | Stop owned emulator |

Omit --write to review changes first. Use the English JSON files directly when the ignored draft files are absent. The rebuild also uses the two local English VTT tracks and FFmpeg with libass and libx264. Use Python 3.11, Pillow and NumPy. The editable *.en.json files are the source of truth. Legacy draft exporters predate editorial corrections, so keep their output separate. Never commit local source records. Map names and record IDs with work/ui/layout.json. At character creation press Up then Circle to select Done. Wait for the rice ball. Choose the first response at all four prompts, then press Start during combat and Circle for swords.

## Data layout

S2PSP.DAT starts at LBA 22672. The menu is UTF-16LE with BOM and CRLF. The error file is UTF-8 with decimal keys and an END sentinel. TH00 starts code at byte 20. Offset 8 stores code length, offset 12 its aligned length. Operand 0x22 holds a little-endian UTF-16 unit count. Block 0x23 stores the size following its 5-byte header. Negative identifier lengths reference earlier instructions from the current opcode. Rebuild remaps block ends and references after resizing. Stable IDs pair the CPK ID with the original instruction offset. Keep icons, line breaks and final choice separators intact. Static widths use FontData.l and FontTexture.l. The game already supports variable advances. No new typeface or renderer code was installed.

Input and screenshots use the emulator debugger. This project has no validated guest input address, thread halt, interpreter state, scratch buffer, hot reload or scene injection yet. No savestates are required. Reboot on a new build. The local movie frame sheets use FFmpeg. An IPS32 patch uses 32-bit positions and must be applied to the exact source hash above in status.md.

## Additional checks in 0.1.1

Run py tools/inventory.py --write to audit the 214 scripts and two menu tables. The build verifies the task records independently. work/source/task_layout.json stores the final text, line counts and widest line with a ten-W estimate for a player name. Use py tools/verify.py to check the exact local build. Local FFmpeg versions or fonts can affect the movie encode and the final hash.

Task instructions contain 64 fixed bytes plus an aligned UTF-16 operand on seven opcodes. The build keeps the instruction indices and control bytes, resizes each operand, and reparses the result. It reconstructs both the individual files and the 182-entry archive. LZSS output is checked twice, per stream and through the complete archive. For the status menu and map, keep the word breaks in translated labels separate from choice separators.

The roll tool renders horizontal English cards with stock glyphs, reusing the existing static display mode, retaining the referenced voice and approximating the previous scroll duration. tools/movies.py reads the original PMF streams from the local ISO, encodes captioned video groups, pads the H.264 streams to the original timestamp boundaries and updates the per-frame byte counts. The output retains the original stream sizes and all audio sectors. The video cache is local and keyed by the script, subtitle track and source. For a clean rebuild after an FFmpeg or font change, use a fresh work/source folder.

Use the debugger input names ltrigger and rtrigger to cycle the pause screens. D-pad rotates the camera in town. The analog input event moves the character. The initial menu defaults to Continue in this profile. Press Up to choose New Game.

## Font test

After building, run `py -3.11 tools/preview.py --write`. The simulator reads the ISO font texture, metrics and opening choices. It checks the rasterized slots, placement, spacing, line widths and unchanged pixels outside the target cells. The native view is `work/ui/preview.png` and the enlarged sheet is `work/ui/font-check.png`.

For comparison, capture the first rice-ball choice in PPSSPP at 480 by 272 with the first option highlighted. Run `py -3.11 tools/preview.py --write --capture work/ui/oflchoice3.png` with that capture path. Each fixed text rectangle must have a grayscale correlation of at least 0.97 with the simulated ink. This tolerates shading and palette differences. The simulation simplifies the backdrop and tests only this layout.
