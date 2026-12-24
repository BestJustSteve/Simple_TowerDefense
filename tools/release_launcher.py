"""Frozen application entry point and isolated packaged smoke test."""

import os
import sys
import tempfile
from pathlib import Path


def smoke_v2(game):
    """Exercise multi-route custom waves and exact legacy-save migration."""
    import json

    from simple_tower_defense.core import persistence

    editor = game.editor
    editor.routes = [[]]
    editor.active_route = 0
    editor.path = [[0, 3], [25, 3]]
    editor.add_route()
    editor.path = [[0, 12], [25, 12]]
    editor.wave_editor.load(
        [
            {"interval": 0.5, "groups": [{"enemy": "grunt", "count": 2}]},
            {"interval": 1.0, "groups": [{"enemy": "boss", "count": 1}]},
        ]
    )
    editor.play("Classic")
    if len(game.waves) != 2 or game.waves[0].enemies != ("grunt", "grunt"):
        raise RuntimeError("Custom wave smoke test failed.")
    map_path = game.current_map
    original_map = map_path.read_bytes()
    checkpoint = game.store.path("checkpoint")
    legacy = json.dumps({**persistence.capture(game), "schema": 1}).encode("utf-8")
    # Only called inside smoke_test's isolated temporary save directory.
    checkpoint.write_bytes(legacy)
    if not game.continue_game() or checkpoint.read_bytes() != legacy:
        raise RuntimeError("Legacy checkpoint read failed.")
    if not game.store.migrate("checkpoint"):
        raise RuntimeError("Legacy checkpoint migration failed.")
    if game.store.status("checkpoint")[0] != "current" or not game.continue_game():
        raise RuntimeError("Schema-2 checkpoint restore failed.")
    if not any(p.read_bytes() == legacy for p in game.store.backups("checkpoint")):
        raise RuntimeError("Legacy checkpoint backup missing.")
    if game.current_map != map_path or map_path.read_bytes() != original_map:
        raise RuntimeError("Custom-map identity changed during save migration.")
    if len(game.waves) != 2:
        raise RuntimeError("Custom wave checkpoint mismatch.")
    game.render()
    game.start_wave()
    spawned = game.spawner.update(10000)
    if len(spawned) != 2 or spawned[0].position.y == spawned[1].position.y:
        raise RuntimeError("Multi-route spawning smoke test failed.")


def smoke_themes(game):
    """Require native artwork and exercise every theme in the editor and gameplay."""
    import pygame

    from simple_tower_defense import settings
    from simple_tower_defense.core import themes
    from simple_tower_defense.ui.environment import decoration_names

    for theme in themes.THEMES.values():
        for name in decoration_names(theme.id):
            path = settings.ASSETS_DIRECTORY / "images" / f"{name}.png"
            if not path.is_file() or pygame.image.load(str(path)).get_size() != (40, 40):
                raise RuntimeError(f"Missing or invalid decoration artwork: {name}")
        for kind in ("grass", "path"):
            for variant in range(4):
                name = theme.terrain_asset(kind, variant)
                path = settings.ASSETS_DIRECTORY / "images" / f"{name}.png"
                if not path.is_file() or pygame.image.load(str(path)).get_size() != (40, 40):
                    raise RuntimeError(f"Missing or invalid themed artwork: {name}")
        game.editor.name = f"{theme.label} smoke"
        game.editor.theme = themes.DEFAULT
        # Exercise the same interactive theme cycle used by mouse and keyboard.
        for _ in range(tuple(themes.THEMES).index(theme.id)):
            game.editor.cycle_theme()
        game.editor.routes = [[[0, 3], [25, 3]], [[0, 12], [25, 12]]]
        game.editor.active_route = 0
        game.editor.wave_editor.load(None)
        game.editor.artwork = True
        game.editor.draw()
        preview_layout = game.editor.preview.environment.decorations
        game.editor.toggle_artwork()
        game.editor.draw()
        game.editor.toggle_artwork()
        game.editor.play("Classic")
        if game.game_map.theme != theme:
            raise RuntimeError(f"Theme smoke test failed: {theme.id}")
        layout = game.environment.decorations
        if layout != preview_layout:
            raise RuntimeError(f"Editor scenery mismatch: {theme.id}")
        game.environment.advance(0.05)
        game.render()
        if not game.save_checkpoint() or not game.continue_game():
            raise RuntimeError(f"Themed checkpoint failed: {theme.id}")
        if game.game_map.theme != theme or game.environment.decorations != layout:
            raise RuntimeError(f"Themed checkpoint mismatch: {theme.id}")


