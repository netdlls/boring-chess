import pygame
import os

SQUARE_SIZE = 80
ASSET_PATH = "assets/pieces"

def load_image(name):
    img = pygame.image.load(os.path.join(ASSET_PATH, name)).convert_alpha()
    return pygame.transform.smoothscale(img, (SQUARE_SIZE, SQUARE_SIZE))

PIECE_IMAGES = {
    "P": load_image("wP.png"),
    "R": load_image("wR.png"),
    "N": load_image("wN.png"),
    "B": load_image("wB.png"),
    "Q": load_image("wQ.png"),
    "K": load_image("wK.png"),
    "p": load_image("bP.png"),
    "r": load_image("bR.png"),
    "n": load_image("bN.png"),
    "b": load_image("bB.png"),
    "q": load_image("bQ.png"),
    "k": load_image("bK.png"),
}