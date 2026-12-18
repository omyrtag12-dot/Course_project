import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import stats_and_charts
from common_screen import (MainFrame, clear, make_table, number_text, show_errors,
                        show_figure)
from classes import (ABSENCE_HOURS, EXAM, EXCUSED, FEEDBACK_KINDS, GRADE_KINDS,
                    LATE, UNEXCUSED)
from helpers import DnevnikError, parse_date, show_date, today


class TeacherFrame(MainFrame):
    def build(self):
        self.disciplines = self.uni.disciplines_of(self.person)

        top = ttk.Frame(self)
        top.pack(fill="x", padx=10, pady=8)
        ttk.Label(top, text="Дисциплина:").pack(side="left")
        self.choice = ttk.Combobox(top, state="readonly", width=40,
                                   values=[str(d) for d in self.disciplines])
        self.choice.pack(side="left", padx=8)
        self.choice.bind("<<ComboboxSelected>>", lambda event: self.refresh())
        self.info = ttk.Label(top)
        self.info.pack(side="left", padx=8)

        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill="both", expand=True)
        self.build_grades(self.add_tab("Оценки"))
        self.build_absences(self.add_tab("Отсъствия"))
        self.build_feedback(self.add_tab("Отзиви"))
        self.build_students(self.add_tab("Студенти"))
        self.stats_tab = self.add_tab("Статистика")
        self.build_schedule(self.add_tab("Разписание"))

        if self.disciplines:
            self.choice.current(0)
            self.refresh()

    @property
    def discipline(self):
        return self.disciplines[self.choice.current()]

    def refresh(self):
        d = self.discipline
        self.info.config(text=f"{d.credits} кредита, {len(d)} студенти")
        self.fill_grades()
        self.fill_absences()
        self.fill_feedback()
        self.fill_students(d.students)
        self.fill_stats()

    def selected(self, table):
        if not table.selection():
            raise DnevnikError("Първо изберете студент от таблицата")
        return [self.uni.students.search(number) for number in table.selection()]

    def add_form(self, tab, kinds):
        form = ttk.Frame(tab)
        form.pack(fill="x", padx=10, pady=(0, 10))
        kind = ttk.Combobox(form, values=kinds, state="readonly", width=15)
        kind.current(0)
        kind.pack(side="left")
        ttk.Label(form, text="Дата:").pack(side="left", padx=(10, 3))
        day = ttk.Entry(form, width=11)
        day.insert(0, today())
        day.pack(side="left")
        return form, kind, day

    def build_grades(self, tab):
        self.grades = make_table(tab, [
            ("Фак. номер", 90), ("Име", 190), ("Контролни", 130),
            ("Курсова работа", 120), ("Изпит", 100), ("Среден", 70), ("Крайна", 70)])
        self.grades.bind("<Double-1>", lambda event: self.open_records("Оценки"))

        form, self.grade_kind, self.grade_day = self.add_form(tab, GRADE_KINDS)
        ttk.Label(form, text="Оценка:").pack(side="left", padx=(10, 3))
        self.grade_value = ttk.Spinbox(form, from_=2, to=6, increment=0.25, width=6)
        self.grade_value.pack(side="left")
        ttk.Button(form, text="Запиши", command=self.add_grade).pack(
            side="left", padx=10)
        ttk.Label(form, text="Двоен клик - всички оценки").pack(side="right")

    def fill_grades(self):
        d = self.discipline
        self.grades.delete(*self.grades.get_children())
        for s in d.students:
            cells = []
            for kind in GRADE_KINDS:
                cells.append(", ".join(g.info() for g in d.grades_of(s, kind)))
            final = d.final_grade(s)
            tag = "red" if final is not None and final < 3 else ""
            self.grades.insert("", "end", iid=s.number, tags=(tag,), values=(
                s.number, s.name, *cells,
                number_text(d.average(s)), number_text(final)))

    @show_errors
    def add_grade(self):
        student = self.selected(self.grades)[0]
        kind = self.grade_kind.get()
        if kind == EXAM and not self.discipline.has_approval(student):
            raise DnevnikError(f"{student.name} няма заверка и не може да се "
                               "яви на изпит")
        self.uni.add_grade(self.discipline, student, kind,
                           parse_date(self.grade_day.get()), self.grade_value.get())
        self.grade_value.delete(0, "end")
        self.refresh()

    def build_absences(self, tab):
        self.absences = make_table(tab, [
            ("Фак. номер", 90), ("Име", 200), (LATE, 90), (UNEXCUSED, 90),
            (EXCUSED, 90), ("Общо часове", 100), ("Заверка", 80)], select="extended")
        self.absences.bind("<Double-1>",
                           lambda event: self.open_records("Отсъствия"))

        form, self.absence_kind, self.absence_day = self.add_form(
            tab, (UNEXCUSED, LATE, EXCUSED))
        ttk.Button(form, text="Запиши за избраните",
                   command=self.add_absences).pack(side="left", padx=10)
        ttk.Label(form, text="Ctrl - избор на няколко. Двоен клик - уважаване").pack(
            side="right")

    def fill_absences(self):
        d = self.discipline
        self.absences.delete(*self.absences.get_children())
        for s in d.students:
            counts = dict.fromkeys(ABSENCE_HOURS, 0)
            for absence in d.absences_of(s):
                counts[absence.kind] += 1
            approved = d.has_approval(s)
            self.absences.insert(
                "", "end", iid=s.number, tags=("" if approved else "red",),
                values=(s.number, s.name, counts[LATE], counts[UNEXCUSED],
                        counts[EXCUSED], f"{d.absence_hours(s):g}",
                        "да" if approved else "не"))

    @show_errors
    def add_absences(self):
        self.uni.add_absences(self.discipline, self.selected(self.absences),
                              self.absence_kind.get(),
                              parse_date(self.absence_day.get()))
        self.refresh()

    def build_feedback(self, tab):
        self.feedback = make_table(tab, [("Дата", 90), ("Студент", 190),
                                         ("Вид", 90), ("Отзив", 400)])
        form, self.feedback_kind, self.feedback_day = self.add_form(
            tab, FEEDBACK_KINDS)
        self.feedback_student = ttk.Combobox(form, state="readonly", width=22)
        self.feedback_student.pack(side="left", padx=10)
        ttk.Button(form, text="Изтрий избрания",
                   command=self.delete_feedback).pack(side="right")
        ttk.Button(form, text="Запиши", command=self.add_feedback).pack(
            side="right", padx=6)
        self.feedback_text = ttk.Entry(form)
        self.feedback_text.pack(side="left", fill="x", expand=True)

    def fill_feedback(self):
        d = self.discipline
        self.feedback_student.set("")
        self.feedback_student["values"] = [s.name for s in d.students]
        self.feedback.delete(*self.feedback.get_children())
        for i, f in enumerate(d.feedback):
            tag = "green" if f.kind == FEEDBACK_KINDS[0] else "red"
            name = self.uni.students.search(f.number).name
            self.feedback.insert("", "end", iid=str(i), tags=(tag,),
                                 values=(show_date(f.day), name, f.kind, f.info()))

    @show_errors
    def add_feedback(self):
        index = self.feedback_student.current()
        if index == -1:
            raise DnevnikError("Изберете студент")
        self.uni.add_feedback(self.discipline, self.discipline.students[index],
                              self.feedback_kind.get(),
                              parse_date(self.feedback_day.get()),
                              self.feedback_text.get())
        self.feedback_text.delete(0, "end")
        self.refresh()

    @show_errors
    def delete_feedback(self):
        if not self.feedback.selection():
            raise DnevnikError("Изберете отзив от таблицата")
        records = self.discipline.feedback
        record = records[int(self.feedback.selection()[0])]
        if messagebox.askyesno("Изтриване", "Да се изтрие ли отзивът?"):
            self.uni.delete_record(records, record)
            self.refresh()

    def build_students(self, tab):
        bar = ttk.Frame(tab)
        bar.pack(fill="x", padx=10, pady=(8, 0))
        ttk.Label(bar, text="Име или фак. номер:").pack(side="left")
        self.search_text = ttk.Entry(bar, width=22)
        self.search_text.pack(side="left", padx=6)
        self.search_text.bind("<Return>", lambda event: self.search())
        ttk.Button(bar, text="Търси", command=self.search).pack(side="left")
        ttk.Button(bar, text="Отличници (от 5.50)",
                   command=self.show_excellent).pack(side="left", padx=6)
        ttk.Button(bar, text="Всички", command=lambda: self.fill_students(
            self.discipline.students)).pack(side="left")

        self.students = make_table(tab, [
            ("Фак. номер", 90), ("Име", 220), ("Специалност", 180),
            ("Кредити", 80), ("Среден успех", 100)])

        form = ttk.Frame(tab)
        form.pack(fill="x", padx=10, pady=(0, 10))
        self.new_student = []
        for label, width in (("Фак. номер:", 12), ("Име:", 24), ("Специалност:", 18)):
            ttk.Label(form, text=label).pack(side="left", padx=(0, 3))
            entry = ttk.Entry(form, width=width)
            entry.pack(side="left", padx=(0, 10))
            self.new_student.append(entry)
        ttk.Button(form, text="Запиши студент", command=self.enroll).pack(side="left")

    def fill_students(self, students):
        self.students.delete(*self.students.get_children())
        for s in students:
            self.students.insert("", "end", values=(
                s.number, s.name, s.program, self.uni.credits_of(s),
                number_text(self.uni.success_of(s))))

    def show_excellent(self):
        self.fill_students(self.uni.excellent_students(self.discipline.students))

    def search(self):
        text = self.search_text.get().strip()
        if text.isdigit():
            student = self.uni.students.search(text)
            found = [student] if student and student in self.discipline else []
        else:
            found = [s for s in self.discipline.students
                     if text.lower() in s.name.lower()]
        self.fill_students(found)

    @show_errors
    def enroll(self):
        number, name, program = [entry.get() for entry in self.new_student]
        student = self.uni.enroll(self.discipline, number, name, program)
        for entry in self.new_student:
            entry.delete(0, "end")
        self.refresh()
        messagebox.showinfo("Студенти", f"{student.name} е записан.\nПри нов студент "
                            "началната парола е факултетният номер.")

    def fill_stats(self):
        clear(self.stats_tab)
        stats = stats_and_charts.grade_stats(self.discipline)
        if not stats:
            ttk.Label(self.stats_tab, text="Още няма оценки").pack(pady=30)
            return
        line = "    ".join(f"{key}: {value}" for key, value in stats.items())
        kinds = "    ".join(f"{kind}: {value:.2f}" for kind, value
                            in stats_and_charts.kind_averages(self.discipline).items())
        ttk.Label(self.stats_tab, text=line, font=("Segoe UI", 10, "bold")).pack(
            anchor="w", padx=12, pady=(10, 2))
        ttk.Label(self.stats_tab, text="Среден по вид:    " + kinds).pack(
            anchor="w", padx=12)
        ttk.Button(self.stats_tab, text="Запази като CSV", command=self.export).pack(
            side="bottom", anchor="w", padx=12, pady=8)
        show_figure(self.stats_tab, stats_and_charts.discipline_figure(self.discipline))

    @show_errors
    def export(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".csv", filetypes=[("CSV файл", "*.csv")],
            initialfile=f"{self.discipline.code}.csv")
        if path:
            stats_and_charts.export_csv(self.discipline, path)
            messagebox.showinfo("CSV", "Файлът е записан")

    def open_records(self, title):
        table = self.grades if title == "Оценки" else self.absences
        if table.selection():
            student = self.uni.students.search(table.selection()[0])
            RecordsWindow(self, title, student)


