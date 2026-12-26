import sdl2.ext
from sdl2.ext import Texture

font_manager =  sdl2.ext.FontManager(
    font_path="./Assets/fonts/NotoSans-Regular.ttf",
    size = 24
)

text_surface = None
text_texture = None

times = 0
frames = 0
fps = 0
def show_fps (renderer, dt) :
    global times, frames, fps, text_surface, text_texture
    
    times += dt
    frames += 1
    if (times > 0.5) :
        fps = frames / times
        times = 0.0
        frames = 0
    
    text_surface = font_manager.render(f"FPS: {int(fps)}", color = sdl2.ext.Color(255, 0, 0))
    text_texture = Texture(renderer, text_surface);
    renderer.copy(text_texture, dstrect=(10, 10, text_texture.size[0], text_texture.size[1]))