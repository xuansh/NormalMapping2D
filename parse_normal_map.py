# pyright: reportAny=false, reportUnknownMemberType=false, reportUnknownParameterType=false, reportMissingParameterType=false, reportUnknownArgumentType=false, reportUnknownVariableType=false

from PIL import Image
import numpy as np
import os


## 传的是图片文件夹的路径 不是单个图片路径 例如: 你应该传Assets/_Run 而不是Assets/_Run/output0.png
def init_normal_map_lighting(src_path, src_nm_path):
    src_img_paths = []
    src_nm_img_paths = []
    with os.scandir(src_path) as entries:
        src_img_paths = sorted(e.path for e in entries if e.is_file())

    with os.scandir(src_nm_path) as entries:
        src_nm_img_paths = sorted(e.path for e in entries if e.is_file())

    src_pixel_a_arr = []
    for src_img_path in src_img_paths:
        src_pixels_a = np.asarray(
            Image.open(src_img_path).convert("RGBA"), dtype=np.float32
        )
        src_pixel_a_arr.append(src_pixels_a)
        
    N_arr = []
    for src_nm_img_path in src_nm_img_paths:
        src_nm_pixels = np.asarray(
            Image.open(src_nm_img_path).convert("RGB"), dtype=np.float32
        )
        _N = src_nm_pixels / 255.0 * 2.0 - 1.0
        N_arr.append(_N / np.linalg.norm(_N, axis=-1, keepdims=True))
    return src_pixel_a_arr, N_arr


def apply_normal_map_lighting(
    src_pixels_a, N, light_pos, player_pos, scale, min_diffuse=0.5, max_diffuse=1.5, brightness=2.0
):

    src_pixels = src_pixels_a[  ..., :3]  # 1
    alpha = src_pixels_a[..., 3]  # 1

    # -1 ~ 1
    
    
    # _L = np.array(light_direction, dtype=np.float32)
    # L = _L / np.linalg.norm(_L, axis=-1, keepdims=True)

    diffuse = []
    op_pixels = []  # 类型为RGBA
    for i in range(N.shape[0]):
        pixels = []
        for j in range(N.shape[1]):
            v = N[i, j]
            L = light_pos - (player_pos[0] + j * scale, player_pos[1] + i * scale, 0)
            # 法线图是 OpenGL 格式（+G 朝上）
            L[1] *= -1
            L /= np.linalg.norm(L, axis=-1, keepdims=True)
            ndotl = max((v[0] * L[0] + v[1] * L[1] + v[2] * L[2]), 0.0)
            ambient = 0.35
            diff = ambient + ndotl * (max_diffuse - ambient)       # 暗面更暗，亮面到 max_diffuse
            diff *= brightness
            
            if alpha[i][j] == 0:
                pixels.append([0, 0, 0, 0])
                continue
            else:
                tmp_pixels = src_pixels[i][j] * diff
                pixels.append(
                    [tmp_pixels[0], tmp_pixels[1], tmp_pixels[2], alpha[i][j]]
                )
        op_pixels.append(pixels)

    op_pixels = np.clip(op_pixels, 0, 255).astype(np.uint8)

    # 需要返回 BGRA 格式
    bgra = np.dstack(
        [
            op_pixels[:, :, 2],
            op_pixels[:, :, 1],
            op_pixels[:, :, 0],
            op_pixels[:, : ,3],
        ]
    )
    return bgra