def smoke_test() -> None:
    """Load all maps and verify packaged graphics and audio."""
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    os.environ["SDL_AUDIODRIVER"] = "dummy"
    with tempfile.TemporaryDirectory() as directory:
        os.environ["SIMPLE_TOWER_DEFENSE_SAVE_DIR"] = directory
        import pygame

        from simple_tower_defense import settings
        from simple_tower_defense.core import challenges, difficulty, synergies
        from simple_tower_defense.game import Game

        try:
            game = Game()
            for filename in difficulty.LEVELS:
                game.reset_level(settings.MAPS_DIRECTORY / filename)
                game.render()
                if not game.save_checkpoint() or not game.continue_game():
                    raise RuntimeError(f"Built-in checkpoint failed: {filename}")
                if game.current_map.name != filename:
                    raise RuntimeError(f"Built-in checkpoint mismatch: {filename}")
            images = list((settings.ASSETS_DIRECTORY / "images").glob("*.png"))
            sounds = list((settings.ASSETS_DIRECTORY / "sounds").glob("*.wav"))
            if len(images) < 31 or len(sounds) < 17:
                raise RuntimeError("Missing packaged artwork or audio.")
            for image in images:
                pygame.image.load(str(image))
            for sound in sounds:
                pygame.mixer.Sound(str(sound))
            if not game.save_checkpoint():
                raise RuntimeError("Checkpoint write failed.")
            if not game.continue_game():
                raise RuntimeError("Checkpoint restore failed.")
            game.reset_level(settings.DEFAULT_MAP, "Normal", "Endless")
            game.wave = 14
            if not game.save_checkpoint() or not game.continue_game():
                raise RuntimeError("Endless checkpoint failed.")
            if game.game_mode != "Endless" or game.wave != 14:
                raise RuntimeError("Endless checkpoint mismatch.")
            game.start_wave()
            if not game.spawner.is_active:
                raise RuntimeError("Endless wave failed to start.")
            advanced = {enemy.kind: enemy for enemy in game.spawner.update(10000)}
            for kind in ("bulwark", "specter"):
                if kind not in advanced:
                    raise RuntimeError(f"Missing advanced Endless enemy: {kind}")
                path = settings.ASSETS_DIRECTORY / "images" / f"enemy_{kind}.png"
                if pygame.image.load(str(path)).get_size() != (32, 32):
                    raise RuntimeError(f"Invalid advanced enemy sprite: {kind}")
                advanced[kind].draw(game.screen)
            if not advanced["bulwark"].abilities.profile.heavy_hit_threshold:
                raise RuntimeError("Missing Bulwark ability.")
            if advanced["specter"].abilities.profile.evade_every != 3:
                raise RuntimeError("Missing Specter ability.")
            game.reset_level(settings.DEFAULT_MAP, "Normal", "Endless")
            game.wave = 30
            game.start_wave()
            game.enemies = game.spawner.update(10000)
            for kind in ("aegis", "tempest"):
                boss = next(enemy for enemy in game.enemies if enemy.kind == kind)
                sprite_path = settings.ASSETS_DIRECTORY / "images" / f"enemy_{kind}.png"
                if pygame.image.load(str(sprite_path)).get_size() != (32, 32):
                    raise RuntimeError(f"Missing boss artwork: {kind}")
                boss.take_damage(boss.max_health * 0.6 / (1 - boss.armor))
                if boss.boss_state.phase != 1:
                    raise RuntimeError(f"Boss phase transition failed: {kind}")
                if kind == "aegis" and not boss.abilities.shield:
                    raise RuntimeError("Aegis phase shield missing.")
            game.render()
            game.reset_level(settings.DEFAULT_MAP)
            game.start_wave()
            game.enemies = game.spawner.update(0)
            game.toggle_support()
            if not game.use_support("freeze"):
                raise RuntimeError("Support power activation failed.")
            game.render()
            # Resolve the remaining wave using the existing combat path.
            game.enemies.extend(game.spawner.update(10000))
            for enemy in game.enemies:
                enemy.take_damage(enemy.health * 10)
            game.resolve_enemies()
            game.update_wave()
            if not game.continue_game():
                raise RuntimeError("Support checkpoint restore failed.")
            if game.support.cooldowns["freeze"] <= 0 or game.support.points != 4:
                raise RuntimeError("Support state checkpoint mismatch.")
            # Tower links are derived from placement, including after a reload.
            game.reset_level(settings.DEFAULT_MAP)
            game.select_tower_type("rapid")
            if not game.purchase_tower((0, 0)):
                raise RuntimeError("Synergy receiver purchase failed.")
            game.select_tower_type("arrow")
            if not game.purchase_tower((1, 0)):
                raise RuntimeError("Synergy partner purchase failed.")
            if not game.save_checkpoint() or not game.continue_game():
                raise RuntimeError("Synergy checkpoint failed.")
            receiver = game.placement.towers[(0, 0)]
            if synergies.find(receiver, game.placement.towers) != synergies.PROFILES["rapid"][1]:
                raise RuntimeError("Synergy link missing after restore.")
            game.selected_tower = receiver
            game.render()
            # Exercise challenge configuration, restoration and isolated records.
            game.menu.choose_mode("Classic")
            game.menu.choose_map(settings.DEFAULT_MAP)
            game.menu.open_challenges()
            for key in challenges.MODIFIERS:
                game.menu.toggle_modifier(key)
            game.render()
            game.menu.start_challenge()
            if game.lives != 15 or game.tower_available("rapid"):
                raise RuntimeError("Challenge resource or arsenal rule failed.")
            if not game.continue_game() or game.modifiers != tuple(challenges.MODIFIERS):
                raise RuntimeError("Challenge checkpoint restore failed.")
            game.start_wave()
            if game.use_support("repair"):
                raise RuntimeError("Challenge repair restriction failed.")
            game.enemies = game.spawner.update(0)
            game.render()
            game.lives = 0
            game.update(0)
            record = challenges.best(
                game.store.read("records"),
                game.current_map.name,
                "Normal",
                "Classic",
                game.modifiers,
            )
            if not record or record["victory"]:
                raise RuntimeError("Challenge record failed.")
            game.reset_level(settings.DEFAULT_MAP, "Normal", "Campaign")
            if game.tower_available("mortar") or not game.tower_available("arrow"):
                raise RuntimeError("Campaign tower locks failed.")
            if not game.save_checkpoint() or not game.continue_game():
                raise RuntimeError("Campaign checkpoint failed.")
            if game.game_mode != "Campaign":
                raise RuntimeError("Campaign mode failed to restore.")
            game.editor.path = [[0, 4], [25, 4]]
            game.editor.play("Classic")
            if not game.save_checkpoint() or not game.continue_game():
                raise RuntimeError("Custom map checkpoint failed.")
            game.select_tower_type("arrow")
            if not game.purchase_tower((0, 0)):
                raise RuntimeError("Statistics smoke tower purchase failed.")
            if not game.save_checkpoint() or not game.continue_game():
                raise RuntimeError("Statistics checkpoint failed.")
            if game.run_statistics["counts"]["built"] != 1:
                raise RuntimeError("Statistics checkpoint mismatch.")
            if not game.finish_statistics():
                raise RuntimeError("Statistics persistence failed.")
            game.statistics_screen.open()
            game.render()
            game.render()
            smoke_v2(game)
            smoke_themes(game)
        finally:
            pygame.quit()


def main() -> None:
    if len(sys.argv) == 3 and sys.argv[1] == "--smoke-test":
        result = Path(sys.argv[2])
        smoke_test()
        result.write_text("OK", encoding="utf-8")
        return
    import pygame

    from simple_tower_defense import settings
    from simple_tower_defense.game import Game

    game = Game()
    icon = settings.ASSETS_DIRECTORY / "images" / "app_icon.png"
    if icon.is_file():
        pygame.display.set_icon(pygame.image.load(str(icon)))
    game.run()


if __name__ == "__main__":
    main()
