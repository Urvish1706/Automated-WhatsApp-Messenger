import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import os

from database import init_db, add_message, get_messages
from messenger import validate_phone
from scheduler import MessageScheduler
from contacts import add_contact, get_contacts, delete_contact

init_db()

root = tk.Tk()
root.title("Automated WhatsApp Messenger")
root.geometry("1000x800")
root.configure(bg="#111B21")

scheduler = MessageScheduler()

tk.Label(
    root,
    text="Automated WhatsApp Messenger",
    font=("Arial", 25, "bold"),
    bg="#075E54",
    fg="white",
    pady=20
).pack(fill="x")

frame = tk.Frame(root, bg="#111B21")
frame.pack(fill="x", padx=30, pady=10)


def label(text):
    tk.Label(
        frame,
        text=text,
        bg="#111B21",
        fg="white",
        font=("Arial", 12)
    ).pack(anchor="w", pady=5)


label("Phone Numbers (+91XXXXXXXXXX)")

phone = tk.Entry(frame, font=("Arial", 14))
phone.pack(fill="x", ipady=6)

label("Message")

message = tk.Text(frame, height=4, font=("Arial", 13))
message.pack(fill="x")

label("Media Attachment")

media = tk.StringVar()

media_frame = tk.Frame(frame)
media_frame.pack(fill="x")

tk.Entry(
    media_frame,
    textvariable=media
).pack(side="left", fill="x", expand=True)


def browse():
    path = filedialog.askopenfilename(
        filetypes=[("Images", "*.png *.jpg *.jpeg")]
    )
    if path:
        media.set(path)


tk.Button(
    media_frame,
    text="Browse",
    command=browse
).pack(side="right")

label("Schedule Date & Time (YYYY-MM-DD HH:MM)")

schedule_time = tk.Entry(frame, font=("Arial", 13))
schedule_time.pack(fill="x", ipady=6)

schedule_time.insert(
    0,
    datetime.now().strftime("%Y-%m-%d %H:%M")
)

consent = tk.BooleanVar()

tk.Checkbutton(
    frame,
    text="Recipients have agreed to receive messages",
    variable=consent,
    bg="#111B21",
    fg="white",
    selectcolor="#075E54"
).pack(anchor="w", pady=8)


def queue_message(scheduled=False):

    numbers = list(dict.fromkeys(
        p.strip() for p in phone.get().split(",")
        if p.strip()
    ))

    msg = message.get("1.0", "end").strip()
    attachment = media.get()

    if not numbers or not (msg or attachment):
        messagebox.showerror("Error", "Enter required details")
        return

    if not consent.get():
        messagebox.showwarning("Consent", "Confirm recipient consent")
        return

    for number in numbers:
        if not validate_phone(number):
            messagebox.showerror("Error", f"Invalid number: {number}")
            return

    if attachment and not os.path.isfile(attachment):
        messagebox.showerror("Error", "Image not found")
        return

    try:
        if scheduled:
            date = datetime.strptime(
                schedule_time.get(),
                "%Y-%m-%d %H:%M"
            )

            if date <= datetime.now():
                raise ValueError()
        else:
            date = datetime.now()

    except ValueError:
        messagebox.showerror("Error", "Invalid future date or time")
        return

    if not messagebox.askyesno(
        "Confirm",
        f"Queue message for {len(numbers)} recipient(s)?"
    ):
        return

    for number in numbers:
        add_message(
            number,
            msg,
            attachment,
            date.strftime("%Y-%m-%d %H:%M:%S")
        )

    messagebox.showinfo("Success", "Message queued")
    refresh_history()


def contact_window():

    win = tk.Toplevel(root)
    win.title("Contact Manager")
    win.geometry("500x450")

    tk.Label(win, text="Contact Name").pack()
    name_entry = tk.Entry(win)
    name_entry.pack(fill="x", padx=20)

    tk.Label(win, text="Phone Number").pack()
    phone_entry = tk.Entry(win)
    phone_entry.pack(fill="x", padx=20)

    contacts_tree = ttk.Treeview(
        win,
        columns=("ID", "Name", "Phone"),
        show="headings"
    )

    for col in ("ID", "Name", "Phone"):
        contacts_tree.heading(col, text=col)
        contacts_tree.column(col, width=140)

    def load_contacts():
        contacts_tree.delete(*contacts_tree.get_children())

        for row in get_contacts():
            contacts_tree.insert("", "end", values=row)

    def save():
        try:
            add_contact(name_entry.get(), phone_entry.get())
            load_contacts()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def remove():
        selected = contacts_tree.selection()

        if selected and messagebox.askyesno(
            "Confirm", "Delete contact?"
        ):
            contact_id = contacts_tree.item(
                selected[0], "values"
            )[0]

            delete_contact(contact_id)
            load_contacts()

    def use_contact():
        selected = contacts_tree.selection()

        if selected:
            number = contacts_tree.item(
                selected[0], "values"
            )[2]

            phone.delete(0, "end")
            phone.insert(0, number)
            win.destroy()

    tk.Button(win, text="Add Contact", command=save).pack(pady=5)

    contacts_tree.pack(fill="both", expand=True, padx=10)

    tk.Button(win, text="Delete Contact", command=remove).pack(pady=5)
    tk.Button(win, text="Use Contact", command=use_contact).pack(pady=5)

    load_contacts()


buttons = tk.Frame(root, bg="#111B21")
buttons.pack(pady=15)

for title, command in [
    ("Send Now", lambda: queue_message(False)),
    ("Schedule Message", lambda: queue_message(True)),
    ("Contacts", contact_window)
]:
    tk.Button(
        buttons,
        text=title,
        command=command,
        bg="#128C7E",
        fg="white",
        font=("Arial", 12, "bold"),
        width=18
    ).pack(side="left", padx=8, ipady=8)

tk.Label(
    root,
    text="Message History",
    font=("Arial", 18, "bold"),
    bg="#111B21",
    fg="white"
).pack(pady=10)

history_frame = tk.Frame(root)
history_frame.pack(fill="both", expand=True, padx=20, pady=10)

columns = ("ID", "Phone", "Message", "Time", "Status")

tree = ttk.Treeview(
    history_frame,
    columns=columns,
    show="headings"
)

for col, width in zip(columns, [40, 150, 280, 180, 100]):
    tree.heading(col, text=col)
    tree.column(col, width=width)

tree.pack(fill="both", expand=True)


def refresh_history():
    tree.delete(*tree.get_children())

    for row in get_messages():
        tree.insert("", "end", values=row)


def auto_refresh():
    refresh_history()
    root.after(2000, auto_refresh)


def close_app():
    if scheduler.busy.locked():
        messagebox.showwarning("Wait", "Message dispatch in progress")
        return

    scheduler.stop()
    root.destroy()


root.protocol("WM_DELETE_WINDOW", close_app)

scheduler.start()
auto_refresh()

root.mainloop()