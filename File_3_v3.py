import tkinter as tk
from tkinter import ttk, messagebox
import csv
import os
from datetime import datetime

# EVENT CLASS 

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


# USER MANAGER
# This class manages user registration and login using a CSV file.

class UserManager:

    def __init__(self):     # Initialises the class and creates the CSV file if it doesn't exist.

        self.file = "users.csv"
        
        # Creates the file and adds column headings if it is missing.
        if not os.path.exists(self.file):

            with open(self.file, "w", newline="") as f:

                writer = csv.writer(f)

                writer.writerow([
                    "Username",
                    "Password"
                ])
 # REGISTRATION
    # Checks if a username already exists and saves new user details.
    def register(self, username, password):

        # Reads existing users to prevent duplicate usernames.
        with open(self.file, newline="") as file:

            reader = csv.DictReader(file)

            for row in reader:

                if row["Username"] == username:
                    return False
                
# Saves the new username and password to the CSV file.
        with open(
            self.file,
            "a",
            newline=""
        ) as file:

            writer = csv.writer(file)

            writer.writerow([
                username,
                password
            ])

        return True #successful

# LOGIN
    # Checks whether the entered username and password match a saved account.
    def login(self, username, password):
        # Reads the saved user accounts.
        with open(self.file, newline="") as file:

            reader = csv.DictReader(file)

            for row in reader:
                #VERIFICATION
                if (
                    row["Username"] == username
                    and row["Password"] == password
                ):
                    return True

        return False #non successful


# LOGIN WINDOW
# This class creates the login and sign-up interface for users.

class LoginWindow:

    # Initialises the login window and sets up the interface.
    def __init__(self, root):

        self.root = root

        # Sets the window title and size.
        self.root.title("Login")
        self.root.geometry("400x300")

        # Creates the user manager to handle account details.
        self.user_manager = UserManager()

        # Displays the application title.
        title = tk.Label(
            root,
            text="Event Booking System",
            font=("Arial", 18, "bold")
        )

        title.pack(pady=20)

        # Creates the username input field.
        tk.Label(
            root,
            text="Username"
        ).pack()

        self.username_entry = tk.Entry(
            root,
            width=25
        )

        self.username_entry.pack()

        # Creates the password input field.
        tk.Label(
            root,
            text="Password"
        ).pack(pady=5)

        self.password_entry = tk.Entry(
            root,
            show="*",
            width=25
        )

        self.password_entry.pack()

        # Creates the login and sign-up buttons.
        tk.Button(
            root,
            text="Login",
            width=15,
            command=self.login
        ).pack(pady=10)

        tk.Button(
            root,
            text="Sign Up",
            width=15,
            command=self.signup
        ).pack()

    # Checks the entered login details and opens the main application.
    def login(self):

        username = self.username_entry.get()
        password = self.password_entry.get()

        # Checks whether the username and password are correct.
        if self.user_manager.login(
            username,
            password
        ):

            # Closes the login window and opens the booking system.
            self.root.destroy()

            new_root = tk.Tk()

            EventBookingApp(
                new_root,
                username
            )

            new_root.mainloop()

        else:

            # Displays an error if the login details are incorrect.
            messagebox.showerror(
                "Error",
                "Invalid username or password"
            )

    # Registers a new user account using the entered details.
    def signup(self):

        username = self.username_entry.get()
        password = self.password_entry.get()

        # Checks that both input fields have been completed.
        if not username or not password:

            messagebox.showerror(
                "Error",
                "Enter a username and password"
            )

            return

        # Attempts to register the new account.
        if self.user_manager.register(
            username,
            password
        ):

            # Displays a success message when registration works.
            messagebox.showinfo(
                "Success",
                "Account created"
            )

        else:

            # Displays an error if the username already exists.
            messagebox.showerror(
                "Error",
                "Username already exists"
            )
class BookingManager:

    def __init__(self):
        self.filename = "bookings.csv"

    def save_booking(self, event, quantity):

        try:

            file_exists = False

            try:
                with open(self.filename, "r"):
                    file_exists = True
            except FileNotFoundError:
                pass

            with open(
                self.filename,
                "a",
                newline="",
                encoding="utf-8"
            ) as file:

                writer = csv.writer(file)

                if not file_exists:
                    writer.writerow(
                        [
                            "EventID",
                            "EventName",
                            "Quantity",
                            "BookedAt"
                        ]
                    )

                writer.writerow(
                    [
                        event.event_id,
                        event.name,
                        quantity,
                        datetime.now()
                    ]
                )

        except Exception as e:

            messagebox.showerror(
                "Error",
                str(e)
            )

    def view_bookings(self):

        bookings = []

        try:

            with open(
                self.filename,
                newline="",
                encoding="utf-8"
            ) as file:

                reader = csv.DictReader(file)

                for row in reader:
                    bookings.append(row)

        except FileNotFoundError:
            pass

        return bookings

# EVENT BOOKING APP
# This class manages the main event booking system after login.

