import random
from enum import Enum

from Domain.god_mode import *

GOD_EYE=GOD_MODE #True - все видно: коридоры, предметы, монстры

class EnemyType(Enum):
    ZOMBIE = "zombie"
    VAMPIRE = "vampire"
    GHOST = "ghost"
    OGRE = "ogre"
    SNAKE_MAGE = "snake_mage"
    MIMIQ = "mimig"


class Enemy:
    def __init__(self, enemy_type, health, agility, strength, hostility, symbol, color):
        self.type = enemy_type
        self.health = health
        self.agility = agility
        self.strength = strength
        self.hostility = hostility
        self.symbol = symbol
        self.color = color
        self.x = 0
        self.y = 0
        self.is_in_combat = False
        # self.is_visible=False
        self.is_visible=GOD_EYE

        self.is_mimiq=False


    def move_pattern(self, player_x, player_y):
        """Случайное движение"""
        directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
        return random.choice(directions)

    def should_chase(self, player_x, player_y):
        distance = abs(self.x - player_x) + abs(self.y - player_y)
        return distance <= self.hostility

    def chase_player(self, player_x, player_y):
        """Движение к игроку кратчайшим путем"""
        dx = 0
        dy = 0

        if self.x < player_x:
            dx = 1
        elif self.x > player_x:
            dx = -1

        if self.y < player_y:
            dy = 1
        elif self.y > player_y:
            dy = -1

        return (dx, dy)

    def calculate_hit(self, target_agility):
        """Попадание по игроку"""
        hit_chance = self.agility / (self.agility + target_agility)
        return random.random() < hit_chance

    def calculate_damage(self):
        """Сколько урона нанес"""
        return self.strength

    def attack(self, target):
        if self.calculate_hit(target.agility):
            damage = self.calculate_damage()
            target.health -= damage
            return damage, True
        return 0, False


class Zombie(Enemy):
    def __init__(self, level:int):
        super().__init__(
            enemy_type=EnemyType.ZOMBIE,
            health=random.randint(8,10) + level,  # высокое
            agility=random.randint(1,2),  # низкая
            strength=5 if (temp:= random.randint(3,5) + level) > 7 else temp,  # средняя
            hostility=random.randint(3,5),  # средняя
            symbol='z',
            color='green'
        )

    @property
    def get(self):
        return [self.type.name, self.health, self.agility, self.strength, self.hostility, self.symbol, self.color, self.x, self.y, self.is_in_combat, self.is_visible, self.is_mimiq]

    def move_pattern(self, player_x, player_y):
        if random.random() < 0.3:  # 30% chance to not move
            return (0, 0)
        return super().move_pattern(player_x, player_y)


class Vampire(Enemy):
    def __init__(self, level):
        # super().__init__(
        #     enemy_type=EnemyType.VAMPIRE,
        #     health=80,  # высокое
        #     agility=70,  # высокая
        #     strength=50,  # средняя
        #     hostility=8,  # высокая
        #     symbol='v',
        #     color='red'
        # )
        super().__init__(
            enemy_type=EnemyType.VAMPIRE,
            health=random.randint(4,8) + level,  # высокое
            agility=random.randint(4,7),  # высокая
            strength=5 if (temp:= random.randint(3,5) + level) > 7 else temp,  # средняя
            hostility=random.randint(5,8),  # высокая
            symbol='v',
            color='red'
        )
        self.first_attack = True

    @property
    def get(self):
        return [self.type.name, self.health, self.agility, self.strength, self.hostility, self.symbol, self.color, self.x, self.y, self.is_in_combat, self.is_visible, self.is_mimiq]

    def move_pattern(self, player_x, player_y):
        return super().move_pattern(player_x, player_y)

    def attack(self, target):
        """Первый удар всегда мимо, следующие крадут часть максимальное здоровье"""
        if self.first_attack:
            self.first_attack = False
            return 0, False

        if self.calculate_hit(target.agility):
            damage = self.calculate_damage()
            target.health -= damage
            if hasattr(target, 'max_health'):
                target.max_health -= damage // 4
            return damage, True
        return 0, False


class Ghost(Enemy):
    def __init__(self, level):
        # super().__init__(
        #     enemy_type=EnemyType.GHOST,
        #     health=30,  # низкое
        #     agility=80,  # высокая
        #     strength=20,  # низкая
        #     hostility=3,  # низкая
        #     symbol='g',
        #     color='white'
        # )
        super().__init__(
            enemy_type=EnemyType.GHOST,
            health=random.randint(1,3) + level,  # низкое
            agility=random.randint(6,8),  # высокая
            strength=random.randint(1,2),  # низкая
            hostility=random.randint(1,3),  # низкая
            symbol='g',
            color='white'
        )
        self.is_visible = True
        self.teleport_cooldown = 0
    
    @property
    def get(self):
        return [self.type.name, self.health, self.agility, self.strength, self.hostility, self.symbol, self.color, self.x, self.y, self.is_in_combat, self.is_visible, self.is_mimiq]

    def move_pattern(self, player_x, player_y):
        """Телепортируется и делается невидимым"""
        self.teleport_cooldown -= 1

        if self.teleport_cooldown <= 0 and not self.is_in_combat:
            # Телепортация
            self.teleport_cooldown = 3
            self.is_visible = random.random() > 0.3  # 70% chance to be visible

            # Случайная телепортация в пределах комнаты
            return (random.randint(-3, 3), random.randint(-3, 3))

        return super().move_pattern(player_x, player_y)


