import pygame
import math

pygame.init()

width, height = 650, 650
win = pygame.display.set_mode((width, height))
pygame.display.set_caption("Planet Sim")

white = (255, 255, 255)
yellow = (235, 160, 31)
blue = (100, 149, 237)

class Planet:
    AU = 149.6e6 * 1000  # Astronomical Unit in meters
    G = 6.67428e-11  # Gravitational Constant
    scale = 250 / AU  # 1AU = 100 pixels
    time_step = 3600 * 24  # 1 day

    def __init__(self, x, y, radius, color, mass):
        self.x = x
        self.y = y
        self.radius = radius
        self.color = color
        self.mass = mass

        self.orbit = []
        self.sun = False
        self.d_to_sun = 0

        self.x_vel = 0
        self.y_vel = 0

    def draw(self, win):
        x = self.x * self.scale + width / 2
        y = self.y * self.scale + height / 2
        
        updated_pts = []
        if len(self.orbit) > 2:
            for point in self.orbit:
                a,b = point
                a = a * self.scale + width / 2
                b= b * self.scale + height / 2
                updated_pts.append((a,b))
        
            pygame.draw.lines(win, self.color, False, updated_pts, 2)
        
        radius = max(1, round(self.radius * self.scale / (250 / self.AU)))
        pygame.draw.circle(win, self.color, (x, y), radius)
        
        if not self.sun:
            font_size = max(1, round(16 * self.scale / (250 / self.AU)))
            distance_font = pygame.font.SysFont("comicsans", font_size)
            distance_text = distance_font.render(f"{round(self.d_to_sun/1000, 1)}km", 1, white)
            win.blit(distance_text, (x - distance_text.get_width()/2, y - distance_text.get_height()/2))    
            
    def attraction(self, other):
        other_x, other_y = other.x, other.y
        distance_x = other_x - self.x
        distance_y = other_y - self.y
        distance = math.sqrt(distance_x ** 2 + distance_y ** 2)

        if other.sun:
            self.d_to_sun = distance

        force = self.G * self.mass * other.mass / distance**2
        theta = math.atan2(distance_y, distance_x)
        force_x = math.cos(theta) * force
        force_y = math.sin(theta) * force
        return force_x, force_y
    
    def update_position(self, planets):
        total_fx = total_fy = 0
        for planet in planets:
            if self == planet:
                continue
            fx, fy = self.attraction(planet)
            total_fx += fx
            total_fy += fy

        self.x_vel += total_fx / self.mass * self.time_step
        self.y_vel += total_fy / self.mass * self.time_step

        self.x += self.x_vel * self.time_step
        self.y += self.y_vel * self.time_step
        self.orbit.append((self.x, self.y))


def main():

    run = True
    clock = pygame.time.Clock()

    sun = Planet(0, 0, 30, yellow, 1.98892 * 10**30)
    sun.sun = True
    
    mercury = Planet(0.387 * Planet.AU, 0, 8, (80, 78, 81), 3.30 * 10**23)
    mercury.y_vel = -47.4 * 1000  # 47.4 km/s
    
    venus = Planet(0.723 * Planet.AU, 0, 14, (255, 255, 255), 4.8685 * 10**24)
    venus.y_vel = -35.02 * 1000  # 35.02 km/s

    earth = Planet(-1 * Planet.AU, 0, 16, blue, 5.9742 * 10**24)
    earth.y_vel = 29.783 * 1000  # 29.783 km/s
    
    mars = Planet(-1.524 * Planet.AU, 0, 12, (188, 39, 50), 6.39 * 10**23)
    mars.y_vel = 24.077 * 1000  # 24.077 km/s

    planets = [sun, mercury, venus, earth, mars]

    while run:

        clock.tick(60)
        win.fill((0, 0, 0))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            if event.type == pygame.MOUSEWHEEL:
                if event.y < 0:
                    Planet.scale = Planet.scale * 0.9
                if event.y > 0:
                    Planet.scale = Planet.scale * 1.1
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    Planet.scale = 250 / Planet.AU

        for planet in planets:
            planet.update_position(planets)
            planet.draw(win)

        pygame.display.update()

    pygame.quit()


main()