class EventBookingApp:

    # Initialises the application for the logged-in user.
    def __init__(
        self,
        root,
        username
    ):

        self.root = root
        self.username = username

        # Creates the booking manager to save and retrieve bookings.
        self.booking_manager = BookingManager()

        # Loads all available events from the CSV file.
        self.events = self.load_events()

        # Sets the main application window title and size.
        self.root.title(
            f"Welcome {username}"
        )

        self.root.geometry("1000x700")

        # Creates the application interface and displays the events.
        self.create_widgets()
        self.load_events_into_listbox()

    # Loads event information from the events CSV file.
    def load_events(self):

        events = {}

        with open(
            "events.csv",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            reader = csv.DictReader(file)

            # Converts each CSV row into an Event object.
            for row in reader:

                event = Event(row)

                # Stores each event using its unique event ID.
                events[event.event_id] = event

        return events

    # Creates the labels, event list, input field and buttons.
    def create_widgets(self):

        # Main heading
        tk.Label(
            self.root,
            text="University Event Booking System",
            font=("Arial", 20, "bold")
        ).pack(pady=10)

        # Logged-in username
        tk.Label(
            self.root,
            text=f"Logged in as: {self.username}"
        ).pack()

        # CATEGORY FILTER

        filter_frame = tk.Frame(self.root)

        filter_frame.pack(pady=10)

        tk.Label(
            filter_frame,
            text="Category:"
        ).pack(side=tk.LEFT, padx=5)

        self.category_var = tk.StringVar(
            value="All"
        )

        # Gets categories directly from the events
        categories = sorted({
            event.category
            for event in self.events.values()
        })

        # Category dropdown
        self.category_box = ttk.Combobox(
            filter_frame,
            textvariable=self.category_var,
            values=["All"] + categories,
            state="readonly",
            width=25
        )

        self.category_box.pack(
            side=tk.LEFT,
            padx=5
        )

        # Filter button
        tk.Button(
            filter_frame,
            text="Filter",
            command=self.filter_events
        ).pack(side=tk.LEFT, padx=5)

        # EVENT LIST

        self.event_list = tk.Listbox(
            self.root,
            width=120,
            height=15
        )

        self.event_list.pack(pady=10)

        # Number of spaces
        tk.Label(
            self.root,
            text="Number of spaces:"
        ).pack()

        self.quantity_entry = tk.Entry(
            self.root
        )

        self.quantity_entry.pack()

        # View event details button
        tk.Button(
            self.root,
            text="View Event Details",
            command=self.view_event
        ).pack(pady=5)

        # Book event button
        tk.Button(
            self.root,
            text="Book Event",
            command=self.book_event
        ).pack(pady=5)

        # My Bookings button
        tk.Button(
            self.root,
            text="My Bookings",
            command=self.show_bookings
        ).pack(pady=5)
        
    # Displays all available events in the listbox.

    def load_events_into_listbox(self):

        self.event_list.delete(
            0,
            tk.END
        )

        for event in self.events.values():

            self.event_list.insert(
                tk.END,
                f"{event.event_id} - "
                f"{event.name} "
                f"({event.available} spaces available)"
            )

    # FILTER EVENTS

    def filter_events(self):

        category = self.category_var.get()

        # Clears the existing event list
        self.event_list.delete(
            0,
            tk.END
        )

        # Displays only events in the selected category
        for event in self.events.values():

            if (
                category == "All"
                or event.category == category
            ):

                self.event_list.insert(
                    tk.END,
                    f"{event.event_id} - "
                    f"{event.name} "
                    f"({event.available} spaces available)"
                )
                
    # Identifies which event the user has selected.
    def get_selected_event(self):

        selected = self.event_list.curselection()

        # Checks whether an event has been selected.
        if not selected:

            messagebox.showerror(
                "Error",
                "Select an event"
            )

            return None

        # Retrieves the selected event ID from the listbox.
        line = self.event_list.get(
            selected[0]
        )

        event_id = line.split("-")[0].strip()

        return self.events[event_id]

    # Displays detailed information about the selected event.
    def view_event(self):

        event = self.get_selected_event()

        if event is None:
            return

        # Shows the selected event's information in a message box.
        messagebox.showinfo(
            "Event Details",
            f"""
Name: {event.name}
Category: {event.category}
Date: {event.date}
Time: {event.time}
Location: {event.location}
Available Spaces: {event.available}
Fee: £{event.fee}
Organiser: {event.organiser}

Description:
{event.description}
"""
        )

    # Processes and saves a booking for the selected event.
    def book_event(self):

        event = self.get_selected_event()

        if event is None:
            return

        # Checks that the quantity entered is a valid whole number.
        try:

            quantity = int(
                self.quantity_entry.get()
            )

        except ValueError:

            messagebox.showerror(
                "Error",
                "Enter a valid number"
            )

            return

        # Checks whether enough spaces are available for the booking.
         # Prevents zero or negative quantities
        if quantity <= 0:

            messagebox.showerror(
                "Error",
                "Please enter at least 1 space"
            )

            return

        # Updates available spaces and saves the user's booking.
        event.available -= quantity

        self.booking_manager.save_booking(
            self.username,
            event,
            quantity
        )

        # Refreshes the event list to show the updated availability.
        self.load_events_into_listbox()

        # Confirms that the booking was successful.
        messagebox.showinfo(
            "Success",
            "Booking Successful"
        )

    # Retrieves and displays all bookings belonging to the logged-in user.
    def show_bookings(self):

        bookings = self.booking_manager.get_user_bookings(
            self.username
        )

        # Displays a message if the user has no bookings.
        if not bookings:

            messagebox.showinfo(
                "My Bookings",
                "No bookings found."
            )

            return

        # Collects the event names and quantities into a text string.
        text = ""

        for booking in bookings:

            text += (
                f"{booking['EventName']} "
                f"(x{booking['Quantity']})\n"
            )

        # Displays the user's bookings in a message box.
        messagebox.showinfo(
            "My Bookings",
            text
        )

root = tk.Tk()

LoginWindow(root)

root.mainloop()