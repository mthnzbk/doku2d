"""Lights in the Grove, a Doku2D tutorial checkpoint."""

import argparse
import sys
from pathlib import Path

from doku2d import Anchor, Area, AudioPlayer, Button, CharacterBody, Entity, Game, Key, Label, VirtualJoystick


PROJECT = Path(__file__).with_name('doku2d.toml')
SPAWN = (120, 180)

LIGHTS = ((250, 180), (460, 190), (470, 430))


class Player(CharacterBody):
    """The player sprite and its movement."""

    def physics_update(self, dt):
        self.velocity = self.input.get_vector() * 180
        self.move_and_slide()


class Light(Area):
    def __init__(self, position, collected):
        super().__init__(position=position, radius=14, color=(255, 220, 110))
        self.collected = collected
        self.taken = False
        self.z_index = 2

    def on_ready(self):
        self.body_entered.connect(self.collect)

    def collect(self, body):
        if isinstance(body, Player) and not self.taken:
            self.taken = True
            self.collected(self)
            self.destroy()


class Grove(Entity):
    def on_ready(self):
        self.score = 0
        self.lights = []
        self.level = None
        self.reset_level()
        self.status = self.game.add(Label(text=''))
        self.status.position = (24, 20)
        self.status.size = (400, 38)

        self.sound = self.game.add(AudioPlayer('res://chime.wav'))
        self.input.bind('save_grove', Key.F5, global_action=True)
        self.input.bind('load_grove', Key.F9, global_action=True)
        self.input.bind('reset_grove', Key.F2, global_action=True)
        if sys.platform == 'android':
            self.add_touch_controls()
        self.update_status()

    def collect_light(self, light):
        self.lights.remove(light)
        self.score += 1
        self.sound.play()
        self.update_status()

    def update_status(self):
        self.status.text = f'Lights: {self.score} / {len(LIGHTS)}'

    def make_lights(self, positions):
        for position in positions:
            self.lights.append(self.level.add(Light(position, self.collect_light)))

    def save(self):
        self.game.saves.save('grove', {
            'score': self.score,
            'position': list(self.player.position),
            'lights': [list(light.position) for light in self.lights if not light.taken],
        })

    def load(self):
        record = self.game.saves.load('grove')
        if record is None:
            return
        for light in self.lights:
            light.destroy()
        self.lights.clear()
        self.score = record['score']
        self.player.teleport(record['position'])
        self.make_lights(record['lights'])
        self.update_status()

    def update(self, dt):
        if self.input.is_action_just_pressed('save_grove'):
            self.save()
        if self.input.is_action_just_pressed('load_grove'):
            self.load()
        if self.input.is_action_just_pressed('reset_grove'):
            self.reset_level()
            self.update_status()

    def reset_level(self):
        if self.level is not None:
            self.level.close()
        self.level = self.game.create_scope()
        self.score = 0
        self.lights.clear()
        world = self.game.resources.load_map('res://level.tmj', collisions=True)
        self.level.add(world)
        self.player = self.level.add(Player(position=SPAWN, size=(20, 24), color=(102, 210, 200)))
        self.make_lights(LIGHTS)

    def add_touch_controls(self):
        stick = self.game.add(VirtualJoystick())
        stick.anchor = Anchor.BOTTOM_LEFT
        stick.offset = (24, -24)
        for caption, offset, callback in (
            ('Save', (-24, -26), self.save),
            ('Load', (-24, -84), self.load),
        ):
            button = self.game.add(Button(text=caption))
            button.anchor = Anchor.BOTTOM_RIGHT
            button.offset = offset
            button.pressed.connect(callback)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--frames', type=int)
    options = parser.parse_args()
    game = Game.from_project(PROJECT)
    game.add(Grove())
    game.run(max_frames=options.frames)


if __name__ == '__main__':
    main()
