import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Expense Tracker - Трекер расходов")
        self.root.geometry("900x600")
        self.root.resizable(True, True)

        # Файл для хранения данных
        self.data_file = "expenses.json"
        self.expenses = []

        # Загрузка существующих данных
        self.load_data()

        # Создание интерфейса
        self.create_widgets()

        # Обновление таблицы
        self.refresh_table()

    def create_widgets(self):
        # ========== Рамка для ввода данных ==========
        input_frame = ttk.LabelFrame(self.root, text="Добавление расхода", padding=10)
        input_frame.pack(fill="x", padx=10, pady=5)

        # Сумма
        ttk.Label(input_frame, text="Сумма (руб.):").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.amount_entry = ttk.Entry(input_frame, width=20)
        self.amount_entry.grid(row=0, column=1, padx=5, pady=5)

        # Категория
        ttk.Label(input_frame, text="Категория:").grid(row=0, column=2, sticky="w", padx=5, pady=5)
        self.category_var = tk.StringVar()
        self.category_combo = ttk.Combobox(input_frame, textvariable=self.category_var, width=15)
        self.category_combo['values'] = ('Еда', 'Транспорт', 'Развлечения', 'Коммунальные услуги', 'Здоровье', 'Одежда', 'Другое')
        self.category_combo.grid(row=0, column=3, padx=5, pady=5)
        self.category_combo.current(0)

        # Дата
        ttk.Label(input_frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=4, sticky="w", padx=5, pady=5)
        self.date_entry = ttk.Entry(input_frame, width=15)
        self.date_entry.grid(row=0, column=5, padx=5, pady=5)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))

        # Кнопка добавления
        self.add_btn = ttk.Button(input_frame, text="➕ Добавить расход", command=self.add_expense)
        self.add_btn.grid(row=0, column=6, padx=10, pady=5)

        # ========== Рамка для фильтрации ==========
        filter_frame = ttk.LabelFrame(self.root, text="Фильтрация", padding=10)
        filter_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(filter_frame, text="Категория:").grid(row=0, column=0, padx=5, pady=5)
        self.filter_category_var = tk.StringVar(value="Все")
        self.filter_category_combo = ttk.Combobox(filter_frame, textvariable=self.filter_category_var, width=15)
        self.filter_category_combo['values'] = ('Все', 'Еда', 'Транспорт', 'Развлечения', 'Коммунальные услуги', 'Здоровье', 'Одежда', 'Другое')
        self.filter_category_combo.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(filter_frame, text="Дата от:").grid(row=0, column=2, padx=5, pady=5)
        self.date_from_entry = ttk.Entry(filter_frame, width=12)
        self.date_from_entry.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(filter_frame, text="Дата до:").grid(row=0, column=4, padx=5, pady=5)
        self.date_to_entry = ttk.Entry(filter_frame, width=12)
        self.date_to_entry.grid(row=0, column=5, padx=5, pady=5)

        self.filter_btn = ttk.Button(filter_frame, text="🔍 Применить фильтр", command=self.apply_filter)
        self.filter_btn.grid(row=0, column=6, padx=10, pady=5)

        self.reset_filter_btn = ttk.Button(filter_frame, text="🔄 Сбросить", command=self.reset_filter)
        self.reset_filter_btn.grid(row=0, column=7, padx=5, pady=5)

        # ========== Рамка для суммы за период ==========
        sum_frame = ttk.LabelFrame(self.root, text="Сумма расходов за период", padding=10)
        sum_frame.pack(fill="x", padx=10, pady=5)

        self.sum_label = ttk.Label(sum_frame, text="Общая сумма: 0.00 руб.", font=("Arial", 12, "bold"))
        self.sum_label.pack()

        # ========== Таблица с расходами ==========
        table_frame = ttk.Frame(self.root)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)

        # Создание таблицы (Treeview)
        columns = ("id", "date", "category", "amount")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)

        self.tree.heading("id", text="ID")
        self.tree.heading("date", text="Дата")
        self.tree.heading("category", text="Категория")
        self.tree.heading("amount", text="Сумма (руб.)")

        self.tree.column("id", width=50, anchor="center")
        self.tree.column("date", width=120, anchor="center")
        self.tree.column("category", width=150, anchor="center")
        self.tree.column("amount", width=120, anchor="center")

        # Скроллбар
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Кнопка удаления выделенной записи
        self.delete_btn = ttk.Button(self.root, text="🗑 Удалить выбранную запись", command=self.delete_selected)
        self.delete_btn.pack(pady=5)

        # Метка с информацией о количестве записей
        self.status_label = ttk.Label(self.root, text="", font=("Arial", 9))
        self.status_label.pack(pady=5)

    def add_expense(self):
        """Добавление нового расхода"""
        try:
            # Проверка суммы
            amount_str = self.amount_entry.get().strip()
            if not amount_str:
                messagebox.showerror("Ошибка", "Введите сумму!")
                return

            amount = float(amount_str)
            if amount <= 0:
                messagebox.showerror("Ошибка", "Сумма должна быть положительным числом!")
                return

            # Получение категории
            category = self.category_var.get().strip()
            if not category:
                messagebox.showerror("Ошибка", "Выберите категорию!")
                return

            # Проверка даты
            date_str = self.date_entry.get().strip()
            if not date_str:
                date_str = datetime.now().strftime("%Y-%m-%d")

            try:
                datetime.strptime(date_str, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("Ошибка", "Неверный формат даты! Используйте ГГГГ-ММ-ДД")
                return

            # Создание ID (автоинкремент)
            new_id = max([e["id"] for e in self.expenses], default=0) + 1

            # Добавление записи
            new_expense = {
                "id": new_id,
                "amount": amount,
                "category": category,
                "date": date_str
            }
            self.expenses.append(new_expense)

            # Сохранение и обновление
            self.save_data()
            self.refresh_table()

            # Очистка поля суммы
            self.amount_entry.delete(0, tk.END)

            messagebox.showinfo("Успех", "Расход успешно добавлен!")

        except ValueError:
            messagebox.showerror("Ошибка", "Сумма должна быть числом!")

    def delete_selected(self):
        """Удаление выбранной записи"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите запись для удаления!")
            return

        item = self.tree.item(selected[0])
        expense_id = int(item['values'][0])

        # Подтверждение удаления
        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить эту запись?"):
            self.expenses = [e for e in self.expenses if e["id"] != expense_id]
            self.save_data()
            self.refresh_table()
            messagebox.showinfo("Успех", "Запись удалена!")

    def apply_filter(self):
        """Применение фильтров"""
        self.refresh_table()

    def reset_filter(self):
        """Сброс фильтров"""
        self.filter_category_var.set("Все")
        self.date_from_entry.delete(0, tk.END)
        self.date_to_entry.delete(0, tk.END)
        self.refresh_table()

    def get_filtered_expenses(self):
        """Возвращает отфильтрованный список расходов"""
        filtered = self.expenses.copy()

        # Фильтр по категории
        category_filter = self.filter_category_var.get()
        if category_filter != "Все":
            filtered = [e for e in filtered if e["category"] == category_filter]

        # Фильтр по дате "от"
        date_from = self.date_from_entry.get().strip()
        if date_from:
            try:
                datetime.strptime(date_from, "%Y-%m-%d")
                filtered = [e for e in filtered if e["date"] >= date_from]
            except ValueError:
                pass

        # Фильтр по дате "до"
        date_to = self.date_to_entry.get().strip()
        if date_to:
            try:
                datetime.strptime(date_to, "%Y-%m-%d")
                filtered = [e for e in filtered if e["date"] <= date_to]
            except ValueError:
                pass

        return filtered

    def calculate_total(self):
        """Подсчёт суммы за отфильтрованный период"""
        filtered = self.get_filtered_expenses()
        total = sum(e["amount"] for e in filtered)
        self.sum_label.config(text=f"Общая сумма: {total:.2f} руб.")

        # Обновление статуса
        self.status_label.config(text=f"Всего записей: {len(filtered)}")

    def refresh_table(self):
        """Обновление таблицы"""
        # Очистка таблицы
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Получение отфильтрованных данных
        filtered = self.get_filtered_expenses()

        # Заполнение таблицы
        for expense in sorted(filtered, key=lambda x: x["date"], reverse=True):
            self.tree.insert("", tk.END, values=(
                expense["id"],
                expense["date"],
                expense["category"],
                f"{expense['amount']:.2f}"
            ))

        # Подсчёт суммы
        self.calculate_total()

    def load_data(self):
        """Загрузка данных из JSON файла"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    self.expenses = json.load(f)
            except (json.JSONDecodeError, IOError):
                self.expenses = []
        else:
            self.expenses = []

    def save_data(self):
        """Сохранение данных в JSON файл"""
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(self.expenses, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseTracker(root)
    root.mainloop()