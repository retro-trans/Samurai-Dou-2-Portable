# English UI for Samurai Dou 2 Portable 0.8.0

Use the English ISO and the companion ULJS00217.ini together with the Japanese ULJS-00217 revision 1.03 in PPSSPP. The IPS32 and xdelta are alternative ways to create the ISO. Apply only one to the original disc. The ISO contains the translated movies, graphics, scripts and menu assets.

## PPSSPP

1. Close the game. In the memory stick directory used by PPSSPP, copy the release file ULJS00217.ini (or work/output/ULJS00217.ini from a local build) into PSP/Cheats. If the file already exists, keep it and append just the block beginning with the English UI entry under the existing game header.
2. Enable cheats in PPSSPP and enable the English UI 0.8.0 entry for this game. The entry only changes text. Turn off unrelated cheats while testing.
3. Restart the game from the title screen without loading an emulator state. Verify New Game → Start → Easy displays Ronin. Versus → Solo → Start during battle should show Resume and Menu.
4. To remove the companion, disable its entry and restart the game. The ISO will still include its own English content.

The file sets fixed text literals and the initial name characters in PSP memory. Each write group checks its original leading characters first. Use only with this revision. No changes are made to the executable on disc. This method was tested on PPSSPPHeadless 2.0.2. Support on a physical PSP is unverified.

## Save compatibility

Old slots display their stored metadata and retain player names. To refresh a description, load normally and save into a new empty slot with the companion active. Keep the original until the new slot loads. The PSP picker abbreviates the player name as ID, day as D and difficulty as Lv. D:1 @ 12 means day one at noon. Dawn and morning share AM, evening and night share PM. Consult the in-game map for the exact period. The original logo remains on the save icon.

## Project testing

Run these commands in the project root. The isolated headless launcher copies the matching text file into its test memory stick and refuses to replace different content.

~~~powershell
$env:SD2_EMU='headless_80'
$env:SD2_SPEED=240
$env:SD2_UI='1'
py tools/verify.py
py tools/emu.py start work/output/Samurai2-EN-0.8.0.iso
py tools/ppsspp_ctl.py shot work/ui/english-check.png
py tools/emu.py stop
~~~

Rebuild with py tools/build.py --write. The movie overlay uses the bundled Lato Bold font. The companion generator is tools/ui_literals.py. The English texts in the extra trailer labels are in tools/trailer_ui.py.
