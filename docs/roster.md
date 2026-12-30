# Character and result names

Added English names in `work/translation/en/roster.en.json` and updated the shared glossary using spellings in the translated story, jobs and character unlocks. Use `py tools/roster.py` for the round-trip and font checks.

| CPK ID | Records | English bytes | Widest label |
| --- | --- | ---: | ---: |
| 1262 | 662 names in 83 groups | 16,520 | 100 px |
| 1263 | 184 cast entries | 13,836 | 103 px |
| 1424 | 30 result titles | 544 | 71 px |

The pool reader keeps each group's ID, all 20 slots and the position of every empty slot. The cast reader copies each 56-byte parameter block unchanged. Both rebuild byte lengths with four-byte alignment. Titles use nine UTF-16 units apiece, including the terminator. Original reconstruction matches byte for byte, and reparsing and rebuilding English produces identical bytes.

Reviewed the 489 distinct pool names for repeated spellings. Some rare surnames have multiple possible readings and lack a pronunciation guide. The eight-letter limit on results requires short titles such as “Eternal” and “Polisher.” The pool and cast tables allow varying lengths on disk. The patch uses a 12-character editorial cap there. Runtime buffer sizes and the available screen width remain unconfirmed. Test named fighters, the dojo and the post-game title display before claiming hardware compatibility.
