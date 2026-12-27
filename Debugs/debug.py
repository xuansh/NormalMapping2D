import sdl2.ext
from sdl2.ext import Texture

FONT_MANAGER = sdl2.ext.FontManager(
    font_path="./Assets/fonts/NotoSans-Regular.ttf", size=24
)

text_surface = None
text_texture = None

times = 0
frames = 0
fps = 0


def draw_fps_overlay(renderer, dt):
    global times, frames, fps, text_surface, text_texture

    times += dt
    frames += 1
    if times > 0.5:
        fps = frames / times
        times = 0.0
        frames = 0

    text_surface = FONT_MANAGER.render(
        f"FPS: {int(fps)}", color=sdl2.ext.Color(255, 0, 0)
    )
    text_texture = Texture(renderer, text_surface)
    renderer.copy(
        text_texture, dstrect=(10, 10, text_texture.size[0], text_texture.size[1])
    )

# show the light
def draw_light_marker(renderer, light_pos, color=sdl2.ext.Color(255, 0, 0), r=6):
    lx, ly = light_pos[0], light_pos[1]
    renderer.draw_line([(lx - r, ly), (lx + r, ly)], color)  # 横
    renderer.draw_line([(lx, ly - r), (lx, ly + r)], color)  # 竖
    renderer.draw_rect((lx - r, ly - r, 2 * r, 2 * r), color)  # 外框


def draw_line_to_light(
    renderer, player_pos, light_pos, W, H, scale, color=sdl2.ext.Color(255, 160, 0)
):
    lx, ly = light_pos[0], light_pos[1]
    cx = int(player_pos[0] + W * scale / 2)
    cy = int(player_pos[1] + H * scale / 2)
    renderer.draw_line([(lx, ly), (cx, cy)], sdl2.ext.Color(255, 160, 0))
