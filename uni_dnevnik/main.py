import os
import tkinter as tk
from tkinter import messagebox, ttk

from demo_data import create_demo
from common_screen import BLUE, WHITE, clear, show_errors
from student_screen import StudentFrame
from teacher_screen import TeacherFrame
from classes import Teacher
from university import DATA_FILE, University
from helpers import DnevnikError


class App(tk.Tk):
    def __init__(self, uni):
        super().__init__()
        self.uni = uni
        self.title("УниДневник")
        self.geometry("960x600")
        self.minsize(900, 520)
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(".", font=("Segoe UI", 10))
        style.configure("Treeview", rowheight=25)
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        self.show_login()

    def show_login(self):
        clear(self)
        page = tk.Frame(self, bg=BLUE)
        page.pack(fill="both", expand=True)
        box = tk.Frame(page, bg=WHITE, padx=35, pady=25)
        box.place(relx=0.5, rely=0.45, anchor="center")
        tk.Label(box, text="УниДневник", bg=WHITE, fg=BLUE,
                 font=("Segoe UI", 20, "bold")).pack(pady=(0, 15))
        tk.Label(box, text="Фак. номер или потребител", bg=WHITE).pack(anchor="w")
        self.username = ttk.Entry(box, width=30)
        self.username.pack(pady=(2, 10))
        tk.Label(box, text="Парола", bg=WHITE).pack(anchor="w")
        self.password = ttk.Entry(box, width=30, show="*")
        self.password.pack(pady=(2, 15))
        self.password.bind("<Return>", lambda event: self.login())
        ttk.Button(box, text="Вход", command=self.login).pack(fill="x")
        ttk.Button(box, text="Регистрация", command=self.show_register).pack(
            fill="x", pady=(8, 0))
        self.username.focus()

    def show_register(self):
        clear(self)
        page = tk.Frame(self, bg=BLUE)
        page.pack(fill="both", expand=True)
        box = tk.Frame(page, bg=WHITE, padx=35, pady=20)
        box.place(relx=0.5, rely=0.48, anchor="center")
        tk.Label(box, text="Регистрация на студент", bg=WHITE, fg=BLUE,
                 font=("Segoe UI", 16, "bold")).pack(pady=(0, 12))
        self.fields = []
        labels = ("Факултетен номер", "Име и фамилия", "Специалност",
                  "Парола", "Повтори паролата")
        for label in labels:
            tk.Label(box, text=label, bg=WHITE).pack(anchor="w")
            entry = ttk.Entry(box, width=30, show="*" if "арол" in label else "")
            entry.pack(fill="x", pady=(2, 8))
            self.fields.append(entry)
        self.fields[-1].bind("<Return>", lambda event: self.register())
        ttk.Button(box, text="Регистрирай се", command=self.register).pack(
            fill="x", pady=(6, 0))
        ttk.Button(box, text="Назад", command=self.show_login).pack(
            fill="x", pady=(8, 0))
        self.fields[0].focus()

    @show_errors
    def register(self):
        number, name, program, password, repeat = [e.get() for e in self.fields]
        if password != repeat:
            raise DnevnikError("Двете пароли не съвпадат")
        student = self.uni.register(number, name, program, password)
        messagebox.showinfo("Регистрация", f"{student.name} е регистриран.\n"
                            "Вече можете да влезете с факултетния си номер.")
        self.show_login()
        self.username.insert(0, student.number)
        self.password.focus()

    @show_errors
    def login(self):
        person = self.uni.login(self.username.get().strip(), self.password.get())
        clear(self)
        frame_class = TeacherFrame if isinstance(person, Teacher) else StudentFrame
        frame_class(self, person).pack(fill="both", expand=True)


def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    try:
        if os.path.exists(DATA_FILE):
            uni = University.load()
        else:
            uni = create_demo()
            uni.save()
    except DnevnikError as error:
        messagebox.showerror("УниДневник", str(error))
        return
    App(uni).mainloop()


if __name__ == "__main__":
    main()
