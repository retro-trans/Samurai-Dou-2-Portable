# Samurai Dou 2 Portable · English 0.1.0

Local test build for the Japanese PSP disc ULJS-00217, disc version 1.03. No DLC supplied. The clean ISO is 567377920 bytes. SHA-256 values follow.

| File | SHA-256 |
|---|---|
| Original | 645a3f2c0c95f4ddbcf9b95d572cc430482121a04e00f2dd54ecd583bdbeb762 |
| English ISO | e6fa22043895caef37cb83187dc259afb33c1150357918246e6cb458ca38bb82 |
| IPS32 | 48cde06817ddc5b718308a3a1a98373130b7969bef43ce225b76beff47c58edf |

## Coverage

The archive manifest covers all 5977 CPK entries. See coverage.json for 216 resources with row counts. The 214 TH00 files contain 7108 nonempty literals and 5484 empty operands. Unmodified round trips matched all 214 originals. English rows include punctuation, duplicate occurrences, units, icons, and unused menu slots. These numbers cannot establish a percentage for the whole game.

| Resource | Reinserted | Scope |
|---|---:|---|
| 1439 | 615 | Menu table, prompts, network setup, challenges and installation. Includes 60 repeated unused slots at 291–320 and 332–361 |
| 5900 | 10 | Network error messages with IDs and separators preserved |
| 1443 A01A1x | 113 | Rice ball, intervention and alternative confrontations |
| 1444 A01A3a | 34 | Chiyo and the girl |
| 1445 A01A4x | 61 | Danpachi, girl present |
| 1446 A01A5x | 45 | Danpachi, girl away |
| 1427 ImgA | 13 labels separately | Title menu, three texture states per label |

The script queue has 6256 non-ASCII literals awaiting classification or translation and 599 ASCII literals including paths and debug output. Local work/source/records.json holds exact source, per-row hashes, English, pixel advances and status. Resource IDs 1443–1446 preserve ASCII paths and debug traces. Continue at CTX/TimeA after A01A5x. Check serifdat2.sx and A00.sx against live events before translating duplicate lines. A00 includes staging notes.

Additional unresolved material includes task binaries, item 1349, JP/weapon (including 73 skill sheets), character names, battle nameplates, title lists, shops, tutorials, vertical opening narration, end_roll, StaffRoll.stf, remaining BPM graphics and executable strings. The PSP executable was unchanged. The inventory does not yet classify every graphic or every script operand.

## Review notes

Compared the four opening scenes in branch order, including both readings of Danpachi's question and the two distinct uses of the affirmative in 1446 at 3580 and 5904. Edited the latter to convey an idea for a job. Preserved the girl's pauses and the gang member's stutter. Rechecked word breaks and punctuation. At 1443:14586 the initial one-line subtitle clipped. The second line now fits in final_walk4.png. At 33008 and 51634 the same invitation breaks after the sword reference. Menu 46 and other durability labels use Dur. to keep the number visible. Roster readings, battle move fragments, concatenated counters and challenge summaries are provisional. Full accuracy, voice and proof passes remain open. No missing glyphs detected in the 878 inserted rows. Check wrapping of 1439:575–579 in the challenge screen. The tool reports these as over 440 px before any runtime wrapping.

## Verification

Reapplied the IPS32 file to the original in memory, verified SHA-256 against the intended edits and reopened the written ISO. Compared all seven changed payloads and all 5970 unchanged logical archive entries. No disc files changed outside S2PSP.DAT. The original disc has not been modified.

Fresh muted headless PPSSPP boot reached New Game, Start, Easy, character setup, the first two rice-ball choices, intervention, the first fight, pause and sword selection. Compare work/ui/choice.png with final_after.png and preview.png. The first choice is 262 px wide. Check final_walk4.png, final_pause.png and final_swords.png. Sword name, some headings, protagonist name and opponent names remain Japanese. Later variants, alternate decisions, ordinary save/load, installation, multiplayer, credits, endings and physical PSP have not been verified.

OPENING.PMF (130.63 s) and SP1.PMF (107.54 s) remain original. Local frame sampling found the opening calligraphy and a Way of the Samurai 3 Plus trailer. The two VTT files are approximate drafts for visible cards and selected dialogue only. FFprobe exposed only H.264. Audio, short speech bubbles, precise timings, movie integration, skipping and replay remain unverified. No subtitle playback is included.

## PSP risks

ISO length, sector locations, stock font, code and file IDs are unchanged. Duplicate CPK data pairs 325/326 and 76/86 share one location per pair after equality checks. New uncompressed entries occupy reclaimed sectors at 2048-byte boundaries. The game reads the new offsets in PPSSPP. CPK CRC fields and aggregate sizes have not been regenerated. The PSP loader's response to those fields, larger decoded scripts, memory pressure and install caching is unknown. Use a clean test memory stick without installed game data. Keep this build local.
