# УниДневник

Електронен дневник за университет, по идея на Shkolo. Настолна програма на Python с tkinter.

## Стартиране

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

При първото пускане се създават примерни данни във файла `data.json`.
Ако той се изтрие, програмата започва отначало с тях.

| Роля | Потребител | Парола |
|---|---|---|
| Преподавател | `ivanova` или `petrov` | 1234 |
| Студент | `2601001` до `2601012` | 1234 |

## Какво може

**Преподавател:** въвежда и трие оценки, въвежда отсъствия за няколко студента наведнъж и ги
уважава, пише отзиви, записва и търси студенти, вижда статистика с графики, записва CSV файл.

**Студент:** вижда своите оценки, кредити, отсъствия, отзиви, разписание и сравнение с групата.
Нов студент може сам да се регистрира от екрана за вход. Дисциплини му се добавят от преподавател
(таб „Студенти“, по факултетен номер).

## Правила

- Крайна оценка = 40% текущ контрол + 60% изпит. При слаб изпит крайната оценка е 2.
- При поправка важи последният изпит.
- Закъснение = 0.5 часа, неуважено отсъствие = 1 час, уважено = 0.
- Над 4 часа по дисциплина няма заверка и не може да се въведе изпит.
- Средният успех е претеглен по кредити.

## Файлове

| Файл | Съдържание |
|---|---|
| `main.py` | стартиране, вход и регистрация |
| `classes.py` | класовете: хора, оценки, отсъствия, отзиви, дисциплини |
| `university.py` | всички данни, запис в JSON, справки |
| `binary_tree.py` | двоично дърво и двоично търсене |
| `stats_and_charts.py` | статистика и графики |
| `common_screen.py`, `teacher_screen.py`, `student_screen.py` | прозорците |
| `helpers.py` | грешки, декоратор за лог, дати |
| `demo_data.py` | примерни данни |

## Теми от конспекта

| Тема | Къде е използвана |
|---|---|
| Списъци, речници | `Discipline.grades`, `University.teachers` |
| Кортежи | `GRADE_KINDS`, `DAYS` |
| Множества | `University.schedule_of` |
| `break` | `BinaryTree.insert` |
| `continue` | `Discipline.grades_of`, `University.success_of` |
| `pass` | класовете за грешки в `helpers.py` |
| `yield`, генератори | `Discipline.grades_of`, `BinaryTree._inorder` |
| `try / except / finally / raise` | `University.save`, `University.load`, `parse_date` |
| Итератор | `ScheduleIterator` |
| Декоратори | `log_action`, `show_errors` |
| `lambda`, `map`, `filter` | `Discipline.absence_hours`, `Discipline.absences_of` |
| `reduce` | `University.credits_of` |
| `zip` | `stats_and_charts.student_figure` |
| `enumerate` | `MainFrame.build_schedule` |
| Наследяване, `super()` | `Person` → `Student`, `Teacher`; `Record` → `Grade`, `Absence`, `Feedback` |
| Полиморфизъм | `role()`, `info()`, `to_dict()`, `build()` |
| Композиция и агрегация | `Discipline` (записите са нейни, а хората идват отвън) |
| Капсулация | `Person.__password` |
| Магически методи | `Person.__eq__`, `__lt__`, `__str__`; `Discipline.__len__`, `__contains__` |
| Дескриптори | `GradeValue`, `Text` |
| Двоично дърво | `BinaryTree` - студентите по факултетен номер |
| Двоично търсене | `binary_search` - използва се в `excellent_students` |
| numpy | `average`, `final_grade`, `grade_stats` |
| pandas | `discipline_table`, `kind_averages`, `export_csv` |
| matplotlib, seaborn | `discipline_figure`, `student_figure` |
| tkinter | файловете `*_screen.py` и `main.py` |

## Ограничения

- Данните са в един файл, затова програмата е за един компютър и един потребител в даден момент.
- Паролите са хеширани със SHA-256 без „сол“, което не е достатъчно за истинска система.
- Разписанието и дисциплините се задават в данните, няма екран за редактирането им.
