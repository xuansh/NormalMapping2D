# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false, reportMissingTypeStubs=false, reportUnknownArgumentType=false
import os
from webbrowser import get
from sdl2 import SDL_FLIP_HORIZONTAL
import sdl2.ext
from PIL import Image
from enum import Enum, unique

DURING_FRAME = 60

# global parameter
sdl2.ext.init()
sdl2.SDL_SetHint(sdl2.SDL_HINT_RENDER_SCALE_QUALITY, b"2")
window = sdl2.ext.Window("This is my 2D normal mapping demo.", size=(640, 480))
window.show()
renderer = sdl2.ext.Renderer(window, flags=sdl2.SDL_RENDERER_PRESENTVSYNC)
factory = sdl2.ext.SpriteFactory(sdl2.ext.TEXTURE, renderer=renderer)

class Player:
    x: float = 0
    y: float = 0
    speed: float = 0
    all_frames = {}
    
    
    def __init__(self, x: float = 0, y: float = 0, speed: float = 0) -> None:
        self.x = x
        self.y = y
        self.speed = speed
        
        self.all_frames['Run'] = self.get_frames("_Run", 10)
        self.all_frames['Idle'] = self.get_frames("_Idle", 10)
    
    
    def get_frames(self, anim_name: str, frame_count: int):

        frames = []
        for i in range(frame_count):
            path = os.path.join(f"Assets/{anim_name}/", f"output{i}.png")
            frames.append(factory.from_image(path))
        return frames


class State(Enum):
    Idle = (0,)
    Run = (1,)


class FSM:
    state: State = State.Idle
    player: Player = Player()

    def __init__(self, player: Player) -> None:
        self.player = player

    # event
    def _on_move_right(self, dt: float):
        self.player.x += self.player.speed * dt
        if self.state == State.Idle:
            # self.player.frames
            ...


class Anim:
    dt: float = 0
    player: Player = Player(0, 100, 100)
    fsm: FSM = FSM(player)

    def __init__(self): ...

    def anim(self, frame_count: int, anim_name: str = "_Idle", scale: int = 1):

        sdl2.ext.init()
        window = sdl2.ext.Window("This is my 2D normal mapping demo.", size=(640, 480))
        window.show()
        sdl2.SDL_SetHint(sdl2.SDL_HINT_RENDER_SCALE_QUALITY, b"2")
        # @ 
        renderer = sdl2.ext.Renderer(window, flags=sdl2.SDL_RENDERER_PRESENTVSYNC)
        factory = sdl2.ext.SpriteFactory(sdl2.ext.TEXTURE, renderer=renderer)

        frames = get_frames(anim_name, frame_count, factory)

        Running = True

        frame_index = 0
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
            # print(f"FPS: {1/dt}")

            now_ticks = sdl2.SDL_GetTicks()
            if now_ticks - last_ticks > DURING_FRAME:
                frame_index = (frame_index + 1) % len(frames)
                last_ticks = now_ticks
            sprite = frames[frame_index]

            if keys[sdl2.SDL_SCANCODE_RIGHT]:
                frames = get_frames("_Run", 10, factory)

            elif keys[sdl2.SDL_SCANCODE_LEFT]:
                frames = get_frames("_Run", 10, factory)
                self.player.x -= self.player.speed * self.dt
            else:
                frames = get_frames("_Idle", 10, factory)

            renderer.clear((255, 255, 255))
            renderer.copy(
                sprite,
                dstrect=(
                    self.player.x,
                    self.player.y,
                    sprite.size[0] * scale,
                    sprite.size[1] * scale,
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



if __name__ == "__main__":
    split_image("./Assets/_Run.png", output_path="Assets/_Run/")
    split_image("./Assets/_Idle.png", output_path="Assets/_Idle/")
    #hello vc