from pygame import *
import os

def load_image(path, size=None):
    full_path = os.path.join("assets", "images", path)

    if os.path.exists(full_path):
        img = image.load(full_path).convert_alpha()

        if size:
            img = transform.scale(img, size)
        return img

    return None

def load_sounds(path):
    full_path = os.path.join("assets", "sound", path)

    if os.path.exists(full_path):
        sound = mixer.Sound(full_path)
        return sound

    return None

