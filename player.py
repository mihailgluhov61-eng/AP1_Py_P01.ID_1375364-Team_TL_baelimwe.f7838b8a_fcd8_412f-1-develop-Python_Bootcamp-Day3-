# Персонаж:
import random
from .items import *
from enum import Enum

from Domain.god_mode import *

class hunger_degree(Enum):
    NORMAL=0
    HUNGRY=1
    VERY_HUNGRY=2
    STARVING=3
    DEATH=4

#константы шагов для голода
if GOD_MODE:
    HUNGRY_STEP=1000000
    VERY_HUNGRY_STEP=1500000
    STARVING_STEP=2000000
    DEATH_STEP=2500000
else:
    HUNGRY_STEP=1000
    VERY_HUNGRY_STEP=1500
    STARVING_STEP=2000
    DEATH_STEP=2500

# ГОЛОДНЫЕ ГОДЫ!
# HUNGRY_STEP=30 
# VERY_HUNGRY_STEP=60 
# STARVING_STEP=90
# DEATH_STEP=120 

class Player:
    def __init__(self, player_name:str):
        self.Level=1 #Уровень
        self.Health=2000 if GOD_MODE else 20 #Здоровье текущее
        self.MaxHealth=2000 if GOD_MODE else 20 #Здоровье максимальное
        self.Str=4 #Сила такущая - без оружия
        self.MaxStr=27 #Сила максимальный уровень (4 своя и 2 - сила макс оружия)
        self.Gold=0 #Золто
        self.Exp=10 #Опыт текущий -  вместо слово ловкость по заданию
        self.MaxExp=10 #Опыт для след уровня
        self.y=0
        self.x=0
        self.items_in_bag_dict={} #словарь всех предметов в сумке
        self.player_name=player_name
        self.hunger=hunger_degree.NORMAL # уровень голода
        self.weapon_in_hand=None

        self.result_game=None
        self.monster_killer=None

        self.appled_items=[]
        self.monster_kill=0 # количество побежденных противников
        self.eat_food=0 #количество съеденной еды,
        self.drank_elix=0 #количество выпитых эликсиров,
        self.read_scrool=0 #количество прочитанных свитков
        self.kick_monster=0 #количество нанесенных
        self.monster_kick=0 #пропущенных ударов
        self.step=0 #количество пройденных клеток
        self.magic_key=False #волшебный ключ от всех дверей

        '''
        При попышении уровня увеличивется здоровье, сила и увеличивается шанс попасть по врагам
        '''

    def set_level(self, lev):
        self.Level = lev

    @property
    def player(self):
        return [self.Level, self.Health, self.MaxHealth, self.Str, self.MaxStr, self.Gold, self.Exp, self.MaxExp, self.y, self.x, self.hunger, self.result_game, self.monster_killer]
    
    def get_weapon_in_hand(self):
        # [self.type_, self.class_, self.health, self.max_health, self.exp, self.Str, self.money, self.is_visible, self.y, self.x]
        if self.weapon_in_hand==None: return []
        else: return self.weapon_in_hand
    
    def generate_start_coord_player(self, start_room:list):
        self.y = random.randint(start_room[0]+1, start_room[0]+1 + start_room[2]-2)
        self.x = random.randint(start_room[1]+1, start_room[1]+1 + start_room[3]-2)

    def apply_item_from_bag(self, number:str):
        '''применяем предмет'''
        item = self.items_in_bag_dict.get(number, None)

        with open("debug.txt", 'a') as file:
            file.write(f"Применен предмет {item[0]}_{item[1]} health={item[2]}, max_health={item[3]}, exp={item[4]}, str={item[5]}, money={item[6]} временный {item[10]} временных на количество шагов {item[11]}\n")
        
        self.appled_items.append(item)
        old_item=None

        if item[0] == "WEAPON" and not self.weapon_in_hand:
            self.weapon_in_hand = item
        elif item[0] == "WEAPON" and self.weapon_in_hand:
            old_item=self.weapon_in_hand
            self.weapon_in_hand = item
            self.Str -= old_item[5]

        # [self.type_,      self.class_,      self.health, self.max_health, self.exp, self.Str, self.money, self.is_visible, self.y, self.x, self.is_temporary, self.step_action]
        # [self.type_.name, self.class_.name, self.health, self.max_health, self.exp, self.Str, self.money, self.is_visible, self.y, self.x]
        #           0              1                2           3               4          5        6               7           8       9

        self.MaxHealth +=  item[3]
        if item[0] == "ELIXIR":
            self.Health = self.Health + item[2]
            self.drank_elix+=1
        
        if item[0] == "FOOD":
            self.eat_food+=1
        if item[0] == "SCROLL":
            self.read_scrool+=1
        
        if self.Health>self.MaxHealth: self.MaxHealth=self.Health 

        self.Str += item[5]
        if self.MaxStr < self.Str and not item[10]:
            self.MaxStr = self.Str

        self.Gold += item[6]
        self.Exp += item[4]


        if item[0] == "FOOD":
            self.hunger=hunger_degree.NORMAL # перекусил - нет голода 

        new_dict={}
        i=1
        for k,v in self.items_in_bag_dict.items():
            if k==number:
                continue
            else:
                new_dict.update({str(i):v})
                i+=1

        self.items_in_bag_dict=new_dict   

        if old_item!=None: return old_item
    
    def eject_item_from_bag(self, number:str):
        '''выкидываем предмет'''
        item = self.items_in_bag_dict.get(number, None)
        # [self.type_.name, self.class_.name, self.health, self.max_health, self.exp, self.Str, self.money, self.is_visible, self.y, self.x]
        #           0              1                2           3               4          5        6               7           8       9
        item = self.items_in_bag_dict.get(number, None)

        new_dict={}
        i=1
        for k,v in self.items_in_bag_dict.items():
            if k==number:
                continue
            else:
                new_dict.update({str(i):v})
                i+=1

        self.items_in_bag_dict=new_dict   

        return item


