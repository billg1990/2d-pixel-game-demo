#!/usr/bin/env python3
"""
Generate 16x16 indexed PNG sprites for a GBC-style puzzle game.
Palettes are limited to 16 colors per sprite.
"""

from PIL import Image

OUTPUT_DIR = "/Users/billg1990/2d-pixel-game-demo/assets/sprites"


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def make_indexed(width, height, palette_colors, pixel_indices):
    """
    Create an indexed-mode PNG.

    palette_colors : list of (R, G, B) tuples, up to 256 entries.
    pixel_indices  : flat list of ints (palette index), length == width*height,
                     row-major order.
    """
    img = Image.new("P", (width, height))

    # PIL palette is a flat bytes object of length 768 (256 * 3)
    flat = []
    for r, g, b in palette_colors:
        flat += [r, g, b]
    # pad to 256 entries
    flat += [0] * (768 - len(flat))
    img.putpalette(flat)
    img.putdata(pixel_indices)
    return img


# ---------------------------------------------------------------------------
# 1. Floor tile  — dark-green GBC checkered floor
# ---------------------------------------------------------------------------
# Palette index 0 = light green, 1 = slightly darker green
FLOOR_PALETTE = [
    (0x9B, 0xBC, 0x0F),   # 0 light
    (0x8B, 0xAC, 0x0F),   # 1 dark
]

