"""Frozen application entry point and isolated packaged smoke test."""

import os
import sys
import tempfile
from pathlib import Path


def smoke_test() -> None:
    """Load all maps and verify packaged graphics and audio."""
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    os.environ["SDL_AUDIODRIVER"] = "dummy"
    with tempfile.TemporaryDirectory() as directory:
        os.environ["SIMPLE_TOWER_DEFENSE_SAVE_DIR"] = directory
        import pygame

        from simple_tower_defense import settings
        from simple_tower_defense.game import Game

        try:
            game = Game()
            for index in range(1, 6):
                game.reset_level(settings.MAPS_DIRECTORY / f"level_{index:02}.json")
                game.render()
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
            game.wave = 11
            if not game.save_checkpoint() or not game.continue_game():
                raise RuntimeError("Endless checkpoint failed.")
            if game.game_mode != "Endless" or game.wave != 11:
                raise RuntimeError("Endless checkpoint mismatch.")
            game.start_wave()
            if not game.spawner.is_active:
                raise RuntimeError("Endless wave failed to start.")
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
