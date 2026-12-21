# ER-диаграмма базы данных (3-я нормальная форма)

```mermaid
erDiagram
    ROLES ||--o{ USERS : "определяет права (1:N)"
    USERS ||--o{ REQUESTS : "назначается мастером (1:N)"
    APPLIANCE_TYPES ||--o{ REQUESTS : "классифицирует технику (1:N)"
    STATUSES ||--o{ REQUESTS : "определяет состояние (1:N)"

    ROLES {
        INTEGER role_id PK "Первичный ключ"
        TEXT role_name UK "Название роли (Оператор, Мастер, Менеджер)"
    }

    USERS {
        INTEGER user_id PK "Первичный ключ"
        TEXT full_name "ФИО сотрудника"
        TEXT login UK "Логин для входа"
        TEXT password "Пароль"
        INTEGER role_id FK "Внешний ключ -> ROLES.role_id"
    }

    APPLIANCE_TYPES {
        INTEGER type_id PK "Первичный ключ"
        TEXT type_name UK "Вид бытовой техники"
    }

    STATUSES {
        INTEGER status_id PK "Первичный ключ"
        TEXT status_name UK "Статус заявки"
    }

    REQUESTS {
        INTEGER request_id PK "Первичный ключ"
        TEXT start_date "Дата создания (ГГГГ-ММ-ДД)"
        TEXT end_date "Дата завершения (NULL если в работе)"
        TEXT due_date "Плановый срок исполнения"
        INTEGER appliance_type_id FK "Внешний ключ -> APPLIANCE_TYPES.type_id"
        TEXT appliance_model "Модель бытовой техники"
        TEXT problem_description "Описание неисправности"
        TEXT client_name "ФИО заказчика"
        TEXT client_phone "Телефон заказчика"
        INTEGER status_id FK "Внешний ключ -> STATUSES.status_id"
        INTEGER master_id FK "Внешний ключ -> USERS.user_id"
        TEXT manager_comment "Комментарий менеджера по согласованию"
    }
```

## Обоснование приведения к 3НФ
1. **1НФ:** Все атрибуты атомарны, отсутствуют повторяющиеся группы, каждая таблица имеет первичный ключ (`PK`).
2. **2НФ:** Все неключевые атрибуты полностью зависят от первичного ключа.
3. **3НФ:** Устранены транзитивные зависимости — справочники ролей (`roles`), статусов (`statuses`) и типов бытовой техники (`appliance_types`) вынесены в отдельные сущности и связаны внешними ключами (`FK`) с обеспечением ссылочной целостности.