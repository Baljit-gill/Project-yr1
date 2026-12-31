import tkinter as tk
from tkinter import ttk, messagebox
import csv
import os
from datetime import datetime


# ==========================================
# EVENT CLASS
# ==========================================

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


# ==========================================
# USER MANAGER
# ==========================================

class UserManager:

    def __init__(self):

        self.file = "users.csv"

        # Creates the user file if it does not exist
        if not os.path.exists(self.file):

            with open(
                self.file,
                "w",
                newline="",
                encoding="utf-8"
            ) as file:

                writer = csv.writer(file)

                writer.writerow([
                    "Username",
                    "Password"
                ])

    # Registers a new user
    def register(self, username, password):

        username = username.strip()

        if not username or not password:
            return False

        # Checks whether the username already exists
        with open(
            self.file,
            newline="",
            encoding="utf-8"
        ) as file:

            reader = csv.DictReader(file)

            for row in reader:

                if row["Username"] == username:
                    return False

        # Saves the new username and password
        with open(
            self.file,
            "a",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.writer(file)

            writer.writerow([
                username,
                password
            ])

        return True

    # Checks login details
    def login(self, username, password):

        with open(
            self.file,
            newline="",
            encoding="utf-8"
        ) as file:

            reader = csv.DictReader(file)

            for row in reader:

                if (
                    row["Username"] == username
                    and row["Password"] == password
                ):
                    return True

        return False


# ==========================================
# BOOKING MANAGER
# ==========================================

class BookingManager:

    def __init__(self):

        self.filename = "bookings.csv"

        # Creates the booking file if missing
        if not os.path.exists(self.filename):

            with open(
                self.filename,
                "w",
                newline="",
                encoding="utf-8"
            ) as file:

                writer = csv.writer(file)

                writer.writerow([
                    "Username",
                    "EventID",
                    "EventName",
                    "Quantity",
                    "BookedAt"
                ])

    # Reads all saved bookings
    def view_bookings(self):

        bookings = []

        with open(
            self.filename,
            newline="",
            encoding="utf-8"
        ) as file:

            reader = csv.DictReader(file)

            required_columns = {
                "Username",
                "EventID",
                "EventName",
                "Quantity"
            }

            if not required_columns.issubset(
                set(reader.fieldnames or [])
            ):
                raise ValueError(
                    "bookings.csv has an incompatible format. "
                    "Back up the file before changing its columns."
                )

            for row in reader:
                bookings.append(row)

        return bookings

    # Saves a booking
    def save_booking(self, username, event, quantity):

        with open(
            self.filename,
            "a",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.writer(file)

            writer.writerow([
                username,
                event.event_id,
                event.name,
                quantity,
                datetime.now().strftime("%d/%m/%Y %H:%M")
            ])

    # Retrieves bookings for the logged-in user
    def get_user_bookings(self, username):

        bookings = []

        for booking in self.view_bookings():

            if booking["Username"] == username:
                bookings.append(booking)

        return bookings

    # Checks whether the user has already booked an event
    def already_booked(self, username, event_id):

        bookings = self.get_user_bookings(username)

        for booking in bookings:

            if booking["EventID"] == event_id:
                return True

        return False

    # Calculates how many spaces have already been booked
    def get_booked_spaces(self, event_id):

        total = 0

        for booking in self.view_bookings():

            if booking["EventID"] == event_id:

                quantity = int(booking["Quantity"])

                if quantity > 0:
                    total += quantity

        return total


# ==========================================
# LOGIN WINDOW
# ==========================================

class LoginWindow:

    def __init__(self, root):

        self.root = root

        self.root.title("Login")
        self.root.geometry("400x300")

        self.user_manager = UserManager()

        # Application title
        title = tk.Label(
            root,
            text="Event Booking System",
            font=("Arial", 18, "bold")
        )

        title.pack(pady=20)

        # Username
        tk.Label(
            root,
            text="Username"
        ).pack()

        self.username_entry = tk.Entry(
            root,
            width=25
        )

        self.username_entry.pack()

        # Password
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

        # Login button
        tk.Button(
            root,
            text="Login",
            width=15,
            command=self.login
        ).pack(pady=10)

        # Sign-up button
        tk.Button(
            root,
            text="Sign Up",
            width=15,
            command=self.signup
        ).pack()

    # Checks login details
    def login(self):

        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        try:

            valid_login = self.user_manager.login(
                username,
                password
            )

        except (OSError, csv.Error) as error:

            messagebox.showerror(
                "Error",
                f"Unable to read user accounts:\n{error}"
            )

            return

        if valid_login:

            # Hide the login window
            self.root.withdraw()

            # Open the main application
            new_root = tk.Toplevel(self.root)

            new_root.protocol(
                "WM_DELETE_WINDOW",
                self.root.destroy
            )

            try:

                EventBookingApp(
                    new_root,
                    username
                )

            except (
                OSError,
                csv.Error,
                ValueError,
                KeyError
            ) as error:

                new_root.destroy()
                self.root.deiconify()

                messagebox.showerror(
                    "Error",
                    f"Unable to open the booking system:\n{error}"
                )

        else:

            messagebox.showerror(
                "Error",
                "Invalid username or password"
            )

    # Registers a new account
    def signup(self):

        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        if not username or not password:

            messagebox.showerror(
                "Error",
                "Enter a username and password"
            )

            return

        try:

            registered = self.user_manager.register(
                username,
                password
            )

        except (OSError, csv.Error) as error:

            messagebox.showerror(
                "Error",
                f"Unable to create account:\n{error}"
            )

            return

        if registered:

            messagebox.showinfo(
                "Success",
                "Account created"
            )

        else:

            messagebox.showerror(
                "Error",
                "Username already exists"
            )


# ==========================================
# EVENT BOOKING APPLICATION
# ==========================================

class EventBookingApp:

    def __init__(self, root, username):

        self.root = root
        self.username = username

        # Creates the booking manager
        self.booking_manager = BookingManager()

        # Loads the events from the CSV file
        self.events = self.load_events()

        # Accounts for bookings from previous sessions
        self.update_available_spaces()

        # Sets the window title and size
        self.root.title(
            f"Welcome {username}"
        )

        self.root.geometry("1000x700")

        # Creates the interface
        self.create_widgets()

        # Displays all events initially
        self.load_events_into_listbox()

    # ======================================
    # LOAD EVENTS
    # ======================================

    def load_events(self):

        events = {}

        with open(
            "events.csv",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            reader = csv.DictReader(file)

            for row in reader:

                event = Event(row)

                events[event.event_id] = event

        return events

    # ======================================
    # UPDATE AVAILABLE SPACES
    # ======================================

    def update_available_spaces(self):

        for event in self.events.values():

            booked_spaces = (
                self.booking_manager.get_booked_spaces(
                    event.event_id
                )
            )

            event.available = max(
                0,
                event.available - booked_spaces
            )

    # ======================================
    # CREATE INTERFACE
    # ======================================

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

        # ==================================
        # CATEGORY FILTER - NEW
        # ==================================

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

        # ==================================
        # EVENT LIST
        # ==================================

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

    # ======================================
    # DISPLAY EVENTS
    # ======================================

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

    # ======================================
    # FILTER EVENTS - NEW
    # ======================================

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

    # ======================================
    # GET SELECTED EVENT
    # ======================================

    def get_selected_event(self):

        selected = self.event_list.curselection()

        if not selected:

            messagebox.showerror(
                "Error",
                "Select an event"
            )

            return None

        # Gets the selected line
        line = self.event_list.get(
            selected[0]
        )

        # Extracts the event ID
        event_id = line.split(" - ", 1)[0].strip()

        return self.events.get(event_id)

    # ======================================
    # VIEW EVENT DETAILS
    # ======================================

    def view_event(self):

        event = self.get_selected_event()

        if event is None:
            return

        messagebox.showinfo(
            "Event Details",
            f"""
Name: {event.name}
Category: {event.category}
Date: {event.date}
Time: {event.time}
Location: {event.location}
Capacity: {event.capacity}
Available Spaces: {event.available}
Fee: £{event.fee:.2f}
Organiser: {event.organiser}

Description:
{event.description}
"""
        )

    # ======================================
    # BOOK EVENT
    # ======================================

    def book_event(self):

        event = self.get_selected_event()

        if event is None:
            return

        # Checks that the quantity is a whole number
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

        # Prevents zero or negative quantities
        if quantity <= 0:

            messagebox.showerror(
                "Error",
                "Please enter at least 1 space"
            )

            return

        # Checks whether enough spaces are available
        if quantity > event.available:

            messagebox.showerror(
                "Error",
                "Not enough spaces available"
            )

            return

        try:

            # Prevents duplicate bookings
            if self.booking_manager.already_booked(
                self.username,
                event.event_id
            ):

                messagebox.showerror(
                    "Error",
                    "You have already booked this event"
                )

                return

            # Saves the booking
            self.booking_manager.save_booking(
                self.username,
                event,
                quantity
            )

        except (
            OSError,
            csv.Error,
            ValueError
        ) as error:

            messagebox.showerror(
                "Booking Error",
                f"Unable to save booking:\n{error}"
            )

            return

        # Reduces the available spaces
        event.available -= quantity

        # Refreshes the list while keeping the filter
        self.filter_events()

        # Clears the quantity field
        self.quantity_entry.delete(
            0,
            tk.END
        )

        # Confirms the booking
        messagebox.showinfo(
            "Success",
            "Booking Successful"
        )

    # ======================================
    # SHOW BOOKINGS
    # ======================================

    def show_bookings(self):

        try:

            bookings = (
                self.booking_manager.get_user_bookings(
                    self.username
                )
            )

        except (
            OSError,
            csv.Error,
            ValueError
        ) as error:

            messagebox.showerror(
                "Error",
                f"Unable to load bookings:\n{error}"
            )

            return

        if not bookings:

            messagebox.showinfo(
                "My Bookings",
                "No bookings found."
            )

            return

        text = ""

        for booking in bookings:

            text += (
                f"{booking['EventName']} "
                f"(x{booking['Quantity']})\n"
            )

        messagebox.showinfo(
            "My Bookings",
            text
        )

# START PROGRAM

if __name__ == "__main__":

    root = tk.Tk()

    LoginWindow(root)

    root.mainloop()