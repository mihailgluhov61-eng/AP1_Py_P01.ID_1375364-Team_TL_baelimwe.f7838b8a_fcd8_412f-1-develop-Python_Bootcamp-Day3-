class Door:
    def __init__(self, y, x, key_need:bool=False, door_color:str=None, door_status = "open", door_is_visited:bool=False):
        '''
        5 видов дверей: обычная всегда открыта и 4 цветные - нужен соотвтесвующего цвета ключ. 
        '''
        self.x=x
        self.y=y
        self.key_need=key_need
        self.door_color=door_color
        self.door_status=door_status
        self.door_is_visited=door_is_visited

    @property
    def door(self):
        return [self.y, self.x, self.key_need, self.door_color, self.door_status, self.door_is_visited]


# dr = Door()
# print(dr.door)