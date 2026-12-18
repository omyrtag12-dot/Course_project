import tkinter as tk
from tkinter import ttk

import stats_and_charts
from common_screen import (BLUE, WHITE, MainFrame, make_table, number_text,
                        show_figure)
from classes import FEEDBACK_KINDS, GRADE_KINDS, MAX_ABSENCES, UNEXCUSED
from helpers import show_date


class StudentFrame(MainFrame):
    def build(self):
        self.disciplines = self.uni.disciplines_of(self.person)
        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill="both", expand=True)
        self.build_home(self.add_tab("Начало"))
        self.build_grades(self.add_tab("Оценки"))
        self.build_absences(self.add_tab("Отсъствия"))
        self.build_feedback(self.add_tab("Отзиви"))
        self.build_schedule(self.add_tab("Разписание"))
        show_figure(self.add_tab("Графика"),
                    stats_and_charts.student_figure(self.person, self.disciplines))

    def build_home(self, tab):
        hours = sum(d.absence_hours(self.person) for d in self.disciplines)
        cards = (
            ("Среден успех", number_text(self.uni.success_of(self.person))),
            ("Кредити", self.uni.credits_of(self.person)),
            ("Отсъствия (часове)", f"{hours:g}"),
        )
        row = ttk.Frame(tab)
        row.pack(fill="x", padx=5, pady=10)
        for title, value in cards:
            card = tk.Frame(row, bg=BLUE)
            card.pack(side="left", fill="x", expand=True, padx=5)
            tk.Label(card, text=value, bg=BLUE, fg=WHITE,
                     font=("Segoe UI", 20, "bold")).pack(pady=(8, 0))
            tk.Label(card, text=title, bg=BLUE, fg=WHITE).pack(pady=(0, 8))

        ttk.Label(tab, text="Последни оценки", font=("Segoe UI", 11, "bold")).pack(
            anchor="w", padx=10)
        table = make_table(tab, [("Дата", 100), ("Дисциплина", 260), ("Вид", 140),
                                 ("Оценка", 80)], height=8)
        latest = [(g, d) for d in self.disciplines for g in d.grades_of(self.person)]
        latest.sort(key=lambda pair: pair[0].day, reverse=True)
        for g, d in latest[:8]:
            table.insert("", "end", values=(show_date(g.day), d.name, g.kind, g.info()))

    def build_grades(self, tab):
        table = make_table(tab, [
            ("Сем.", 45), ("Дисциплина", 210), ("Кредити", 65), ("Контролни", 120),
            ("Курсова работа", 115), ("Изпит", 90), ("Среден", 70), ("Крайна", 70)])
        for d in self.disciplines:
            cells = []
            for kind in GRADE_KINDS:
                cells.append(", ".join(g.info() for g in
                                       d.grades_of(self.person, kind)))
            table.insert("", "end", values=(
                d.semester, d.name, d.credits, *cells,
                number_text(d.average(self.person)),
                number_text(d.final_grade(self.person))))
        ttk.Label(tab, text="Крайна оценка = 40% текущ контрол + 60% изпит").pack(
            anchor="w", padx=12, pady=(0, 10))

    def build_absences(self, tab):
        table = make_table(tab, [("Дата", 100), ("Дисциплина", 260), ("Вид", 130),
                                 ("Часове", 80)])
        for d in self.disciplines:
            for a in d.absences_of(self.person):
                tag = "red" if a.kind == UNEXCUSED else ""
                table.insert("", "end", tags=(tag,), values=(
                    show_date(a.day), d.name, a.kind, a.hours))
        lost = [d.name for d in self.disciplines if not d.has_approval(self.person)]
        text = f"Допустими са до {MAX_ABSENCES} часа по дисциплина. "
        if lost:
            text += "Без заверка: " + ", ".join(lost)
        else:
            text += "Имате заверка по всички дисциплини."
        ttk.Label(tab, text=text).pack(anchor="w", padx=12, pady=(0, 10))

    def build_feedback(self, tab):
        table = make_table(tab, [("Дата", 90), ("Дисциплина", 190), ("Вид", 90),
                                 ("Отзив", 380)])
        for d in self.disciplines:
            for f in d.feedback_of(self.person):
                tag = "green" if f.kind == FEEDBACK_KINDS[0] else "red"
                table.insert("", "end", tags=(tag,), values=(
                    show_date(f.day), d.name, f.kind, f.info()))
