# Уровень;
from .door import *
from .room import *
from .items import *
from .bag import *
from .monsters import *
import random
import heapq

from Domain.god_mode import *

HEIGHT_TERMINAL=55
WIDTH_TERMINAL=170

class Level:
    def __init__(self):
        self.level=1 # уровень
        self.room_list=[] # список всех комнат
        self.corridor_list=[] # список всех коридоров
        self.door_list=[] # список всех дверей уровня
        self.start_room=None # стартовая комната
        self.finish_room=None # финишная комната
        self.tree_list=[] # список связей комнат
        self.room_coords_list=[] # список координа каждой точки каждой комнаты, включая стены
        self.room_coords_list_for_items_and_monster=[] # список координат внутрянки комнат, кроме стен и первой комнат
        self.items_coords_list=[] # список координат и типов предмето
        self.monsters_coords_list=[] # список координат и типов монстров
        self.finish=[]

        self.room_for_keys=[]
        self.room_for_close_doors=[]
        self.coord_for_keys=[]
        self.coord_for_close_door=[]
        self.close_door_roords=[]

    def __generate_room(self, level):
        if level<3:
            chance_fog_of_war=0
        elif 3<=level<6:
            chance_fog_of_war=0.05
        else:
            chance_fog_of_war=0.15
        for i in range(9):
            h, w = random.randint(4, 14), random.randint(8, 30)
            x, y = random.randint(3, WIDTH_TERMINAL-w-6), random.randint(3, HEIGHT_TERMINAL-h-5)
            fog_of_war = random.choices([True, False], weights=[chance_fog_of_war, 1-chance_fog_of_war])[0]

            temp = Room(y, x, h, w, fog_of_war)
            while any(not Room.is_correct_room(temp, room_) for room_ in self.room_list):
                h, w = random.randint(4, 10), random.randint(4, 20)
                x, y = random.randint(3, WIDTH_TERMINAL-w-6), random.randint(3, HEIGHT_TERMINAL-h-3)
                temp = Room(y, x, h, w, fog_of_war)
            self.room_list.append(temp)

            for x_ in range(temp.x, temp.x+temp.w + 1):
                for y_ in range(temp.y, temp.y+temp.h + 1):
                    self.room_coords_list.append([y_, x_])

        self.start_room = random.choice(self.room_list)
        self.start_room.is_visited=True #открываем отображение стартовой комнаты 

        temp = self.room_list.copy()
        temp.remove(self.start_room)
        self.finish_room = random.choice(temp)

        for room_ in temp:
            for x_ in range(room_.x+1, room_.x+room_.w):
                for y_ in range(room_.y+1, room_.y+room_.h):
                    self.room_coords_list_for_items_and_monster.append([y_, x_])

    @staticmethod
    def room_distance(room1: 'Room', room2: 'Room'):
        return ((room2.x - room1.x) **2 + (room2.y - room1.y)**2) ** 0.5
    
    @staticmethod
    def coord_distance(coord1: list, coord2: list):
        return ((coord2[0] - coord1[0]) **2 + (coord2[1] - coord1[1])**2) ** 0.5
    
    @staticmethod
    def coord_distance_manhethen(coord1: list, coord2: list):
        return abs(coord2[0]-coord1[0]) + abs(coord2[1]-coord1[1])
        
    def check_coords_in_room(self, point:list):
        # тут point = [y,x]
        y,x = point
        if y<=0 or y >= HEIGHT_TERMINAL-1 or x<=0 or x>=WIDTH_TERMINAL-1:
            return True #стены
        return point in self.room_coords_list
    
    def __get_coords_perimeter_room(self, room_:'Room'):
        '''
        получает координаты периметра комнаты для поиска лучшего размещения дверей
        '''
        coords_perimeter_room=[]
        for x_ in range(room_.x, room_.x + room_.w):
            coords_perimeter_room.append([room_.y, x_])
            coords_perimeter_room.append([room_.y + room_.h, x_])
        for y_ in range(room_.y, room_.y + room_.h):
            coords_perimeter_room.append([y_, room_.x])
            coords_perimeter_room.append([y_, room_.x + room_.w]) #!!!! -1

        # print(coords_perimeter_room) 
        corners = [[room_.y,room_.x], 
                      [room_.y + room_.h, room_.x],
                      [room_.y + room_.h, room_.x + room_.w], 
                      [room_.y, room_.x + room_.w],
                      [room_.y, room_.x + room_.w-1]]
        
        coords_perimeter_room_res= [[y,x] for (y,x) in coords_perimeter_room if [y,x] not in corners]

        return coords_perimeter_room_res
 
    def __get_best_coords_for_door(self, room_:'Room'):
        '''
        две точки на периметре комнат
        '''
        perimeter = self.__get_coords_perimeter_room(room_)
        return random.choice(perimeter)

    def generate_tree(self):
        # делаем матрицу графов (центров комнат)
        matrix=[[0 for i in range(len(self.room_list))] for j in range(9)]
        for i in range(len(self.room_list)):
            for j in range(len(self.room_list)):
                if i==j: matrix[i][j]=float('inf') # бесконечно большой флоат
                else: matrix[i][j] = round(self.room_distance(self.room_list[j], self.room_list[i]), 1)

        # ищем минималное остовное дерево по алгоритму Прима
        # https://ru.wikipedia.org/wiki/Алгоритм_Прима
        set_U, set_V=set(), set(range(len(self.room_list)))

        set_V.remove(0)
        set_U.add(0) # начинаем с 0 графа-комнаты

        while len(set_V):
            min_road=float('inf')

            for u in set_U:
                for v in set_V:
                    if matrix[u][v] < min_road and matrix[u][v] != 0:
                        min_road = matrix[u][v]
                        min_elem = v
                        start_graph = u
                        finish_graph = v
            
            set_U.add(min_elem)
            set_V.remove(min_elem)

            self.tree_list.append([start_graph+1, finish_graph+1])

        #формируем перечень комнат для размещения ключей
        for (a,b) in self.tree_list:
            if a==1: self.room_for_keys.append(b)
            if b==1: self.room_for_keys.append(a)

        #формируем перечень комнат для заркытия дверей
        for (a,b) in self.tree_list:
            if a in self.room_for_keys and a!=1:
                if b!=1: self.room_for_close_doors.append(b)
            if b in self.room_for_keys and b!=1:
                if a!=1: self.room_for_close_doors.append(a)
                   
        #формируем перечень координат для размещения ключей
        for i in self.room_for_keys:
            room_=self.room_list[i-1]
            for x_ in range(room_.x+1, room_.x+room_.w):
                for y_ in range(room_.y+1, room_.y+room_.h):
                    self.coord_for_keys.append([y_, x_])

        #формируем перечень координат для закрытия дверей
        for i in self.room_for_close_doors:
            room_=self.room_list[i-1]
            for x_ in range(room_.x, room_.x + room_.w):
                self.coord_for_close_door.append([room_.y, x_])
                self.coord_for_close_door.append([room_.y + room_.h, x_])
            for y_ in range(room_.y, room_.y + room_.h):
                self.coord_for_close_door.append([y_, room_.x])
                self.coord_for_close_door.append([y_, room_.x + room_.w])

        # with open("debug.txt", 'a') as file:
        #     with open("debug.txt", "a") as file:
        #         file.write("tree: " + "-".join(f"({a},{b})" for a,b in self.tree_list) + "\n")
        #         file.write("room_for_keys: " + ", ".join(str(r) for r in self.room_for_keys) + "\n")
        #         file.write("room_for_close_doors: " + ", ".join(str(r) for r in self.room_for_close_doors) + "\n")
        #         file.write("coord_for_close_door: " + ", ".join(str(r) for r in self.coord_for_close_door) + "\n")

        #         # file.write("rooms: " + ", ".join(str(r) for r in self.room_list) + "\n")
        #         file.write("coord for keys: " + ", ".join(f"({a},{b})" for a,b in self.coord_for_keys) + "\n")

            
        # # добавлем дополнительные связи между комнатами рандомные
        # count_add_road = random.randint(0,6)

        # for i in range(count_add_road):
        #     random_first_room = random.randint(1,len(self.room_list))
        #     random_second_room = random.randint(1,len(self.room_list))
        #     if random_second_room==random_first_room:
        #         random_second_room=(random_second_room+1)%len(self.room_list)
            
        #     if [random_first_room, random_second_room] not in self.tree_list and [random_second_room, random_first_room] not in self.tree_list:
        #         self.tree_list.append([random_first_room, random_second_room])

    def count_occupied_coords(self, y, x):
        # вверх, вниз, влево, вправо
        up=0
        temp_y=y-1
        while self.check_coords_in_room([temp_y,x]):
            temp_y-=1
            up+=1
        down=0
        temp_y=y+1
        while self.check_coords_in_room([temp_y,x]):
            temp_y+=1
            down+=1
        left=0
        temp_x=x-1
        while self.check_coords_in_room([y,temp_x]):
            temp_x-=1
            left+=1
        right=0
        temp_x=x+1
        while self.check_coords_in_room([y,temp_x]):
            temp_x+=1
            right+=1
        
        return [up, down, left, right]

    def generate_corridor(self):
        for road in self.tree_list:
            door_coords = self.__get_best_coords_for_door(self.room_list[road[0]-1]), self.__get_best_coords_for_door(self.room_list[road[1]-1])
            (y1, x1), (y2, x2) = door_coords

            if self.room_list[road[0]-1].is_visited == True:
                if [y1, x1] in self.coord_for_close_door:
                    dr1=Door(y1, x1,True,None,"close", True)
                    self.close_door_roords.append([y1, x1]) 
                else:
                    dr1=Door(y1, x1,False,None,"open", True)
            else:
                if [y1, x1] in self.coord_for_close_door:
                    dr1=Door(y1, x1, True,None,"close", False)
                    self.close_door_roords.append([y1, x1]) 
                else:
                    dr1=Door(y1, x1, False,None,"open", False)
            self.door_list.append(dr1)

            if self.room_list[road[1]-1].is_visited == True:
                if [y2, x2] in self.coord_for_close_door:
                    dr2=Door(y2, x2,True,None,"close", True)
                    self.close_door_roords.append([y2, x2]) 
                else:
                    dr2=Door(y2, x2,False,None,"open", True)
            else:
                if [y2, x2] in self.coord_for_close_door:
                    dr2=Door(y2, x2, True,None,"close", False)
                    self.close_door_roords.append([y2, x2]) 
                else:
                    dr2=Door(y2, x2, False,None,"open", False)
            #     dr2=Door(y2, x2, False,None,"open", True)
            # else:
            #     dr2=Door(y2, x2, False,None,"open", False)
            self.door_list.append(dr2)

            # добавляем двери
            self.corridor_list.append([y1, x1, False])
            self.corridor_list.append([y2, x2, False])

            cur_y, cur_x = y1, x1
            visited = {(y1, x1)}
            last_move = None  # чтобы не бгал туда-сюда

            while (cur_y, cur_x) != (y2, x2):
                # возможные направления движения
                moves = [
                    (cur_y + 1, cur_x),  # вниз
                    (cur_y - 1, cur_x),  # вверх
                    (cur_y, cur_x - 1),  # влево
                    (cur_y, cur_x + 1),  # вправо
                ]

                #оцениваем каждый ход
                scores = []
                for move in moves:
                    if move in visited:
                        score = float('inf')  # уже были
                    elif self.check_coords_in_room(list(move)):
                        score = float('inf')  # нельзя через комнату
                    else:
                        # добавим лёгкий "штраф" за смену направления
                        dist = self.coord_distance(list(move), [y2, x2])
                        if last_move and (
                            (move[0]-cur_y, move[1]-cur_x) != last_move
                        ):
                            dist += 0.2  # немного хуже, чем продолжать в ту же сторону
                        score = dist
                    scores.append(score)

                # ели можно попасть в дверь напрямую
                if [y2, x2] in [list(m) for m in moves]:
                    cur_y, cur_x = y2, x2
                    # self.corridor_list.append([cur_y, cur_x, False])
                    self.corridor_list.append([next_y, next_x, GOD_EYE])
                    break

                # если все направления заняты — выходим
                if all(s == float('inf') for s in scores):
                    break

                #лучшее направление
                best_index = scores.index(min(scores))
                next_y, next_x = moves[best_index]
                # self.corridor_list.append([next_y, next_x, False])
                self.corridor_list.append([next_y, next_x, GOD_EYE])
                visited.add((next_y, next_x))

                last_move = (next_y - cur_y, next_x - cur_x)
                cur_y, cur_x = next_y, next_x
    
    def generate_item_for_level(self, level, balance:str):
        self.level=level
        if level<6:
            count_TREASURE = random.randint(1,3) # сокровища
            count_FOOD = random.randint(1,2) # еда
            count_ELIXIR = random.randint(0,2) # эликсиры 
            count_SCROLL = random.randint(0,2) # свитки 
            count_WEAPON = random.randint(0,3) # оружие 
        elif 6 <= level < 13:
            count_TREASURE = random.randint(1,5) # сокровища
            count_FOOD = random.randint(2,4) # еда
            count_ELIXIR = random.randint(0,4) # эликсиры 
            count_SCROLL = random.randint(0,5) # свитки 
            count_WEAPON = random.randint(0,3) # оружие 
        else:
            count_TREASURE = random.randint(2,9) # сокровища
            count_FOOD = random.randint(3,8) # еда
            count_ELIXIR = random.randint(1,7) # эликсиры 
            count_SCROLL = random.randint(0,6) # свитки 
            count_WEAPON = random.randint(0,4) # оружие 

        if balance=="HARD":
            count_FOOD*=2
            count_ELIXIR*=2

        item = Items()
        for i in range(count_TREASURE):
            y,x = random.choice(self.room_coords_list_for_items_and_monster)
            self.room_coords_list_for_items_and_monster.remove([y,x])
            self.items_coords_list.append(item.generate_TREASURE(y,x))
            if [y,x] in self.coord_for_keys: self.coord_for_keys.remove([y,x])
        for i in range(count_FOOD):
            y,x = random.choice(self.room_coords_list_for_items_and_monster)
            self.room_coords_list_for_items_and_monster.remove([y,x])
            self.items_coords_list.append(item.generate_FOOD(y,x))
            if [y,x] in self.coord_for_keys: self.coord_for_keys.remove([y,x])
        for i in range(count_ELIXIR):
            y,x = random.choice(self.room_coords_list_for_items_and_monster)
            self.room_coords_list_for_items_and_monster.remove([y,x])
            self.items_coords_list.append(item.generate_ELIXIR(y,x))
            if [y,x] in self.coord_for_keys: self.coord_for_keys.remove([y,x])
        for i in range(count_SCROLL):
            y,x = random.choice(self.room_coords_list_for_items_and_monster)
            self.room_coords_list_for_items_and_monster.remove([y,x])
            self.items_coords_list.append(item.generate_SCROLL(y,x))
            if [y,x] in self.coord_for_keys: self.coord_for_keys.remove([y,x])
        for i in range(count_WEAPON):
            y,x = random.choice(self.room_coords_list_for_items_and_monster)
            self.room_coords_list_for_items_and_monster.remove([y,x])
            self.items_coords_list.append(item.generate_WEAPON(y,x))
            if [y,x] in self.coord_for_keys: self.coord_for_keys.remove([y,x])

    def generate_monsters_for_level(self, level, balance:str):
        '''генерация монстров на карту уровня'''
        if level<6:
            monster_list_for_generate=[EnemyType.OGRE, EnemyType.SNAKE_MAGE]
            # monster_list_for_generate=[EnemyType.MIMIQ]
            count = 1 # количество монстров на уровне максимум = level + random(0, count)   
        elif 6 <= level < 12:
            monster_list_for_generate=[EnemyType.OGRE, EnemyType.GHOST, EnemyType.SNAKE_MAGE]
            count = 2 # количество монстров на уровне максимум = level + random(0, count)   
        elif 12 <= level < 18: 
            monster_list_for_generate=[EnemyType.OGRE, EnemyType.GHOST, EnemyType.SNAKE_MAGE, EnemyType.VAMPIRE]
            count = 3 # количество монстров на уровне максимум = level + random(0, count)   
        else:
            monster_list_for_generate=[EnemyType.OGRE, EnemyType.GHOST, EnemyType.SNAKE_MAGE, EnemyType.VAMPIRE, EnemyType.ZOMBIE, EnemyFactory.MIMIQ]
            count = 4 # количество монстров на уровне максимум = level + random(0, count)  

        if balance=="HARD":
            count=0

        # monster_list_for_generate=[EnemyType.MIMIQ]
        # count = 5 # количество монстров на уровне максимум = level + random(0, count)   

        monsters=EnemyFactory(level)
        monster_count_for_level=level+random.randint(0, count)
        for i in range(monster_count_for_level):
            # выбираем кооринаты для размещения монстров
            y,x = random.choice(self.room_coords_list_for_items_and_monster)
            monster=monsters.create_enemy(random.choice(monster_list_for_generate), level)
            monster.y,monster.x = y,x
            self.room_coords_list_for_items_and_monster.remove([y,x])

            if [y,x] in self.coord_for_keys: self.coord_for_keys.remove([y,x])

            self.monsters_coords_list.append(monster.get)

    def generate_magic_key(self, level):
        '''генерация волшебного ключа'''
        if level > 12: 
            item = Items()
            y,x = random.choice(self.coord_for_keys)
            if [y,x] in self.room_coords_list_for_items_and_monster: self.room_coords_list_for_items_and_monster.remove([y,x])
            if [y,x] in self.coord_for_keys: self.coord_for_keys.remove([y,x])

            self.items_coords_list.append(item.generate_MAGIC_KEY(y,x))


    def generate_finish_for_level(self, level):
        '''генерация перехода на след уровень'''
        # [self.y, self.x, self.h, self.w, self.fog_of_war, self.is_visited]
        y_, x_ = random.choice(self.room_coords_list_for_items_and_monster)
        self.finish=[y_,x_, GOD_EYE]
        
    def generate_level(self, level, balance:str):
        self.level=level
        if level < 6: # все комнаты с обычными дверями
            self.__generate_room(level)
        elif 6 <= level < 13: # 2 комнаты с цветными дверями (1 цвет)
            self.__generate_room(level)
        else: # 4 комнаты с цветными дверями (2 цвета)
            self.__generate_room(level)
        self.generate_tree() # сделали минимальное остовное дерево для комнат
        self.generate_corridor() # сгенерии коридоры от центров комнат по пути дерева
        self.generate_item_for_level(level, balance) #генерим предметы на карту
        self.generate_monsters_for_level(level, balance) # генерим монстров на карту
        self.generate_magic_key(level) #генерим ключ

        self.generate_finish_for_level(level) # генерим переход на след уровень
