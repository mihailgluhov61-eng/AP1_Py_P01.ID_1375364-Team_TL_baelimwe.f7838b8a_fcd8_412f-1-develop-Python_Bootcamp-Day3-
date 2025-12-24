import curses
from Domain.bag import *
from Domain.player import *
from collections import deque

from Domain.god_mode import *


class Controller:
    def __init__(self, y, x, room_list:list, corridor_list:list, door_list:list, items_coords_list:list, player:list, monsters_coords_list:list, finish:list):
        self.x=x
        self.y=y
        self.room_list=room_list
        # self.room_coords_list=room_coords_list # список координа каждой точки каждой комнаты, включая стены
        self.corridor_list=corridor_list
        self.door_list=door_list
        self.items_coords_list=items_coords_list # список координат и типов предметов

        self.player=player #данные об игроке [9]=x [8]=y
        self.monsters_coords_list=monsters_coords_list # список координат и типов монтсров
        self.finish=finish
        self.count_step_player=0

#----------------------
        self.monster_states = {}
        for i in range(len(self.monsters_coords_list)):
            self._init_monster_state(i)

        self.player_sleep = 0

    # ------------------------
    # Вспомогательные методы игрока
    # ------------------------
    def _get_player_coord(self):
        if hasattr(self.player, 'y') and hasattr(self.player, 'x'):
            return (self.player.y, self.player.x)
        else:
            pl = self.player.player
            return (pl[8], pl[9])

    def _set_player_health(self, new_health):
        if hasattr(self.player, 'health'):
            self.player.Health = new_health
        if hasattr(self.player, 'player'):
            try:
                self.player.Health = new_health
            except Exception:
                pass

    def _get_player_health(self):
        if hasattr(self.player, 'health'):
            return self.player.health
        if hasattr(self.player, 'player'):
            return self.player.player[1]
        return 0

    def _get_player_max_health(self):
        if hasattr(self.player, 'max_health'):
            return self.player.max_health
        if hasattr(self.player, 'player'):
            return self.player.player[2]
        return None

    def _set_player_max_health(self, val):
        if hasattr(self.player, 'max_health'):
            self.player.max_health = val
        if hasattr(self.player, 'player'):
            try:
                self.player.player[2] = val
            except Exception:
                pass

    def _get_player_strength(self):
        if hasattr(self.player, 'strength'):
            return self.player.strength
        if hasattr(self.player, 'player'):
            return self.player.player[3]
        return 1

    def _get_player_agility(self):
        if hasattr(self.player, 'agility'):
            return self.player.agility
        if hasattr(self.player, 'player'):
            return self.player.player[6]
        return 1

    # ------------------------
    # Состояние монстров
    # ------------------------

    def _init_monster_state(self, idx):
        self.monster_states[idx] = {
            'patrol_dir': random.choice([(0, 1), (1, 0), (0, -1), (-1, 0)]),
            'ogre_rest': False,
            'ogre_will_counter': False,
            'vampire_first': True,
            'ghost_cd': 0,
            'is_visible_toggle': True,
            'snake_dir': random.choice([(1, 1), (-1, -1), (1, -1), (-1, 1)]),
            'sleep_source': 0,
            'target': None,   # последняя известная позиция игрока
        }

    # ------------------------
    # Карта проходимости / FOV / pathfinding
    # ------------------------

    def _build_walkable(self):

        walkable = set()
        for c in self.corridor_list:
            walkable.add((c[0], c[1]))
        for room in self.room_list:
            for ry in range(room[0] + 1, room[0] + room[2]):
                for rx in range(room[1] + 1, room[1] + room[3]):
                    walkable.add((ry, rx))
        for d in self.door_list:
            walkable.add((d[0], d[1]))
        return walkable

    def _line_of_sight(self, from_y, from_x, to_y, to_x):
        walkable = self._build_walkable()

        y0, x0 = from_y, from_x
        y1, x1 = to_y, to_x

        dy = abs(y1 - y0)
        dx = abs(x1 - x0)
        sy = 1 if y0 < y1 else -1
        sx = 1 if x0 < x1 else -1

        err = dx - dy
        y, x = y0, x0

        while True:
            if (y, x) != (y0, x0) and (y, x) != (y1, x1):
                if (y, x) not in walkable:
                    return False

            if (y, x) == (y1, x1):
                break

            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

        return True

    def _next_step_towards(self, from_y, from_x, to_y, to_x):
        if (from_y, from_x) == (to_y, to_x):
            return (from_y, from_x)

        walkable = self._build_walkable()
        start = (from_y, from_x)
        goal = (to_y, to_x)

        if start not in walkable or goal not in walkable:
            return None

        q = deque()
        q.append(start)
        came_from = {start: None}

        directions = [
            (-1, 0), (1, 0), (0, -1), (0, 1),      
            (-1, -1), (-1, 1), (1, -1), (1, 1)     
        ]

        while q:
            y, x = q.popleft()
            if (y, x) == goal:
                break

            for dy, dx in directions:
                ny, nx = y + dy, x + dx
                if (ny, nx) not in walkable:
                    continue

                if dy != 0 and dx != 0:
                    if (y + dy, x) not in walkable or (y, x + dx) not in walkable:
                        continue

                if (ny, nx) in came_from:
                    continue

                came_from[(ny, nx)] = (y, x)
                q.append((ny, nx))

        if goal not in came_from:
            return None

        cur = goal
        while came_from[cur] != start and came_from[cur] is not None:
            cur = came_from[cur]
        return cur

    # ------------------------
    # Патрулирование
    # ------------------------

    def _patrol_move(self, mtype, idx, x, y):
        st = self.monster_states.setdefault(idx, {})

        if mtype == "ZOMBIE":
            if random.random() < 0.3:
                return (0, 0)
            
            dy, dx = random.choice([(0, 1), (0, -1), (1, 0), (-1, 0), (0, 0)])
            if not self.is_free_coord(y+dy,x+dx):
                return (0, 0)
        
            return (dy, dx)
            

        if mtype == "VAMPIRE":
            dirs = [(0, 1), (1, 0), (0, -1), (-1, 0)]
            idx_dir = st.get('patrol_i', 0)
            d = dirs[idx_dir % 4]
            if random.random() < 0.2:
                idx_dir = (idx_dir + 1) % 4
            st['patrol_i'] = idx_dir
            return d

        if mtype == "GHOST":
            if st.get('ghost_cd', 0) <= 0:
                st['ghost_cd'] = 3
                st['is_visible_toggle'] = (random.random() > 0.3)
                
                dy, dx = random.randint(-3, 3), random.randint(-3, 3)
                if not self.is_free_coord(y+dy,x+dx):
                    return (0, 0)
            
                return (dy, dx)
            
            else:
                st['ghost_cd'] = st.get('ghost_cd', 0) - 1
                return (0, 0)
            

        if mtype == "OGRE":
            if 'ogre_dir' not in st:
                st['ogre_dir'] = random.choice([(0, 1), (1, 0), (0, -1), (-1, 0)])
            if random.random() < 0.15:
                st['ogre_dir'] = random.choice([(0, 1), (1, 0), (0, -1), (-1, 0)])
            dy, dx = st['ogre_dir']


            if not self.is_free_coord(y+dy,x+dx):
                return (0, 0)

            return (dy, dx)


        if mtype == "SNAKE_MAGE":
            if 'snake_dir' not in st:
                st['snake_dir'] = random.choice([(1, 1), (-1, -1), (1, -1), (-1, 1)])
            if random.random() < 0.25:
                dy, dx = st['snake_dir']
                st['snake_dir'] = (dx, dy)
            dy, dx = st['snake_dir']

            if not self.is_free_coord(y+dy,x+dx):
                return (0, 0)

            return (dy, dx)
        
        if mtype == "MIMIQ":
            return (0, 0)
        
    
        return (0, 0)

    # ------------------------
    # Бой
    # ------------------------

    def _hit_success(self, attacker_dex, defender_dex):
        base = 0.6
        diff = attacker_dex - defender_dex
        chance = base + diff * 0.03
        chance = max(0.05, min(0.95, chance))
        return random.random() < chance

    def _fight_monster(self, m_idx):
        try:
            m = self.monsters_coords_list[m_idx]
        except IndexError:
            return True

        mtype = m[0]
        m_health = m[1]
        m_agil = m[2]
        m_str = m[3]

        if hasattr(self.player, 'player'):
            pl = self.player.player
            p_health = pl[1]
            p_max = pl[2]
            p_str = pl[3]
            p_agil = pl[4] # ловкость - exp который)
        else:
            p_health = self._get_player_health()
            p_max = self._get_player_max_health() or p_health
            p_str = self._get_player_strength()
            p_agil = self._get_player_agility()

        state = self.monster_states.setdefault(m_idx, {})

        if mtype == "GHOST":
            try:
                m[10] = True
            except Exception:
                pass
            state['is_in_combat'] = True

        if mtype == "MIMIQ":
            state['is_in_combat'] = True
            m[11] = True

        if mtype == "OGRE" and state.get('ogre_rest', False):
            player_hit = False
            if self.player_sleep <= 0 and self._hit_success(p_agil, m_agil):
                m_health -= p_str
                player_hit = True
                self.player.kick_monster+=1

            state['ogre_rest'] = False
            state['ogre_will_counter'] = True

            if m_health <= 0:
                try:
                    del self.monsters_coords_list[m_idx]
                except Exception:
                    pass
                self._reindex_monster_states()
                self._set_player_health(p_health)

                # НАГРАДА ЗА УБИЙСТВО ОГРА
                self.player[6]+=p_str*random.randint(6,11)
                self.player[6]+=p_str/(random.randint(10,15)) #увеличиваем ловкост на 10-15% от силы монстра

                return True

            m[1] = m_health
            self._set_player_health(p_health)
            return True

        player_first = (p_agil >= m_agil)
        seq = ['player', 'monster'] if player_first else ['monster', 'player']

        for actor in seq:
            if actor == 'player':
                if self.player_sleep > 0:
                    self.player_sleep -= 1
                else:
                    if mtype == "VAMPIRE" and state.get('vampire_first', True):
                        state['vampire_first'] = False
                    else:
                        if self._hit_success(p_agil, m_agil):
                            m_health -= p_str
                            self.player.kick_monster+=1

                if m_health <= 0:
                    try:
                        del self.monsters_coords_list[m_idx]
                    except Exception:
                        pass
                    self._reindex_monster_states()
                    self._set_player_health(p_health)
                    self.player.monster_kill+=1

                    # НАГРАДА ЗА УБИЙСТВО МОНСТРА
                    self.player.Gold+=p_str*random.randint(7,12)
                    self.player.Gold+=p_str/(random.randint(10,15)) #увеличиваем ловкост на 10-15% от силы монстра


                    return True

            else:
                if mtype == "OGRE":

                    if state.get('ogre_will_counter', False):
                        state['ogre_will_counter'] = False
                        damage = m_str
                        p_health -= damage
                    else:
                        if self._hit_success(m_agil, p_agil):
                            p_health -= m_str//2
                            self.player.monster_kick+=1

                        state['ogre_rest'] = True
               

                elif mtype == "ZOMBIE":
                    if self._hit_success(m_agil, p_agil):
                        p_health -= m_str
                        self.player.monster_kick+=1

                elif mtype == "GHOST":
                    if m[10] is True:
                        if self._hit_success(m_agil, p_agil):
                            p_health -= m_str
                            self.player.monster_kick+=1
                    else:
                        pass

                elif mtype == "SNAKE_MAGE":
                    if self._hit_success(m_agil, p_agil):
                        p_health -= m_str
                        self.player.monster_kick+=1
                        if random.random() < 0.3:
                            self.player_sleep = max(self.player_sleep, 1)

                elif mtype == "VAMPIRE":
                    if self._hit_success(m_agil, p_agil):
                        p_health -= m_str
                        self.player.monster_kick+=1
                        cur_max = self._get_player_max_health()
                        if cur_max is not None:
                            new_max = max(1, cur_max - (m_str // 4))
                            self._set_player_max_health(new_max)
                

                elif mtype == "MIMIQ":
                    if self._hit_success(m_agil, p_agil):
                        p_health -= m_str
                        self.player.monster_kick+=1

                else:
                    if self._hit_success(m_agil, p_agil):
                        p_health -= m_str
                        self.player.monster_kick+=1


                # игрока убили
                if p_health <= 0:
                    self._set_player_health(0)

                    self.player.result_game = "MOSTER_KILL"
                    self.player.monster_killer = mtype

                    return False

        m[1] = m_health
        self._set_player_health(p_health)

        if m[1] <= 0:
            try:
                del self.monsters_coords_list[m_idx]
            except Exception:
                pass
            self._reindex_monster_states()


        return True

    def _reindex_monster_states(self):
        # old_states = self.monster_states
        # self.monster_states = {}
        # for i in range(len(self.monsters_coords_list)):
        #     if i in old_states:
        #         self.monster_states[i] = old_states[i]
        #     else:
        #         self._init_monster_state(i)
        
        self.monster_states = {}
        for i in range(len(self.monsters_coords_list)):
            self._init_monster_state(i)

    # ------------------------
    # Обновление монстров (ход ИИ)
    # ------------------------

    def update_monsters(self):
        i = 0
        while i < len(self.monsters_coords_list):
            m = self.monsters_coords_list[i]
            mtype = m[0]
            m_x, m_y = m[7], m[8]
            hostility = m[4]

            py, px = self._get_player_coord()
            state = self.monster_states.setdefault(i, {})

            dist_to_player = abs(m_x - px) + abs(m_y - py)
            has_los = self._line_of_sight(m_y, m_x, py, px)

            if has_los and dist_to_player <= hostility:
                state['target'] = (py, px)

            target = state.get('target')
            chasing = target is not None

            moved = False

            if chasing:
                if mtype == "MIMIQ":
                    m[11]= self._line_of_sight(m_y, m_x, py, px)

                ty, tx = target
                step = self._next_step_towards(m_y, m_x, ty, tx)

                if step is not None:
                    new_y, new_x = step
                    if self.is_free_coord(new_y, new_x):
                        m[8], m[7] = new_y, new_x
                        m_y, m_x = new_y, new_x
                        moved = True
                else:
                    state['target'] = None
                    chasing = False

                py, px = self._get_player_coord()
                if chasing and (m_y, m_x) == (ty, tx) and not self._line_of_sight(m_y, m_x, py, px):
                    state['target'] = None

            if not chasing:
                dy, dx = self._patrol_move(mtype, i, m_x, m_y)
                new_y = m_y + dy
                new_x = m_x + dx
                if self.is_free_coord(new_y, new_x):
                    m[8], m[7] = new_y, new_x
                    m_y, m_x = new_y, new_x
                    moved = True

            py, px = self._get_player_coord()
            if m[8] == py and m[7] == px:

                # with open("debug.txt", 'a') as file:
                #     file.write(f"fight if run. mostrer_health={m[1]}, player_healt={self.player.Health}\n")

                alive = self._fight_monster(i)
                if not alive:
                    return False
                if i >= len(self.monsters_coords_list):
                    continue
            i += 1

        return True

    # ------------------------
    # Проверки карты / визиты / видимость
    # ------------------------

#----------------------
    def can_move(self, y, x, is_player=False):
        '''проверка, что координата внутри комнаты или коридора или в кооринате двери'''
        door_list_coord=[[elem[0], elem[1]] for elem in self.door_list]
        corridor_list_coord=[[elem[0], elem[1]] for elem in self.corridor_list]
        room_coords_list=[]
        
        close_door_coords=[[elem[0], elem[1]] for elem in self.door_list if elem[4]=="close"]

        for room in self.room_list:
            for y_ in range(room[0]+1, room[0]+1 + room[2]-1):
                for x_ in range(room[1]+1, room[1]+1 + room[3]-1):
                    room_coords_list.append([y_, x_])

        if [y,x] not in door_list_coord and [y,x] not in corridor_list_coord and [y,x] not in room_coords_list and not is_player:
            return False
        
        if [y,x] not in door_list_coord and [y,x] not in corridor_list_coord and [y,x] not in room_coords_list and is_player:
            return False
        if [y,x] in close_door_coords and not self.player.magic_key and [y,x] in close_door_coords and is_player:
            return False
        
        return True

    def is_free_coord(self, y, x):
        '''проверка, что координата внутри комнаты или коридора или в кооринате двери и она не занята монстром или предметом'''

        # it = [self.type_, self.class_, self.health, self.max_health, self.exp, self.Str, self.money, self.is_visible, self.y, self.x]
        #           0           1             2             3               4       5           6            7             8      9
        # [self.type.name, self.health, self.agility, self.strength, self.hostility, self.symbol, self.color, self.x, self.y, self.is_in_combat, self.is_visible]
        #        0              1               2           3              4             5           6            7      8          9                   10

        item_list_coord=[[item[8], item[9]] for item in self.items_coords_list]
        monster_list_coord=[[mnstr[8], mnstr[7]] for mnstr in self.monsters_coords_list]

        # corridor_list_coord=[[elem[0], elem[1]] for elem in self.corridor_list if elem[2]]

        if [y,x] in item_list_coord or not self.can_move(y,x) or [y,x] in monster_list_coord: #and [y,x] not in corridor_list_coord:
            return False
        
        return True

    def in_room(self, y, x, room:list):
        '''переданные координаты находятся внутри комнаты'''
        room_coords_list=[]
        for y_ in range(room[0]+1, room[0]+1 + room[2]):
                for x_ in range(room[1]+1, room[1]+1 + room[3]):
                    room_coords_list.append([y_, x_])
        return [y,x] in room_coords_list
    
    def in_perimeter_room(self, y, x, room:list):
        '''переданные координаты находятся на периметре комнаты'''
        coords_perimeter_room=[]
        for x_ in range(room[1], room[1] + room[3]):
            coords_perimeter_room.append([room[0], x_])
            coords_perimeter_room.append([room[0] + room[2], x_]) #!! -1
        for y_ in range(room[0], room[0] + room[2]):
            coords_perimeter_room.append([y_, room[1]])
            coords_perimeter_room.append([y_, room[1] + room[3]])
        return [y,x] in coords_perimeter_room

    def all_items_is_visible_FALSE(self):
        '''все предметы скрываем'''
        for it in self.items_coords_list:
            # it[7]=False
            it[7]=GOD_EYE
        self.finish[2]=False
    
    def all_monsters_is_visible_FALSE(self):
        '''все монстры скрываем'''
        for it in self.monsters_coords_list:
            if [it[8],it[7]] not in self.corridor_list: # если монстр вышел в коридор - видимый
                # it[10]=False
                it[10]=GOD_EYE

    def items_in_room_is_visible_TRUE(self, room:list):
        '''все предметы внутри комнаты отображаем'''
        # it = [self.type_, self.class_, self.health, self.max_health, self.exp, self.Str, self.money, self.is_visible, self.y, self.x]
        #           0           1             2             3               4       5           6            7             8      9
        # room = [self.y, self.x, self.h, self.w, self.fog_of_war, self.is_visited]
        #            0       1      2       3           4               5
        for it in self.items_coords_list:
            if it[8] > room[0] and it[8] <= room[0] + room[2] and it[9] > room[1] and it[9] < room[1] + room[3]:
                # with open("debug.txt","a") as file:
                #     file.write(f"запустили items=TRUE, {it[0]}\n")
                it[7]=True
        if self.finish[0] > room[0] and self.finish[0] <= room[0] + room[2] and self.finish[1] > room[1] and self.finish[1] < room[1] + room[3]:
            self.finish[2]=True

    def monsters_in_room_is_visible_TRUE(self, room:list):
        '''все враги внутри комнаты отображаем'''
        # [self.type.name, self.health, self.agility, self.strength, self.hostility, self.symbol, self.color, self.x, self.y, self.is_in_combat, self.is_visible]
        #        0              1               2           3              4             5           6            7      8          9                   10
        # room = [self.y, self.x, self.h, self.w, self.fog_of_war, self.is_visited]
        #            0       1      2       3           4               5
        for it in self.monsters_coords_list:
            if it[8] > room[0] and it[8] <= room[0] + room[2] and it[7] > room[1] and it[7] < room[1] + room[3] and it[0]!="GOST":
                it[10]=True
                if it[0]=="GOST": it[10]=random.choice([True, False])

    def change_coords_player(self, move:str):
        '''меняем координаты ирока на поле в зависимости от нажатой клавиши'''
        new_y, new_x = self.y, self.x
        if move in "kwA":# or go=="A":
            new_y=self.y-1
        elif move in "jsB":# or go=="B":
            new_y=self.y+1
        elif move in "ldC":# or go=="C":
            new_x=self.x+1
        elif move in "haD":# or go=="D":
            new_x=self.x-1
        #ниже - так в оригинальной версии
        elif move=="y": #вверх и влево
            new_x=self.x-1
            new_y=self.y-1
        elif move=="u": #вверх и вправо
            new_x=self.x+1
            new_y=self.y-1
        elif move=="y": #вниз и влево
            new_x=self.x-1
            new_y=self.y+1
        elif move=="u": #вниз и вправо
            new_x=self.x+1
            new_y=self.y+1
        return (new_y, new_x)

    def corridor_is_visited(self, new_y, new_x):
        '''Отметили коридор как посещенный'''
        for corridor in self.corridor_list:
                if corridor[0]==new_y and corridor[1]==new_x:
                    corridor[2]=True
                # экспериментально - отмечаем крестовые и угловые еоридоры как посещенные
                if corridor[0]==new_y+1 and corridor[1]==new_x:
                    corridor[2]=True
                elif corridor[0]==new_y-1 and corridor[1]==new_x:
                    corridor[2]=True
                elif corridor[0]==new_y and corridor[1]==new_x+1:
                    corridor[2]=True
                elif corridor[0]==new_y and corridor[1]==new_x-1:
                    corridor[2]=True

    def coord_player_in_coord_item(self, new_y, new_x, bag:Bag, item:list, move:str):
        '''коорлината игрока и предмета совпадает'''

        if bag.count < bag.count_max and move==",": #мне больше нравиться выбор поднимать или нет
            
            for k,v in bag.items_in_bag_dict.items():
                if item[0]== "WEAPON" and  "WEAPON" in v:
                    return False
                
            # if item[0]== "WEAPON" and bag.items_in_bag_dict.get("WEAPON", None)!=None:
            #     return False

            if item[0] != "TREASURE" and item[0] != "MAGIC_KEY" :
                bag.add_item_to_bag(item)
            else:
                self.player.Gold += item[6]

            if item[0] == "MAGIC_KEY":
                self.player.magic_key=True

            return True
        return False

    def room_is_visited(self, new_y, new_x):
        '''Отметили комнату как посещенную'''
        for room in self.room_list:
            # если мы в комнате
            if self.in_room(new_y, new_x, room):
                room[-1]=True
                #Отметили двери как отображать
                for door in self.door_list:
                    if self.in_perimeter_room(door[0], door[1], room):
                        door[-1]=True
                # отметили предметы как отображать в том числе лестницу след уровня
                self.items_in_room_is_visible_TRUE(room)
                # отметили монстров как отображать
                self.monsters_in_room_is_visible_TRUE(room)
                
                break
            else:
                # отметили предметы как не отображать в том числе лестницу след уровня
                self.all_items_is_visible_FALSE()
                # отметили монстров как не отображать
                self.all_monsters_is_visible_FALSE()

    def cooord_is_free(self, y, x):
        '''проверка, что координата свободна и на нее можно разместить предмет'''
        corridor_coord_list=[[elem[0], elem[1]] for elem in self.corridor_list]
        room_coords_list=[]
        item_coord_list=[[elem[8], elem[9]] for elem in self.items_coords_list]

        for room in self.room_list:
            for y_ in range(room[0]+1, room[0] + room[2]-1):
                for x_ in range(room[1]+1, room[1] + room[3]-1):
                    room_coords_list.append([y_, x_])

        if [y,x] in  item_coord_list: return False
        if [y,x] not in corridor_coord_list and [y,x] not in room_coords_list and [y,x]:
            return False
        return True

    def item_from_bag_at_coord(self, item:list):
        '''размещение предмета в комнате\кориоре'''
        y, x = self.y, self.x
    
        for i in range(1,5):
            if self.cooord_is_free(y+i,x): 
                y,x=y+i,x
                break
            elif self.cooord_is_free(y-i,x): 
                y,x=y-i,x
                break
            elif self.cooord_is_free(y,x+i): 
                y,x=y,x+i
                break
            elif self.cooord_is_free(y,x-i): 
                y,x=y,x-i
                break
            elif self.cooord_is_free(y-i,x+i): 
                y,x=y-i,x+i
                break
            elif self.cooord_is_free(y-i,x-i): 
                y,x=y-i,x-i
                break
            elif self.cooord_is_free(y+i,x+i): 
                y,x=y+i,x+i
                break
            elif self.cooord_is_free(y+i,x-i): 
                y,x=y+i,x-i
                break

        item[8], item[9] = y,x
        item[7]=True #видимость предмета
        self.items_coords_list.append(item)

    def change_hunger(self, start_y, start_x, end_y, end_x):
        # если покушали
        if self.player.hunger==hunger_degree.NORMAL and self.count_step_player > HUNGRY_STEP:
            self.count_step_player=0

        #логика такая - если сделал шаг - устал - проголодался, не смог сделать шаг - не устал - не проголодался
        if (start_y, start_x) != (end_y, end_x):
            self.count_step_player = self.count_step_player + 1


        # [self.Level, self.Health, self.MaxHealth, self.Str, self.MaxStr, self.Gold, self.Exp, self.NextLevelExp, self.y, self.x, self.hunger]

        if self.count_step_player>=HUNGRY_STEP and self.count_step_player<VERY_HUNGRY_STEP:
            self.player.hunger=hunger_degree.HUNGRY
            self.player.Health = self.player.Health - ( self.player.Health*(VERY_HUNGRY_STEP - HUNGRY_STEP)/100 ) / (VERY_HUNGRY_STEP - HUNGRY_STEP)
            # self.player.Health -= 0.001 * self.player.Health 
        elif self.count_step_player>=VERY_HUNGRY_STEP and self.count_step_player<STARVING_STEP:
            self.player.hunger=hunger_degree.VERY_HUNGRY
            self.player.Health = self.player.Health - ( self.player.Health*(STARVING_STEP - VERY_HUNGRY_STEP)/100 ) / (STARVING_STEP - VERY_HUNGRY_STEP)
            # self.player.Health -= 0.002 * self.player.Health 
        elif self.count_step_player>=STARVING_STEP and self.count_step_player<DEATH_STEP:
            self.player.hunger=hunger_degree.STARVING
            self.player.Health = self.player.Health - ( self.player.Health*(DEATH_STEP - STARVING_STEP)/100 ) / (DEATH_STEP - STARVING_STEP)
            # self.player.Health -= 0.003 * self.player.Health 
        elif self.count_step_player==DEATH_STEP:
            self.player.hunger=hunger_degree.DEATH
            self.player.Health=0

        if self.player.Health<0:
            self.player.hunger=hunger_degree.DEATH

    def apply_temporary_items(self):  
        '''на каждом шаге изменяется количество шагов, на котором предмет еще действует. когда 0 - действие прекращается'''
        # item
        # [self.type_, self.class_, self.health, self.max_health, self.exp, self.Str, self.money, self.is_visible, self.y, self.x, self.is_temporary, self.step_action]
        #    0              1                2           3            4          5        6              7           8       9.         10                  11
        # player
        # [self.Level, self.Health, self.MaxHealth, self.Str, self.MaxStr, self.Gold, self.Exp, self.MaxExp, self.y, self.x, self.hunger, self.result_game, self.monster_killer]
        for it in self.player.appled_items:
            if it[10] and it[11]:
                it[11]-=1
            
            # зкончиилось время действия
            if it[10] and it[11]==0:
                self.player.Health-=it[2]
                self.player.MaxHealth-=it[3]
                self.player.Str-=it[4]
                self.player.Gold-=it[6]
                self.player.Exp-=it[6]

                if self.player.Health<=0: self.player.Health=1
    

#----------------------
    def change_all(self, move: str, bag: Bag):
        self.apply_temporary_items() # применили окончание всех временных предметов
        
        if self.player.Health <=0:
            return False

        # Если игрок спит — он пропускает свой ход, но монстры всё равно ходят
        if self.player_sleep > 0:
            self.player_sleep -= 1
            alive = self.update_monsters()
            return alive

        new_y, new_x = self.change_coords_player(move)

        if self.can_move(new_y, new_x, True):

            self.player.step+=1

            self.y, self.x = new_y, new_x
            if hasattr(self.player, 'y') and hasattr(self.player, 'x'):
                self.player.y, self.player.x = new_y, new_x
            if hasattr(self.player, 'player'):
                try:
                    self.player.player[8] = new_y
                    self.player.player[9] = new_x
                except Exception:
                    pass

            self.corridor_is_visited(new_y, new_x)
            self.room_is_visited(new_y, new_x)

            for el in list(self.items_coords_list):
                if new_y == el[8] and new_x == el[9]:
                    if self.coord_player_in_coord_item(new_y, new_x, bag, el, move):
                        try:
                            self.items_coords_list.remove(el)
                        except ValueError:
                            pass

            alive = self.update_monsters()
            # return alive
            return True

        alive = self.update_monsters()
        # return alive

        return True

            

                


    
