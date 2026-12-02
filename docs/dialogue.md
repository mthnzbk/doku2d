# Dialogue

[TR](dialoguetr.md) · [Documentation](index.md)

**How do I let the player choose an answer?** Write the conversation in a `.dialogue` file and open it with `DialogueBox`. The box uses the active GUI theme and reveals the text one character at a time.

## First conversation

Run this from the repository root to open the bundled [harbor dialogue](../examples/assets/harbor.dialogue).

```python
from doku2d import DialogueBox, Game

game = Game(asset_root="examples/assets")
dialogue = game.add(DialogueBox(characters_per_second=45))
dialogue.continue_text = "Continue"
dialogue.start("res://harbor.dialogue")
game.run()
```

Enter or Space completes the text. Press again to advance. Answers appear underneath when the line is complete. Use the arrow keys to select one and Enter or the mouse to confirm it. Escape closes the conversation. Page Up and Page Down scroll long lines. Set `characters_per_second=0` to show the whole line immediately.

## The dialogue file

Copy this example into your own project's `assets/harbor.dialogue` and change
the first example to `asset_root="assets"`. Supply the two portrait images
or omit their declarations for a text-only conversation.

```text
@portrait "Harbor keeper" left "portraits/keeper.png"
@portrait "Lale" right "res://portraits/lale.png"

~ start
Harbor keeper: Will you carry the letter?
Lale: Who should I give it to?
Harbor keeper: To Ayla. She is waiting by the mill door.
- Yes => accepted
- No => END

~ accepted
Lale: I will follow the path and deliver it.
| I put the letter in my bag.
=> END
```

- `~ name` opens a section. If `start` exists, it is the default entry. Otherwise the first section is used. Pass `section="accepted"` to `dialogue.start(tree, section="accepted")` to open a particular section.
- `Speaker: Text` adds a spoken line. A line starting with `|` inserts a newline in the same speech box. Use plain text for unnamed narration.
- Place `- Answer => destination` at the end of a section. Use `=> destination` for an automatic jump and `END` to close the conversation.
- Declare `@portrait` before the sections. The portrait appears on the chosen side above the line. Relative image paths are resolved from the dialogue file's directory. `res://` uses the game's asset directory.
- Lines starting with `#` are comments. Section names must begin with a letter or underscore. Invalid destinations raise a load error with the relevant line number.

## Connect it to a game

Use `DialogueTree.load("res://harbor.dialogue", resources=game.resources)` to load once and call `dialogue.start(tree)` when an interaction opens the conversation.

| Signal | Arguments |
| --- | --- |
| `line_changed` | One `DialogueLine` |
| `choice_selected` | One `DialogueChoice`, which contains the text and destination |
| `event_triggered` | The event name |
| `finished` | No arguments |

Connect the game's own input to `dialogue.confirm()`, `dialogue.skip()`, `dialogue.choose(index)` and `dialogue.close()` as needed. The dialogue box keeps processing when `game.paused = True`. The game decides when to pause its world. [DialogueBox reference](api-reference.md#dialoguebox) · [DialogueTree reference](api-reference.md#dialoguetree)

## Conditions and events

```text
~ start
Ayla: Did you bring the letter?
- Hand it over => delivered [if has_letter]
- I will come back later => END

~ delivered
Ayla: Thank you.
@event letter_delivered
=> reward [if reward_ready]
=> END

~ reward
Ayla: Here is your reward.
```

With this file loaded into `tree`, pass a dictionary that the game can update when it receives a dialogue event.

```python
state = {"has_letter": True}

def handle_event(name):
    if name == "letter_delivered":
        state["has_letter"] = False
        state["reward_ready"] = True

dialogue.event_triggered.connect(handle_event)
dialogue.start(tree, state=state)
```

`[if flag]` and `[if not flag]` control choices and jumps. A missing flag is false. When several jumps are listed, the first matching one wins. The section ends if none matches. An `@event` attached to a line fires when the player confirms it. An event at the start of the section fires before the first line. The game can use the handler to change inventory, quest flags or rewards before the next branch runs.

## Save and resume a conversation

The following snippet assumes `flags` is the dictionary passed as the dialogue state. Read the chapter slot after it has been saved.

```python
game.saves.save("chapter", {"dialogue": dialogue.snapshot(), "flags": flags})

saved = game.saves.load("chapter")
flags = saved["flags"]
if saved["dialogue"] is not None:
    dialogue.restore("res://harbor.dialogue", saved["dialogue"], state=flags)
```

