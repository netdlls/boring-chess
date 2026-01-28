import pygame

pygame.init()

WIDTH, HEIGHT = 640, 640
WINDOW = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Chess")

from board import ChessBoard

FPS = 60

def main():
    clock = pygame.time.Clock()
    board = ChessBoard(WINDOW)

    running = True
    while running:
        dt = clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.MOUSEBUTTONDOWN:
                board.handle_click(pygame.mouse.get_pos())

        board.update(dt) 
        board.draw()

        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()
