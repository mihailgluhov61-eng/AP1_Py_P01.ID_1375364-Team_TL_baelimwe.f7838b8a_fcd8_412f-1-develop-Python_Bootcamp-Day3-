# Коридор;

from .door import *
from .room import *

class Corridor:
    def __init__(self):
        self.corridor_dict=dict() # 12 - между 1 и 2 второй комнатой, 23 - между 2 и третьей и т.п.

    def generate_corridor(self, door1: 'Door', room1: 'Room', door2: 'Door', room2: 'Room',):
        pass