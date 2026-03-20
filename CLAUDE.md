# My Pixel Puzzle Game

## Game concept
Top-down pixel art puzzle game, aesthetic of Pokémon Gen 1/2 (Game Boy Color era).
Grid-based movement, 16x16 tiles, 16-color palette per screen.

## Tech stack
- Engine: Godot 4, GDScript
- Art: Aseprite sprites, Tiled .tmx maps
- Resolution: 160x144 (GBC native), scaled up 4x

## Puzzle rules
[describe your core mechanics here]

## File structure
/scenes — Godot scene files
/assets/sprites — Aseprite exports
/assets/maps — Tiled .tmx files
/scripts — GDScript files

## Code style
Always use GDScript, not C#. Keep scenes small and reusable.
Run `godot --headless --check-only` before committing.
