import Work

print('menu')
print("options: ")
print("1. View events")
print("Do you want to view events? (y/n)")
choice = input("Enter your choice: ")

if choice.lower() == 'y':
    events = Work.load_events()
    for event_id, event in events.items():
        print(f"Event ID: {event.event_id}")
        print(f"Name: {event.name}")
        print(f"Category: {event.category}")
        print(f"Date: {event.date}")
        print(f"Time: {event.time}")
        print(f"Location: {event.location}")
        print(f"Capacity: {event.capacity}")
        print(f"Available Spaces: {event.available}")
        print(f"Fee: ${event.fee:.2f}")
        print(f"Organiser: {event.organiser}")
        print(f"Description: {event.description}")
        print("-" * 40)
        
booking_choice = input("Do you want to book an event? (y/n): ")
if booking_choice.lower() == 'y':
    event_id = input("Enter the Event ID you want to book: ")
    if event_id in events:
        event = events[event_id]
        try:
            event.reserve()
            print(f"Successfully booked {event.name}. Remaining spaces: {event.available}")
        except ValueError as e:
            print(e)
    else:
        print("Invalid Event ID.")

book_again = input("Do you want to book another event? (y/n): ")

while book_again.lower() == 'y':
    if book_again.lower() == 'y':
        event_id = input("Enter the Event ID you want to book: ")
        if event_id in events:
            event = events[event_id]
            try:
                event.reserve()
                print(f"Successfully booked {event.name}. Remaining spaces: {event.available}")
            except ValueError as e:
                print(e)
        else:
            print("Invalid Event ID.")
    book_again = input("Do you want to book another event? (y/n): ")