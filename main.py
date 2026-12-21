import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from database import DatabaseManager

STYLE_BG = "#F4F6F9"
STYLE_PRIMARY = "#1E40AF"
STYLE_TEXT = "#1F2937"
FONT_HEADER = ("Segoe UI", 14, "bold")
FONT_REGULAR = ("Segoe UI", 10)
FONT_BOLD = ("Segoe UI", 10, "bold")

class RepairApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.db = DatabaseManager()
        self.current_user = None
        self.configure(bg=STYLE_BG)
        self.geometry("1120x620")
        self.minsize(980, 540)
        self.configure_styles()
        self.show_login_frame()

    def configure_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame", background=STYLE_BG)
        style.configure("TLabel", background=STYLE_BG, foreground=STYLE_TEXT, font=FONT_REGULAR)
        style.configure("Header.TLabel", background=STYLE_BG, foreground=STYLE_PRIMARY, font=FONT_HEADER)
        style.configure("TButton", font=FONT_BOLD, padding=6)
        style.configure("Treeview", font=FONT_REGULAR, rowheight=26)
        style.configure("Treeview.Heading", font=FONT_BOLD)

    def clear_window(self):
        for widget in self.winfo_children():
            widget.destroy()

    def show_login_frame(self):
        self.clear_window()
        self.title("Авторизация — Учёт заявок на ремонт бытовой техники")

        container = ttk.Frame(self)
        container.place(relx=0.5, rely=0.5, anchor="center")

        ttk.Label(container, text="Вход в систему учёта заявок", style="Header.TLabel").grid(
            row=0, column=0, columnspan=2, pady=(0, 15)
        )

        ttk.Label(container, text="Логин:").grid(row=1, column=0, sticky="w", pady=5)
        login_entry = ttk.Entry(container, width=30, font=FONT_REGULAR)
        login_entry.grid(row=1, column=1, pady=5, padx=(10, 0))

        ttk.Label(container, text="Пароль:").grid(row=2, column=0, sticky="w", pady=5)
        password_entry = ttk.Entry(container, width=30, show="*", font=FONT_REGULAR)
        password_entry.grid(row=2, column=1, pady=5, padx=(10, 0))

        hint_text = "Тестовые аккаунты (пароль 1234): operator, master1, manager"
        ttk.Label(container, text=hint_text, font=("Segoe UI", 9, "italic")).grid(
            row=3, column=0, columnspan=2, pady=(8, 12)
        )

        def handle_login():
            login = login_entry.get().strip()
            password = password_entry.get().strip()

            if not login or not password:
                messagebox.showwarning(
                    "Предупреждение при входе",
                    "Поля «Логин» и «Пароль» не могут быть пустыми.\n"
                    "Введите учётные данные и повторите попытку."
                )
                return

            user = self.db.authenticate_user(login, password)
            if not user:
                messagebox.showerror(
                    "Ошибка авторизации",
                    "Неверный логин или пароль.\n"
                    "Проверьте раскладку клавиатуры и правильность ввода данных."
                )
                return

            self.current_user = {
                "user_id": user[0],
                "full_name": user[1],
                "role_name": user[2]
            }
            self.show_main_frame()

        ttk.Button(container, text="Войти", command=handle_login).grid(
            row=4, column=0, columnspan=2, pady=5, sticky="ew"
        )

    def show_main_frame(self):
        self.clear_window()
        role = self.current_user["role_name"]
        full_name = self.current_user["full_name"]
        self.title(f"Список заявок на ремонт — {full_name} ({role})")

        top_bar = ttk.Frame(self)
        top_bar.pack(fill="x", padx=15, pady=10)

        ttk.Label(top_bar, text="Заявки на ремонт бытовой техники", style="Header.TLabel").pack(side="left")

        ttk.Button(top_bar, text="Назад (Выход)", command=self.show_login_frame).pack(side="right", padx=(5, 0))
        ttk.Button(top_bar, text="Статистика и отчёты", command=self.show_stats_frame).pack(side="right", padx=5)

        search_bar = ttk.Frame(self)
        search_bar.pack(fill="x", padx=15, pady=(0, 10))

        ttk.Label(search_bar, text="Поиск (№, клиент, модель, статус):").pack(side="left")
        search_entry = ttk.Entry(search_bar, width=35, font=FONT_REGULAR)
        search_entry.pack(side="left", padx=8)

        columns = (
            "id", "start", "due", "end", "type",
            "model", "problem", "client", "phone", "status", "master", "comment"
        )
        tree = ttk.Treeview(self, columns=columns, show="headings")

        headers = {
            "id": ("№", 45),
            "start": ("Создана", 85),
            "due": ("Срок до", 85),
            "end": ("Завершена", 85),
            "type": ("Вид техники", 120),
            "model": ("Модель", 110),
            "problem": ("Неисправность", 150),
            "client": ("Клиент", 120),
            "phone": ("Телефон", 100),
            "status": ("Статус", 120),
            "master": ("Мастер", 130),
            "comment": ("Комментарий менеджера", 140)
        }

        for col, (text, width) in headers.items():
            tree.heading(col, text=text)
            tree.column(col, width=width, anchor="w")

        tree.pack(fill="both", expand=True, padx=15, pady=(0, 10))

        def load_table(query=""):
            for item in tree.get_children():
                tree.delete(item)
            rows = self.db.get_all_requests(query)
            if query and not rows:
                messagebox.showinfo(
                    "Результаты поиска",
                    f"По запросу «{query}» заявки не найдены.\n"
                    "Попробуйте изменить критерий поиска или сбросьте фильтр."
                )
            for row in rows:
                tree.insert("", "end", values=row)

        def on_search():
            load_table(search_entry.get().strip())

        def on_reset():
            search_entry.delete(0, "end")
            load_table()

        ttk.Button(search_bar, text="Найти", command=on_search).pack(side="left", padx=4)
        ttk.Button(search_bar, text="Сбросить", command=on_reset).pack(side="left", padx=4)

        action_bar = ttk.Frame(self)
        action_bar.pack(fill="x", padx=15, pady=(0, 15))

        def on_add():
            if role == "Мастер":
                messagebox.showwarning(
                    "Ограничение прав доступа",
                    "Роль «Мастер» не позволяет регистрировать новые заявки.\n"
                    "Обратитесь к оператору для создания заявки."
                )
                return
            self.show_request_form_frame()

        def on_edit():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning(
                    "Заявка не выбрана",
                    "Выберите заявку в таблице для редактирования.\n"
                    "Нажмите левой кнопкой мыши на нужную строку."
                )
                return
            request_id = tree.item(selected[0])["values"][0]
            self.show_request_form_frame(request_id=request_id)

        def on_delete():
            if role != "Оператор":
                messagebox.showwarning(
                    "Ограничение прав доступа",
                    "Удаление заявок доступно только пользователю с ролью «Оператор»."
                )
                return

            selected = tree.selection()
            if not selected:
                messagebox.showwarning(
                    "Заявка не выбрана",
                    "Выберите заявку в таблице перед удалением."
                )
                return

            request_id = tree.item(selected[0])["values"][0]
            confirm = messagebox.askyesno(
                "Подтверждение удаления",
                f"Вы действительно хотите безвозвратно удалить заявку № {request_id}?\n"
                "Это действие нельзя отменить."
            )
            if confirm:
                self.db.delete_request(request_id)
                load_table()
                messagebox.showinfo("Информация", f"Заявка № {request_id} успешно удалена.")

        ttk.Button(action_bar, text="Добавить заявку", command=on_add).pack(side="left", padx=(0, 8))
        ttk.Button(action_bar, text="Редактировать заявку", command=on_edit).pack(side="left", padx=8)
        ttk.Button(action_bar, text="Удалить заявку", command=on_delete).pack(side="left", padx=8)

        load_table()

    def show_request_form_frame(self, request_id=None):
        self.clear_window()
        role = self.current_user["role_name"]
        mode_title = "Редактирование заявки" if request_id else "Новая заявка на ремонт"
        self.title(f"{mode_title} — Учёт заявок на ремонт бытовой техники")

        header_bar = ttk.Frame(self)
        header_bar.pack(fill="x", padx=20, pady=12)

        ttk.Label(header_bar, text=mode_title, style="Header.TLabel").pack(side="left")
        ttk.Button(header_bar, text="Назад к списку", command=self.show_main_frame).pack(side="right")

        form = ttk.Frame(self)
        form.pack(fill="both", expand=True, padx=20, pady=5)

        types = self.db.get_appliance_types()
        statuses = self.db.get_statuses()
        masters = self.db.get_masters()

        type_map = {name: tid for tid, name in types}
        status_map = {name: sid for sid, name in statuses}
        master_map = {"Не назначен": None}
        for mid, mname in masters:
            master_map[mname] = mid

        ttk.Label(form, text="Вид бытовой техники:*").grid(row=0, column=0, sticky="w", pady=6)
        type_combo = ttk.Combobox(form, values=list(type_map.keys()), state="readonly", width=37)
        type_combo.grid(row=0, column=1, sticky="w", pady=6, padx=10)

        ttk.Label(form, text="Модель техники:*").grid(row=1, column=0, sticky="w", pady=6)
        model_entry = ttk.Entry(form, width=40)
        model_entry.grid(row=1, column=1, sticky="w", pady=6, padx=10)

        ttk.Label(form, text="Описание неисправности:*").grid(row=2, column=0, sticky="w", pady=6)
        problem_entry = ttk.Entry(form, width=40)
        problem_entry.grid(row=2, column=1, sticky="w", pady=6, padx=10)

        ttk.Label(form, text="ФИО клиента:*").grid(row=3, column=0, sticky="w", pady=6)
        client_entry = ttk.Entry(form, width=40)
        client_entry.grid(row=3, column=1, sticky="w", pady=6, padx=10)

        ttk.Label(form, text="Телефон клиента (+7...):*").grid(row=4, column=0, sticky="w", pady=6)
        phone_entry = ttk.Entry(form, width=40)
        phone_entry.grid(row=4, column=1, sticky="w", pady=6, padx=10)

        ttk.Label(form, text="Плановый срок (ГГГГ-ММ-ДД):*").grid(row=5, column=0, sticky="w", pady=6)
        due_entry = ttk.Entry(form, width=40)
        due_entry.grid(row=5, column=1, sticky="w", pady=6, padx=10)

        ttk.Label(form, text="Дата завершения (ГГГГ-ММ-ДД):").grid(row=6, column=0, sticky="w", pady=6)
        end_entry = ttk.Entry(form, width=40)
        end_entry.grid(row=6, column=1, sticky="w", pady=6, padx=10)

        ttk.Label(form, text="Статус заявки:*").grid(row=7, column=0, sticky="w", pady=6)
        status_combo = ttk.Combobox(form, values=list(status_map.keys()), state="readonly", width=37)
        status_combo.grid(row=7, column=1, sticky="w", pady=6, padx=10)

        ttk.Label(form, text="Ответственный мастер:").grid(row=8, column=0, sticky="w", pady=6)
        master_combo = ttk.Combobox(form, values=list(master_map.keys()), state="readonly", width=37)
        master_combo.grid(row=8, column=1, sticky="w", pady=6, padx=10)

        ttk.Label(form, text="Комментарий менеджера (продление/согласование):").grid(
            row=9, column=0, sticky="w", pady=6
        )
        comment_entry = ttk.Entry(form, width=40)
        comment_entry.grid(row=9, column=1, sticky="w", pady=6, padx=10)

        if request_id:
            data = self.db.get_request_by_id(request_id)
            for name, tid in type_map.items():
                if tid == data[4]:
                    type_combo.set(name)
            model_entry.insert(0, data[5])
            problem_entry.insert(0, data[6])
            client_entry.insert(0, data[7])
            phone_entry.insert(0, data[8])
            due_entry.insert(0, data[3])
            if data[2]:
                end_entry.insert(0, data[2])
            for name, sid in status_map.items():
                if sid == data[9]:
                    status_combo.set(name)
            selected_master = "Не назначен"
            for name, mid in master_map.items():
                if mid == data[10]:
                    selected_master = name
            master_combo.set(selected_master)
            if data[11]:
                comment_entry.insert(0, data[11])
        else:
            type_combo.current(0)
            status_combo.current(0)
            master_combo.set("Не назначен")
            due_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))

        if role == "Мастер":
            type_combo.configure(state="disabled")
            model_entry.configure(state="disabled")
            client_entry.configure(state="disabled")
            phone_entry.configure(state="disabled")
            due_entry.configure(state="disabled")
            master_combo.configure(state="disabled")
            comment_entry.configure(state="disabled")
        elif role != "Менеджер":
            comment_entry.configure(state="disabled")

        def validate_date(date_text):
            try:
                datetime.strptime(date_text, "%Y-%m-%d")
                return True
            except ValueError:
                return False

        def handle_save():
            model = model_entry.get().strip()
            problem = problem_entry.get().strip()
            client = client_entry.get().strip()
            phone = phone_entry.get().strip()
            due_date = due_entry.get().strip()
            end_date = end_entry.get().strip()
            status_name = status_combo.get()
            type_name = type_combo.get()
            master_name = master_combo.get()
            comment = comment_entry.get().strip()

            if not model or not problem or not client or not phone or not due_date:
                messagebox.showerror(
                    "Ошибка валидации данных",
                    "Не заполнены обязательные поля (отмечены символом *).\n"
                    "Заполните все обязательные поля и нажмите «Сохранить»."
                )
                return

            if not validate_date(due_date):
                messagebox.showerror(
                    "Некорректный формат даты",
                    "Плановый срок должен быть указан в формате ГГГГ-ММ-ДД (например, 2026-12-25).\n"
                    "Исправьте дату и повторите сохранение."
                )
                return

            if end_date and not validate_date(end_date):
                messagebox.showerror(
                    "Некорректный формат даты",
                    "Дата завершения должна быть указана в формате ГГГГ-ММ-ДД.\n"
                    "Оставьте поле пустым, если ремонт ещё не завершён."
                )
                return

            if status_name == "Готова к выдаче" and not end_date:
                end_date = datetime.now().strftime("%Y-%m-%d")

            try:
                if request_id:
                    self.db.update_request(
                        request_id,
                        due_date,
                        end_date if end_date else None,
                        type_map[type_name],
                        model,
                        problem,
                        client,
                        phone,
                        status_map[status_name],
                        master_map[master_name],
                        comment
                    )
                    messagebox.showinfo("Успешно", f"Изменения по заявке № {request_id} сохранены.")
                else:
                    today = datetime.now().strftime("%Y-%m-%d")
                    new_id = self.db.add_request(
                        today,
                        due_date,
                        type_map[type_name],
                        model,
                        problem,
                        client,
                        phone,
                        status_map[status_name],
                        master_map[master_name]
                    )
                    messagebox.showinfo("Успешно", f"Создана новая заявка № {new_id}.")
                self.show_main_frame()
            except Exception as exc:
                messagebox.showerror(
                    "Ошибка сохранения в БД",
                    f"Не удалось сохранить данные: {exc}\n"
                    "Проверьте корректность введённых значений."
                )

        ttk.Button(form, text="Сохранить", command=handle_save).grid(
            row=10, column=1, sticky="w", pady=15, padx=10
        )

    def show_stats_frame(self):
        self.clear_window()
        self.title("Статистика работы отдела — Учёт заявок на ремонт бытовой техники")

        header_bar = ttk.Frame(self)
        header_bar.pack(fill="x", padx=20, pady=12)

        ttk.Label(header_bar, text="Статистика выполненных заявок", style="Header.TLabel").pack(side="left")
        ttk.Button(header_bar, text="Назад к списку", command=self.show_main_frame).pack(side="right")

        completed_count = self.db.get_completed_requests_count()
        avg_days = self.db.calculate_average_repair_days()

        card = ttk.Frame(self)
        card.pack(padx=20, pady=30, anchor="w")

        ttk.Label(
            card,
            text=f"Количество выполненных заявок (статус «Готова к выдаче»): {completed_count}",
            font=FONT_BOLD
        ).pack(anchor="w", pady=8)

        ttk.Label(
            card,
            text=f"Среднее время выполнения ремонта: {avg_days} дн.",
            font=FONT_BOLD
        ).pack(anchor="w", pady=8)

if __name__ == "__main__":
    app = RepairApp()
    app.mainloop()