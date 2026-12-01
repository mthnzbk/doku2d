"""A label that follows input bindings and the active input device."""
from .text import Label
from .theme import box, disk, label, texture


class InputHint(Label):
    def __init__(self, action, *, caption='', icons=None, name=None):
        super().__init__(name)
        self.action = action
        self.caption = caption
        self.icons = dict(icons or {})
        self.process_mode = 'always'

    def update(self, dt):
        hint = self.input.binding_hint(self.action)
        text = f'{hint}  {self.localize(self.caption)}'.rstrip()
        if self.text != text:
            self.text = text

    def render(self, target, states):
        hint = self.input.binding_hint(self.action) if self.input is not None else None
        image = self.icons.get(hint)
        if image is not None:
            image = self.game.resources.get_texture(image)
            size = min(24, self.size.y)
            texture(target, states, image, (2, (self.size.y-size)/2, size, size))
            label(target, states, self, self.localize(self.caption),
                  (size+6, 0, max(0, self.size.x-size-6), self.size.y))
            return
        if not self.text.startswith('Gamepad '):
            super().render(target, states)
            return
        y = self.size.y/2
        box(target, states, (2, y-7, 21, 14), self.theme.surface, self.theme.border, radius=5)
        box(target, states, (6, y-1, 6, 2), self.theme.text)
        box(target, states, (8, y-3, 2, 6), self.theme.text)
        disk(target, states, (17, y), 2, self.theme.accent)
        label(target, states, self, self.text, (30, 0, max(0, self.size.x-30), self.size.y))
