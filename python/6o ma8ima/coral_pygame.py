import pygame
pygame.init()

window = pygame.display.set_mode((512, 512))
pygame.display.set_caption("Παράθυρο pygame")

window.fill((255, 127, 80))
pygame.display.flip()
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            exit()