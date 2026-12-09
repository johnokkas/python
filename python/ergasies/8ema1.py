import pygame
# Αρχικοποίηση της pygame
pygame.init()
# Δημιουργία παραθύρου διαστάσεων 750x700 με δυνατότητα αλλαγής μεγέθους (RESIZABLE)
window = pygame.display.set_mode((750, 700), pygame.RESIZABLE)
# Ορισμός κατάλληλου τίτλου (caption) που δηλώνει ότι το παράθυρο αλλάζει μέγεθος
pygame.display.set_caption("Παράθυρο 750x700 με δυνατότητα αλλαγής μεγέθους")
# Κύριος βρόχος εκτέλεσης
running = True
while running:
    for event in pygame.event.get():
        # Έξοδος όταν ο χρήστης πατήσει το Χ του παραθύρου
        if event.type == pygame.QUIT:
            running = False
    # Γέμισμα του παραθύρου με μπλε χρώμα (RGB: 0, 0, 255)
    window.fill((0, 0, 255))
    # Ενημέρωση της οθόνης
    pygame.display.flip()
# Τερματισμός της pygame
pygame.quit()