def make_floor():
    pixels = []
    for row in range(16):
        for col in range(16):
            # 2x2 checkerboard: light when (row//2 + col//2) is even
            idx = (row // 2 + col // 2) % 2
            pixels.append(idx)
    return make_indexed(16, 16, FLOOR_PALETTE, pixels)


# ---------------------------------------------------------------------------
# 2. Wall tile  — gray brick pattern
# ---------------------------------------------------------------------------
# Palette:
#   0 = top highlight  #c0c0c0
#   1 = medium gray    #808080   (brick body)
#   2 = dark mortar    #404040
#   3 = slightly lighter brick for brick-face alternation  #909090

WALL_PALETTE = [
    (0xC0, 0xC0, 0xC0),  # 0 light top
    (0x80, 0x80, 0x80),  # 1 medium brick body
    (0x40, 0x40, 0x40),  # 2 dark mortar
    (0x90, 0x90, 0x90),  # 3 secondary brick body
]

def make_wall():
    # Row 0 is the top highlight strip.
    # Brick rows: each brick row is 4 pixels tall.
    #   Row y within brick row:
    #     y==0  -> top mortar line (index 2)
    #     y==1,2-> brick body
    #     y==3  -> bottom mortar line (index 2)
    # Vertical mortar columns alternate offsets every brick row (running bond).
    #   brick row 0: mortar at x=8  (columns 8)
    #   brick row 1: mortar at x=0 and x=4  (columns 0,4)  <-- offset bricks
    # Brick body alternates between palette 1 and 3 for slight texture.

    pixels = []
    for row in range(16):
        row_data = []
        if row == 0:
            # Top highlight
            row_data = [0] * 16
        else:
            # Which brick row are we in? (rows 1-15 -> brick rows)
            brick_row = (row - 1) // 4     # 0,1,2
            y_in_brick = (row - 1) % 4

            # Mortar columns for this brick row (running bond)
            if brick_row % 2 == 0:
                mortar_cols = {8}
            else:
                mortar_cols = {0, 8}       # offset by half-brick (8px bricks)

            for col in range(16):
                is_mortar_v = col in mortar_cols
                is_mortar_h = (y_in_brick == 0 or y_in_brick == 3)

                if is_mortar_h or is_mortar_v:
                    row_data.append(2)  # dark mortar
                else:
                    # Alternate brick color by brick_row for subtle texture
                    row_data.append(1 if brick_row % 2 == 0 else 3)

        pixels.extend(row_data)

    return make_indexed(16, 16, WALL_PALETTE, pixels)


# ---------------------------------------------------------------------------
# 3. Player sprite  — top-down, red outfit, black hair
# ---------------------------------------------------------------------------
# Palette:
#   0 = transparent / background  (use a distinctive color; Godot/Aseprite
#       treat index 0 as transparent when the sprite has a transparent bg)
#   1 = black        #000000  (hair, outline)
#   2 = skin         #F0C070  (face, hands)
#   3 = red          #C03030  (shirt / body)
#   4 = dark red     #802020  (shirt shadow)
#   5 = tan          #D4A060  (skin shadow)
#   6 = white        #F8F8F8  (eyes)
#   7 = dark pants   #404080  (legs/pants)
#   8 = medium pants #6060A0

PLAYER_PALETTE = [
    (0x00, 0x00, 0x00),  # 0 — transparent stand-in (black bg, unused pixels)
    (0x00, 0x00, 0x00),  # 1 black (outline / hair)
    (0xF0, 0xC0, 0x70),  # 2 skin
    (0xC0, 0x30, 0x30),  # 3 red shirt
    (0x80, 0x20, 0x20),  # 4 dark red shadow
    (0xD4, 0xA0, 0x60),  # 5 skin shadow
    (0xF8, 0xF8, 0xF8),  # 6 white eyes
    (0x40, 0x40, 0x80),  # 7 dark pants
    (0x60, 0x60, 0xA0),  # 8 medium pants
]

# Pixel map: 16 rows x 16 cols, using palette indices above.
# '.' = 0 (transparent/background), numbers = palette index.
# Character faces south (front-facing, top-down overhead view).

_P = [
    # row  0123456789ABCDEF
    "................",  #  0
    "................",  #  1
    "....11111111....",  #  2
    "...1222222221...",  #  3  hair row
    "...1222222221...",  #  4  hair row
    "...1226226221...",  #  5  face with eyes
    "...1222222221...",  #  6
    "...1222222221...",  #  7
    "....13333331....",  #  8  shirt top
    "...133333331....",  #  9  shirt body (wider)
    "...133333331....",  # 10  shirt body
    "...1333331.1....",  # 11  shirt bottom / arms gap
    "....177771......",  # 12  pants top
    "....177771......",  # 13  pants
    "....1..11.......",  # 14  feet/legs
    "................",  # 15
]

def make_player():
    char_map = {
        '.': 0,
        '1': 1,
        '2': 2,
        '3': 3,
        '4': 4,
        '5': 5,
        '6': 6,
        '7': 7,
        '8': 8,
    }
    pixels = []
    for row_str in _P:
        for ch in row_str:
            pixels.append(char_map[ch])
    return make_indexed(16, 16, PLAYER_PALETTE, pixels)


# ---------------------------------------------------------------------------
# 4. Box / crate sprite  — top-down wooden crate (Sokoban style)
# ---------------------------------------------------------------------------
# Palette:
#   0 = transparent    (unused background pixels)
#   1 = light wood     #c8a060  (main plank face)
#   2 = dark wood      #8b5a2b  (edges / border)
#   3 = very dark      #5a3010  (cross lines on top)
#   4 = highlight      #e0c080  (top-left corner catch-light)

BOX_PALETTE = [
    (0x00, 0x00, 0x00),  # 0 transparent stand-in
    (0xC8, 0xA0, 0x60),  # 1 light wood
    (0x8B, 0x5A, 0x2B),  # 2 dark wood edges
    (0x5A, 0x30, 0x10),  # 3 very dark cross lines
    (0xE0, 0xC0, 0x80),  # 4 highlight
]

# '.' = 0 transparent
# 'L' = 1 light wood
# 'D' = 2 dark wood edge
# 'X' = 3 very dark cross
# 'H' = 4 highlight

_BOX = [
    # 0123456789ABCDEF
    "DDDDDDDDDDDDDDDD",  #  0  top border
    "DHHLLLLLLLLLLLD D",  #  1  (Note: will be trimmed to 16)
    "DLHLLXLLLLLLLLD",  #  2
    "DLLLXLLLLLXLLLD",  #  3
    "DLLLLLXLXLLLLD D",  #  4
    "DXLLLLLXLLLLLXD",  #  5
    "DLXllllllllxlld",  #  6
    "DLlXlllllXllll D",  #  7
    "DLllXlllXlllll D",  #  8
    "DLlllXlXllllll D",  #  9
    "DXllllXlllllxXd",  # 10
    "DLlllXlXlllllLd",  # 11
    "DLllXlllXllllLd",  # 12
    "DLlXlllllXlllLd",  # 13
    "DLXllllllllXlld",  # 14
    "DDDDDDDDDDDDDDDD",  # 15  bottom border
]

# The above sketch is a bit rough; let's define it precisely as a 2D list.
# Cross pattern: a diagonal X from corner to corner plus a border.
# Border = columns 0,15 and rows 0,15 use index 2 (dark wood).
# Inner cross: from (1,1)-(14,14), draw the two diagonals as index 3.
#   diagonal A: row == col  (top-left to bottom-right), within 1..14
#   diagonal B: row + col == 15 (top-right to bottom-left), within 1..14
# Highlight: (1,1) pixel = index 4.
# Everything else = index 1 (light wood).

def make_box():
    pixels = []
    for row in range(16):
        for col in range(16):
            # Outer border (1-pixel thick)
            if row == 0 or row == 15 or col == 0 or col == 15:
                pixels.append(2)  # dark wood
            # Diagonal cross lines (within the inner 14x14 area, 1..14)
            elif row == col or (row + col) == 15:
                pixels.append(3)  # very dark cross
            # Top-left inner corner highlight
            elif row == 1 and col == 1:
                pixels.append(4)  # highlight
            else:
                pixels.append(1)  # light wood
    return make_indexed(16, 16, BOX_PALETTE, pixels)


# ---------------------------------------------------------------------------
# 5. Goal marker  — star/diamond on GBC green floor
# ---------------------------------------------------------------------------
# Palette:
#   0 = floor light    #9bbc0f  (GBC light green, matches floor tile)
#   1 = floor dark     #8bac0f  (GBC dark green, checkerboard companion)
#   2 = gold outline   #c8a000  (star outline / inner ring)
#   3 = gold fill      #f8d000  (star bright fill)
#   4 = gold shadow    #b08800  (star shadow / depth)

GOAL_PALETTE = [
    (0x9B, 0xBC, 0x0F),  # 0 floor light green
    (0x8B, 0xAC, 0x0F),  # 1 floor dark green
    (0xC8, 0xA0, 0x00),  # 2 gold outline
    (0xF8, 0xD0, 0x00),  # 3 gold bright
    (0xB0, 0x88, 0x00),  # 4 gold shadow
]

# Floor is a 2x2 checkerboard (same pattern as make_floor).
# On top of that, draw a 4-pointed diamond/star centred at (7.5, 7.5):
#   The star is defined by which pixels are "inside" the star shape.
#   A 4-pointed star centred at (7,7) (0-indexed) with arm half-length ~5:
#     pixel (r,c) is in the star if:
#       |r - 7| + |c - 7| <= 5   (diamond / 4-pointed star body)
#     pixel is on the outline if:
#       |r - 7| + |c - 7| == 5   -> gold outline (2)
#     pixel is inner bright:
#       |r - 7| + |c - 7| <= 3   -> gold fill (3)
#     pixel is mid ring:
#       4 <= |r - 7| + |c - 7| <= 5 -> gold outline/shadow (2)
#     center pixel stays gold fill.
# This gives a clean diamond with a bright centre and darker edge ring.

def make_goal():
    pixels = []
    for row in range(16):
        for col in range(16):
            # Base checkerboard floor
            floor_idx = (row // 2 + col // 2) % 2  # 0 or 1

            dist = abs(row - 7) + abs(col - 7)  # Manhattan distance from centre

            if dist == 0:
                # Dead centre: brightest gold
                pixels.append(3)
            elif dist <= 3:
                # Inner star body: bright gold fill
                pixels.append(3)
            elif dist == 4:
                # Mid ring: gold shadow for depth
                pixels.append(4)
            elif dist == 5:
                # Outer ring / tips: gold outline
                pixels.append(2)
            else:
                # Floor outside the star
                pixels.append(floor_idx)
    return make_indexed(16, 16, GOAL_PALETTE, pixels)


# ---------------------------------------------------------------------------
# Export
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import os

    floor = make_floor()
    floor.save(os.path.join(OUTPUT_DIR, "floor.png"))
    print("Saved floor.png")

    wall = make_wall()
    wall.save(os.path.join(OUTPUT_DIR, "wall.png"))
    print("Saved wall.png")

    player = make_player()
    player.save(os.path.join(OUTPUT_DIR, "player.png"))
    print("Saved player.png")

    box = make_box()
    box.save(os.path.join(OUTPUT_DIR, "box.png"))
    print("Saved box.png")

    goal = make_goal()
    goal.save(os.path.join(OUTPUT_DIR, "goal.png"))
    print("Saved goal.png")

    print("Done — all 5 sprites exported.")
