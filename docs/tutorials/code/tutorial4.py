"""Lights in the Grove, a Doku2D tutorial checkpoint."""

import argparse
from pathlib import Path

from doku2d import Game, CharacterBody


PROJECT = Path(__file__).with_name('doku2d.toml')
SPAWN = (120, 180)


class Player(CharacterBody):
    """The player sprite and its movement."""

    def physics_update(self, dt):
        self.velocity = self.input.get_vector() * 180
        self.move_and_slide()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--frames', type=int)
    options = parser.parse_args()
    game = Game.from_project(PROJECT)
    game.add(game.resources.load_map('res://level.tmj', collisions=True))
    game.add(Player(position=SPAWN, size=(20,24), color=(102,210,200), name="Player"))
    game.run(max_frames=options.frames)


if __name__ == '__main__':
    main()
