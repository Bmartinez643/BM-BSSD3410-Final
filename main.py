import pygame as pg
import csv
import random
from Individual import Individual

WIDTH = 1100
HEIGHT = 700
POPULATION_SIZE = 100
GENERATIONS = 200

def load_cities():
    cities = []

    with open("uscities.csv", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            if row["state_id"] not in ["AK", "HI"] and row["city"] not in ["Brooklyn", "Queens"]:
                cities.append({
                    "name": row["city"],
                    "lat": float(row["lat"]),
                    "lng": float(row["lng"]),
                    "population": int(row["population"])
                })

    cities.sort(key=lambda city: city["population"], reverse=True)
    return cities[:20]

def city_position(city):
    x = 60 + (city["lng"] + 125) / 59 * 980
    y = 70 + (50 - city["lat"]) / 26 * 480
    return int(x), int(y)

def draw_map(screen):
    coordinates = [
        (-124, 48), (-123, 46), (-124, 42),
        (-123, 39), (-120, 35), (-117, 32.5),
        (-114, 32.5), (-111, 31.3), (-108, 31.3),
        (-106, 32), (-104, 29.5), (-101, 29),
        (-97, 26), (-97, 28), (-94, 29),
        (-90, 29), (-88, 30), (-85, 30),
        (-83, 28), (-81, 25), (-80, 26),
        (-81, 30), (-80, 32), (-77, 35),
        (-75, 38), (-74, 40), (-70, 42),
        (-67, 45), (-69, 47), (-72, 45),
        (-75, 45), (-79, 43), (-82, 42),
        (-83, 46), (-89, 48), (-95, 49),
        (-110, 49), (-123, 49)
    ]

    points = []

    for lng, lat in coordinates:
        points.append(city_position({"lat": lat, "lng": lng}))

    pg.draw.polygon(screen, (40, 50, 60), points)
    pg.draw.polygon(screen, (120, 130, 140), points, 2)

def create_population(cities):
    population = []

    for i in range(POPULATION_SIZE):
        chromosome = Individual.create_gnome(cities)
        population.append(Individual(chromosome))

    return population

def next_generation(population):
    population.sort(key=lambda x: x.fitness)
    new_population = population[:10]

    for i in range(90):
        parent1 = random.choice(population[:50])
        parent2 = random.choice(population[:50])
        new_population.append(parent1.mate(parent2))

    new_population.sort(key=lambda x: x.fitness)
    return new_population

def draw_text(screen, font, text, x, y, color=(255, 255, 255)):
    screen.blit(font.render(text, True, color), (x, y))

def draw_screen(screen, font, cities, selected, best, generation, start_button, reset_button, running):
    screen.fill((25, 30, 40))
    draw_map(screen)

    draw_text(screen, font, "Road Trip Optimizer - Genetic Algorithm", 20, 15)

    if best is not None:
        points = []

        for city in best.chromosome:
            points.append(city_position(city))

        pg.draw.lines(screen, (50, 200, 120), True, points, 3)

    for city in cities:
        x, y = city_position(city)

        if city in selected:
            color = (50, 200, 120)
        else:
            color = (180, 180, 180)

        pg.draw.circle(screen, color, (x, y), 7)
        draw_text(screen, font, city["name"], x + 10, y - 10)

    pg.draw.line(screen, (100, 100, 100), (0, 570), (WIDTH, 570), 2)

    pg.draw.rect(screen, (40, 130, 80), start_button)
    pg.draw.rect(screen, (150, 60, 60), reset_button)

    draw_text(screen, font, "Start", 55, 635)
    draw_text(screen, font, "Reset", 185, 635)

    draw_text(screen, font, "Selected Cities: " + str(len(selected)), 20, 585)
    draw_text(screen, font, "Generation: " + str(generation), 330, 585)

    if best is not None:
        draw_text(screen, font, "Shortest Distance: " + str(round(best.fitness, 2)) + " miles", 330, 620)
    else:
        draw_text(screen, font, "Shortest Distance: --", 330, 620)

    if running:
        draw_text(screen, font, "Optimizing route...", 800, 585)
    elif generation == GENERATIONS:
        draw_text(screen, font, "Optimization complete", 800, 585)
    else:
        draw_text(screen, font, "Select at least 3 cities", 800, 585)

    pg.display.update()

def main():
    pg.init()

    screen = pg.display.set_mode((WIDTH, HEIGHT))
    pg.display.set_caption("Road Trip Optimizer")

    font = pg.font.Font(None, 24)
    clock = pg.time.Clock()

    cities = load_cities()
    selected = []
    population = []
    best = None
    generation = 0
    running = False

    start_button = pg.Rect(20, 620, 110, 45)
    reset_button = pg.Rect(150, 620, 110, 45)

    active = True

    while active:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                active = False

            if event.type == pg.MOUSEBUTTONUP:
                pos = event.pos

                if reset_button.collidepoint(pos):
                    selected = []
                    population = []
                    best = None
                    generation = 0
                    running = False

                elif start_button.collidepoint(pos):
                    if len(selected) >= 3 and not running:
                        population = create_population(selected)
                        population.sort(key=lambda x: x.fitness)
                        best = population[0]
                        generation = 0
                        running = True

                elif not running:
                    for city in cities:
                        x, y = city_position(city)

                        if (pos[0] - x)**2 + (pos[1] - y)**2 <= 100:
                            if city in selected:
                                selected.remove(city)
                            else:
                                selected.append(city)

                            best = None
                            generation = 0
                            break

        if running:
            population = next_generation(population)
            best = population[0]
            generation += 1

            if generation >= GENERATIONS:
                running = False

        draw_screen(screen, font, cities, selected, best, generation, start_button, reset_button, running)

        clock.tick(15)

    pg.quit()

if __name__ == "__main__":
    main()
