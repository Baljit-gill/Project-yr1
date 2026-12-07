import tkinter as tk
from tkinter import ttk, messagebox
import csv
from datetime import datetime

from Work import load_events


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


class EventBookingApp:

    def __init__(self, root):

        self.root = root

        self.root.title(
            "University Event Booking System"
        )

        self.root.geometry("1100x700")

        self.booking_manager = BookingManager()

        self.events = load_events()

        self.create_widgets()

        self.load_events()

    def create_widgets(self):

        title = tk.Label(
            self.root,
            text="University Event Booking System",
            font=("Arial", 20, "bold")
        )

        title.pack(pady=10)

        filter_frame = tk.Frame(self.root)
        filter_frame.pack()

        tk.Label(
            filter_frame,
            text="Category:"
        ).grid(
            row=0,
            column=0,
            padx=5
        )

        self.category_var = tk.StringVar()

        self.category_box = ttk.Combobox(
            filter_frame,
            textvariable=self.category_var,
            values=[
                "All",
                "Academic",
                "Sports",
                "Career",
                "Social",
                "Workshop"
            ],
            state="readonly"
        )

        self.category_box.current(0)

        self.category_box.grid(
            row=0,
            column=1,
            padx=5
        )

        tk.Button(
            filter_frame,
            text="Filter",
            command=self.filter_events
        ).grid(
            row=0,
            column=2,
            padx=5
        )

        self.event_list = tk.Listbox(
            self.root,
            width=130,
            height=15
        )

        self.event_list.pack(
            pady=15
        )

        quantity_frame = tk.Frame(self.root)

        quantity_frame.pack()

        tk.Label(
            quantity_frame,
            text="Number of Spaces:"
        ).pack(
            side=tk.LEFT,
            padx=5
        )

        self.quantity_entry = tk.Entry(
            quantity_frame,
            width=10
        )

        self.quantity_entry.pack(
            side=tk.LEFT
        )

        button_frame = tk.Frame(self.root)

        button_frame.pack(
            pady=10
        )

        tk.Button(
            button_frame,
            text="View Details",
            width=15,
            command=self.view_event
        ).grid(
            row=0,
            column=0,
            padx=10
        )

        tk.Button(
            button_frame,
            text="Book Event",
            width=15,
            command=self.book_event
        ).grid(
            row=0,
            column=1,
            padx=10
        )

        tk.Button(
            button_frame,
            text="View Bookings",
            width=15,
            command=self.show_bookings
        ).grid(
            row=0,
            column=2,
            padx=10
        )

    def load_events(self):

        self.event_list.delete(
            0,
            tk.END
        )

        for event in self.events.values():

            self.event_list.insert(
                tk.END,
                f"{event.event_id} | "
                f"{event.name} | "
                f"{event.category} | "
                f"{event.available} spaces available"
            )

    def filter_events(self):

        category = self.category_var.get()

        self.event_list.delete(
            0,
            tk.END
        )

        for event in self.events.values():

            if category == "All" or event.category == category:

                self.event_list.insert(
                    tk.END,
                    f"{event.event_id} | "
                    f"{event.name} | "
                    f"{event.category} | "
                    f"{event.available} spaces available"
                )

    def get_selected_event(self):

        selection = self.event_list.curselection()

        if not selection:

            messagebox.showwarning(
                "Warning",
                "Please select an event"
            )

            return None

        selected_line = self.event_list.get(
            selection[0]
        )

        event_id = selected_line.split("|")[0].strip()

        return self.events[event_id]

    def view_event(self):

        event = self.get_selected_event()

        if event is None:
            return

        details = (
            f"ID: {event.event_id}\n\n"
            f"Name: {event.name}\n\n"
            f"Category: {event.category}\n\n"
            f"Date: {event.date}\n\n"
            f"Time: {event.time}\n\n"
            f"Location: {event.location}\n\n"
            f"Available Spaces: {event.available}\n\n"
            f"Fee: £{event.fee:.2f}\n\n"
            f"Organiser: {event.organiser}\n\n"
            f"Description:\n{event.description}"
        )

        messagebox.showinfo(
            "Event Information",
            details
        )

    def book_event(self):

        event = self.get_selected_event()

        if event is None:
            return

        try:

            quantity = int(
                self.quantity_entry.get()
            )

        except ValueError:

            messagebox.showerror(
                "Error",
                "Enter a valid quantity"
            )

            return

        if quantity <= 0:

            messagebox.showerror(
                "Error",
                "Quantity must be greater than 0"
            )

            return

        if quantity > event.available:

            messagebox.showerror(
                "Error",
                "Not enough spaces available"
            )

            return

        event.available -= quantity

        self.booking_manager.save_booking(
            event,
            quantity
        )

        self.load_events()

        messagebox.showinfo(
            "Success",
            f"Successfully booked {quantity} space(s) for {event.name}"
        )

    def show_bookings(self):

        bookings = self.booking_manager.view_bookings()

        if not bookings:

            messagebox.showinfo(
                "Bookings",
                "No bookings found."
            )

            return

        text = ""

        for booking in bookings:

            text += (
                f"Event: {booking['EventName']}\n"
                f"Spaces: {booking['Quantity']}\n"
                f"Booked: {booking['BookedAt']}\n\n"
            )

        messagebox.showinfo(
            "Saved Bookings",
            text
        )


root = tk.Tk()

app = EventBookingApp(root)

root.mainloop()
