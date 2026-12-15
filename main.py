"""Simple Tower Defense application entry point."""

from simple_tower_defense.game import Game


def main() -> None:
    game = Game()
    game.run()


if __name__ == "__main__":
    main()
