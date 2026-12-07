import csv

class Event:
    def __init__(self, row):
        self.event_id = row["EventID"]
        self.name = row["EventName"]
        self.category = row["Category"]
        self.date = row["Date"]
        self.time = row["Time"]
        self.location = row["Location"]
        self.capacity = int(row["Capacity"])
        self.available = int(row["AvailableSpaces"])
        self.fee = float(row["Fee"])
        self.organiser = row["Organiser"]
        self.description = row["Description"]

def load_events(path="events.csv"):
    events = {}

    try:
        with open(path, newline="", encoding="utf-8-sig") as file:

            for row in csv.DictReader(file):
                event = Event(row)
                events[event.event_id] = event

    except FileNotFoundError:
        print("events.csv not found")

    return events
