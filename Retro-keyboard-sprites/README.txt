RETRO KEYBOARD SPRITES

ES   Spanish (Spain ISO)
US   English (US ANSI)
KR   Korean (Dubeolsik)
JP   Japanese (JIS)

Each layout includes a transparent PNG atlas and a matching JSON map.
Each physical key has four frames: light-up, light-down, dark-up, dark-down.
The JSON frame x, y, w and h values are source rectangles in pixels, measured
from the atlas's top-left. boardX and boardY give each key's position on the
assembled keyboard, also from the top-left, in pixels.

For a press, swap the source rectangle from up to down and keep the same
destination position. The bottom edge stays anchored as the key travels
three pixels. Use nearest-neighbor filtering for integer-scale rendering.
Key IDs are unique within each layout. The legend field describes the
printed keycap, with | separating localized secondary legends.
