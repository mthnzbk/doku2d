import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from sfml.graphics import Image, Texture
from sfml.window import Event

from doku2d import (Canvas, CircleMask, Color, Entity, FogOfWar, Game, HingeJoint,
                    LayeredNavigation, MapData, Path2D, PhysicsMaterial, ReflectionSurface,
                    RigidBody, Sprite, StaticBody, TileMap, TileSet)


class RC4Features(unittest.TestCase):
    def test_scoped_tasks_keep_shared_assets_and_release_on_close(self):
        with tempfile.TemporaryDirectory() as directory:
            Path(directory, 'entry.txt').write_text('example', encoding='utf-8')
            game = Game(project_root=directory)
            self.addCleanup(game.close)
            first, second = game.create_scope(), game.create_scope()
            first.preload('entry.txt')
            second.preload('entry.txt')
            called = []

            async def sequence():
                await game.wait(1)
                called.append(True)

            task = first.spawn(sequence())
            game.update(.1)
            first.close()
            self.assertTrue(task.done)
            self.assertFalse(called)
            self.assertEqual(game.resources.cache_info['text'], 1)
            second.close()
            self.assertEqual(game.resources.cache_info['text'], 0)

    def test_local_tiles_and_joints_do_not_rebuild_unaffected_bodies(self):
        game = Game()
        self.addCleanup(game.close)
        tiles = TileSet(Texture.from_image(Image.create(16,16,Color.WHITE)), tile_size=(16,16))
        tiles.set_solid(0)
        world = TileMap(tile_set=tiles)
        layer = world.add_layer('Ground')
        for cell in ((0,0),(20,0)):
            layer.set_cell(cell, 0)
        world.enable_collisions()
        game.add(world)
        game.flush_deferred()
        untouched = next(body for body in world.colliders if body.tile_cell == (20,0))
        layer.erase_cell((0,0))
        game.update(1/60)
        self.assertEqual(world.colliders, (untouched,))
        door = game.add(RigidBody(position=(320,40), physics_material=PhysicsMaterial(.2,.1)))
        hinge = game.add(HingeJoint(untouched, door, anchor=(328,24)))
        game.remove(door)
        self.assertIsNone(hinge.game)

    def test_isometric_projection_layer_links_and_fog(self):
        world = TileMap(MapData(size=(6,4), tile_size=(32,16), orientation='isometric'))
        world.add_tileset(TileSet(Texture.from_image(Image.create(32,16,Color.WHITE)), tile_size=(32,16)))
        ground, bridge, wall = (world.add_layer(name) for name in ('Ground','Bridge','Wall'))
        ground.fill((0,0,6,4),0)
        bridge.fill((1,2,4,1),0)
        wall.set_cell((2,2),0)
        game = Game()
        self.addCleanup(game.close)
        game.add(world)
        self.assertEqual(world.world_to_map(world.map_to_world((3,2))), (3,2))
        navigation = LayeredNavigation(world)
        navigation.add_layer('floor', walkable='Ground')
        navigation.add_layer('bridge', walkable='Bridge')
        navigation.connect(('floor',1,2), ('bridge',1,2))
        self.assertIn(('bridge',1,2), navigation.find_path(('floor',3,2), ('bridge',3,2)))
        fog = game.add(FogOfWar(world, lambda:world.map_to_world((1,2)), radius=4, blocked_layers='Wall'))
        self.assertIn((2,2), fog.visible_cells)
        self.assertNotIn((3,2), fog.visible_cells)

    def test_reflection_and_mask_render_in_the_right_place(self):
        game = Game(size=(80,80), bar_color=Color.BLACK)
        self.addCleanup(game.close)
        actors = Canvas('Actors')
        texture = Texture.from_image(Image.create(12,12,Color.RED))
        character = game.add(Sprite(texture), canvas=actors)
        character.position = (30,24)
        game.world.pixel_snap = True
        portrait = game.add(Sprite(texture))
        portrait.position = (55.4,24.3)
        portrait.mask = CircleMask(radius=4)
        pond = game.add(ReflectionSurface(rect=(4,34,60,24), sources=[actors], opacity=1))
        pond.z_index = 50
        target = game.create_render_texture()
        target.clear(Color.BLACK)
        game.render(target)
        target.display()
        pixels = target.texture.to_image()
        self.assertEqual(pixels[55,24], Color.RED)
        self.assertEqual(pixels[50,20], Color.BLACK)
        self.assertEqual(pixels[30,44], Color.RED)

    def test_system_edge_touches_are_reserved_and_suspend_clears_actions(self):
        game = Game(size=(100,100), suspend_on_focus_loss=True)
        self.addCleanup(game.close)
        game._safe_insets = (10,0,10,0)
        self.assertEqual(game.safe_area, (10,0,80,100))
        game.input.bind_gesture('pan', 'swipe_right')
        begin = SimpleNamespace(type=Event.TOUCH_BEGAN, finger=1, position=(3,20))
        end = SimpleNamespace(type=Event.TOUCH_ENDED, finger=1, position=(60,20))
        self.assertTrue(game.handle_event(begin))
        self.assertTrue(game.handle_event(end))
        self.assertFalse(game.input.is_action_pressed('pan'))
        begin.position = (12,20)
        game.handle_event(begin)
        game.handle_event(end)
        self.assertTrue(game.input.is_action_pressed('pan'))
        game.handle_event(SimpleNamespace(type=Event.LOST_FOCUS))
        self.assertTrue(game.suspended)
        self.assertFalse(game.input.is_action_pressed('pan'))
        game.handle_event(SimpleNamespace(type=Event.GAINED_FOCUS))
        self.assertFalse(game.suspended)

    def test_world_time_does_not_slow_hud_and_path_samples_have_distance(self):
        game = Game()
        self.addCleanup(game.close)
        hud = game.add(Entity(), canvas=Canvas('HUD', screen_space=True))
        actor = game.add(Entity())
        world_updates, hud_updates = [], []
        actor.update = world_updates.append
        hud.update = hud_updates.append
        game.time_scale = .5
        game.update(.2)
        self.assertEqual(world_updates, [.1])
        self.assertEqual(hud_updates, [.2])
        route = Path2D([(0,0),(100,0),(200,0)])
        self.assertAlmostEqual(route.sample(55).x, 55, places=4)
