# Dialogue

[TR](dialoguetr.md) · [Documentation](index.md)

**How do I let the player choose an answer?** Put the conversation in a `.dialogue` file. Pass the resulting tree to a dialogue box.

```python
from doku2d import DialogueBox, DialogueTree

tree = DialogueTree.load('res://harbor.dialogue', resources=game.resources)
box = game.add(DialogueBox())
box.start(tree)
```

The repository's [harbor dialogue](../examples/assets/harbor.dialogue) and [preview dialogue](../examples/assets/preview.dialogue) are complete syntax examples. Keep asset paths relative to their conversation file. A named section can contain lines, answer choices and links to other sections. Use a short branch first and confirm both answers lead to an existing section.

Save this as `assets/harbor.dialogue` to try the first snippet:

```text
~ start
Keeper: Will you carry this letter?
- Yes => accepted
- No => END

~ accepted
Keeper: Thank you.
=> END
```

Enter or Space reveals the current line and then advances it. Use the arrow keys and Enter, or the mouse, to choose an answer. Escape closes the box. Use `characters_per_second=0` for immediate text.

## Logic, presentation and storage

- Use conditions to hide or disable choices, events to notify the game and values to format text. The engine handles the dialogue flow. Inventory, quest flags and other game rules belong to the game.
- Add a portrait and choose a side for it. Set a typewriter speed, a delay or a pause per line. `@expression`, `@pause` and `@voice` apply to the preceding line. Choose the voice bus with `voice_bus`.
- Supply translated strings through `game.localization`. Change `game.locale` while a conversation is open. Use the same dialogue tree with different catalogs.
- Keep a `DialogueHistory` to show past lines and selected replies. Create a checkpoint to save the active conversation. Load the matching tree and state when restoring it.
- Timed choices, locked answers, player text entry and shared sections work in the same format. A `SpeechBubble` can display dialogue close to a world object. [DialogueBox reference](api-reference.md#dialoguebox) · [DialogueTree reference](api-reference.md#dialoguetree)

## Test and preview

Run the preview with a real file from the repository:

```sh
python -m doku2d.dialogue examples/assets/preview.dialogue
```

Use the preview to follow branches, inspect missing translations or assets and switch the active language. The branch graph helps spot unreachable sections or states where every choice is unavailable. [Preview source example](../examples/assets/preview.dialogue)
