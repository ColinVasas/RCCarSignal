import time
import pygame

pygame.init()
pygame.joystick.init()
js = pygame.joystick.Joystick(0)
js.init()

print("Axes:", js.get_numaxes(), "Buttons:", js.get_numbuttons())
print("Move triggers/sticks. Ctrl+C to stop.")

while True:
    pygame.event.pump()
    axes = [round(js.get_axis(i), 3) for i in range(js.get_numaxes())]
    print(axes, end="\r")
    time.sleep(0.05)