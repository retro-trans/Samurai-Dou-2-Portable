# Changelog

## 0.8.0

- First English release for the Japanese PSP disc ULJS-00217 v1.03. Includes dialogue, jobs, menus, equipment, credits, selected movie captions and an optional PPSSPP text file.
- Promoted the tested 0.1.9 ISO without changing its bytes. Compared 11 scenes against 0.1.8, including the sword stats, opening choices and street encounter.

## 0.1.9

- Switched Latin text, generated menu graphics and English movie overlays to bundled Lato Bold (SIL OFL 1.1). Preserved character widths, controller icons and non-Latin glyphs.
- Added an ISO font simulation and native PPSSPP comparison. Checked the title, character setup, opening narration and three opening choices. Physical PSP testing remains open.

## 0.1.8

- Moved “Coming soon!” to the release-date area in the trailer. The caption had overlapped the PlayStation header in the previous preview.

## 0.1.7

- Corrected the trailer closing card to “Coming soon!” and translated the Punk nameplate in the costume sequence.

## 0.1.6

- Tracked the moving speech bubbles in three trailer shots and shortened the price caption to avoid a passing line of dialogue. Retained the runtime text changes from 0.1.5.

## 0.1.5

- Added ULJS00217.ini for PPSSPP. The optional English UI entry sets the fresh default name to Ronin and translates the Versus pause choices, Challenge route and level, and the metadata written to new save slots. Existing saves retain their stored names and descriptions.
- Added timed English labels and dialogue to the three reported gameplay clips in the bonus trailer. The disc patches include these movie changes. They preserve the original audio.
- Added a headless launch option and companion-file verification. See docs/english-ui.md for setup, save compatibility and limitations.

## 0.1.4

- Corrected the shared Atk and Def labels used by the Sword Vault. Verified both pages, switching views, field stats, the Item Box and Versus after cold boot. Loaded an earlier story save at Main Gate.

## 0.1.3

- Translated the Item Box texture and abbreviated the storage stats. Replay showed the alternate Sword Vault view still used the shared labels.

## 0.1.2

- Shortened the Versus sword headings to Style, Atk and Def to separate adjacent stats.

## 0.1.1

- Added English for the remaining story and branch scripts, shops, challenge scenarios, NPCs, tutorials, jobs, rewards and journal entries. Repacked the separate job archive including scripts absent from the loose files.
- Localized item descriptions, weapon and move names, character pools, roster, result titles, staff credits and menu textures. Moved the existing Latin name-entry page to the first tab.
- Replaced scrolling Japanese narration with horizontal English cards. Added captions to the opening title and the main trailer text using the original video and unmodified audio.
- Fixed challenge descriptions that split words, a swapped install and trailer label, stripes on menu headings and crowded record and camera labels. Corrected the results heading and score unit after testing a defeat.
- Added full-archive and movie checks, English patch recovery via xdelta, and PPSSPP screenshot evidence. See docs/status.md for unresolved strings, runtime coverage and hardware caveats.

## 0.1.0

- Added a local English PSP test ISO and IPS32 patch for ULJS-00217 version 1.03.
- Inserted 625 menu and network entries and 253 opening scene entries. Rendered 13 title labels using the original proportional glyphs.
- Added CPK inventory, TH00 relocation, row lookup, preview, isolated emulator control, glossary and coverage records.
- Fixed a subtitle that clipped during the first confrontation and a label that overlapped the sword rating.
- Verified the clean-image patch and tested through the first battle. See docs/status.md for missing content, movie drafts and PSP risks.