class RecordsWindow(tk.Toplevel):
    def __init__(self, parent, title, student):
        super().__init__(parent)
        self.parent = parent
        self.uni = parent.uni
        self.discipline = parent.discipline
        self.student = student
        self.is_grades = title == "Оценки"
        self.title(f"{title} - {student.name}")
        self.geometry("460x330")
        self.grab_set()

        self.table = make_table(self, [("Дата", 100), ("Вид", 140),
                                       ("Стойност", 120)], height=8)
        buttons = ttk.Frame(self)
        buttons.pack(pady=(0, 10))
        if not self.is_grades:
            ttk.Button(buttons, text="Уважи", command=self.excuse).pack(side="left")
        ttk.Button(buttons, text="Изтрий", command=self.delete).pack(
            side="left", padx=8)
        ttk.Button(buttons, text="Затвори", command=self.destroy).pack(side="left")
        self.fill()

    def fill(self):
        if self.is_grades:
            self.records = list(self.discipline.grades_of(self.student))
        else:
            self.records = self.discipline.absences_of(self.student)
        self.table.delete(*self.table.get_children())
        for i, record in enumerate(self.records):
            self.table.insert("", "end", iid=str(i), values=(
                show_date(record.day), record.kind, record.info()))

    def selected(self):
        if not self.table.selection():
            raise DnevnikError("Изберете ред от таблицата")
        return self.records[int(self.table.selection()[0])]

    @show_errors
    def excuse(self):
        self.uni.excuse_absence(self.selected())
        self.fill()
        self.parent.refresh()

    @show_errors
    def delete(self):
        record = self.selected()
        if not messagebox.askyesno("Изтриване", "Да се изтрие ли записът?",
                                   parent=self):
            return
        records = self.discipline.grades if self.is_grades \
            else self.discipline.absences
        self.uni.delete_record(records, record)
        self.fill()
        self.parent.refresh()
