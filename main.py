# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false, reportMissingTypeStubs=false, reportUnknownArgumentType=false
import os
from sdl2 import render
import sdl2.ext
from PIL import Image
from enum import Enum
import numpy as np
from parse_normal_map import init_normal_map_lighting, apply_normal_map_lighting

from Debugs.debug import show_fps

DURING_FRAME = 55

# global parameter
sdl2.ext.init()
sdl2.SDL_SetHint(sdl2.SDL_HINT_RENDER_SCALE_QUALITY, b"0")
window = sdl2.ext.Window("This is my 2D normal mapping demo.", size=(640, 480))
window.show()
renderer = sdl2.ext.Renderer(window)
factory = sdl2.ext.SpriteFactory(sdl2.ext.TEXTURE, renderer=renderer)

light_pos = (100, 150, 100)


class Player:
    x: float = 0
    y: float = 0
    speed: float = 0
    frame_index: int = 0

    def __init__(self, x: float = 0, y: float = 100, speed: float = 100) -> None:
        self.x = x
        self.y = y
        self.speed = speed

        # 预加载所有的frames
        self.all_frames = {}
        self.all_frames["Idle"] = init_normal_map_lighting(
            "Assets/_Idle", "Assets/_Idle_normal/"
        )
        self.all_frames["Run"] = init_normal_map_lighting(
            "Assets/_Run", "Assets/_Run_normal/"
        )

        self.now_frame = self.get_frame("Idle", 0)

    def get_frame(self, anim_name: str, index: int, flip=False):
        l_vec = [light_pos[0] - self.x, light_pos[1] - self.y, light_pos[2]]
        src_pixels_a_arr, N_arr = self.all_frames[anim_name]
        pixels = src_pixels_a_arr[index]
        if flip:
            pixels = pixels[:, ::-1, :]
        bgra = apply_normal_map_lighting(pixels, N_arr[index], l_vec)
        return bgra


class State(Enum):
    Idle = (0,)
    Run = (1,)


class Direction(Enum):
    Left = (0,)
    Right = (1,)


class FSM:
    state: State = State.Idle
    player: Player
    direction: Direction

    def __init__(self, player: Player) -> None:
        self.player = player

        # 初始化player的frame 和 fsm的state
        self.state = State.Idle
        self.direction = Direction.Right
        self.player.now_frame = self.player.get_frame(
            "Idle",
            self.player.frame_index,
            flip=(self.direction == Direction.Left),
        )

    # event
    def _on_move_right(self, dt: float):
        self.player.x += self.player.speed * dt
        self.direction = Direction.Right
        self.state = State.Run


    def _on_move_left(self, dt: float):
        self.player.x -= self.player.speed * dt
        self.direction = Direction.Left
        self.state = State.Run


    def _on_stop_move(self, dt: float):
        if self.state == State.Run:
            self.state = State.Idle

class Screen:
    dt: float = 0

    def __init__(self):
        self.player = Player(0, 300, 150)
        self.fsm = FSM(self.player)

    def anim(self, scale: int = 1):
        W: int
        H: int
        Running = True
        last_ticks = sdl2.SDL_GetTicks()
        keys = sdl2.SDL_GetKeyboardState(None)

        last_counter = sdl2.SDL_GetPerformanceCounter()
        freq = sdl2.SDL_GetPerformanceFrequency()
        while Running:
            for event in sdl2.ext.get_events():
                if event.type == sdl2.SDL_QUIT:
                    Running = False

            current_counter = sdl2.SDL_GetPerformanceCounter()
            self.dt = (current_counter - last_counter) / freq
            last_counter = current_counter

            now_ticks = sdl2.SDL_GetTicks()
            if now_ticks - last_ticks > DURING_FRAME:
                anim_name = "Run" if self.fsm.state == State.Run else "Idle"
                frame_count = len(self.player.all_frames[anim_name][0])
                self.player.frame_index = (self.player.frame_index + 1) % frame_count
                self.player.now_frame = self.player.get_frame(
                    anim_name,
                    self.player.frame_index,
                    flip=self.fsm.direction == Direction.Left,
                )
                last_ticks = now_ticks
            bgra = self.player.now_frame
            H, W, _ = bgra.shape
            buf = np.ascontiguousarray(bgra)
            surface = sdl2.SDL_CreateRGBSurfaceFrom(
                buf.ctypes.data,
                W,
                H,
                32,
                W * 4,
                0x00FF0000,
                0x0000FF00,
                0x000000FF,
                0xFF000000,
            )
            surface._buffer = buf

            if keys[sdl2.SDL_SCANCODE_RIGHT]:
                self.fsm._on_move_right(self.dt)
            elif keys[sdl2.SDL_SCANCODE_LEFT]:
                self.fsm._on_move_left(self.dt)
            else:
                self.fsm._on_stop_move(self.dt)

            texture = sdl2.ext.Texture(renderer, surface)
            renderer.clear((255, 255, 255))
            
            show_fps(renderer, self.dt)
            
            # show the light
            lx, ly = light_pos[0], light_pos[1]
            red = sdl2.ext.Color(255, 0, 0)
            r = 6
            renderer.draw_line([(lx - r, ly), (lx + r, ly)], red)   # 横
            renderer.draw_line([(lx, ly - r), (lx, ly + r)], red)   # 竖
            renderer.draw_rect((lx - r, ly - r, 2 * r, 2 * r), red) # 外框

            #show line between player and light
            cx = int(self.player.x + W * scale / 2)
            cy = int(self.player.y + H * scale / 2)
            renderer.draw_line([(lx, ly), (cx, cy)], sdl2.ext.Color(255, 160, 0))

            renderer.copy(
                texture,
                dstrect=(
                    int(self.player.x),
                    int(self.player.y),
                    W * scale,
                    H * scale,
                ),
            )
            renderer.present()


def split_image(image_path: str, output_path: str = "Output/"):
    per_frame_width = 120
    os.makedirs(output_path, exist_ok=True)

    img = Image.open(image_path)
    img_width, _ = img.size

    nx = 0
    bboxs = []
    crs = []

    while nx < img_width:
        cr = img.crop((0 + nx, 0, 120 + nx, 80))
        crs.append(cr)
        bboxs.append(cr.getbbox())
        nx += per_frame_width
    finals = [999, 999, 0, 0]
    for bbox in bboxs:
        a, b, c, d = bbox
        if a <= finals[0]:
            finals[0] = a
        if b <= finals[1]:
            finals[1] = b
        if c >= finals[2]:
            finals[2] = c
        if d >= finals[3]:
            finals[3] = d
    for i, cr in enumerate(crs):
        cr = cr.crop(finals)
        cr.save(output_path + f"output{i}.png")


def split_all():
    split_image("./Assets/_Run.png", output_path="Assets/_Run/")
    split_image("./Assets/_Run_normal.png", output_path="Assets/_Run_normal/")
    split_image("./Assets/_Idle.png", output_path="Assets/_Idle/")
    split_image("./Assets/_Idle_normal.png", output_path="Assets/_Idle_normal/")


if __name__ == "__main__":

    screen = Screen()
    screen.anim(scale=2)
