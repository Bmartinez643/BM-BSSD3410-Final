import random
import math

class Individual:
    def __init__(self, chromosome):
        self.chromosome = chromosome
        self.fitness = self.cal_fitness()

    @classmethod
    def create_gnome(cls, cities):
        return random.sample(cities, len(cities))

    def cal_fitness(self):
        distance = 0

        for i in range(len(self.chromosome)):
            city1 = self.chromosome[i]
            city2 = self.chromosome[(i + 1) % len(self.chromosome)]

            lat1 = math.radians(city1["lat"])
            lat2 = math.radians(city2["lat"])
            dlat = lat2 - lat1
            dlng = math.radians(city2["lng"] - city1["lng"])

            a = math.sin(dlat / 2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlng / 2)**2
            distance += 3959 * 2 * math.asin(math.sqrt(min(1, a)))

        return distance

    def mate(self, parent2):
        midpoint = len(self.chromosome) // 2
        child = self.chromosome[:midpoint]

        for city in parent2.chromosome:
            if city not in child:
                child.append(city)

        if random.random() < 0.1:
            i, j = random.sample(range(len(child)), 2)
            child[i], child[j] = child[j], child[i]

        return Individual(child)