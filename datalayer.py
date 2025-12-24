from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

def get_project_root() -> Path:
    path_ = Path(__file__).resolve()
    while path_.name != "src" and path_.parent != path_:
        path_ = path_.parent

    if path_.name == "src":
        return path_.parent

    return Path(__file__).resolve().parent


def ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def saves_dir() -> Path:
    return ensure_dir(get_project_root() / "src" / "datasets" / "saves")


def stats_dir() -> Path:
    return ensure_dir(get_project_root() / "src" / "datasets" / "stats")


def last_session_file() -> Path:
    return saves_dir() / "last_session.json"


def hall_of_fame_file() -> Path:
    return stats_dir() / "hall_of_fame.json"



def dump_player(plr) -> Dict[str, Any]:

    hunger_val = getattr(plr, "hunger", None)
    hunger_name = getattr(hunger_val, "name", str(hunger_val)) if hunger_val is not None else "NORMAL"

    return {
        "player_name": getattr(plr, "player_name", "Rogue"),
        "Level": getattr(plr, "Level", 1),
        "Health": getattr(plr, "Health", 12),
        "MaxHealth": getattr(plr, "MaxHealth", 12),
        "Str": getattr(plr, "Str", 3),
        "MaxStr": getattr(plr, "MaxStr", 3),
        "Gold": getattr(plr, "Gold", 0),
        "Exp": getattr(plr, "Exp", 0),
        "MaxExp": getattr(plr, "MaxExp", getattr(plr, "MaxLevelExp", 0)),
        "y": getattr(plr, "y", 0),
        "x": getattr(plr, "x", 0),
        "hunger": hunger_name,
        "weapon_in_hand": getattr(plr, "weapon_in_hand", None),

        "items_in_bag_dict": getattr(plr, "items_in_bag_dict", {}),
        "appled_items": getattr(plr, "appled_items", []),

        "monster_kill": getattr(plr, "monster_kill", 0),
        "eat_food": getattr(plr, "eat_food", 0),
        "drank_elix": getattr(plr, "drank_elix", 0),
        "read_scrool": getattr(plr, "read_scrool", 0),
        "kick_monster": getattr(plr, "kick_monster", 0),
        "monster_kick": getattr(plr, "monster_kick", 0),
        "step": getattr(plr, "step", 0),
    }


def load_player(plr, data: Dict[str, Any]):
    plr.player_name = data.get("player_name", getattr(plr, "player_name", "Rogue"))

    plr.Level = data.get("Level", getattr(plr, "Level", 1))
    plr.Health = data.get("Health", getattr(plr, "Health", 12))
    plr.MaxHealth = data.get("MaxHealth", getattr(plr, "MaxHealth", 12))
    plr.Str = data.get("Str", getattr(plr, "Str", 3))
    plr.MaxStr = data.get("MaxStr", getattr(plr, "MaxStr", 3))
    plr.Gold = data.get("Gold", getattr(plr, "Gold", 0))
    plr.Exp = data.get("Exp", getattr(plr, "Exp", 0))

    if hasattr(plr, "MaxExp"):
        plr.MaxExp = data.get("MaxExp", getattr(plr, "MaxExp", 0))

    plr.y = data.get("y", getattr(plr, "y", 0))
    plr.x = data.get("x", getattr(plr, "x", 0))

    hunger_name = data.get("hunger", "NORMAL")
    try:
        from Domain.player import hunger_degree
        plr.hunger = hunger_degree[hunger_name]
    except Exception:
        try:
            plr.hunger = hunger_name
        except Exception:
            pass

    plr.weapon_in_hand = data.get("weapon_in_hand", getattr(plr, "weapon_in_hand", None))

    try:
        plr.items_in_bag_dict = data.get("items_in_bag_dict", getattr(plr, "items_in_bag_dict", {}))
        plr.appled_items = data.get("appled_items", getattr(plr, "appled_items", []))
    except Exception:
        pass

    plr.monster_kill = data.get("monster_kill", 0)
    plr.eat_food = data.get("eat_food", 0)
    plr.drank_elix = data.get("drank_elix", 0)
    plr.read_scrool = data.get("read_scrool", 0)
    plr.kick_monster = data.get("kick_monster", 0)
    plr.monster_kick = data.get("monster_kick", 0)
    plr.step = data.get("step", 0)


def dump_bag(bag) -> Dict[str, Any]:
    return {
        "count": getattr(bag, "count", 0),
        "count_max": getattr(bag, "count_max", 0),
        "items_in_bag_dict": getattr(bag, "items_in_bag_dict", {}),
    }


def load_bag(bag, data: Dict[str, Any]):
    bag.count = data.get("count", getattr(bag, "count", 0))
    bag.count_max = data.get("count_max", getattr(bag, "count_max", 0))
    bag.items_in_bag_dict = data.get("items_in_bag_dict", getattr(bag, "items_in_bag_dict", {}))


def dump_level(level) -> Dict[str, Any]:
    """
    Сохраняем плоские структуры, которые будут
    напрямую использованы Controller/View.
    """
    room_list = []
    door_list = []

    if getattr(level, "room_list", None):
        try:
            room_list = [r.room for r in level.room_list]
        except Exception:
            room_list = []

    if getattr(level, "door_list", None):
        try:
            door_list = [d.door for d in level.door_list]
        except Exception:
            door_list = []

    start_room = None
    if getattr(level, "start_room", None) is not None:
        try:
            start_room = level.start_room.room
        except Exception:
            start_room = None

    return {
        "level_number": getattr(level, "level", getattr(level, "Level", None)),
        "room_list": room_list,
        "door_list": door_list,
        "corridor_list": getattr(level, "corridor_list", []),
        "items_coords_list": getattr(level, "items_coords_list", []),
        "monsters_coords_list": getattr(level, "monsters_coords_list", []),
        "finish": getattr(level, "finish", []),
        "start_room": start_room,
    }



class SaveRepository:
    VERSION = 1

    def has_last_session(self) -> bool:
        p = last_session_file()
        return p.exists() and p.stat().st_size > 0

    def load_last_session(self) -> Dict[str, Any]:
        p = last_session_file()
        if not p.exists():
            return {}
        try:
            with p.open("r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return {}

    def save_last_session(
        self,
        *,
        current_level: int,
        plr,
        bag,
        level=None,
        controller=None
    ):
        payload: Dict[str, Any] = {
            "version": self.VERSION,
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "current_level": current_level,
            "player": dump_player(plr),
            "bag": dump_bag(bag),
            "level_state": dump_level(level) if level is not None else {},
            "controller_state": {
                "count_step_player": getattr(controller, "count_step_player", 0),
                "monster_states": getattr(controller, "monster_states", {}),
            } if controller is not None else {},
        }

        p = last_session_file()
        with p.open("w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)

    def clear_last_session(self):
        p = last_session_file()
        if p.exists():
            p.unlink()


class StatsRepository:
    def load(self) -> List[Dict[str, Any]]:
        p = hall_of_fame_file()
        if not p.exists():
            return []
        try:
            with p.open("r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return []

    def add_attempt(self, attempt: Dict[str, Any], *, top: int = 10) -> List[Dict[str, Any]]:
        data = self.load()
        data.append(attempt)

        data.sort(key=lambda x: x.get("Gold", 0), reverse=True)
        data = data[:top]

        p = hall_of_fame_file()
        with p.open("w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

        return data
