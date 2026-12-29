import sdl2.ext
from sdl2.ext import Texture

FONT_MANAGER = sdl2.ext.FontManager(
    font_path="./Assets/fonts/NotoSans-Regular.ttf", size=16
)

times = 0
frames = 0
fps = 0

# def rss_mb():
#     with open("/proc/self/status") as f:
#         for line in f:
#             if line.startswith("VmRSS"):
#                 return int(line.split()[1]) / 1024
#     return 0

# TODO(@vc920): 把上面的内存占用加上ovo
#               我已经把rss_mb()写好了 返回出来是个小数 f"RSS: {rss_mb():.2f} MB") 这么接在FPS后面就好
# Related: #7 https://github.com/xuansh/NormalMapping2D/issues/7


# TODO(@vc920): 再加个Player的坐标 光源的坐标 角色的状态
#               所以 显示出来应该是这样的 FPS: 144 | 内存: 114 MB | Player坐标: (100, 100) | 光源坐标: (0, 60)
#               *** 看一下issue ***
#               ***** 要在Debug/draw_info_overlay这个分支下进行 *****
# Related: #9 https://github.com/xuansh/NormalMapping2D/issues/9

def draw_text(renderer, text, pos) :
    text_surface = FONT_MANAGER.render(
        text, color=sdl2.ext.Color(255, 0, 0)
    )
    text_texture = Texture(renderer, text_surface)
    renderer.copy(
        text_texture, dstrect=(pos[0], pos[1], text_texture.size[0], text_texture.size[1])
    )
    text_texture.destroy()
    sdl2.SDL_FreeSurface(text_surface)
    text_surface = None
    text_texture = None

def draw_info_overlay(renderer, dt, player_pos, light_pos):
    global times, frames, fps
    times += dt
    frames += 1
    if times > 0.5:
        fps = frames / times
        times = 0.0
        frames = 0
    info = f"FPS: {int(fps)}"
    info += f" | Player: {int(player_pos[0])}, {int(player_pos[1])}"
    info += f" | Light: {int(light_pos[0])}, {int(light_pos[1])}"
    draw_text(renderer, info, (0, 0))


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
