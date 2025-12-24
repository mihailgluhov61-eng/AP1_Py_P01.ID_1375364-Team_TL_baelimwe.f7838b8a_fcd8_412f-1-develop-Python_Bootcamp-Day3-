from View.interface import *
from Domain.player import *
from Domain.level import *
from Domain.door import *
from Domain.room import *
from Domain.corridor import *
from Controller.controller import *
from Domain.bag import *
from Domain.monsters import *
from View.text_for_interfaces import *

from Datalayer.datalayer import (
    SaveRepository,
    StatsRepository,
    load_player,
    load_bag,
    stats_dir
)
from View.text_for_interfaces import *


import json
import time

from datetime import datetime

FIN_LEVEL=21 #количество уровней (этот будет конечный)

class Game:
    def __init__(self, view=None, plr=None, bag=None, level=None, controller=None):
        self.view=view
        self.plr=plr
        self.bag=bag
        self.level=level
        self.controller=controller
        self.result_game=None
        self.monster_killer=None
        self.player_quit=False

        self.save_repo = SaveRepository()
        self.stats_repo = StatsRepository()
        self.loaded_session = None

        self.start_time = None


#----------
    def initialisation(self, stdscr):
        curses.curs_set(0)  
        stdscr.keypad(True)  

        self.view = View()
        self.view.start()  # все экраны до начала игры

        # --- инициализация игрока ---
        player_name = self.view.input_name_interface(stdscr)
        self.plr = Player(player_name)
        self.bag = Bag()
        self.bag.generate_start_bag()

        if self.save_repo.has_last_session():
            data = self.save_repo.load_last_session()
            saved_player = (data.get("player") or {}).get("player_name")

            # продолжаем только если ник совпал
            if saved_player == player_name:
                self.loaded_session = data
                load_player(self.plr, data.get("player", {}))
                load_bag(self.bag, data.get("bag", {}))

        self.start_time = time.time()

    def save_game(self):
        if not self.plr or not self.bag:
            return

        current_level = getattr(self.plr, "Level", 1)

        self.save_repo.save_last_session(
            current_level=current_level,
            plr=self.plr,
            bag=self.bag,
            level=self.level,
            controller=self.controller
        )

    def delete_save_game_file(self):
        self.save_repo.clear_last_session()

    def save_level_progress_file(self, passed_level: int):
        try:
            sdir = stats_dir()
        except Exception:
            # fallback
            sdir = Path(os.path.dirname(os.path.abspath(__file__))) / "datasets" / "stats"
            sdir.mkdir(parents=True, exist_ok=True)

        level_time = time.time()

        res = f"{self.plr.player_name} прошел {passed_level} уровень {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}."

        level_dict = {
            "player_name": self.plr.player_name,
            "player_level": passed_level,
            "Gold": self.plr.Gold,
            "monster_kill": getattr(self.plr, "monster_kill", 0),
            "eat_food": getattr(self.plr, "eat_food", 0),
            "drank_elix": getattr(self.plr, "drank_elix", 0),
            "read_scrool": getattr(self.plr, "read_scrool", 0),
            "kick_monster": getattr(self.plr, "kick_monster", 0),
            "monster_kick": getattr(self.plr, "monster_kick", 0),
            "step": getattr(self.plr, "step", 0),
            "res": res,
            "time": level_time
        }

        last_path = Path(sdir) / "level.json"
        with last_path.open("w", encoding="utf-8") as f:
            json.dump(level_dict, f, ensure_ascii=False, indent=4)

