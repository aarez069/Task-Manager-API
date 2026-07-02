import json


def load_data():
    with open("tasks.json", "r") as f:
        data = json.load(f)
    return data


def save_data(new_data):
    with open("tasks.json", "w") as f:
        json.dump(new_data, f)
