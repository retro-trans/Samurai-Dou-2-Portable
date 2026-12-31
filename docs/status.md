# Samurai Dou 2 Portable · English 0.8.0

Release build for ULJS-00217 version 1.03. The original Japanese disc and the English test image are each 567,377,920 bytes. The v0.8.0 release uses the same ISO as local test build 0.1.9.

## Playtest update

0.8.0 uses Lato Bold in the original 18-pixel cells. All 164 target slots passed the font test. The metrics, palette, remaining glyphs and decoded atlas size are unchanged. PPSSPP cold boot covered the title, character setup, opening narration and first choice. Choice widths were 262, 205 and 143 pixels against 265 available. The simulated rows correlated with the captured luminance at 0.9896, 0.9867 and 0.9871. See [font test](debug_tools.md#font-test). Earlier coverage below includes prior builds.

Use the [English UI companion](english-ui.md) with the 0.8.0 ISO for the default name, new save descriptions, Challenge labels and Versus pause. The three reported trailer clips have extra English overlays in the ISO.

Version 0.1.4 fixes the Versus and Sword Vault stat columns and the Item Box texture. PPSSPP v2.0.2 cold boots confirmed all three and restored an earlier story save at noon. Those tests predate the optional 0.1.5 UI file. See work/playtests/Samurai2-20261230-210459/report.md locally.

## Results

Both patches independently reproduced the test ISO from the original. The build reopened all 5,977 archive entries, compared the 582 selected decoded payloads against the generated data and checked the remaining 5,395 original stored payloads byte for byte. This is structural verification. Full in-game and hardware verification remain open.

| File | SHA-256 |
|---|---|
| Original | 645a3f2c0c95f4ddbcf9b95d572cc430482121a04e00f2dd54ecd583bdbeb762 |
| English ISO | 2c1182b3f46992e1fb3a3999d57bcf309fd0ec6af5d958c2a67975a586f0ebd8 |
| IPS32 | 1b57a71da534717911a8b24b0daa9b1a28c575435f0499eab0c9b8d80a562ec2 |
| xdelta | d61dd37c658c8a53934c53259623f2368702f27d1666b6c8d49e29653b58f452 |

## Coverage

| Group | What was checked |
|---|---|
| Scripts and menu tables | 214 TH00 scripts, 615 menu entries and 10 network messages. 7,134 English rows, including 6,509 script literals. The 599 retained ASCII operands include file paths, separators and diagnostics. No pending non-ASCII literals or missing glyphs in this inventory. |
| Town, tutorial and job data | 8,363 distinct strings in 12,049 nonempty positions across the combined inventory. Verified 175 individual files and 182 packed entries. Checked substitutions, choices, word wrapping and archive decoding. |
| Items and traders | 63 item records, 148 prompts and merchant lines. |
| Swords | 75 files including 1,492 nonempty move-name occurrences. |
| Names and results | 662 random names, 184 roster entries, 30 titles and their texture mappings. |
| Narration and staff | 31 English card resources, 30 timing resources and 205 credit rows including spacers and the logo command. The 97 linked staff stills remain original. |
| UI | Rebuilt graphic labels for the title, character setup, name entry, shops, inventory, pause, map, records, results and challenge screens. The original Japanese logos and decorative text remain. |
| Video | 3,927 opening frames and 3,238 trailer frames. Translated the opening title, promotional cards and selected speech bubbles. Both video streams decoded to the original frame counts. The 1,054 and 869 original audio sectors matched exactly. |

See coverage.json for the script and menu audit. See the route, task, weapon, item, roster and credits reviews in this folder for decisions and remaining uncertainties. Counts include repeated, unused and development records. They do not measure the percentage of routes played.

## Runtime evidence

Muted headless PPSSPP tests during the 0.1.1 edits covered the opening movie and title handoff, the bonus trailer and return, challenge selection and a playable Oboro encounter, setup, the horizontal introduction, alternate rice-ball replies, confrontation, the world map, Main Gate NPC and merchant dialogue, a branching response, sword and move screens, inventory and Status. The install prompt was declined. The final build loaded a fresh test save after restarting PPSSPP. Records showed the same 15.0% rating and 35 points and the Nobody title. See save11.png, loaded11.png, restored11.png and titles11.png. Later tests covered Records, Options, Latin input, the first story choice, enemy nameplates, a defeat, rating, title, scores and creating an isolated PPSSPP save. The rating screen exposed two remaining graphic labels that were subsequently translated and checked in a second defeat. See postfight.png and result2.png. Some earlier screenshots document tests of intermediate revisions. See work/ui for records11.png, options11.png, name11.png, name-entry11.png, choice-final.png, c11n2.png, npc11.png, npc13.png, moves11.png, cfirst.png, movie-menu.png and movie-play.png. Movie framebuffer captures may include a repeated lower region outside the PSP viewport.

## Remaining work and risks

- With the ISO alone, the default protagonist name, PSP save description, Versus pause and Challenge markers still display Japanese. Old save descriptions persist until a new save is written. The first keyboard page is now ABC. Japanese character entry remains available. The executable has not been modified.
- Incidental writing on scenery, logos, brief combat HUD text inside the trailer and some fast speech bubbles remain untranslated. Automated audio recognition produced unreliable results. The original voice track and all music are preserved. No complete transcription or synchronization review is claimed.
- The maze homophone joke, older tutorial button references, names without readings, context-dependent dialogue and endings need further in-game review. The horizontal narration cards use estimated durations. Credit names for several PSP teams remain provisional.
- Full branching playthroughs, other save paths, installation, multiplayer, all item effects and shops, every ending, the staff roll and real PSP hardware have not been verified. No physical PSP or supplied save with all routes unlocked was available in the workspace.
- Archive positions use 2,048-byte alignment. Reclaimed space comes from 177 verified duplicate slots whose logical entries now reference identical data. CPK aggregate lengths and CRC metadata were not regenerated. Larger decoded files and name buffers, install caching, movie decoder behavior and memory limits on physical hardware are unconfirmed. Test with clean game data and keep backups of saves.

For build and audit commands see debug_tools.md. The previous status is preserved in status-0.1.0.md.


