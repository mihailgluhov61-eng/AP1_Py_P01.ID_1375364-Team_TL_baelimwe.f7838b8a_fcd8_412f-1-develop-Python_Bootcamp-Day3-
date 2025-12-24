import curses
from curses import wrapper
from curses.textpad import rectangle
import os  # для опредеения текущей директориии файла py
import json
# from datetime import datetime 
import time
from .text_for_interfaces import *

import datetime


HEIGHT_DISPLAY=59
HEIGHT_TERMINAL=55
WIDTH_TERMINAL=170

class View:
    # #без curses
    # def __init__(self):
    #     pass

    def __init__(self):
        self.window = curses.newwin(HEIGHT_DISPLAY, WIDTH_TERMINAL, 0,0) # новое окно под размер игры

        curses.init_pair(1, curses.COLOR_BLUE, curses.COLOR_BLACK) # текст - фон
        curses.init_pair(2, curses.COLOR_CYAN, curses.COLOR_BLACK)
        curses.init_pair(3, curses.COLOR_GREEN, curses.COLOR_BLACK)
        curses.init_pair(4, curses.COLOR_MAGENTA, curses.COLOR_BLACK)
        curses.init_pair(5, curses.COLOR_RED, curses.COLOR_BLACK)
        curses.init_pair(6, curses.COLOR_WHITE, curses.COLOR_BLACK)
        curses.init_pair(7, curses.COLOR_YELLOW, curses.COLOR_BLACK)

        curses.init_color(8, 500, 500, 500) #серый цвет
        curses.init_color(9, 600, 300, 0) #коричневый цвет
        curses.init_pair(15, 8, curses.COLOR_BLACK)
        curses.init_pair(16, 8, 8)
        curses.init_pair(17, 89, curses.COLOR_BLACK)
        curses.init_pair(18, 9, 9)
        curses.init_pair(19, curses.COLOR_WHITE, 8)
        curses.init_pair(20, curses.COLOR_GREEN, 8)
        curses.init_pair(21, curses.COLOR_RED, 8)
        curses.init_pair(22, curses.COLOR_YELLOW, 8)

        curses.init_pair(23, curses.COLOR_BLACK, curses.COLOR_YELLOW)
        curses.init_pair(24, curses.COLOR_BLACK, curses.COLOR_WHITE)

        curses.init_pair(8, curses.COLOR_BLUE, curses.COLOR_BLUE) # текст - фон
        curses.init_pair(9, curses.COLOR_CYAN, curses.COLOR_CYAN)
        curses.init_pair(10, curses.COLOR_GREEN, curses.COLOR_GREEN)
        curses.init_pair(11, curses.COLOR_MAGENTA, curses.COLOR_MAGENTA)
        curses.init_pair(12, curses.COLOR_RED, curses.COLOR_RED)
        curses.init_pair(13, curses.COLOR_WHITE, curses.COLOR_WHITE)
        curses.init_pair(14, curses.COLOR_YELLOW, curses.COLOR_YELLOW)

        self.BLACK_AND_BLUE=curses.color_pair(1)
        self.BLACK_AND_CYAN=curses.color_pair(2)
        self.BLACK_AND_GREEN=curses.color_pair(3)
        self.BLACK_AND_MAGENTA=curses.color_pair(4)
        self.BLACK_AND_RED=curses.color_pair(5)
        self.BLACK_AND_WHITE=curses.color_pair(6)
        self.BLACK_AND_YELLOW=curses.color_pair(7)
        self.BLUE=curses.color_pair(8)
        self.CYAN=curses.color_pair(9)
        self.GREEN=curses.color_pair(10)
        self.MAGENTA=curses.color_pair(11)
        self.RED=curses.color_pair(12)
        self.WHITE=curses.color_pair(13)
        self.YELLOW=curses.color_pair(14)

        self.BLACK_AND_GREY=curses.color_pair(15)
        self.GREY=curses.color_pair(16)
        self.BLACK_AND_BROWN=curses.color_pair(17)
        self.BROWN=curses.color_pair(18)
        self.GREY_AND_WHITE=curses.color_pair(19)
        self.GREY_AND_GREEN=curses.color_pair(20)
        self.GREY_AND_RED=curses.color_pair(21)
        self.GREY_AND_YELLOW=curses.color_pair(22)
        self.YELLOW_AND_BLACK=curses.color_pair(23)
        self.WHITE_AND_BLACK=curses.color_pair(24)

    def print_text(self, color_pair, text, y, x):
        self.window.attron(color_pair)
        cur_y, cur_x = y, x
        for i in range(len(text)): 
            self.window.addstr(cur_y+i,cur_x, text[i])

    def start_game_interface(self, stdscr:curses.window):
        '''стартовый интерфейс'''
        self.window.clear()
        self.window.refresh()

        self.print_text(self.BLACK_AND_WHITE, START_TEXT, 20, WIDTH_TERMINAL//2 - len(START_TEXT[0])//2)
        self.print_text(self.BLACK_AND_GREEN, LOGO_21, 2, WIDTH_TERMINAL - 4 - len(LOGO_21[0]))
        self.print_text(self.BLACK_AND_WHITE, AUTORS, HEIGHT_TERMINAL - 1 - len(AUTORS), WIDTH_TERMINAL - 3 - len(AUTORS[0]))
        self.print_text(self.BLACK_AND_WHITE, OST_TEXT, HEIGHT_TERMINAL - 1 - len(AUTORS), 2)
        
        rectangle(self.window, 0,0, HEIGHT_DISPLAY-1,WIDTH_TERMINAL-2)
        rectangle(self.window, 1, 1, HEIGHT_DISPLAY-4-1,WIDTH_TERMINAL-3)
        rectangle(self.window, HEIGHT_DISPLAY-4,1, HEIGHT_DISPLAY-2,WIDTH_TERMINAL-3)

        self.window.addstr(HEIGHT_DISPLAY-3,2, START, curses.A_BOLD | curses.A_BLINK)
        self.window.addstr(HEIGHT_DISPLAY-3, WIDTH_TERMINAL - 3 - len(HELP), HELP)

        self.window.refresh()

    def input_name_interface(self, stdscr:curses.window):
        '''интерфейс ввода имени'''
        good_words="abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789()_+-=!@#$%^&*"
        self.window.clear()
        # self.window.refresh()

        part = os.path.dirname(os.path.abspath(__file__))

        with open(part+"/welcome_text.txt", 'r') as file:
            i=0
            for line in file.readlines():
                self.window.addstr(2+i, 2, line)
                i+=1

        rectangle(self.window, 0,0, HEIGHT_DISPLAY-1,WIDTH_TERMINAL-2)
        rectangle(self.window, 1, 1, HEIGHT_DISPLAY-4-1,WIDTH_TERMINAL-3)
        rectangle(self.window, HEIGHT_DISPLAY-4,1, HEIGHT_DISPLAY-2,WIDTH_TERMINAL-3)

        self.window.addstr(HEIGHT_DISPLAY-3,2, INPUT_NAME, curses.A_BOLD)
        
        # self.window.refresh()

        player_name = ""
        while 1:
            key = self.window.getkey()
            if key in ("\n", "\r", curses.KEY_ENTER) or len(player_name)==10:
                if len(player_name)==0:
                    player_name="player_"+str(time.time()).split('.')[0]
                break
            elif key in ("\b", "\x7f", curses.KEY_BACKSPACE) or key==chr(127):
                if len(player_name)>0:
                    player_name=player_name[:-1]
                    self.window.addstr(HEIGHT_DISPLAY-3,2+len(INPUT_NAME)+2, " "*10) #стираем все, что было написано ранее
            else:
                if key in good_words:
                    player_name +=key

            self.window.addstr(HEIGHT_DISPLAY-3,2+len(INPUT_NAME)+2, player_name, curses.A_UNDERLINE)
            self.window.refresh()
  
        return player_name

    def help_menu(self, stdscr:curses.window):
        '''интерфейс меню помощи'''
        self.window.clear()
        self.window.refresh()

        part = os.path.dirname(os.path.abspath(__file__))
        with open(part+"/manual.txt", 'r') as file:
            # self.window.addstr(3,3, file.readline())
            i=0
            for line in file.readlines():
                self.window.addstr(2+i,3, line)
                i+=1

        rectangle(self.window, 0,0, HEIGHT_DISPLAY-1,WIDTH_TERMINAL-2)
        rectangle(self.window, 1, 1, HEIGHT_DISPLAY-4-1,WIDTH_TERMINAL-3)
        rectangle(self.window, HEIGHT_DISPLAY-4,1, HEIGHT_DISPLAY-2,WIDTH_TERMINAL-3)

        self.window.addstr(HEIGHT_DISPLAY-3,2, HELP_MENU, curses.A_BOLD | curses.A_BLINK)

        self.window.refresh()

    def end_game_interface(self, stdscr:curses.window, monstre_name, player_name):
        ''' интерфейс окончания игры - убили'''

        self.window.clear()
        self.window.refresh()

        self.print_text(self.BLACK_AND_WHITE, DEATH_TEXT, HEIGHT_TERMINAL - 1 - len(DEATH_TEXT), WIDTH_TERMINAL//2 - len(DEATH_TEXT[0])//2)
  
        rectangle(self.window, 0,0, HEIGHT_DISPLAY-1,WIDTH_TERMINAL-2)
        rectangle(self.window, 1, 1, HEIGHT_DISPLAY-4-1,WIDTH_TERMINAL-3)
        rectangle(self.window, HEIGHT_DISPLAY-4,1, HEIGHT_DISPLAY-2,WIDTH_TERMINAL-3)

        self.window.addstr(HEIGHT_DISPLAY-16,WIDTH_TERMINAL//2-len(DEATH_TEXT)+18, f"{monstre_name} убил игрока {player_name}".center(40, " "), curses.A_BOLD )
        self.window.addstr(HEIGHT_DISPLAY-14,WIDTH_TERMINAL//2-len(DEATH_TEXT)+18, str(datetime.now().strftime("%d-%m-%Y %H:%M:%S").center(40, " ")))

        self.window.addstr(HEIGHT_DISPLAY-3,2, HALL_OF_FAME, curses.A_BOLD | curses.A_BLINK)

        self.window.refresh()
        key=self.window.getkey()

        while key not in 'qQhH':
            key=self.window.getkey()

        return key
    
    def death_interface(self, stdscr:curses.window):
        '''интерфейс окончания игры - умер от голода'''
        self.window.clear()
        self.window.refresh()

        self.print_text(self.BLACK_AND_WHITE, DEATH_TEXT, HEIGHT_TERMINAL - 1 - len(DEATH_TEXT), WIDTH_TERMINAL//2 - len(DEATH_TEXT[0])//2)
  
        rectangle(self.window, 0,0, HEIGHT_DISPLAY-1,WIDTH_TERMINAL-2)
        rectangle(self.window, 1, 1, HEIGHT_DISPLAY-4-1,WIDTH_TERMINAL-3)
        rectangle(self.window, HEIGHT_DISPLAY-4,1, HEIGHT_DISPLAY-2,WIDTH_TERMINAL-3)

        self.window.addstr(HEIGHT_DISPLAY-16,WIDTH_TERMINAL//2-len(DEATH_TEXT)+18, f"Умер от голода".center(40, " "), curses.A_BOLD )
        self.window.addstr(HEIGHT_DISPLAY-14,WIDTH_TERMINAL//2-len(DEATH_TEXT)+18, str(datetime.now().strftime("%d-%m-%Y %H:%M:%S").center(40, " ")))

        self.window.addstr(HEIGHT_DISPLAY-3,2, HALL_OF_FAME, curses.A_BOLD | curses.A_BLINK)

        self.window.refresh()

        key=self.window.getkey()

        while key not in 'qQhH':
            key=self.window.getkey()

        return key
    
    def death_magic_interface(self, stdscr:curses.window):
        '''интерфейс окончания игры - умер от препаратов'''
        self.window.clear()
        self.window.refresh()

        self.print_text(self.BLACK_AND_WHITE, DEATH_TEXT, HEIGHT_TERMINAL - 1 - len(DEATH_TEXT), WIDTH_TERMINAL//2 - len(DEATH_TEXT[0])//2)
  
        rectangle(self.window, 0,0, HEIGHT_DISPLAY-1,WIDTH_TERMINAL-2)
        rectangle(self.window, 1, 1, HEIGHT_DISPLAY-4-1,WIDTH_TERMINAL-3)
        rectangle(self.window, HEIGHT_DISPLAY-4,1, HEIGHT_DISPLAY-2,WIDTH_TERMINAL-3)

        self.window.addstr(HEIGHT_DISPLAY-16,WIDTH_TERMINAL//2-len(DEATH_TEXT)+18, f"Умер от магии (свиток или эликсир)".center(40, " "), curses.A_BOLD )
        self.window.addstr(HEIGHT_DISPLAY-14,WIDTH_TERMINAL//2-len(DEATH_TEXT)+18, str(datetime.now().strftime("%d-%m-%Y %H:%M:%S").center(40, " ")))

        self.window.addstr(HEIGHT_DISPLAY-3,2, HALL_OF_FAME, curses.A_BOLD | curses.A_BLINK)

        self.window.refresh()

        key=self.window.getkey()

        while key not in 'qQhH':
            key=self.window.getkey()

        return key
    
    def print_hall_of_fame(self, stdscr:curses.window):
        '''интерфейс лучших результатов'''
        self.window.clear()
        self.window.refresh()

        part = os.path.dirname(os.path.abspath(__file__))

        with open(part+"/hall_of_fame.json", 'r') as file:
            list_=json.load(file)

        i,j=2,1
        for el in list_:
            self.window.addstr(5+i,3, f"{j} - {el.get("res")}\n\t СТАТИСТИКА: ЗОЛОТА {el.get("Gold")}, УРОВЕНЬ-{el.get("monster_kill")}, СЪЕЛ-{el.get("eat_food")}, ВЫПИЛ-{el.get("drank_elix")}, ПРОЧИТАЛ-{el.get("read_scrool")}, УДАРИЛ-{el.get("kick_monster")}, УДАРИДИ-{el.get("monster_kick")}. ШАГОВ-{el.get("step")}")
            i+=2
            j+=1

  
        rectangle(self.window, 0,0, HEIGHT_DISPLAY-1,WIDTH_TERMINAL-2)
        rectangle(self.window, 1, 1, HEIGHT_DISPLAY-4-1,WIDTH_TERMINAL-3)
        rectangle(self.window, HEIGHT_DISPLAY-4,1, HEIGHT_DISPLAY-2,WIDTH_TERMINAL-3)

        self.window.addstr(3,5, f"ЗАЛ СЛАВЫ".center(40, " "), curses.A_BOLD | curses.A_UNDERLINE)

        self.window.addstr(HEIGHT_DISPLAY-3,2, QUIT_TEXT, curses.A_BOLD | curses.A_BLINK)

        self.window.refresh()
        
        time.sleep(1)

        key=self.window.getkey()
        while key not in 'qQ':
            key=self.window.getkey()
 
    def goobye_interface(self, stdscr:curses.window):
        '''интерфейс окончания игры - игрок нажал Q'''
        self.window.clear()
        self.window.refresh()

        self.print_text(self.BLACK_AND_WHITE, GOODBYE_TEXT, HEIGHT_TERMINAL//2 - 1 - len(GOODBYE_TEXT), WIDTH_TERMINAL//2 - len(GOODBYE_TEXT[0])//2)
  
        rectangle(self.window, 0,0, HEIGHT_DISPLAY-1,WIDTH_TERMINAL-2)
        rectangle(self.window, 1, 1, HEIGHT_DISPLAY-4-1,WIDTH_TERMINAL-3)
        rectangle(self.window, HEIGHT_DISPLAY-4,1, HEIGHT_DISPLAY-2,WIDTH_TERMINAL-3)

        for i in range(5,0,-1):
            self.window.addstr(HEIGHT_DISPLAY-3,2, f"Выход из игры черех {i} секунд", curses.A_BOLD | curses.A_BLINK)
            self.window.refresh()
            time.sleep(1)

        # self.window.refresh()
         
    def win_game_interface(self, stdscr:curses.window, player_name, finish_time, gold):
        '''интерфейс окончания игры - выиграл'''
        self.window.clear()
        self.window.refresh()

        self.print_text(self.BLACK_AND_WHITE, WINNER_TEXT, HEIGHT_TERMINAL//2 - 1 - len(WINNER_TEXT), WIDTH_TERMINAL//2 - len(WINNER_TEXT[0])//2)
  
        rectangle(self.window, 0,0, HEIGHT_DISPLAY-1,WIDTH_TERMINAL-2)
        rectangle(self.window, 1, 1, HEIGHT_DISPLAY-4-1,WIDTH_TERMINAL-3)
        rectangle(self.window, HEIGHT_DISPLAY-4,1, HEIGHT_DISPLAY-2,WIDTH_TERMINAL-3)

        game_time=str(datetime.timedelta(seconds=finish_time)).split('.')[0]
        text=f"Игрок {player_name} затратил на прохождение этого шедевра {game_time} и смог нафармить {gold} электронных монет."
        self.window.addstr(HEIGHT_DISPLAY-30,3, text.center(WIDTH_TERMINAL-6, " "), curses.A_BOLD )

        self.window.addstr(HEIGHT_DISPLAY-3,2, HALL_OF_FAME, curses.A_BOLD | curses.A_BLINK)

        self.window.refresh()
        key=self.window.getkey()

        while key not in 'qQhH':
            key=self.window.getkey()

        return key
    
    def print_room(self, room:list):

        self.window.attron(self.BLACK_AND_YELLOW)
        if room[5]:
            for y_ in range(room[0], room[0]+room[2]+1):
                for x_ in range(room[1], room[1]+room[3]+1):
                    if (y_ == room[0] or y_ == room[0]+room[2]) and x_ != room[1] and x_!=room[1]+room[3]:
                        self.window.addstr(y_, x_, "═")
                    elif (x_ == room[1] or x_==room[1]+room[3]) and y_ != room[0] and y_ != room[0]+room[2]:
                        self.window.addstr(y_, x_, "║")
                    elif y_ == room[0] and x_ == room[1]: 
                        self.window.addstr(y_, x_, "╔")
                    elif y_ == room[0] and x_ == x_==room[1]+room[3]: 
                        self.window.addstr(y_, x_, "╗")
                    elif y_ == room[0]+room[2] and x_ == room[1]: 
                        self.window.addstr(y_, x_, "╚")
                    elif y_ == room[0]+room[2] and x_ == x_==room[1]+room[3]: 
                        self.window.addstr(y_, x_, "╝")
                    else:
                        self.window.addstr(y_, x_, "·")
        self.window.attron(self.BLACK_AND_WHITE)

    def print_door(self, door:list, color):
        self.window.attron(color)
        if door[5]:
            self.window.addstr(door[0], door[1], "╬")
        self.window.attron(self.BLACK_AND_WHITE)

    def print_corridor(self, corridor_list:list):
        self.window.attron(self.GREY)
        for corridor in corridor_list:
            if corridor[2]:
                self.window.addstr(corridor[0], corridor[1], " ") 
        self.window.attroff(self.GREY)

    def print_info(self, player:list):
        # 0 self.Level=1 #Уровень
        # 1 self.Health=12 #Здоровье текущее
        # 2 self.MaxHealth=12 #Здоровье максимальное
        # 3 self.Str=4 #Сила такущая - без оружия
        # 4 self.MaxStr=26 #Сила максимальный уровень (4 своя и 22 - сила макс оружия)
        # 5 self.Gold=0 #Золто
        # 6 self.Exp=0 #Опыт текущий -  вместо слово ловкость по заданию
        # 7 self.NextLevelExp=10 #Опыт для след уровня
        # 8 self.y=0
        # 9 self.x=0
        # 10 self.items_in_bag_dict={} #словарь всех предметов в сумке
        # 11 self.player_name=player_name

        text=f"Уровень подземелья: {player[0]}     Здоровье: {player[1]:.{0}f}/{player[2]}     Сила: {player[3]}/{player[4]}     Золото: {player[5]:.{0}f}     Ловкость: {player[6]}"

        self.window.addstr(HEIGHT_DISPLAY-3, 3, text)
        self.window.addstr(HEIGHT_DISPLAY-3, WIDTH_TERMINAL - 3 - len(HELP), HELP)

    def print_player(self, player:list, corridor_list:list, door_list:list):
        # self.window.addstr(3,3, f"{player[-2]},{player[-1]}") #текущие кооринаты игрока

        for el in corridor_list:
            if [player[8], player[9]] == [el[0], el[1]]:
                self.window.attron(self.GREY_AND_WHITE)
                break
        
        for el in door_list:
            if [player[8], player[9]] == [el[0], el[1]]:
                self.window.attron(self.BLACK_AND_WHITE)
                break
        
        self.window.addstr(player[8],player[9], "@")
        self.window.attroff(self.BLACK_AND_GREY)
    
    def print_items(self, items_list:list):
        self.window.attron(self.BLACK_AND_WHITE)
        # it = [self.type_, self.class_, self.health, self.max_health, self.exp, self.Str, self.money, self.is_visible, self.y, self.x]
        #           0           1             2             3               4       5           6            7             8      9
        # TREASURE = 0 # сокровища 
        # FOOD = 1 # еда 
        # ELIXIR = 2 # эликсиры
        # SCROLL = 3 # свитки 
        # WEAPON = 4 # оружие 


        for it in items_list:
            if it[7] and it[0]=="TREASURE": # сокровища 
                self.window.attron(self.BLACK_AND_YELLOW)
                self.window.addstr(it[8],it[9], "G")
            if it[7] and it[0]=="FOOD": # еда
                self.window.attron(self.BLACK_AND_GREEN)
                self.window.addstr(it[8],it[9], "F")
            if it[7] and it[0]== "ELIXIR": # эликсиры
                self.window.attron(self.BLACK_AND_CYAN)
                self.window.addstr(it[8],it[9], "E")
            if it[7] and it[0]=="SCROLL": # свитки 
                self.window.attron(self.BLACK_AND_BLUE)
                self.window.addstr(it[8],it[9], "S")
            if it[7] and it[0]=="WEAPON": # оружие 
                self.window.attron(self.BLACK_AND_MAGENTA)
                self.window.addstr(it[8],it[9], "W")
            
            
            if it[7] and it[0]=="MAGIC_KEY": # ключ
                self.window.attron(self.WHITE_AND_BLACK)
                self.window.addstr(it[8],it[9], "K")
        self.window.attron(self.BLACK_AND_WHITE)

    def print_next_level(self, finish:list):
        self.window.attron(self.BLACK_AND_YELLOW)
    
        if finish[2]:
            self.window.attron(self.YELLOW_AND_BLACK)
            self.window.addstr(finish[0],finish[1], "≡")
            
        self.window.attron(self.BLACK_AND_WHITE)

    def print_hunger(self, stdscr:curses.window, hunger:str, count_step_player:str):
        # self.window.addstr(HEIGHT_DISPLAY-3, WIDTH_TERMINAL - 3 - len(HELP) - 20 - 4, count_step_player)


        # if hunger == "NORNAL":
        #     self.window.addstr(HEIGHT_DISPLAY-3, WIDTH_TERMINAL - 3 - len(HELP) - len(" "*15) - 4, " "*15)
        # el
        if hunger == "HUNGRY":
            self.window.addstr(HEIGHT_DISPLAY-3, WIDTH_TERMINAL - 3 - len(HELP) - len(HUNGRY_TEXT) - 4, HUNGRY_TEXT, curses.A_BOLD | curses.A_UNDERLINE)
        elif hunger == "VERY_HUNGRY":
            self.window.addstr(HEIGHT_DISPLAY-3, WIDTH_TERMINAL - 3 - len(HELP) - len(VERY_HUNGRY_TEXT) - 4, VERY_HUNGRY_TEXT, curses.A_BOLD | curses.A_UNDERLINE)
        elif hunger == "STARVING":
            self.window.addstr(HEIGHT_DISPLAY-3, WIDTH_TERMINAL - 3 - len(HELP) - len(STARVING_TEXT) - 4, STARVING_TEXT, curses.A_BOLD | curses.A_UNDERLINE)
        # elif hunger == "NORMAL":
        #     self.window.addstr(HEIGHT_DISPLAY-3, WIDTH_TERMINAL - 3 - len(HELP) - len("NORN") - 4, "NORM", curses.A_BOLD | curses.A_UNDERLINE)
            
    def print_game_interface(self, stdscr:curses.window, room_list:list, corridor_list:list, door_list:list, player:list, items_list:list, monsters_list:list, finish:list):
        '''интерфейс уровня'''

        self.window.clear()
        # self.window.refresh()
  
        rectangle(self.window, 0,0, HEIGHT_DISPLAY-1,WIDTH_TERMINAL-2)
        rectangle(self.window, 1, 1, HEIGHT_DISPLAY-4-1,WIDTH_TERMINAL-3)
        rectangle(self.window, HEIGHT_DISPLAY-4,1, HEIGHT_DISPLAY-2,WIDTH_TERMINAL-3)

        #отображаем коридоры
        self.print_corridor(corridor_list)
    
        #отображаем комнаты
        for room in room_list:
            self.print_room(room)

        #отображаем двери
        for door in door_list:
            #пока без различных цветов дверей
            self.print_door(door, self.BLACK_AND_YELLOW)

        #отображаем информационную панель
        self.print_info(player)

        #отображаем предметы
        self.print_items(items_list)

        #отображаем монстров
        self.print_monsters(monsters_list, corridor_list, player, door_list)

        #отображаем конец уровня
        self.print_next_level(finish)

        #отображаем героя
        self.print_player(player, corridor_list, door_list)

        #отображаем битву
        self.print_fight(monsters_list, player, corridor_list, door_list)

        self.window.noutrefresh()

    def print_bag(self, stdscr:curses.window, bag:dict, weapon_in_hand:list):
        '''интерфейс сожержимого сумки'''
        self.window.clear()
        self.window.refresh()

        i=4
        self.window.addstr(i,7, "СОДЕРЖИМОЕ СУМКИ", curses.A_BOLD | curses.A_UNDERLINE)

        # with open("debug.txt","a") as file:
        #     file.write(str(type(weapon_in_hand)))

        i+=2
        for number, item_ in bag.items():
            # [self.type_.name, self.class_.name, self.health, self.max_health, self.exp, self.Str, self.money, self.is_visible, self.y, self.x]
            self.window.addstr(i,3, f"{number} - тип предмета {str(item_[0])} класс предмета {str(item_[1])}")
            i+=1

        part = os.path.dirname(os.path.abspath(__file__))
        with open(part+"/text_for_bag.txt", 'r') as file:
            i=0
            for line in file.readlines():
                self.window.addstr(HEIGHT_TERMINAL-8+i,3, line)
                i+=1
 
        self.window.addstr(HEIGHT_TERMINAL-10,3, f"Оружие в руках игрока {"нет" if len(weapon_in_hand)==0 else f"класс предмета {weapon_in_hand[1]}"}")

        rectangle(self.window, 0,0, HEIGHT_DISPLAY-1,WIDTH_TERMINAL-2)
        rectangle(self.window, 1, 1, HEIGHT_DISPLAY-4-1,WIDTH_TERMINAL-3)
        rectangle(self.window, HEIGHT_DISPLAY-4,1, HEIGHT_DISPLAY-2,WIDTH_TERMINAL-3)

        self.window.addstr(HEIGHT_DISPLAY-3,2, BAG_TEXT, curses.A_BOLD | curses.A_BLINK)

        self.window.refresh()

    def print_item_coord(self, stdscr:curses.window):
        '''информационное сообщение, чтo на клетке с предметом'''

        rectangle(self.window, 0,0, HEIGHT_DISPLAY-1,WIDTH_TERMINAL-2)
        rectangle(self.window, 1, 1, HEIGHT_DISPLAY-4-1,WIDTH_TERMINAL-3)
        rectangle(self.window, HEIGHT_DISPLAY-4,1, HEIGHT_DISPLAY-2,WIDTH_TERMINAL-3)

        self.window.attron(self.BLACK_AND_YELLOW)
        self.window.addstr(HEIGHT_DISPLAY-3,2, " "*150, curses.A_BOLD | curses.A_BLINK)
        self.window.addstr(HEIGHT_DISPLAY-3,2, ITEM_TEXT, curses.A_BOLD | curses.A_BLINK)
        self.window.attroff(self.BLACK_AND_YELLOW)

        self.window.refresh()

    def print_finish_coord(self, stdscr:curses.window, level:int):
        '''информационное сообщение, чтo на клетке с переходом на след уровень.концом игры'''

        rectangle(self.window, 0,0, HEIGHT_DISPLAY-1,WIDTH_TERMINAL-2)
        rectangle(self.window, 1, 1, HEIGHT_DISPLAY-4-1,WIDTH_TERMINAL-3)
        rectangle(self.window, HEIGHT_DISPLAY-4,1, HEIGHT_DISPLAY-2,WIDTH_TERMINAL-3)

        self.window.attron(self.BLACK_AND_YELLOW)
        self.window.addstr(HEIGHT_DISPLAY-3,2, " "*150, curses.A_BOLD | curses.A_BLINK)
        if level != 9:
            self.window.addstr(HEIGHT_DISPLAY-3,2, NEXT_LEVE_TEXT, curses.A_BOLD | curses.A_BLINK)
        else:
            self.window.addstr(HEIGHT_DISPLAY-3,2, FINISH_TEXT, curses.A_BOLD | curses.A_BLINK)
        self.window.attroff(self.BLACK_AND_YELLOW)

        self.window.refresh()

    def print_monsters(self, monsters_list:list, corridor_list:list, player:list, door_list:list):
        self.window.attron(self.BLACK_AND_WHITE)
        # ZOMBIE = "zombie"
        # VAMPIRE = "vampire"
        # GHOST = "ghost"
        # OGRE = "ogre"
        # SNAKE_MAGE = "snake_mage"
        # ['SNAKE_MAGE', 50, 90, 30, 7, 's', 'white', 0, 0, False]
        # [self.type.name, self.health, self.agility, self.strength, self.hostility, self.symbol, self.color, self.x, self.y, self.is_in_combat, self.is_visible]
        #        0              1               2           3              4             5           6            7      8          9                   10

        for it in monsters_list:
            in_corridor, in_door=False, False
            for el in corridor_list:
                if [it[8],it[7]] == [el[0], el[1]]:
                    in_corridor=True
                    break
            for el in door_list:
                if [it[8],it[7]] == [el[0], el[1]]:
                    in_door=True
                    break

            if it[10] and it[0]=="ZOMBIE":
                if in_corridor and not in_door:
                    self.window.attron(self.GREY_AND_GREEN)
                else:
                    self.window.attron(self.BLACK_AND_GREEN)
                self.window.addstr(it[8],it[7], "Z")
            if it[10] and it[0]=="VAMPIRE":
                if in_corridor:
                    self.window.attron(self.GREY_AND_RED)
                else:
                    self.window.attron(self.BLACK_AND_RED)
                self.window.addstr(it[8],it[7], "V")
            if it[10] and it[0]== "GHOST": 
                if in_corridor:
                    self.window.attron(self.GREY_AND_WHITE)
                else:
                    self.window.attron(self.BLACK_AND_WHITE)
                self.window.addstr(it[8],it[7], "G")
            if it[10] and it[0]=="OGRE": 
                if in_corridor:
                    self.window.attron(self.GREY_AND_YELLOW)
                else:
                    self.window.attron(self.BLACK_AND_YELLOW)
                self.window.addstr(it[8],it[7], "O")
            if it[10] and it[0]=="SNAKE_MAGE": 
                if in_corridor:
                    self.window.attron(self.GREY_AND_WHITE)
                else:
                    self.window.attron(self.BLACK_AND_WHITE)
                self.window.addstr(it[8],it[7], "S")


            if it[10] and it[0]=="MIMIQ": 
                if in_corridor:
                    self.window.attron(self.GREY_AND_WHITE)
                    self.window.addstr(it[8],it[7], "m")
                else:
                    if it[11]:
                        self.window.attron(self.BLACK_AND_WHITE)
                        self.window.addstr(it[8],it[7], "m")
                    else:
                        #мимк притворяется золотом
                        self.window.attron(self.BLACK_AND_YELLOW)
                        self.window.addstr(it[8],it[7], "G")
                
        self.window.attron(self.BLACK_AND_WHITE)

    def print_fight(self, monsters_list:list, player:list, corridor_list:list, door_list:list):
        # [self.type.name, self.health, self.agility, self.strength, self.hostility, self.symbol, self.color, self.x, self.y, self.is_in_combat, self.is_visible]
        #        0              1               2           3              4             5           6            7      8          9                   10

        in_corridor, in_door=False, False
        for el in corridor_list:
            if [player[8], player[9]] == [el[0], el[1]]:
                in_corridor=True
                break
        for el in door_list:
            if [player[8], player[9]] == [el[0], el[1]]:
                in_door=True
                break

        for mnstr in monsters_list:
            if [player[8], player[9]] == [mnstr[8], mnstr[7]] and in_door:
                # with open("debug.txt", 'a') as file:
                #     file.write(f"player helth={player[1]}, monster type={mnstr[0]}\n")

                self.window.attron(self.BLACK_AND_WHITE)

                self.window.addstr(player[8],player[9], "#")
                self.window.addstr(HEIGHT_DISPLAY-3, WIDTH_TERMINAL - 3 - len(HELP) - len(" "*15) - 15, " "*15)
                self.window.addstr(HEIGHT_DISPLAY-3, WIDTH_TERMINAL - 3 - len(HELP) - len("Идет бой") - 15, "Идет бой", curses.A_BOLD | curses.A_UNDERLINE)
                break
            elif [player[8], player[9]] == [mnstr[8], mnstr[7]] and in_corridor and not in_door:
                # with open("debug.txt", 'a') as file:
                #     file.write(f"player coords={[player[8], player[9]]}, monster type={mnstr[0]}, monster coords={[mnstr[8], mnstr[7]]}\n")

                self.window.attron(self.GREY_AND_WHITE)

                self.window.addstr(player[8],player[9], "#")

                self.window.attron(self.BLACK_AND_WHITE)
                self.window.addstr(HEIGHT_DISPLAY-3, WIDTH_TERMINAL - 3 - len(HELP) - len(" "*15) - 4, " "*15)
                self.window.addstr(HEIGHT_DISPLAY-3, WIDTH_TERMINAL - 3 - len(HELP) - len("Идет бой") - 4, "Идет бой", curses.A_BOLD | curses.A_UNDERLINE)
                break
        self.window.attron(self.BLACK_AND_WHITE)


    def start(self):
        '''запуск всех интерфейсов до запуска самой игры'''
        self.start_game_interface(self.window)
        key=self.window.getkey()
        while key in "pPqQ":
            if key in "pP":
                self.help_menu(self.window)
                while self.window.getkey() not in "pP": pass
                self.start_game_interface(self.window)    
                key=self.window.getkey()
            if key in "qQ":
                self.goobye_interface(self.window)
                exit()
