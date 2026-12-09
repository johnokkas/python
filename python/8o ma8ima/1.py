import pygame

pygame.init()
RED = [255,0,0]
GREEN = [0,255,0]
BLUE = [0,0,255]
BLACK = [0,0,0]
WHITE = [255,255,255]
CORAL = [255,127,80]
YELLOW = (255,255,0)
CYAN = (0,255,255)
size = (800,800)
window=pygame.display.set_mode(size)
pygame.display.set_caption("Σχήματα σε pygame")
done = False
clock = pygame.time.Clock()
while not done:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            done = True
    window.fill(WHITE)
    pygame.draw.polygon(window,BLUE,[[150,150],[250,550],[650,700]],8)
    pygame.draw.polygon(window,YELLOW,[[100,100],[200,500],[600,650]],8)
    pygame.draw.rect(window,BLUE,[70,140,200,240],10)
    pygame.draw.ellipse(window,GREEN,[40,30,100,70],5)
    pygame.draw.circle(window,CORAL,[150,180],70,8)
    pygame.draw.polygon(window,RED,[[200,200],[0,300],[300,350]],8)
    pygame.draw.line(window,BLACK,[120,80],[800,600],8)
    font = pygame.font.SysFont('Times New Roman',72,True,False)
    text = font.render("Δείγμα",True,BLACK)
    window.blit(text,[300,400])
    pygame.display.flip()
clock.tick(60)
pygame.quit()