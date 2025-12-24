# Комната;
import random
from Domain.god_mode import *


HEIGHT_TERMINAL=55
WIDTH_TERMINAL=170


class Room:
    def __init__(self, y:int, x:int, h:int, w:int, fog_of_war:bool=False, is_visited:bool=GOD_EYE):
        self.y=y
        self.x=x
        self.h=h #высота
        self.w=w #ширина
        self.fog_of_war=fog_of_war #туман войны. если да, то в комнате отображать видимыми только по одному пикселю вокруг игрока
        self.is_visited=is_visited #признак посещения комнаты
        self.center_room_y=int(self.y + self.h//2) # чтобы построить дерево
        self.center_room_x=int(self.x + self.w//2) # чтобы построить дерево
        self.start_room=None # стартовая комната
        self.finish_room=None # финишная комната
        self.room_coords_list=[] # список координа каждой точки каждой комнаты, включая стены

    @property
    def room(self):
        return [self.y, self.x, self.h, self.w, self.fog_of_war, self.is_visited]
    
    @property
    def center(self):
        return [self.center_room_y, self.center_room_x]
    
    
    @staticmethod
    def is_correct_room(first: 'Room', second: 'Room', step=1):
        # соприкосновение тоже False
        if (first.x + first.w + step < second.x or # слева от second
            second.x + second.w + step < first.x or # справа от second
            first.y + first.h + step < second.y or # сверху от second
            second.y + second.h + step < first.y # снизу от second
            ):
            return True
        return False
    
