# Emperor Tadpole Speaker

Small Script Extender mod for Baldur's Gate 3, plus some notes on how tadpoles are tracked per character.

At the end of Act 2, after the Orpheus fight, the Emperor gives you the astral tadpole. If you used tadpole powers before, your hand reaches for it on its own and you need a Wisdom check to say no. I wanted one companion to eat all the tadpoles while Tav stays clean, so I looked into how the game decides who gets that check.

## How it works in the game

The check is already per character. Eating tadpoles with someone else doesn't affect Tav.

In the dialog `INT_EmperorRevealed_AfterOrpheus` the options look like this:

| Option | Shows when the speaker |
| --- | --- |
| No, I won't do it. (Wisdom check) | has `TADPOLE_ASSIGNED` |
| Actually, I'd rather not. | doesn't have `TADPOLE_ASSIGNED` |
| Drop it on the ground and stomp on it. | doesn't have `TADPOLE_ASSIGNED` |

`TADPOLE_ASSIGNED` is set in `GLO_Tadpole_PostEA` the first time a character picks a power in the illithid tree, and only on that character. Eating a tadpole gives that character a point. Spending it on a power is what sets the tag.

When the first tadpole is eaten, everyone who accepted the powers gets Illithid Persuasion for free, your own character included. That free power doesn't set the tag, save games confirm it.

The whole tadpole system is written up in [RESEARCH.md](RESEARCH.md).

Other things that are per character too:

- tadpoles eaten and the "first consumed" flag
- the powers you pick
- the astral tadpole and the half illithid form

Some things are party wide. The first tadpole anyone eats unlocks the illithid tree for the whole party (`DB_GLO_TadpoleTreeEnabled`, `GLO_Tadpole_State_TreeUnlocked`, `GLO_Tadpole_State_PartyUsedPowers`). Companions who refused the tadpole get `TADPOLE_REFUSAL` and can't use powers.

The Act 2 to Act 3 stuff (the night ambush, the Absolute pain countdown, "get in the portal") checks the `ILLITHID` tag. Every party member has that from the start because everyone has a tadpole in their head, so eating tadpoles doesn't change any of it.

## The catch

The check is on whoever talks to the Emperor. If you click on him, that's the character you have selected, so pick one who never unlocked a power.

If the scene starts on its own, the game just takes the first character in its player list. There's even a note in the script saying this should be done properly. So it can pick the companion who ate everything, and then you get the forced check.

## What the mod does

When the scene starts on its own, the mod starts it first with a better speaker:

1. your own character, if they never unlocked a power
2. any other party member who never unlocked a power

If nobody fits, or none of them can talk right now, the game picks like it always does. Clicking on the Emperor yourself isn't changed.

It doesn't edit any game files or dialogs, it only picks the speaker. Not tested in a full playthrough yet, so tell me if the scene still picks the wrong character. The Script Extender console prints a line starting with `[EmperorTadpoleSpeaker]` when it steps in.

## Install

1. Install [Norbyte's Script Extender](https://github.com/Norbyte/bg3se).
2. Put `EmperorTadpoleSpeaker.pak` in `%LOCALAPPDATA%\Larian Studios\Baldur's Gate 3\Mods`.
3. Enable it in your mod manager.

It's safe to add to an existing save. It only matters at the end of Act 2.

## Build

`build.ps1` packs `src` into `build\EmperorTadpoleSpeaker.pak` with LSLib's Divine.exe. Pass `-Divine <path>` if yours is somewhere else.

The source code is public. See LICENSE for what you can do with it.
