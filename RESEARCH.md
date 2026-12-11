# How tadpoles work in BG3

Notes on the whole tadpole system: who gets what, what is tracked per character and what counts for the whole party. Everything here comes from the game's own files (patch 8, hotfix 11) and real save games, not from guessing. How it was checked is at the bottom.

In the files the dream visitor is called "Daisy". Flags and tags are written like in the game files.

## Short answers

- **Does everyone get the first power when one character eats a tadpole?** Yes. Every party member who accepted the tadpole powers gets Illithid Persuasion for free the moment anyone eats the first one. Your own character always accepts automatically.
- **Does that free power count as "using" tadpoles?** No. The game marks a character with `TADPOLE_ASSIGNED` only when you pick a power in the tree yourself. The free Illithid Persuasion doesn't set it. Checked in saves, see below.
- **Can Astarion eat everything while Tav stays clean?** Mostly. Tav's own checks look at Tav. As long as you never spend a point on Tav, Tav gets the free "no" in the Emperor scene and in the other places that check it. A handful of lines look at the whole party instead, listed below.
- **Astral tadpole?** The half illithid form only goes to whoever uses it. Most reactions check the character you talk with. A few Emperor and dream visitor lines only check "someone in the party ate it".

## How it unlocks, step by step

1. **Start of the game.** Every party member gets the `ILLITHID` tag (the tadpole in their head). Most "use your tadpole" dialog options and the Act 2 to Act 3 scenes check this tag. Eating tadpoles doesn't change it.
2. **First dream (`NIGHT_DaisyDream1`).** Sets `DB_GLO_DaisyUnlocked`. From now on:
   - your own character accepts the powers automatically, and also accepts the astral tadpole later (`GLO_Daisy_State_AstralIndividualAccepted`)
   - Astarion, Gale and Minthara accept by default (`DB_TadpolePowers_UnlockedByDefault`)
   - every other companion gets `TADPOLE_REFUSAL` until you talk them into it. Karlach, Lae'zel, Minsc, Shadowheart and Wyll have dialogs that can do that (`GLO_Daisy_State_IndividualAccepted`)
   - before this dream, trying to eat a tadpole only gives "the tadpole is not ready"
3. **First tadpole eaten.** The first time a character who accepted uses a tadpole jar, the dream visitor talks to them (`GLO_Tadpole_Consume`). After that:
   - that character gets `GLO_Tadpole_Event_FirstConsumed` and one point
   - any other tadpole jars in the party's inventories are eaten too, and their points also go to that first character
   - the power tree opens for the whole party (`DB_GLO_TadpoleTreeEnabled`, global flag `GLO_Tadpole_State_TreeUnlocked`)
4. **Tree opens for everyone who accepted.** For each of them: the tadpole button turns on, they get one point and Illithid Persuasion right away, and the tag `TADPOLE_TREE_UNLOCKED`. This is the "everyone gets the first perk" part.
5. **Every tadpole after that.** The script turns a tadpole jar into a point for the party member who receives it, and the jar is gone. So whoever picks it up gets the point. A point that is never spent doesn't mark anyone.
6. **Picking a power yourself.** The first time a character picks a power in the tree, the game fires `TadpolePowerAssigned`. That sets `TADPOLE_ASSIGNED` on that character and the global flag `GLO_Tadpole_State_PartyUsedPowers`.

## The free power doesn't count, checked in saves

The game keeps a database `DB_TadpolePowerAssigned(character, first power picked)` that is only filled by the event in step 6, next to `DB_GLO_TadpoleTreeEnabledForPlayer` for everyone who got the free power in step 4. From two real saves:

| Save | Got the free Illithid Persuasion | Picked a power themselves (`TADPOLE_ASSIGNED`) |
| --- | --- | --- |
| Playthrough A | 6 characters, Gale, Wyll and 4 others | only 2, one picked Concentrated Blast, Wyll picked Force Tunnel |
| Playthrough B | 3 characters, Gale and 2 others | only 1 (Concentrated Blast) |

If the free power counted, all of them would be listed with Illithid Persuasion as their first power. None are.

## What is per character and what is party wide

