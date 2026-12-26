from PIL import Image
import numpy as np

nm_path = "Assets/_Idle_normal/output0.png"
src_path = "Assets/_Idle/output0.png"

light_direction = [0.5, 0.5, 0.7]

nm_img = Image.open(nm_path)
src_img = Image.open(src_path)


nm_rgb = nm_img.convert("RGB")
src_rgba = src_img.convert("RGBA")

nm_pixels = np.asarray(nm_rgb, dtype=np.float32)  # (H, W, 3), 0~255
src_pixels_a = np.asarray(src_rgba, dtype=np.float32)
src_pixels = src_pixels_a[..., :3]
alpha = src_pixels_a[..., 3]

_N = nm_pixels / 255.0 * 2.0 - 1.0                   # 解码到 [-1, 1]

N = _N / np.linalg.norm(_N, axis=-1, keepdims=True)

_L = np.array(light_direction, dtype=np.float32)

L = _L / np.linalg.norm(_L, axis=-1, keepdims=True)

diffuse = []
for i in range(N.shape[0]):
    diff = []
    for j in range(N.shape[1]):
        v = N[i, j]
        diff.append((v[0]*L[0] + v[1]*L[1] + v[2]*L[2]))
    diffuse.append(diff)
diffuse = np.clip(diffuse, 0.3, 1.0)

op_pixels = []
for i in range(src_pixels.shape[0]):
    pixels = []
    for j in range(src_pixels.shape[1]):
        if alpha[i][j] == 0:
            pixels.append([0, 0, 0, 0])
            continue
        else:
            tmp_pixels = src_pixels[i][j] * diffuse[i][j]
            pixels.append([tmp_pixels[0], tmp_pixels[1], tmp_pixels[2], alpha[i][j]])
    op_pixels.append(pixels)

op_pixels = np.clip(op_pixels, 0, 255).astype(np.uint8)    
img = Image.fromarray(op_pixels, mode="RGBA")
img.show()

    