import enum
import random 

from Domain.god_mode import *


class Items_TYPE(enum.Enum):
    TREASURE = 0 # сокровища (имеют стоимость, накапливаются и влияют на итоговый рейтинг, можно получить только при победе над монстром);
    FOOD = 1 # еда (восстанавливает здоровье на некоторую величину);
    ELIXIR = 2 # эликсиры (временно повышают одну из характеристик: ловкость, силу, максимальное здоровье);
    SCROLL = 3 # свитки (постоянно повышают одну из характеристик: ловкость, силу, максимальное здоровье);
    WEAPON = 4 # оружие (имеют характеристику силы, при использовании оружия меняется формула вычисления наносимого урона).
    MAGIC_KEY=5 #ключ от всех закрытых дверей

class TREASURE_class(enum.Enum):
    GOLD = 0
    MONEY = 1 # легче нести больше значение

class FOOD_class(enum.Enum):
    CHICKEN = 0
    BURGER = 1 
    CAKE = 2

class ELIXIR_class(enum.Enum):
    POSITIVE_EXP = 0
    POSITIVE_HEALTH = 1
    POSITIVE_STR = 2
    NEGATIVE_EXP = 3
    NEGATIVE_HEALTH = 4
    NEGATIVE_STR = 5
    NEGATIVE_TREASURE = 6

class SCROLL_class(enum.Enum):
    POSITIVE_EXP = 0
    POSITIVE_HEALTH = 1
    POSITIVE_STR = 2
    NEGATIVE_EXP = 3
    NEGATIVE_HEALTH = 4
    NEGATIVE_STR = 5

class WEAPON_class(enum.Enum):
    SWORD = 0 # меч
    AXE = 1 # топор
    CROSSBOW = 2 #арбалет
    MACE = 3 #булава
    KNIFE = 4 #нож


