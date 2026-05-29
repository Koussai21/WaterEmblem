#!/usr/bin/env python3
"""Point d'entree de WaterEmblem.

Lancement :
    python main.py
"""

from wateremblem.game import Game


def main():
    try:
        Game().play()
    except (KeyboardInterrupt, EOFError):
        print("\nPartie interrompue. A bientot !")


if __name__ == "__main__":
    main()
