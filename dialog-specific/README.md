# Dialog specific

Everything about single dialog lines goes here.

- `mindflayer_dialog.txt`: every line that only plays when a character is a full mind flayer. Sorted by act, then companion talks in the endgame, endgame and epilogue. Before the endgame it also lists options you lose as a mind flayer.
- `drow_dialog.txt`: every line that only plays for a drow, in four parts: Lolth-sworn drow, Seldarine drow, any drow and half-drow. Each part is sorted by act.
- `mindflayer_dialog_checks.tsv`: which dialogs check for a mind flayer, on whom, and how often.
- `tadpole_dialog_checks.tsv`: which dialogs check the tadpole flags and tags, and whether they look at the speaker or the whole party.

In the two txt files every line comes with up to 3 lines that lead up to it, the replies after it, and the developers' own writer notes where there are any.

## Cut content

Both txt files cover the game's whole dialog data, also lines you can't reach anymore. Cut content is marked:

- "unreachable": nothing in its dialog leads to that line
- "not in the dialog bank": the game can't start that dialog at all (77 dialogs are like this, none of them have mind flayer or drow lines)
- "no text": a text slot with no English text, usually a silent action
- text in |pipes|: placeholder text the developers left in, mostly in the epilogue

No mind flayer or drow line turned out to be unreachable or in a dialog the game can't start.

All of it comes from the game's own files (patch 8, hotfix 11). The scripts that made them are in [tools](../tools). Text belongs to Larian, it's here so people can look things up.