`snapshot()` returns a JSON-compatible dictionary or `None` if the conversation is closed. It stores the section, line, visible text progress, pause, selected answer and voice position. Events that already ran are preserved as completed. If a save occurs during a choice or event, the next update completes the pending step. Restore against the same dialogue tree because the snapshot refers to section names and line order. Put game flags and rewards in the same save slot.

## Expressions, pauses and voices

```text
@portrait Ayla left "portraits/ayla.png"
@portrait Ayla left "portraits/ayla_relieved.png" relieved

~ start
Ayla: You made it.
@expression relieved
@pause 0.4
@voice "voice/ayla_arrival.ogg"
Ayla: Can you close the door?
```

`@expression`, `@pause` and `@voice` apply to the preceding line. The pause is measured in seconds and happens before the typewriter and voice start. Advancing stops the previous line's voice. Voice playback uses the `SFX` bus by default. Set `dialogue.voice_bus` to route it elsewhere or `dialogue.voice_enabled = False` to open new lines silently.

## Translations and game values

```text
~ start
Ayla: [tr harbor.greeting] Welcome, {player_name}.
- [tr harbor.give] Deliver {letter_count} letters => END [if has_letter]
- See you later => END
```

Put `[tr key]` at the beginning of a line or answer. The following text is the fallback when the key is missing. Load catalogs with `game.localization.load_catalog(...)` or project settings. Changing `game.locale` updates an open conversation.

```python
box.start("res://harbor.dialogue", state={
    "player_name": "Lale", "letter_count": 2, "has_letter": True,
})
```

Simple placeholders such as `{player_name}` read from `state`. Use the same placeholders in the translated text. Missing values stay visible in braces. Write `{{` and `}}` for literal braces. Read raw text from `box.line.text` and the data in `box.choices`. Use `box.display_text` and `box.choice_text(choice)` for resolved text. [Localized GUI](gui.md#localized-interfaces)

## Preview and test a conversation

Run this command from a repository checkout with Doku2D installed. The two sample catalogs let you switch the dialogue language in the preview.

```powershell
python -m doku2d.dialogue examples/assets/preview.dialogue --assets examples/assets --locale en --fallback en --catalog tr=locale/dialogue-tr.json --catalog en=locale/dialogue-en.json
```

Select a section and choose **Bölümü oynat** (Play section). Toggle flags to see how answers and jumps change. The warnings list gives the source line of missing portrait and voice assets. You can preview the affected lines. **Konumu kaydet** (Save position) and **Kayıttan sürdür** (Resume from save) work within the current preview session.

The same file is available in **Diyalog önizleme** (Dialogue preview) after running `python -m examples.gallery`. Use **Dil** (Language) to update the current dialogue. Missing translations list the file, line and key. **Değerleri uygula** (Apply values) copies the names and numbers from the JSON field into the open conversation.

**Denetle** (Analyze) finds sections that are unreachable from the selected entry and conditions under which every answer might be unavailable. It analyzes the file's conditions. Python event handlers can still change the live state. Select a warning to open the section with example conditions. **Harita** (Graph) shows sections and their connections. The preview refreshes when you save the file. [Preview fixture](../examples/assets/preview.dialogue)

## Timers, locked answers, input and shared conversations

```text
~ gate
Guard: Wait…[pause=0.3] [shake]The gate is closing![/shake]
@timeout 12 closed
- Enter the code => code [if has_letter] [locked "Bring the letter first"]
- Step back => closed

~ code
Guard: Enter the two-digit code.
@input gate_code number "Gate code" 10 99
=> shared [if gate_code == 42]
=> closed

~ shared
Guard: The lighthouse keeper can show you the way.
@call "shared-keeper.dialogue" greeting END

~ closed
Guard: We are closed for the day.
=> END
```

- Use `[locked "..."]` to show an answer with a lock reason when its condition is false.
- `@timeout seconds section` counts down after the final line has been revealed. The timer and the return point of a called conversation are saved.
- `@input` stores the answer in the mutable `state` dictionary. For `text`, bounds are character counts. For `number`, they are numeric limits. Conditions can compare JSON values with `==` or `!=`.
- In `@call`, the final name is the return section. The called file's path is relative to the caller. For this example, place `shared-keeper.dialogue` beside the caller. Start it with `~ greeting`, add a line and finish it with `=> END`. `END` ends the current nested conversation.
- Inline `[pause=0.3]` pauses the typewriter within the line. Built-in RichLabel effects such as `[shake]` and `[wave]` work in dialogue text.
- `box.history` contains confirmed lines and selected answers. Attach the ready-made `DialogueHistory(box)` control to show them in the UI.
- `SpeechBubble(npc, tr("npc.greeting", default="Hello!"))` attaches a short line to a world entity. Call `say(...)` to open a new line.
