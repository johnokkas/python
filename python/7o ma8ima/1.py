import pygame
pygame.init()
RED = [255,0,0]
GREEN = [0,255,0]
BLUE = [0,0,255]
BLACK = [0,0,0]
WHITE = [255,255,255]
size = (700,500)
window=pygame.display.set_mode(size)
pygame.display.set_caption("dfdfd")
done = False
clock = pygame.time.Clock()
while not done:
    for event in pygame.event.get():
        if event.type == pygame.quit:
            done == True
    window.fill(WHITE)
    font= pygame.font.SysFont('Arial',40,True,False)
    text = font.render("keimeno",True,RED)
    window.blit(text,[400,250])
    pygame.display.flip()
    pygame.draw.ellipse(window,RED,[40,30,100,70],5)
clock.tick(60)
pygame.quit()