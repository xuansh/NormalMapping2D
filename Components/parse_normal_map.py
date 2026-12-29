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
    src_pixels_a,
    N,
    light_pos,
    player_pos,
    scale=2,
    min_diffuse=0.6,
    max_diffuse=1.5,
    brightness=1.5,
    ambient=0.15,
    light_color=(1, 0.88, 0.62),
):

    src_pixels = src_pixels_a[..., :3] 
    alpha = src_pixels_a[..., 3]  
    light_color = np.array(light_color, dtype=np.float32)
    N = np.array(N, dtype=np.float32)
    H, W = N.shape[:2]
    
    xs = player_pos[0] + np.arange(W, dtype=np.float32) * scale
    ys = player_pos[1] + np.arange(H, dtype=np.float32) * scale
    X, Y = np.meshgrid(xs, ys)
    Z = np.zeros((H, W), dtype=np.float32)
    
    L = np.stack([
        light_pos[0] - X,
        light_pos[1] - Y,
        light_pos[2] - Z
    ], axis=-1)
    L[..., 1] *= -1

    norm = np.linalg.norm(L, axis=-1, keepdims=True)
    norm = np.where(norm==0.0, 1.0, norm)
    L /= norm
    
    ndotl = np.sum(N * L, axis=-1)
    ndotl = np.clip(ndotl, 0.0, None)
    
    diff = ambient + ndotl * (
        max_diffuse - ambient
    )  # 暗面更暗，亮面到 max_diffuse
    diff *= brightness
    
    lit = src_pixels * diff[..., None] * light_color
    mask = (alpha != 0)[..., None]
    lit = np.where(mask, lit, 0.0)
    
    op = np.concatenate([lit, alpha[..., None]], axis=-1)
    op = np.clip(op, 0, 255).astype(np.int8)
    bgra = op[..., [2, 1, 0, 3]]
    
    return bgra
