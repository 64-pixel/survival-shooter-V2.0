import json
import os,sys, copy

if getattr(sys, 'frozen', False):
    SAVE_FILE = os.path.join(os.path.dirname(sys.executable), 'save.json')

else:
    SAVE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'save.json')

DEFAULT_DATA = {
    'completed_levels':[],

    'endless_kills':0,
    'endless_best_kills':0,
    'endless_time':0,
    'endless_best_time':0,

    'level1_last_time':0,
    'level1_best_time':0,

    'level2_last_time':0,
    'level2_best_time':0,

    'level3_last_time':0,
    'level3_best_time':0,

    'level4_last_time':0,
    'level4_best_time':0,

    'level5_last_time':0,
    'level5_best_time':0,

    'boss_level5_defeated': False,

    'unlocked_levels': [1],
    'music_volume':0.3,
    'sound_volume':0.3

}


def load_save():
    if not os.path.exists(SAVE_FILE):
        return copy.deepcopy(DEFAULT_DATA)

    try:
        with open(SAVE_FILE, 'r') as file:
            data = json.load(file)

        for key, value, in DEFAULT_DATA.items():
            if key not in data:
                data[key] = copy.deepcopy(value)

        return data
    except (json.JSONDecodeError, OSError):
        return copy.deepcopy(DEFAULT_DATA)

def save_game(data):
    with open(SAVE_FILE, 'w') as file:
        json.dump(data,file, indent=4)