Per character (the game checks the character you're talking with, or the one acting):

| What | Set when | Used for |
| --- | --- | --- |
| `TADPOLE_ASSIGNED` tag | you pick a power yourself | forced Wisdom roll at the astral tadpole offer, Netherbrain final choice (evil endings), dream visitor "use your illithid potential" bark, a Karlach and a Shadowheart line about themselves |
| `GLO_Tadpole_Event_FirstConsumed` | this character ate their first tadpole | companion reactions to you: Astarion, Gale, Karlach, Lae'zel, Minthara, Wyll, and the Act 3 windmill mind flayer ("just like you did before") |
| `TADPOLE_TREE_UNLOCKED` tag | got the free power | the game's own debug setup |
| `TADPOLE_REFUSAL` tag | companion refused | blocks eating tadpoles and using the tree |
| tadpole points and powers | eating, picking powers | the power tree |
| `PARTIAL_CEREMORPH` tag | used the astral tadpole | 25 dialogs, mostly companions reacting to you, Emperor, Raphael, endgame |
| `GLO_Tadpoled_UsedToday1` | used the tadpole in a conversation | once per long rest, per character |
| `GLO_TadpoledCount1` to `6` | each tadpole use in conversation | 6 rising narrator lines ("a shiver runs across your mind..."), Jaheira notices at 3 or more |

Party wide (anyone in the party counts):

| Flag | Set when | Checked in |
| --- | --- | --- |
| `GLO_Tadpole_State_TreeUnlocked` | first tadpole eaten by anyone | 5 companion topics about tadpole powers (Karlach, Lae'zel, Minsc, Shadowheart, Wyll) |
| `GLO_Tadpole_State_PartyUsedPowers` | anyone picked a power | 1 dream visitor line at camp ("I see you've been using the powers") |
| `GLO_Tadpoled_PartyUsed` | anyone used the tadpole in a conversation | the Act 1 Voice of the Absolute scene (2 versions) |
| `GLO_Tadpole_Event_AstralTouchedTadpoleEaten` | anyone ate the astral tadpole | 4 dialogs: the Emperor after Orpheus, using the astral tadpole, 2 dream visitor camp scenes |
| `GLO_Tadpole_State_ReceivedAstralTadpole` | the party got the astral tadpole | 8 dialogs |

The full list, dialog by dialog, is in [dialog-specific/tadpole_dialog_checks.tsv](dialog-specific/tadpole_dialog_checks.tsv).

## Using the tadpole in conversations

The "use your tadpole" options in dialogs are separate from the power tree. They need the `ILLITHID` tag, which everyone has, and work once per long rest per character. If the speaker already used theirs today, they can borrow it from a party member standing close enough (`GLO_TadpoleSharing`). The one whose tadpole was used gets marked for the day.

Each use moves that character's own counter up one step (`GLO_TadpoledCount1` to `6`), with a new narrator line each time. All of this is per character. There's old code that also counted tadpole power casts in combat, but it only lists a power from early access, so casting today's powers doesn't move the counter.

## The Emperor's astral tadpole

- After the Orpheus fight the Emperor hands it to the character talking with him (`INT_EmperorRevealed_AfterOrpheus`).
- If that character has `TADPOLE_ASSIGNED`, the only "no" is a Wisdom roll ("No, I won't do it."). Without the tag they get "Actually, I'd rather not." and the stomp option.
- When this scene starts by itself, the game picks the first party member in its list. That's what the mod in this repo changes.
- You can eat it right there (sets the party wide `AstralTouchedTadpoleEaten`) or keep it. There's only one.
- Later only someone with `GLO_Daisy_State_AstralIndividualAccepted` can use it. Your own character has it automatically, companions get it through their dialogs.
- Using it gives only that character the `TAD_PARTIAL_CEREMORPH` status, the `PARTIAL_CEREMORPH` tag, the look, 6 extra points and 6 powers for free.

## Turning into a full mind flayer

There are two ways for the party:

- **The endgame tadpole.** At the end of the game you can use the special tadpole to transform. The dialog sets `END_General_Event_DialogFullCeremorph` and the script puts the `MIND_FLAYER_FORM` status on that character.
- **The spell `Shout_MindFlayerForm`.** It puts the exact same `MIND_FLAYER_FORM` status on whoever casts it. Normal players only get it through mods or the console.

The story doesn't care which way you used. `Act3c_END_Misc` has a rule that runs when anyone gets `MIND_FLAYER_FORM`, from anything except the Thrall of the Absolute game over:

- that character gets the `FULL_CEREMORPH` tag
- the endgame tadpole is taken off the map and `END_General_State_SupremeTadpoleAvailable` is cleared
- the first character to get the tag becomes the party's mind flayer (`DB_END_General_PartyMindFlayer`). They get the finished crown controller item (`S_END_CrownController_Complete`) bound to them, and the global flags `END_General_State_PartyMemberIsMindFlayer` and, for your own character, `END_General_State_PlayerIsMindFlayer` are set. For Karlach it's `END_General_State_CompKarlachIsMindFlayer`.

None of this is undone when the form ends. It doesn't break a save, people do it in normal runs, the game just treats that character as a mind flayer from then on. The tadpole flags (`TADPOLE_ASSIGNED`, first consumed, points, the tree) are not touched by it.

The civilian versions (`Shout_LOW_MindFlayerFormCivilian`, `Shout_END_MindFlayerFormCivilian`) use other statuses that the story only reacts to for specific Lower City NPCs. They change your look but give none of the mind flayer passives.

### What reacts to it before the endgame

All 9,371 dialogs (`Gustav.pak` and `Shared.pak`) were scanned for checks on `FULL_CEREMORPH`, the `MINDFLAYER` tag and the `END_General_State_*MindFlayer` flags. 79 dialogs check them. 64 of those are endgame or epilogue dialogs (`END_` and `EPI_`), and 10 more are the companions' `InPartyEND` dialogs, which the game only uses in the endgame (`DB_END_General_InPartyDialogs`). 2 are generic combat barks for real mind flayer enemies. What's left:

| Where | What happens if the character you talk with has `FULL_CEREMORPH` |
| --- | --- |
| Withers, "Can you help me change my class?" | "Most impossible, for thou art illithid." No respec. |
| Karlach, "Can I kiss you?" | the option is gone |
| Magic mirror | can't use it to change your looks (`GLO_MagicMirror`) |
| Githyanki creche, zaith'isk | its leftover statuses are removed (`Act1b_CRE_GithInfirmary`) |
| Thrall of the Absolute game over | a different line |

The mind flayer form also has the `MINDFLAYER` tag, which counts as a telepath (`QRY_IsTelepath`). The only script that asks is the crime interrogation, about the guard, not about you. The "became a mind flayer" ending achievement checks `END_General_State_PlayerIsMindFlayer` at the end.

So outside the endgame, transforming one character costs you respec at Withers and the magic mirror for that character, and Karlach's kiss option if it's the one romancing her. Everything else waits for the endgame, where the game already handles a party member who's a mind flayer before the choice (there are lines like `RejectedOrpheus_AlreadyMindFlayer`).

The full list is in [dialog-specific/mindflayer_dialog_checks.tsv](dialog-specific/mindflayer_dialog_checks.tsv). Every line itself, with the replies that follow, is in [dialog-specific/mindflayer_dialog.txt](dialog-specific/mindflayer_dialog.txt).

## The tadpole button

Each character's tadpole button is set on its own with `SetTadpoleTreeState(character, state)`. From how the scripts use it: `0` when the tree isn't open yet or the character has no tadpole, `1` when the character refused, `2` when it's open. The game sets it again when a character becomes active, so a mod that changes it has to keep setting it. There's a debug text event `tadui <state>` for the host character.

## The power tree

26 powers. Illithid Persuasion is the root, a power opens when any one power next to it is taken. 10 need the half illithid form (`NeedsHalfIllithidToUnlock` in `TadpolePowersTree.lsx`).

| Power | Needs one of | Half illithid |
| --- | --- | --- |
| Illithid Persuasion | | |
| Psionic Overload, Peace Breaker, Force Tunnel, Concentrated Blast, Transfuse Health | Illithid Persuasion | |
| Stage Fright | Psionic Overload, Displacer Beast | |
| Drain Ability | Psionic Overload, Imperil | |
| Luck of the Far Realms | Peace Breaker, Expertise | |
| Charm | Peace Breaker, Psionic Dominance | |
| Displace | Force Tunnel, Black Hole | |
| Repulsor | Force Tunnel, Levitate | |
| Cull the Weak | Concentrated Blast, Mind Blast | |
| Psionic Backlash | Concentrated Blast, Mind Sanctuary | |
| Shield of Thralls | Transfuse Health, Freecast | |
| Perilous Stakes | Transfuse Health, Absorb Intellect | |
| Displacer Beast | Stage Fright, Absorb Intellect | yes |
| Imperil | Drain Ability, Expertise | yes |
| Expertise | Luck of the Far Realms, Imperil | yes |
| Psionic Dominance | Charm, Black Hole | yes |
| Black Hole | Displace, Psionic Dominance | yes |
| Levitate | Repulsor, Mind Blast | yes |
| Mind Blast | Cull the Weak, Levitate | yes |
| Mind Sanctuary | Psionic Backlash, Freecast | yes |
| Freecast | Shield of Thralls, Mind Sanctuary | yes |
| Absorb Intellect | Perilous Stakes, Displacer Beast | yes |

## Tips for "one character eats, the rest stay clean"

- Let the eater (say Astarion) eat the first tadpole. Tav will still get the free Illithid Persuasion and the button, that can't be avoided without a mod. It doesn't mark Tav.
- Never spend a point on Tav. Tadpoles Tav picks up after the tree opens become points on Tav, that's fine as long as they stay unspent. Hand jars to the eater before the tree opens, or pick them up with the eater.
- Using the tadpole in conversations with Tav doesn't set `TADPOLE_ASSIGNED`, but it does move Tav's own counter and narrator lines up.
- Talk to the Emperor after the Orpheus fight with Tav, or use the mod in this repo.
- Give the astral tadpole to the eater if you want the half illithid form on them.

## What a mod could still do

Ideas, not built yet:

1. **Keep a character fully out of the tree.** Stop the automatic acceptance for your own character (or anyone you pick), so they don't get the free power or the button and can't eat tadpoles. Doable with Script Extender by removing the acceptance right after the game adds it.
2. **Turn the tadpole button off** for characters who never took a tadpole, with `SetTadpoleTreeState`. Done in version 1.1 of the mod in this repo, only for Tavs since 1.1.1. It sets the state again after each place the game sets it. State 0 doesn't remove the button from the hotbar, it shows "you don't have a tadpole", same as before the first tadpole is eaten. It doesn't touch the `ILLITHID` tag.
3. **Pick the speaker** for the astral tadpole scene. Done, version 1.0.

There's no Osiris query for how many tadpole points a character has. The game only offers `GetTadpolePowersCount` (powers owned, the free one counts as 1) and `HasTadpolePower`. That's why the mod also records every `PROC_AddTadpolePoint` it sees.
4. **Party wide lines.** The few global flags above can't become per character without editing the dialogs themselves, which would clash with other mods and game updates. Not worth it for 1 to 5 lines each.

## How this was checked

- Story scripts: `GLO_Tadpole`, `GLO_Tadpole_PostEA`, `GLO_TadpoleSharing` and `Act2b_INT_EmperorRevealed`, compared against the current `Gustav.pak`. None of the hotfix paks change them.
- Stats and the power tree from `Shared.pak` and `Gustav.pak`.
- All 9,220 dialogs in `Gustav.pak` scanned for every flag and tag with tadpole, illithid, ceremorph, daisy or absolute in the name, and whether the check is on a speaker or the whole party. Flag and tag names come from the game's own Flags and Tags folders.
- Osiris databases read straight out of save games (`StorySave.bin`).
- Not checked: the engine side, like exactly what the UI does for each button state. That part isn't in any data file.

The tools are in [tools](tools): `scan_dialogs.py` for the dialog scan, `scan_mindflayer.py` for the mind flayer checks, `export_dialog_lines.py` for the mind flayer and drow lines as text and `StoryDump` for reading save databases, flag names and every id used in the world data. They need LSLib's Divine.exe to unpack the game files first.

The source code is public. See LICENSE for what you can do with it.