class Items:
    def __init__(self):
        self.type_=None #тип
        self.class_=None #подтип
        self.health=0 #здоровье (количество единиц повышения, для еды)
        self.max_health=0 #максимальный уровень здоровья (количество единиц повышения, для свитков и эликсиров, вместе с этим повышается и сам уровень здоровья)
        self.exp=0 #опыт - ловкость (количество единиц повышения, для свитков и эликсиров)
        self.Str=0 #сила (количество единиц повышения, для свитков, эликсиров и оружия)
        self.money=0 #стоимость (для сокровищ)
        self.is_visible=GOD_EYE
        self.x=0
        self.y=0

        self.is_temporary = False
        self.step_action = 0
    
    def get_item(self):
        # return [self.type_.name, self.class_.name, self.health, self.max_health, self.exp, self.Str, self.money, self.is_visible, self.y, self.x]
        return [self.type_, self.class_, self.health, self.max_health, self.exp, self.Str, self.money, self.is_visible, self.y, self.x, self.is_temporary, self.step_action]
    
    def set_coord(self, y, x):
        self.x=x
        self.y=y

    def generate_MAGIC_KEY(self, y, x):
        self.type_ = Items_TYPE.MAGIC_KEY
        self.class_ = "MAGIC_KEY"

        self.health=0
        self.max_health=0 
        self.exp=0
        self.Str=0 
        self.money=0
        self.y=y
        self.x=x
        self.is_temporary = False
        self.step_action = 0

        return [self.type_.name, self.class_, self.health, self.max_health, self.exp, self.Str, self.money, self.is_visible, self.y, self.x, self.is_temporary, self.step_action]
    


    def generate_TREASURE(self, y, x):
        # по сравнению с заданием расширил. добавил золото - тяжелое и немного его и бумажные деньги
        self.type_ = Items_TYPE.TREASURE
        self.class_ = random.choice([TREASURE_class.GOLD, TREASURE_class.MONEY])

        self.health=0
        self.max_health=0 
        self.exp=0
        self.Str=0 
        self.money=0

        if self.class_==TREASURE_class.GOLD: self.money=random.randint(1,101)
        else: self.money=random.randint(50,501)

        self.y=y
        self.x=x

        self.is_temporary = False
        self.step_action = 0

        if self.health<0: self.health=0
        if self.max_health<0: self.max_health=0 
        if self.exp<0: self.exp=0
        if self.Str<0: self.Str=0 
        if self.money<0: self.money=0

        return [self.type_.name, self.class_.name, self.health, self.max_health, self.exp, self.Str, self.money, self.is_visible, self.y, self.x, self.is_temporary, self.step_action]
    

    def generate_FOOD(self, y, x):
        # по сравнению с заданием расширил. курица, бургер и торт
        self.type_ = Items_TYPE.FOOD
        self.class_ = random.choice([FOOD_class.CHICKEN, FOOD_class.BURGER, FOOD_class.CAKE])

        self.health=0
        self.max_health=0 
        self.exp=0
        self.Str=0 
        self.money=0

        if self.class_==FOOD_class.CHICKEN:
            self.health=4
            self.max_health=2
        elif self.class_==FOOD_class.BURGER:
            self.health=3
            self.max_health=1
        elif self.class_==FOOD_class.CAKE:
            self.health=2
            self.max_health=0

        self.y=y
        self.x=x

        self.is_temporary = False
        self.step_action = 0

        if self.health<0: self.health=0
        if self.max_health<0: self.max_health=0 
        if self.exp<0: self.exp=0
        if self.Str<0: self.Str=0 
        if self.money<0: self.money=0

        return [self.type_.name, self.class_.name, self.health, self.max_health, self.exp, self.Str, self.money, self.is_visible, self.y, self.x, self.is_temporary, self.step_action]

        # return [self.type_.name, self.class_.name, self.health, self.max_health, self.exp, self.Str, self.money, self.is_visible, self.y, self.x]
    
    def generate_ELIXIR(self, y, x):
        # по сравнению с заданием расширил. не до оригинала, конечно, но вариаций сильно больше, чем требовалось. полный рандом
        self.type_ = Items_TYPE.ELIXIR
        self.class_ = random.choice([ELIXIR_class.POSITIVE_EXP, ELIXIR_class.NEGATIVE_EXP, ELIXIR_class.NEGATIVE_HEALTH, ELIXIR_class.POSITIVE_HEALTH, ELIXIR_class.POSITIVE_STR, ELIXIR_class.NEGATIVE_STR, ELIXIR_class.NEGATIVE_TREASURE])
        
        self.health=0
        self.max_health=0 
        self.exp=0
        self.Str=0 
        self.money=0

        if self.class_==ELIXIR_class.POSITIVE_EXP:
            self.exp=random.randint(1,6)
        elif self.class_==ELIXIR_class.NEGATIVE_EXP:
            self.exp=-random.randint(1,4)
        elif self.class_==ELIXIR_class.NEGATIVE_HEALTH:
            self.health=-random.randint(1,5)
        elif self.class_==ELIXIR_class.POSITIVE_HEALTH:
            self.health=random.randint(1,5)
            self.max_health=random.randint(1,3)
        elif self.class_==ELIXIR_class.POSITIVE_STR:
            self.Str=random.randint(1,4)
        elif self.class_==ELIXIR_class.NEGATIVE_STR:
            self.Str=-random.randint(1,4)
        elif self.class_==ELIXIR_class.NEGATIVE_TREASURE:
            self.money=-random.randint(1,31)

        self.is_temporary = random.choices([True, False], weights=[0.2, 0.8])
        self.step_action = random.randint(100,200) if self.is_temporary else 0

        self.y=y
        self.x=x

        if self.health<0: self.health=0
        if self.max_health<0: self.max_health=0 
        if self.exp<0: self.exp=0
        if self.Str<0: self.Str=0 
        if self.money<0: self.money=0

        return [self.type_.name, self.class_.name, self.health, self.max_health, self.exp, self.Str, self.money, self.is_visible, self.y, self.x, self.is_temporary, self.step_action]
    
    def generate_SCROLL(self, y, x):
        self.type_ = Items_TYPE.SCROLL
        self.class_ = random.choice([SCROLL_class.POSITIVE_EXP, SCROLL_class.NEGATIVE_EXP, SCROLL_class.NEGATIVE_HEALTH, SCROLL_class.POSITIVE_HEALTH, SCROLL_class.POSITIVE_STR, SCROLL_class.NEGATIVE_STR])
        
        self.health=0
        self.max_health=0 
        self.exp=0
        self.Str=0 
        self.money=0

        if self.class_==SCROLL_class.POSITIVE_EXP:
            self.exp=random.randint(1,6)
        elif self.class_==SCROLL_class.NEGATIVE_EXP:
            self.exp=-random.randint(1,4)
        elif self.class_==SCROLL_class.NEGATIVE_HEALTH:
            self.health=-random.randint(1,5)
        elif self.class_==SCROLL_class.POSITIVE_HEALTH:
            self.health=random.randint(1,5)
            self.max_health=random.randint(1,3)
        elif self.class_==SCROLL_class.POSITIVE_STR:
            self.Str=random.randint(1,4)
        elif self.class_==SCROLL_class.NEGATIVE_STR:
            self.Str=-random.randint(1,4)
        

        self.is_temporary = random.choices([True, False], weights=[0.8, 0.2])
        self.step_action = random.randint(100,200) if self.is_temporary else 0

        self.y=y
        self.x=x

        if self.health<0: self.health=0
        if self.max_health<0: self.max_health=0 
        if self.exp<0: self.exp=0
        if self.Str<0: self.Str=0 
        if self.money<0: self.money=0

        return [self.type_.name, self.class_.name, self.health, self.max_health, self.exp, self.Str, self.money, self.is_visible, self.y, self.x, self.is_temporary, self.step_action]

    def generate_WEAPON(self, y, x):
        self.type_ = Items_TYPE.WEAPON
        self.class_ = random.choice([WEAPON_class.AXE, WEAPON_class.CROSSBOW, WEAPON_class.MACE, WEAPON_class.AXE, WEAPON_class.KNIFE, WEAPON_class.SWORD])

        self.health=0
        self.max_health=0 
        self.exp=0
        self.Str=0 
        self.money=0

        if self.class_==WEAPON_class.SWORD:
            self.Str=random.randint(14,19)
        elif self.class_==WEAPON_class.AXE:
            self.Str=random.randint(15,23)
        elif self.class_==WEAPON_class.CROSSBOW:
            self.Str=random.randint(10,21)
        elif self.class_==WEAPON_class.MACE:
            self.Str=random.randint(16,23)      
        elif self.class_==WEAPON_class.KNIFE:
            self.Str=random.randint(7,17)

        self.y=y
        self.x=x

        self.is_temporary = False
        self.step_action = 0

        if self.health<0: self.health=0
        if self.max_health<0: self.max_health=0 
        if self.exp<0: self.exp=0
        if self.Str<0: self.Str=0 
        if self.money<0: self.money=0

        return [self.type_.name, self.class_.name, self.health, self.max_health, self.exp, self.Str, self.money, self.is_visible, self.y, self.x, self.is_temporary, self.step_action]




