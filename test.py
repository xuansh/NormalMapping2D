import sdl2.ext
from sdl2.ext import Texture

font_manager =  sdl2.ext.FontManager(
    font_path="Assets/your_font.ttf",
    size = 48
)

sdl2.ext.init()
window = sdl2.ext.Window("This is my 2D normal mapping demo.", size=(640, 480))
window.show()
renderer = sdl2.ext.Renderer(window, flags=sdl2.SDL_RENDERER_PRESENTVSYNC)
factory = sdl2.ext.SpriteFactory(sdl2.ext.TEXTURE, renderer=renderer)

text_surface = font_manager.render("Hello, World!");
text_texture = Texture(renderer, text_surface);

running = True

while (running) :
    for event in sdl2.ext.get_events():
            if event.type == sdl2.SDL_QUIT:
                running = False;
    
    renderer.clear((0, 0, 0));
    renderer.copy(text_texture, dstrect = (0, 0, text_texture[0]));
    renderer.present();