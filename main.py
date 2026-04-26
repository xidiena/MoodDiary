import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime
import random

DATA_FILE = 'data.json'

def load_data():
    """Загружает записи из JSON-файла. Если файла нет – возвращает пустой список."""
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data
    except (json.JSONDecodeError, FileNotFoundError):
        return []

def save_data(data):
    """Сохраняет список записей в JSON-файл."""
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

class MoodDiary:
    def __init__(self, root):
        self.root = root
        self.root.title("Дневник настроения")
        self.root.geometry("500x450")

        self.records = load_data()

        # --- Поля ввода ---
        frame_top = ttk.Frame(root)
        frame_top.pack(pady=10, padx=10, fill='x')

        ttk.Label(frame_top, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=0, sticky='w')
        self.entry_date = ttk.Entry(frame_top, width=15)
        self.entry_date.grid(row=0, column=1, padx=5)

        ttk.Label(frame_top, text="Настроение (1-10):").grid(row=1, column=0, sticky='w', pady=5)
        self.entry_mood = ttk.Entry(frame_top, width=15)
        self.entry_mood.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(frame_top, text="Заметка:").grid(row=2, column=0, sticky='w')
        self.entry_note = ttk.Entry(frame_top, width=40)
        self.entry_note.grid(row=2, column=1, columnspan=2, padx=5)

        # --- Кнопки ---
        btn_frame = ttk.Frame(root)
        btn_frame.pack(pady=5)
        ttk.Button(btn_frame, text="Добавить запись", command=self.add_record).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Показать все", command=self.show_all).pack(side='left', padx=5)

        # --- Фильтр ---
        filter_frame = ttk.Frame(root)
        filter_frame.pack(pady=5, padx=10, fill='x')
        ttk.Label(filter_frame, text="Мин. настроение:").pack(side='left')
        self.filter_mood = ttk.Entry(filter_frame, width=5)
        self.filter_mood.pack(side='left', padx=5)
        ttk.Button(filter_frame, text="Фильтровать", command=self.filter_records).pack(side='left', padx=5)
        ttk.Button(filter_frame, text="Случайная запись", command=self.random_record).pack(side='left', padx=5)

        # --- Таблица (список записей) ---
        tree_frame = ttk.Frame(root)
        tree_frame.pack(pady=10, padx=10, fill='both', expand=True)

        columns = ('date', 'mood', 'note')
        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings')
        self.tree.heading('date', text='Дата')
        self.tree.heading('mood', text='Настроение')
        self.tree.heading('note', text='Заметка')
        self.tree.column('date', width=100)
        self.tree.column('mood', width=100)
        self.tree.column('note', width=250)

        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        self.show_all()  # отображаем все записи при старте

    # --- Валидация ---
    def validate(self, date_str, mood_str, note_str):
        errors = []
        # Проверка даты
        try:
            date = datetime.strptime(date_str, '%Y-%m-%d')
            if date > datetime.now():
                errors.append("Дата не может быть в будущем.")
        except ValueError:
            errors.append("Некорректная дата. Формат: ГГГГ-ММ-ДД")

        # Проверка настроения
        if not mood_str.isdigit():
            errors.append("Настроение должно быть целым числом от 1 до 10.")
        else:
            mood = int(mood_str)
            if mood < 1 or mood > 10:
                errors.append("Настроение должно быть от 1 до 10.")

        # Заметка может быть любой, но можно добавить проверку длины
        if len(note_str.strip()) == 0:
            errors.append("Заметка не может быть пустой.")

        return errors

    def add_record(self):
        date_str = self.entry_date.get().strip()
        mood_str = self.entry_mood.get().strip()
        note_str = self.entry_note.get().strip()

        errors = self.validate(date_str, mood_str, note_str)
        if errors:
            messagebox.showerror("Ошибка", "\n".join(errors))
            return

        # Генерируем id с помощью random (на случай, если потребуется)
        record = {
            'id': random.randint(1000, 9999),
            'date': date_str,
            'mood': int(mood_str),
            'note': note_str
        }
        self.records.append(record)
        save_data(self.records)
        self.show_all()
        self.clear_entries()
        messagebox.showinfo("Успех", "Запись добавлена!")

    def clear_entries(self):
        self.entry_date.delete(0, tk.END)
        self.entry_mood.delete(0, tk.END)
        self.entry_note.delete(0, tk.END)

    def show_all(self):
        self.display_records(self.records)

    def filter_records(self):
        min_mood_str = self.filter_mood.get().strip()
        if not min_mood_str.isdigit():
            messagebox.showerror("Ошибка", "Введите целое число для минимального настроения.")
            return
        min_mood = int(min_mood_str)
        filtered = [r for r in self.records if r['mood'] >= min_mood]
        self.display_records(filtered)

    def random_record(self):
        if not self.records:
            messagebox.showinfo("Случайная запись", "Нет записей для выбора.")
            return
        record = random.choice(self.records)
        messagebox.showinfo("Случайная запись",
                            f"Дата: {record['date']}\nНастроение: {record['mood']}\nЗаметка: {record['note']}")

    def display_records(self, records):
        # Очищаем таблицу
        for row in self.tree.get_children():
            self.tree.delete(row)
        # Заполняем
        for r in records:
            self.tree.insert('', tk.END, values=(r['date'], r['mood'], r['note']))

if __name__ == '__main__':
    root = tk.Tk()
    app = MoodDiary(root)
    root.mainloop()