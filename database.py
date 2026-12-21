import sqlite3
from datetime import datetime

class DatabaseManager:
    def __init__(self, db_name="repair_service.db"):
        self.db_name = db_name
        self.init_database()

    def get_connection(self):
        conn = sqlite3.connect(self.db_name)
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def init_database(self):
        # Создание таблиц в 3-й нормальной форме (3НФ) со ссылочной целостностью
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS roles (
                    role_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    role_name TEXT NOT NULL UNIQUE
                );
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    full_name TEXT NOT NULL,
                    login TEXT NOT NULL UNIQUE,
                    password TEXT NOT NULL,
                    role_id INTEGER NOT NULL,
                    FOREIGN KEY (role_id) REFERENCES roles(role_id) ON DELETE RESTRICT
                );
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS appliance_types (
                    type_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    type_name TEXT NOT NULL UNIQUE
                );
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS statuses (
                    status_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    status_name TEXT NOT NULL UNIQUE
                );
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS requests (
                    request_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    start_date TEXT NOT NULL,
                    end_date TEXT,
                    due_date TEXT NOT NULL,
                    appliance_type_id INTEGER NOT NULL,
                    appliance_model TEXT NOT NULL,
                    problem_description TEXT NOT NULL,
                    client_name TEXT NOT NULL,
                    client_phone TEXT NOT NULL,
                    status_id INTEGER NOT NULL,
                    master_id INTEGER,
                    manager_comment TEXT,
                    FOREIGN KEY (appliance_type_id) REFERENCES appliance_types(type_id) ON DELETE RESTRICT,
                    FOREIGN KEY (status_id) REFERENCES statuses(status_id) ON DELETE RESTRICT,
                    FOREIGN KEY (master_id) REFERENCES users(user_id) ON DELETE SET NULL
                );
            """)

            self._seed_initial_data(cursor)
            conn.commit()

    def _seed_initial_data(self, cursor):
        cursor.execute("SELECT COUNT(*) FROM roles;")
        if cursor.fetchone()[0] > 0:
            return

        roles = [("Оператор",), ("Мастер",), ("Менеджер",)]
        cursor.executemany("INSERT INTO roles (role_name) VALUES (?);", roles)

        users = [
            ("Иванов Иван Иванович", "operator", "1234", 1),
            ("Петров Петр Петрович", "master1", "1234", 2),
            ("Сидоров Алексей Сергеевич", "master2", "1234", 2),
            ("Смирнова Елена Викторовна", "manager", "1234", 3)
        ]
        cursor.executemany(
            "INSERT INTO users (full_name, login, password, role_id) VALUES (?, ?, ?, ?);",
            users
        )

        types = [
            ("Холодильник",),
            ("Стиральная машина",),
            ("Микроволновая печь",),
            ("Посудомоечная машина",),
            ("Пылесос",)
        ]
        cursor.executemany("INSERT INTO appliance_types (type_name) VALUES (?);", types)

        statuses = [
            ("Новая заявка",),
            ("В процессе ремонта",),
            ("Ожидание запчастей",),
            ("Готова к выдаче",)
        ]
        cursor.executemany("INSERT INTO statuses (status_name) VALUES (?);", statuses)

        sample_requests = [
            (
                "2026-12-01",
                "2026-12-04",
                "2026-12-05",
                1,
                "LG GA-B459",
                "Не морозит верхняя камера",
                "Козлов Дмитрий",
                "+79001112233",
                4,
                2,
                ""
            ),
            (
                "2026-12-10",
                None,
                "2026-12-25",
                2,
                "Bosch Serie 4",
                "Не сливает воду при отжиме",
                "Морозова Анна",
                "+79004445566",
                2,
                3,
                ""
            )
        ]
        cursor.executemany("""
            INSERT INTO requests (
                start_date, end_date, due_date, appliance_type_id,
                appliance_model, problem_description, client_name,
                client_phone, status_id, master_id, manager_comment
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
        """, sample_requests)

    def authenticate_user(self, login, password):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT u.user_id, u.full_name, r.role_name
                FROM users u
                JOIN roles r ON u.role_id = r.role_id
                WHERE u.login = ? AND u.password = ?;
            """, (login, password))
            return cursor.fetchone()

    def get_all_requests(self, search_query=""):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            sql = """
                SELECT
                    req.request_id,
                    req.start_date,
                    req.due_date,
                    COALESCE(req.end_date, '—'),
                    t.type_name,
                    req.appliance_model,
                    req.problem_description,
                    req.client_name,
                    req.client_phone,
                    s.status_name,
                    COALESCE(u.full_name, 'Не назначен'),
                    COALESCE(req.manager_comment, '')
                FROM requests req
                JOIN appliance_types t ON req.appliance_type_id = t.type_id
                JOIN statuses s ON req.status_id = s.status_id
                LEFT JOIN users u ON req.master_id = u.user_id
            """
            if search_query:
                sql += """
                    WHERE CAST(req.request_id AS TEXT) LIKE ?
                       OR req.client_name LIKE ?
                       OR req.appliance_model LIKE ?
                       OR s.status_name LIKE ?
                """
                pattern = f"%{search_query}%"
                cursor.execute(sql + " ORDER BY req.request_id DESC;", (pattern, pattern, pattern, pattern))
            else:
                cursor.execute(sql + " ORDER BY req.request_id DESC;")
            return cursor.fetchall()

    def get_request_by_id(self, request_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM requests WHERE request_id = ?;", (request_id,))
            return cursor.fetchone()

    def add_request(self, start_date, due_date, type_id, model, problem, client_name, client_phone, status_id, master_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO requests (
                    start_date, end_date, due_date, appliance_type_id,
                    appliance_model, problem_description, client_name,
                    client_phone, status_id, master_id, manager_comment
                ) VALUES (?, NULL, ?, ?, ?, ?, ?, ?, ?, ?, '');
            """, (start_date, due_date, type_id, model, problem, client_name, client_phone, status_id, master_id))
            conn.commit()
            return cursor.lastrowid

    def update_request(self, request_id, due_date, end_date, type_id, model, problem, client_name, client_phone, status_id, master_id, manager_comment):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE requests
                SET due_date = ?,
                    end_date = ?,
                    appliance_type_id = ?,
                    appliance_model = ?,
                    problem_description = ?,
                    client_name = ?,
                    client_phone = ?,
                    status_id = ?,
                    master_id = ?,
                    manager_comment = ?
                WHERE request_id = ?;
            """, (due_date, end_date, type_id, model, problem, client_name, client_phone, status_id, master_id, manager_comment, request_id))
            conn.commit()

    def delete_request(self, request_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM requests WHERE request_id = ?;", (request_id,))
            conn.commit()

    def get_completed_requests_count(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT COUNT(*)
                FROM requests req
                JOIN statuses s ON req.status_id = s.status_id
                WHERE s.status_name = 'Готова к выдаче';
            """)
            return cursor.fetchone()[0]

    def calculate_average_repair_days(self):
        # Расчёт среднего времени ремонта в днях только по завершённым заявкам с корректными датами
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT req.start_date, req.end_date
                FROM requests req
                JOIN statuses s ON req.status_id = s.status_id
                WHERE s.status_name = 'Готова к выдаче'
                                  AND req.end_date IS NOT NULL
                  AND req.end_date != '';
            """)
            rows = cursor.fetchall()

        if not rows:
            return 0.0

        total_days = 0
        valid_count = 0
        for start_str, end_str in rows:
            start_dt = datetime.strptime(start_str, "%Y-%m-%d")
            end_dt = datetime.strptime(end_str, "%Y-%m-%d")
            delta = (end_dt - start_dt).days
            if delta >= 0:
                total_days += delta
                valid_count += 1

        if valid_count == 0:
            return 0.0

        return round(total_days / valid_count, 2)

    def get_appliance_types(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT type_id, type_name FROM appliance_types ORDER BY type_id;")
            return cursor.fetchall()

    def get_statuses(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT status_id, status_name FROM statuses ORDER BY status_id;")
            return cursor.fetchall()

    def get_masters(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT u.user_id, u.full_name
                FROM users u
                JOIN roles r ON u.role_id = r.role_id
                WHERE r.role_name = 'Мастер'
                ORDER BY u.user_id;
            """)
            return cursor.fetchall()
