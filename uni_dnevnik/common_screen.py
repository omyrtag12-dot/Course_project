import tkinter as tk
from functools import wraps
from tkinter import messagebox, simpledialog, ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from helpers import DnevnikError

BLUE = "#3f7fa8"
WHITE = "#ffffff"
RED_ROW = "#f8d0cb"
GREEN_ROW = "#dcefd9"


def show_errors(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except DnevnikError as error:
            messagebox.showerror("Грешка", str(error))
        except OSError as error:
            messagebox.showerror("Грешка", f"Проблем с файл:\n{error}")
    return wrapper


def number_text(value):
    return "-" if value is None else f"{value:.2f}"


def make_table(parent, columns, height=8, select="browse"):
    frame = ttk.Frame(parent)
    frame.pack(fill="both", expand=True, padx=10, pady=8)
    names = [title for title, _ in columns]
    table = ttk.Treeview(frame, columns=names, show="headings", height=height,
                         selectmode=select)
    for title, width in columns:
        table.heading(title, text=title, anchor="w")
        table.column(title, width=width, anchor="w")
    table.tag_configure("red", background=RED_ROW)
    table.tag_configure("green", background=GREEN_ROW)
    scroll = ttk.Scrollbar(frame, command=table.yview)
    table.configure(yscrollcommand=scroll.set)
    scroll.pack(side="right", fill="y")
    table.pack(side="left", fill="both", expand=True)
    return table


def clear(widget):
    for child in widget.winfo_children():
        child.destroy()


def show_figure(parent, figure):
    canvas = FigureCanvasTkAgg(figure, master=parent)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=5)


class MainFrame(ttk.Frame):
    def __init__(self, app, person):
        super().__init__(app)
        self.uni = app.uni
        self.person = person

        header = tk.Frame(self, bg=BLUE)
        header.pack(fill="x")
        tk.Label(header, text="УниДневник", bg=BLUE, fg=WHITE,
                 font=("Segoe UI", 15, "bold")).pack(side="left", padx=12, pady=8)
        ttk.Button(header, text="Изход", command=app.show_login).pack(
            side="right", padx=10)
        ttk.Button(header, text="Смяна на парола",
                   command=self.change_password).pack(side="right")
        tk.Label(header, text=str(person), bg=BLUE, fg=WHITE).pack(
            side="right", padx=12)

        self.build()

    def build(self):
        raise NotImplementedError

    def add_tab(self, title):
        tab = ttk.Frame(self.tabs)
        self.tabs.add(tab, text=title)
        return tab

    @show_errors
    def change_password(self):
        old = simpledialog.askstring("Парола", "Стара парола:", show="*", parent=self)
        if old is None:
            return
        new = simpledialog.askstring("Парола", "Нова парола:", show="*", parent=self)
        if new is None:
            return
        self.uni.change_password(self.person, old, new)
        messagebox.showinfo("Парола", "Паролата е сменена")

    def build_schedule(self, tab):
        table = make_table(tab, [("Ден", 110), ("Час", 70), ("Дисциплина", 260),
                                 ("Вид", 110), ("Зала", 100)])
        for day, lessons in self.uni.schedule_of(self.person):
            if not lessons:
                table.insert("", "end", values=(day, "", "няма занятия", "", ""))
                continue
            for i, x in enumerate(lessons):
                name = self.uni.disciplines[x["code"]].name
                table.insert("", "end", values=(day if i == 0 else "", x["time"],
                                                name, x["kind"], x["room"]))