class Ogre(Enemy):
    def __init__(self, level):
        # super().__init__(
        #     enemy_type=EnemyType.OGRE,
        #     health=12,  # очень высокое
        #     agility=15,  # низкая
        #     strength=4,  # очень высокая
        #     hostility=5,  # средняя
        #     symbol='O',
        #     color='yellow'
        # )
        super().__init__(
            enemy_type=EnemyType.OGRE,
            health=random.randint(10,13) + level,  # очень высокое
            agility=random.randint(10,15),  # низкая
            strength=4 if (temp:= random.randint(3,5) + level) > 8 else temp,  # очень высокая
            hostility=random.randint(4,6),  # средняя
            symbol='O',
            color='yellow'
        )
        self.is_resting = False
        self.will_counterattack = False

    @property
    def get(self):
        return [self.type.name, self.health, self.agility, self.strength, self.hostility, self.symbol, self.color, self.x, self.y, self.is_in_combat, self.is_visible, self.is_mimiq]
    
    def move_pattern(self, player_x, player_y):
        """Огр ходит на две клетки"""
        dx, dy = super().move_pattern(player_x, player_y)
        return (dx * 2, dy * 2)

    def attack(self, target):
        """Отдыхает после атаки, затем контратакует"""
        if self.is_resting:
            self.is_resting = False
            self.will_counterattack = True
            return 0, False

        if self.will_counterattack:
            self.will_counterattack = False
            # Гарантированная контратака
            damage = self.calculate_damage() * 2  # Усиленная контратака
            target.health -= damage
            return damage, True

        success = super().attack(target)
        if success[1]:  # Если атака успешна
            self.is_resting = True
        return success


class SnakeMage(Enemy):
    def __init__(self, level):
        # super().__init__(
        #     enemy_type=EnemyType.SNAKE_MAGE,
        #     health=50,  # среднее
        #     agility=90,  # очень высокая
        #     strength=30,  # средняя
        #     hostility=7,  # высокая
        #     symbol='s',
        #     color='white'
        # )
        super().__init__(
            enemy_type=EnemyType.SNAKE_MAGE,
            health=random.randint(2,5) + level,  # среднее
            agility=random.randint(7,9),  # очень высокая
            strength=3 if (temp:= random.randint(2,5) + level) > 7 else temp,  # средняя
            hostility=random.randint(5,7),  # высокая
            symbol='s',
            color='white'
        )
        self.diagonal_direction = 1

    @property
    def get(self):
        return [self.type.name, self.health, self.agility, self.strength, self.hostility, self.symbol, self.color, self.x, self.y, self.is_in_combat, self.is_visible, self.is_mimiq]
    
    def move_pattern(self, player_x, player_y):
        """двигается по диагонали, меняя направление"""
        self.diagonal_direction *= -1  

        if self.diagonal_direction == 1:
            return (1, 1)
        else:
            return (-1, -1)

    def attack(self, target):
        """Атака с шансом усыпления"""
        damage, hit = super().attack(target)

        if hit and random.random() < 0.3: 
            # Усыпление на один ход
            if hasattr(target, 'sleep_turns'):
                target.sleep_turns = 1

        return damage, hit

class Mimiq(Enemy):
    def __init__(self, level:int):
        super().__init__(
            enemy_type=EnemyType.MIMIQ,
            health=random.randint(1,3),  # низкая
            agility=random.randint(6,8),  # высокая
            strength=random.randint(1,3),  # низкая
            hostility=random.randint(1,3),  # низкая
            symbol='m',
            color='white'
        )
        self.is_resting = False
        self.will_counterattack = False

    @property
    def get(self):
        return [self.type.name, self.health, self.agility, self.strength, self.hostility, self.symbol, self.color, self.x, self.y, self.is_in_combat, self.is_visible, self.is_mimiq]

    def move_pattern(self, player_x, player_y):
        '''Стоит на месте приитвояясь предметом'''
        return (0, 0)




class EnemyFactory:
    def __init__(self, level:int):
        self.monster_list=[]


    def create_enemy(self, enemy_type, level:int):
        if enemy_type == EnemyType.ZOMBIE:
            # self.monster_list.append(Zombie.Zombie)
            return Zombie(level)
        elif enemy_type == EnemyType.VAMPIRE:
            # self.monster_list.append(Vampire.Vampire)
            return Vampire(level)
        elif enemy_type == EnemyType.GHOST:
            # self.monster_list.append(Ghost.Ghost)
            return Ghost(level)
        elif enemy_type == EnemyType.OGRE:
            # self.monster_list.append(Ogre.Ogre)
            return Ogre(level)
        elif enemy_type == EnemyType.SNAKE_MAGE:
            # self.monster_list.append(SnakeMage.SnakeMage)
            return SnakeMage(level)
        elif enemy_type == EnemyType.MIMIQ:
            return Mimiq(level)
        else:
            raise ValueError(f"Unknown enemy type: {enemy_type}")
        


# monster_list=[EnemyType.OGRE, EnemyType.GHOST, EnemyType.SNAKE_MAGE, EnemyType.VAMPIRE, EnemyType.ZOMBIE]
# monster_class=EnemyFactory()
# for i in range(1,6):
#     monster_class.monster_list.append(monster_class.create_enemy(random.choice(monster_list)).get)

# ['SNAKE_MAGE', 50, 90, 30, 7, 's', 'white', 0, 0, False]
# for el in monster_class.monster_list:
#     print(el)
    # print(f"{el.health}")

# print(monster_class.monster_list)