import pygame
pygame.init()
RED = [255,0,0]
GREEN = [0,255,0]
BLUE = [0,0,255]
BLACK = [0,0,0]
WHITE = [255,255,255]
CORAL = [255,127,80]
size = (1000,900)
window = pygame.display.set_mode(size)
pygame.display.set_caption("Σχήματα σε pygame")
done = False
clock = pygame.time.Clock()
while not done:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            done = True
    window.fill(BLACK)
    pygame.draw.rect(window,GREEN,[50,70,150,200],5)
    pygame.draw.ellipse(window,RED,[60,60,100,100],8)
    pygame.draw.polygon(window,WHITE,[[300,300],[0,400],[500,600]],8)
    pygame.draw.line(window,CORAL,[0,0],[600,600],10)
    for y_offset in range(100,500,200):
        pygame.draw.line(window,BLUE,[0,100 + y_offset],[300,80 + y_offset],5)
    for x_offset in range(10,400,50):
        pygame.draw.line(window,GREEN,[x_offset,100],[x_offset - 5,400],20)
        pygame.draw.line(window,RED,[x_offset,30],[x_offset - 10,500],8)
    font = pygame.font.SysFont('Lucida Sans Unicode',50,True,False)
    text = font.render("Σχήματα και κείμενο",True,WHITE)
    window.blit(text,[300,400])
    pygame.display.flip()
clock.tick(60)
pygame.quit