#----------
    def pause_menu(self, stdscr, room_list, corridor_list, door_list, items_list):
        self.view.help_menu(stdscr)
        while 1:
            move2=self.view.window.getkey()
            if move2 in "pP": break
        self.view.print_game_interface(stdscr, room_list, corridor_list, door_list, self.plr.player, items_list, self.level.monsters_coords_list, self.controller.finish)

    def do_something_item_from_bag(self, stdscr):
        while 1:
            self.view.window.addstr(HEIGHT_DISPLAY-3,2, " "*100)
            self.view.window.addstr(HEIGHT_DISPLAY-3,2, CHOISE_ACTION_BAG)
            move2=self.view.window.getkey()

            if move2 == '=':
                self.view.window.addstr(HEIGHT_DISPLAY-3,2, " "*100)
                self.view.window.addstr(HEIGHT_DISPLAY-3,2, APPLY_ITEM)
                move2=self.view.window.getkey()
                #что-то примении из сумки
                if move2 in self.plr.items_in_bag_dict.keys():
                    self.view.window.addstr(HEIGHT_DISPLAY-3,2, " "*100)
                    self.view.window.addstr(HEIGHT_DISPLAY-3,2, f"Было выбрано {move2}. Применяем.")
                    self.view.window.refresh()
                    time.sleep(2)
                    item_ro_coord=self.plr.apply_item_from_bag(move2)
                    if item_ro_coord: 
                        self.controller.item_from_bag_at_coord(item_ro_coord)

                    #                     item_ro_coord=self.plr.apply_item_from_bag(move2)
                    # if item_ro_coord: 
                    #     self.controller.item_from_bag_at_coord(item_ro_coord)


                    self.bag.count -= 1
                    self.bag.items_in_bag_dict = self.plr.items_in_bag_dict #сохрании изменени в сумке
                    self.view.print_bag(stdscr, self.plr.items_in_bag_dict, self.plr.get_weapon_in_hand())
                elif move2 in "iI": break
            elif move2 == '-':
                self.view.window.addstr(HEIGHT_DISPLAY-3,2, " "*100)
                self.view.window.addstr(HEIGHT_DISPLAY-3,2, EJECT_ITEM)
                move2=self.view.window.getkey()
                #что-то выкинули из сумки
                if move2 in self.plr.items_in_bag_dict.keys():
                    self.view.window.addstr(HEIGHT_DISPLAY-3,2, " "*100)
                    self.view.window.addstr(HEIGHT_DISPLAY-3,2, f"Было выбрано {move2}. Выкидываем на поле.")
                    self.view.window.refresh()
                    time.sleep(2)

                    it_=self.plr.eject_item_from_bag(move2) # выброшенный предмет
                    self.controller.item_from_bag_at_coord(it_)
                    self.bag.count -= 1
                    self.bag.items_in_bag_dict = self.plr.items_in_bag_dict

                    self.view.print_bag(stdscr, self.plr.items_in_bag_dict, self.plr.get_weapon_in_hand())
                elif move2 in "iI": break

            if move2 in "iI": break

    def exit_game(self, stdscr, key):
        # в любом раскладе сохраняем прогресс в json зала славы
        part = os.path.dirname(os.path.abspath(__file__))

        if self.result_game == "WIN":
            res = f"{self.plr.player_name} ПРОШЕЛ ВСЕ ПОЗДЕМЕЛЬЯ И ВЫЖИЛ {str(datetime.now().strftime("%d-%m-%Y %H:%M:%S"))}."
        elif self.result_game == "DEATH":
            res = f"{self.plr.player_name} УМЕР ОТ ГОЛОДА НА {self.plr.Level} УРОВНЕ {str(datetime.now().strftime("%d-%m-%Y %H:%M:%S"))}."
        elif self.result_game == "MOSTER_KILL":
            res = f"{self.plr.player_name} БЫЛ УБИТ {self.monster_killer} НА {self.plr.Level} УРОВНЕ {str(datetime.now().strftime("%d-%m-%Y %H:%M:%S"))}."
        elif self.result_game == "QUIT":
            res = f"{self.plr.player_name} ВЫШЕЛ ИЗ ИГРЫ НА {self.plr.Level} УРОВНЕ {str(datetime.now().strftime("%d-%m-%Y %H:%M:%S"))}."

        dict_={
            "player_name": self.plr.player_name,
            "player_level": self.plr.Level,
            "Gold": self.plr.Gold,
            "monster_kill": self.plr.monster_kill,
            "eat_food":self.plr.eat_food,
            "drank_elix": self.plr.drank_elix,
            "read_scrool":self.plr.read_scrool,
            "kick_monster":self.plr.kick_monster,
            "monster_kick":self.plr.monster_kick,
            "step":self.plr.step,

            "res": res,
            "time": time.time() #чтобы ислючить затираение игроков с абсолютно одинаковыми результатами
        }

        self.monster_kill=0 # количество побежденных противников
        self.eat_food=0 #количество съеденной еды,
        self.drank_elix=0 #количество выпитых эликсиров,
        self.read_scrool=0 #количество прочитанных свитков
        self.kick_monster=0 #количество нанесенных
        self.monster_kick=0 #пропущенных ударов
        self.step=0 #количество пройденных клеток

        try:
            with open(part+"/View/hall_of_fame.json", 'r') as file:
                list_=json.load(file)
        except:
            list_=[]

        list_.append(dict_)
        list_=sorted(list_, key= lambda x:x.get("Gold"), reverse=True)
        list_=list_[:10] #10 лучших

        with open(part+"/View/hall_of_fame.json", 'w') as file:
            json.dump(list_, file, indent=4, ensure_ascii=False) #, indent=4, ensure_ascii=False русские буквы  
        

        if key in "qQ":
            return
        if key in "hH":
            self.view.print_hall_of_fame(stdscr)

    def game_level(self, stdscr, level_: int):
        # --- если есть загруженная сессия, берем уровень из нее ---
        if self.loaded_session:
            level_ = self.loaded_session.get("current_level", level_)

        self.plr.Level = level_
        self.level = Level()

        level_state = {}
        controller_state = {}
        use_saved_level = False

        if self.loaded_session:
            level_state = self.loaded_session.get("level_state") or {}
            controller_state = self.loaded_session.get("controller_state") or {}
            use_saved_level = bool(level_state.get("room_list"))

        if use_saved_level:
            # --- CONTINUE: восстанавливаем уровень ---
            room_list = level_state.get("room_list", [])
            door_list = level_state.get("door_list", [])
            corridor_list = level_state.get("corridor_list", [])
            items_list = level_state.get("items_coords_list", [])

            self.level.monsters_coords_list = level_state.get("monsters_coords_list", [])
            self.level.finish = level_state.get("finish", [])

        else:
            # --- обычная генерация ---
            self.level.generate_level(level_, self.check_is_balance())

            room_list = [room_.room for room_ in self.level.room_list]
            door_list = [door_.door for door_ in self.level.door_list]
            corridor_list = self.level.corridor_list
            items_list = self.level.items_coords_list

            self.plr.generate_start_coord_player(self.level.start_room.room)

        # --- создаем контроллер ---
        self.controller = Controller(
            self.plr.y, self.plr.x,
            room_list, corridor_list, door_list,
            items_list, self.plr,
            self.level.monsters_coords_list,
            self.level.finish
        )

        # --- восстановим счетчики контроллера, если есть ---
        if use_saved_level:
            self.controller.count_step_player = controller_state.get(
                "count_step_player",
                self.controller.count_step_player
            )
            ms = controller_state.get("monster_states")
            if isinstance(ms, dict) and ms:
                self.controller.monster_states = ms

        # первый кадр
        self.view.print_game_interface(
            stdscr, room_list, corridor_list, door_list,
            self.plr.player, items_list,
            self.level.monsters_coords_list, self.controller.finish
        )
        curses.doupdate()

        # НЕ сбрасываем голод/шаги при continue
        if not use_saved_level:
            self.plr.hunger = hunger_degree.NORMAL
            self.controller.count_step_player = 0

        # флаг загрузки используем один раз
        self.loaded_session = None

        while 1:
            move = self.view.window.getkey()
            start_y, start_x = self.plr.y, self.plr.x

            self.plr.items_in_bag_dict = self.bag.bag  # отдали сумку игроку

            death_magic = self.controller.change_all(move, self.bag)

            self.view.print_game_interface(
                stdscr, room_list, corridor_list, door_list,
                self.plr.player, items_list,
                self.level.monsters_coords_list, self.controller.finish
            )

            # если находимся на координате с предметом
            for el in self.controller.items_coords_list:
                if self.plr.y == el[8] and self.plr.x == el[9]:
                    self.view.print_item_coord(stdscr)

            # если находимся на координате с лестницей
            if self.plr.y == self.controller.finish[0] and self.plr.x == self.controller.finish[1]:
                self.view.print_finish_coord(stdscr, level_)
                if move == '>':
                    # --- SAVE AFTER LEVEL (battery save) ---
                    self.save_repo.save_last_session(
                        current_level=level_ + 1,
                        plr=self.plr,
                        bag=self.bag,
                        level=self.level,
                        controller=self.controller
                    )

                    # --- save per-level short stats to level.json ---
                    self.save_level_progress_file(passed_level=level_)

                    self.plr.Level += 1
                    break

            # выбросить оружие из рук (если есть)
            if move in "/":
                if self.plr.weapon_in_hand:
                    self.controller.item_from_bag_at_coord(self.plr.weapon_in_hand)
                    self.plr.Str -= self.plr.weapon_in_hand[5]
                    self.plr.weapon_in_hand = None

            # меню паузы
            if move in "pP":
                self.pause_menu(stdscr, room_list, corridor_list, door_list, items_list)

            # выход из игры (с сохранением текущего уровня)
            if move in "qQ":
                self.player_quit = True
                self.result_game = "QUIT"

                self.save_repo.save_last_session(
                    current_level=level_,
                    plr=self.plr,
                    bag=self.bag,
                    level=self.level,
                    controller=self.controller
                )
                break

            # содержимое сумки
            if move in "iI":
                self.view.print_bag(stdscr, self.plr.items_in_bag_dict, self.plr.get_weapon_in_hand())
                self.do_something_item_from_bag(stdscr)
                self.view.print_game_interface(
                    stdscr, room_list, corridor_list, door_list,
                    self.plr.player, items_list,
                    self.level.monsters_coords_list, self.controller.finish
                )

            # система голода
            self.controller.change_hunger(start_y, start_x, self.plr.y, self.plr.x)
            self.view.print_hunger(stdscr, str(self.plr.hunger.name), str(self.controller.count_step_player))

            if self.plr.hunger == hunger_degree.DEATH:
                self.result_game = "DEATH"
                break

            if death_magic is False:
                self.result_game = "DEATH_MAGIC"
                break

            if self.plr.Health <= 0:
                self.result_game = "MOSTER_KILL"
                self.monster_killer = self.plr.monster_killer
                break

            curses.doupdate()

    def check_is_balance(self):
        count_food_in_bag=0
        for k,item in self.bag.items_in_bag_dict.items():
            if item[0]=="FOOD":
                count_food_in_bag+=1

        if self.plr.Health <= self.plr.MaxHealth*0.3 and count_food_in_bag <=3:
            return "HARD"
        return "NORMAL"


def main(stdscr: curses.window):
    game = Game()
    start_time = time.time()

    game.initialisation(stdscr)

    level = 1
    if game.loaded_session:
        level = game.loaded_session.get("current_level", 1)

    while level <= FIN_LEVEL and game.plr.Health > 0 and not game.player_quit and not game.result_game:
        game.game_level(stdscr, level)

        if game.player_quit:
            break

        level += 1

        if level == FIN_LEVEL + 1 and not game.player_quit and not game.result_game:
            game.result_game = "WIN"

    if game.result_game and game.result_game != "QUIT":
        game.delete_save_game_file()

    if game.result_game == "WIN":
        key = game.view.win_game_interface(stdscr, game.plr.player_name, time.time() - start_time, game.plr.Gold)
    elif game.result_game == "MOSTER_KILL":
        key = game.view.end_game_interface(stdscr, game.monster_killer, game.plr.player_name)
    elif game.result_game == "DEATH":
        key = game.view.death_interface(stdscr)
    elif game.result_game == "DEATH_MAGIC":
        key = game.view.death_magic_interface(stdscr)
    else:
        key = None

    if game.player_quit:
        game.view.goobye_interface(stdscr)
    else:
        game.exit_game(stdscr, key)


wrapper(main)