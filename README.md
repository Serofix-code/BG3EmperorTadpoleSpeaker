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

It does two things. Neither edits game files or dialogs.

### Tadpole powers off for Tavs who never took a tadpole

When the first tadpole is eaten, the game turns the tadpole powers on for everyone who accepted them, Tav included, and gives them Illithid Persuasion for free. The mod sets the tadpole button back to how it looks before anyone ate a tadpole ("you don't have a tadpole") on Tavs who never took one, and turns it on again as soon as they do.

The button itself stays on the hotbar. The game doesn't let a script remove it, this is the closest it gets.

Only characters you made yourself count as Tavs: your Tav or Dark Urge, other players' Tavs and hirelings. The origin companions (Astarion, Gale, Karlach, Lae'zel, Shadowheart, Wyll, Jaheira, Minsc, Minthara, Halsin) are left alone, so you can still give them tadpoles like normal.

It doesn't remove the tadpole itself. The `ILLITHID` tag that Moonrise Towers and other places check is never touched, so the Absolute's followers still let you in.

A Tav counts as having taken one when they:

- ate a tadpole
- got a tadpole point (after the tree is open, picking up a tadpole jar gives the point straight to whoever picked it up)
- picked a power in the tree
- used the astral tadpole

This also works on existing saves. Tavs who already ate one keep their button. If you used 1.1.0, which also changed companions, 1.1.1 gives each companion the game's own state back the next time they're in the party. The one case the mod can't see in an old save is a character whose only tadpoles came from picking up jars, without ever spending a point. Use the console command below for them.

So if you want Tav to stay clean, pick up tadpole jars with the character who eats them.

Script Extender console commands, for the character you have selected:

- `!tadpolebutton show` turns the powers on
- `!tadpolebutton hide` turns them off no matter what, also works on companions
- `!tadpolebutton list` prints every party member, whether they're a Tav and whether they count

### Speaker for the Emperor's astral tadpole

When the scene starts on its own, the mod starts it first with a better speaker:

1. your own character, if they never unlocked a power
2. any other party member who never unlocked a power

If nobody fits, or none of them can talk right now, the game picks like it always does. Clicking on the Emperor yourself isn't changed.

Not tested in a full playthrough yet, so tell me if something doesn't work. The Script Extender console prints lines starting with `[EmperorTadpoleSpeaker]` when the mod does something.

## Install

1. Install [Norbyte's Script Extender](https://github.com/Norbyte/bg3se).
2. Put `EmperorTadpoleSpeaker.pak` in `%LOCALAPPDATA%\Larian Studios\Baldur's Gate 3\Mods`.
3. Enable it in your mod manager.

It's safe to add to an existing save.

## Build

`build.ps1` packs `src` into `build\EmperorTadpoleSpeaker.pak` with LSLib's Divine.exe. Pass `-Divine <path>` if yours is somewhere else.

The source code is public. See LICENSE for what you can do with it.
