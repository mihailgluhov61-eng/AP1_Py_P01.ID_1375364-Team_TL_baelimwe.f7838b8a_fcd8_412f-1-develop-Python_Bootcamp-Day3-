from .items import *

class Bag:
    def __init__(self):
        self.count=4
        self.count_max=9
        self.items_in_bag_dict={}

    def generate_start_bag(self):
        item=Items()
        self.items_in_bag_dict.update({"1":item.generate_FOOD(0,0)})
        self.items_in_bag_dict.update({"2":item.generate_FOOD(0,0)})
        self.items_in_bag_dict.update({"3":item.generate_FOOD(0,0)})
        self.items_in_bag_dict.update({"4":item.generate_WEAPON(0,0)})
        
    @property
    def bag(self):
        return dict(self.items_in_bag_dict)
    

    # ['ELIXIR', 'POSITIVE_STR', 0, 0, 0, 3, 0, False, 47, 66]
    def add_item_to_bag(self, item:list):
        # if item[0]!="MAGIC_KEY":
        self.count += 1
        self.items_in_bag_dict.update({str(self.count):item})

        # with open("debug.txt","a") as file:
        #     for k,v in self.items_in_bag_dict.items():
        #         file.write(f"{str(k)}: {str(v)}\n")
        # self.items_in_bag_dict.update({str(self.count):item})
        

    
    # def add_bag()
        
    
    