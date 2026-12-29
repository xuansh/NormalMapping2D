# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false, reportMissingTypeStubs=false, reportUnknownArgumentType=false
import os
from sdl2 import render
import sdl2.ext
from PIL import Image
from enum import Enum
import numpy as np
from Components.parse_normal_map import init_normal_map_lighting, apply_normal_map_lighting

from Debugs.debug import draw_info_overlay, draw_light_marker, draw_line_to_light

DURING_FRAME = 55
SCALE = 2
LIGHT_POSITION = np.array([0, 60, 100], dtype=np.float32)
PLATER_INIT_POSITION = (0, 0)
PLAYER_INIT_SPEED = 150
CAMERA_OFFSET = (0, 90)
WINDOW_SIZE = (768, 448)

# global parameter
sdl2.ext.init()
sdl2.SDL_SetHint(sdl2.SDL_HINT_RENDER_SCALE_QUALITY, b"0")
window = sdl2.ext.Window("This is my 2D normal mapping demo.", size=WINDOW_SIZE)
window.show()
renderer = sdl2.ext.Renderer(window, flags=sdl2.SDL_RENDERER_PRESENTVSYNC)
factory = sdl2.ext.SpriteFactory(sdl2.ext.TEXTURE, renderer=renderer)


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
        src_pixels_a_arr, N_arr = self.all_frames[anim_name]
        pixels = src_pixels_a_arr[index]
        N = N_arr[index]
        if flip:
            pixels = pixels[:, ::-1, :]
            N = N[:, ::-1, :].copy()
            N[..., 0] *= -1
        bgra = apply_normal_map_lighting(
            pixels,
            N_arr[index],
            LIGHT_POSITION,
            (self.x, self.y),
        )
        return bgra


class State(Enum):
    Idle = (0,)
    Run = (1,)


class Direction(Enum):
    Left = (0,)
    Right = (1,)


class Camera:
    x: float
    y: float
    view_w: float
    view_h: float
    offset_x: float
    offset_y: float

    def __init__(self, view_w, view_h, zoom=1):
        self.x = 0.0
        self.y = 0.0
        self.view_w = view_w
        self.view_h = view_h
        self.zoom = zoom

    def follow(self, target_x, target_y):
        self.x = target_x - self.view_w / 2
        self.y = target_y - self.view_h / 2

    def world_to_camera(self, wx, wy):
        return wx - self.x, wy - self.y

    def update_camera(self, player_pos):
        self.x = player_pos[0]
        self.y = player_pos[1]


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

    def __init__(self, bg_img_path: str):
        self.player = Player(
            PLATER_INIT_POSITION[0], PLATER_INIT_POSITION[1], PLAYER_INIT_SPEED
        )
        self.fsm = FSM(self.player)
        self.bg_img_path = bg_img_path
        # self.camera = Camera()
        self.camera = Camera(WINDOW_SIZE[0], WINDOW_SIZE[1])
        # 提前创建背景的factory
        self.bg_factory = sdl2.ext.SpriteFactory(sdl2.ext.TEXTURE, renderer=renderer)
        self.bg_sprite = self.bg_factory.from_image(self.bg_img_path)
        

    def anim(self):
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


            try:
                surface = sdl2.SDL_CreateRGBSurfaceWithFormat(
                    0, W, H, 32, sdl2.SDL_PIXELFORMAT_ARGB8888
                )
                if not surface:
                    raise RuntimeError(f"SDL_CreateRGBSurface failed: W={W}, H={H}")
                view = sdl2.ext.pixels3d(surface, transpose=False)  # shape: (H, W, 4)
                view[:, :, :] = bgra  # 直接拷贝

                del view
                view = None
                texture = sdl2.ext.Texture(renderer, surface)

                if keys[sdl2.SDL_SCANCODE_RIGHT]:
                    self.fsm._on_move_right(self.dt)
                elif keys[sdl2.SDL_SCANCODE_LEFT]:
                    self.fsm._on_move_left(self.dt)
                else:
                    self.fsm._on_stop_move(self.dt)
                
                
                # 让相机跟随Player
                self.camera.follow(self.player.x, self.player.y)
                
                renderer.clear((255, 255, 255))
                self.draw_bg()

                draw_info_overlay(renderer, self.dt, (self.player.x, self.player.y), (LIGHT_POSITION[0], LIGHT_POSITION[1]))

                sx, sy = self.camera.world_to_camera(self.player.x, self.player.y)
                off_sx, off_sy = sx + CAMERA_OFFSET[0], sy + CAMERA_OFFSET[1]
                lx, ly = self.camera.world_to_camera(
                    LIGHT_POSITION[0], LIGHT_POSITION[1]
                )
                draw_light_marker(renderer, (lx, ly))

                draw_line_to_light(
                    renderer,
                    (off_sx, off_sy),
                    (lx, ly),
                    W,
                    H,
                    SCALE,
                )

                sx, sy = self.camera.world_to_camera(self.player.x, self.player.y)

                renderer.copy(
                    texture,
                    dstrect=(
                        off_sx,
                        off_sy,
                        W * SCALE,
                        H * SCALE,
                    ),
                )
                renderer.present()
            finally:
                # 释放内存
                if view is not None:
                    del view
                    view = None
                if texture is not None:
                    texture.destroy()
                    texture = None
                if surface is not None:
                    sdl2.SDL_FreeSurface(surface)
                    surface = None

    def draw_bg(self):

        tile_w = self.bg_sprite.size[0] * 2
        tile_h = self.bg_sprite.size[1] * 2
        base_x = int(round(-self.camera.x - WINDOW_SIZE[0] / 2))
        base_y = int(round(-self.camera.y - WINDOW_SIZE[1] / 2))

        for i in range(3):  # 或根据窗口宽度动态计算需要几块
            renderer.copy(
                self.bg_sprite,
                dstrect=(base_x + i * tile_w, base_y, tile_w, tile_h),
            )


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

    bg_img_path = "Assets/country_tiles_night_384x224.png"
    screen = Screen(bg_img_path)
    screen.anim()
