import pygame
pygame.init()

window = pygame.display.set_mode((700, 700))
pygame.display.set_caption("Μπλε παράθυρο 700x700")

window.fill((0,0,255))
pygame.display.flip()
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            exit()