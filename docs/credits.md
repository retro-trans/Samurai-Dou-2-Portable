# Staff roll review

Entry 5591 contains 205 records. All 205 were read and mapped in source order, in groups of 80, 80 and 45. Each record includes a vertical position followed by left, center and right CP932 strings. The English copy preserves every position, column, blank cell and the LOGO_0 command at row 202.

## Accuracy and editorial choices

The Japanese disc controls row order, role descriptions and attribution. Cross-checked romanizations against [GameFAQs cast and staff](https://gamefaqs.gamespot.com/ps2/915115-way-of-the-samurai-2/credit) and [MobyGames credits](https://www.mobygames.com/game/18966/way-of-the-samurai-2/credits/ps2/). The latter helped correct rows 45, 53, 59, 60, 68, 79, 89, 196 and 198. Row 58 keeps Sugihara as printed in the PSP source. Row 99 uses [Yasumichi Kushida](https://artist.cdjournal.com/a/kushida-yasumichi/870447). Roles 90, 99, 106 and 109 follow the disc and project character names where outside cast lists differ. Row 93 abbreviates the given name and province title. Row 152 shortens the title in the left column.

Some romanizations remain tentative, especially the location in 109, publishing and sales staff in 176–189 and manual team in 192–194. The respective credits have no phonetic guides.

## Verification

The source and English tables both round-trip exactly under tools/credits.py, with identical 32,808-byte length. The maximum measured widths are 184, 386 and 182 pixels for left, center and right. The test uses estimated limits of 210 pixels per side and 440 centered. The ending still needs an in-game check for spacing and scrolling.

Reviewed a decoded contact sheet of the 97 associated str1 through str97 BPM graphics, entries 5592–5688. They show in-game scenes with incidental signs and props. No separate staff text overlays were visible. Kept them intact.
