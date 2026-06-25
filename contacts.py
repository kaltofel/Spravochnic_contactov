import sqlite3
import os
import csv
from datetime import datetime

DB_NAME = "contacts.db"


def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')


def pause():
    input("\nНажмите Enter для продолжения...")


def init_db():
    """Создаёт таблицы, добавляет birthday при необходимости и наполняет демо-данными при первом запуске."""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    # Создание таблицы групп
    cur.execute("""
                CREATE TABLE IF NOT EXISTS groups
                (
                    id
                    INTEGER
                    PRIMARY
                    KEY
                    AUTOINCREMENT,
                    name
                    TEXT
                    NOT
                    NULL
                    UNIQUE
                )
                """)

    # Создание таблицы контактов (без birthday в начальном определении)
    cur.execute("""
                CREATE TABLE IF NOT EXISTS contacts
                (
                    id
                    INTEGER
                    PRIMARY
                    KEY
                    AUTOINCREMENT,
                    first_name
                    TEXT
                    NOT
                    NULL,
                    last_name
                    TEXT
                    NOT
                    NULL,
                    phone
                    TEXT,
                    email
                    TEXT,
                    group_id
                    INTEGER,
                    FOREIGN
                    KEY
                (
                    group_id
                ) REFERENCES groups
                (
                    id
                )
                    )
                """)

    # Проверяем, есть ли столбец birthday, и добавляем, если его нет
    cur.execute("PRAGMA table_info(contacts)")
    columns = [col[1] for col in cur.fetchall()]
    if 'birthday' not in columns:
        cur.execute("ALTER TABLE contacts ADD COLUMN birthday TEXT")

    # Заполняем группы, если таблица пуста
    cur.execute("SELECT COUNT(*) FROM groups")
    if cur.fetchone()[0] == 0:
        groups = ["Семья", "Друзья", "Коллеги", "Учёба"]
        for g in groups:
            cur.execute("INSERT INTO groups (name) VALUES (?)", (g,))
        conn.commit()

    # Заполняем контакты, если таблица пуста
    cur.execute("SELECT COUNT(*) FROM contacts")
    if cur.fetchone()[0] == 0:
        demo_contacts = [
            ("Иван", "Петров", "+79161234567", "ivan@example.com", "1985-03-12", 1),
            ("Мария", "Петрова", "+79169876543", "maria@example.com", "1988-07-25", 1),
            ("Алексей", "Сидоров", "+79031234567", "alex@friends.ru", "1990-11-30", 2),
            ("Ольга", "Кузнецова", "+79059876543", "", "1995-01-17", 2),
            ("Сергей", "Иванов", "+79261234567", "sergey@company.com", "1982-09-05", 3),
            ("Елена", "Смирнова", "", "elena@university.edu", "2000-12-21", 4),
        ]
        for first, last, phone, email, bday, gid in demo_contacts:
            cur.execute(
                "INSERT INTO contacts (first_name, last_name, phone, email, birthday, group_id) VALUES (?,?,?,?,?,?)",
                (first, last, phone, email, bday, gid)
            )
        conn.commit()

    conn.close()


def show_groups():
    """Выводит список групп."""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT id, name FROM groups ORDER BY id")
    groups = cur.fetchall()
    conn.close()
    print("Доступные группы:")
    for g in groups:
        print(f"{g[0]}. {g[1]}")
    return groups


def calculate_age(birthday_str):
    """Вычисляет возраст по строке даты рождения YYYY-MM-DD."""
    try:
        birth = datetime.strptime(birthday_str, "%Y-%m-%d")
        today = datetime.now()
        age = today.year - birth.year - ((today.month, today.day) < (birth.month, birth.day))
        return age
    except:
        return None


def add_contact():
    """Добавляет новый контакт."""
    clear_screen()
    print("--- Добавление контакта ---")
    first = input("Имя: ").strip()
    if not first:
        print("Имя не может быть пустым!")
        pause()
        return
    last = input("Фамилия: ").strip()
    if not last:
        print("Фамилия не может быть пустой!")
        pause()
        return
    phone = input("Телефон (Enter, если нет): ").strip()
    email = input("Email (Enter, если нет): ").strip()
    bday = input("Дата рождения ГГГГ-ММ-ДД (Enter, если нет): ").strip()
    if bday:
        try:
            datetime.strptime(bday, "%Y-%m-%d")
        except ValueError:
            print("Неверный формат даты!")
            pause()
            return

    groups = show_groups()
    group_id = input("ID группы (Enter, если без группы): ").strip()
    group_id = int(group_id) if group_id.isdigit() else None

    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO contacts (first_name, last_name, phone, email, birthday, group_id) VALUES (?,?,?,?,?,?)",
        (first, last, phone if phone else None, email if email else None, bday if bday else None, group_id)
    )
    conn.commit()
    conn.close()
    print("\nКонтакт добавлен!")
    pause()


def view_contacts(filter_group_id=None):
    """Показывает контакты, при необходимости фильтруя по группе."""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    if filter_group_id is not None:
        cur.execute("""
                    SELECT c.id, c.last_name, c.first_name, c.phone, c.email, c.birthday, g.name
                    FROM contacts c
                             LEFT JOIN groups g ON c.group_id = g.id
                    WHERE c.group_id = ?
                    ORDER BY c.last_name, c.first_name
                    """, (filter_group_id,))
    else:
        cur.execute("""
                    SELECT c.id, c.last_name, c.first_name, c.phone, c.email, c.birthday, g.name
                    FROM contacts c
                             LEFT JOIN groups g ON c.group_id = g.id
                    ORDER BY c.last_name, c.first_name
                    """)
    contacts = cur.fetchall()
    conn.close()

    clear_screen()
    print("--- Справочник контактов ---")
    if not contacts:
        print("Список пуст.")
    else:
        header = f"{'ID':<5} {'Фамилия':<20} {'Имя':<15} {'Телефон':<15} {'Email':<25} {'Возраст':<8} {'Группа'}"
        print(header)
        print("-" * 110)
        for c in contacts:
            phone = c[3] if c[3] else "—"
            email = c[4] if c[4] else "—"
            age = calculate_age(c[5]) if c[5] else "—"
            group = c[6] if c[6] else "—"
            print(f"{c[0]:<5} {c[1][:19]:<20} {c[2][:14]:<15} {phone[:14]:<15} {email[:24]:<25} {str(age):<8} {group}")
    pause()


def filter_by_group():
    """Показывает список групп и выводит контакты выбранной группы."""
    clear_screen()
    groups = show_groups()
    if not groups:
        print("Нет доступных групп.")
        pause()
        return
    gid = input("Введите ID группы для фильтра: ").strip()
    if gid.isdigit():
        view_contacts(filter_group_id=int(gid))
    else:
        print("Некорректный ID.")
        pause()


def search_contacts():
    """Поиск по фамилии или имени."""
    clear_screen()
    query = input("Введите строку для поиска (имя или фамилия): ").strip()
    if not query:
        print("Пустой запрос.")
        pause()
        return

    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
                SELECT c.id, c.last_name, c.first_name, c.phone, c.email, c.birthday, g.name
                FROM contacts c
                         LEFT JOIN groups g ON c.group_id = g.id
                WHERE c.first_name LIKE ?
                   OR c.last_name LIKE ?
                ORDER BY c.last_name, c.first_name
                """, (f"%{query}%", f"%{query}%"))
    contacts = cur.fetchall()
    conn.close()

    clear_screen()
    print(f"--- Результаты поиска: '{query}' ---")
    if not contacts:
        print("Ничего не найдено.")
    else:
        print(f"{'ID':<5} {'Фамилия':<20} {'Имя':<15} {'Телефон':<15} {'Email':<25} {'Возраст':<8} {'Группа'}")
        print("-" * 110)
        for c in contacts:
            phone = c[3] if c[3] else "—"
            email = c[4] if c[4] else "—"
            age = calculate_age(c[5]) if c[5] else "—"
            group = c[6] if c[6] else "—"
            print(f"{c[0]:<5} {c[1][:19]:<20} {c[2][:14]:<15} {phone[:14]:<15} {email[:24]:<25} {str(age):<8} {group}")
    pause()


def delete_contact():
    """Удаляет контакт по ID."""
    clear_screen()
    view_all_contacts_without_pause()
    contact_id = input("\nВведите ID контакта для удаления: ").strip()
    if not contact_id.isdigit():
        print("Некорректный ID.")
        pause()
        return
    contact_id = int(contact_id)

    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("DELETE FROM contacts WHERE id = ?", (contact_id,))
    if cur.rowcount == 0:
        print("Контакт с таким ID не найден.")
    else:
        print("Контакт удалён.")
    conn.commit()
    conn.close()
    pause()


def view_all_contacts_without_pause():
    """Вывод всех контактов без очистки экрана и паузы (вспомогательная)."""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
                SELECT c.id, c.last_name, c.first_name, c.phone, c.email, c.birthday, g.name
                FROM contacts c
                         LEFT JOIN groups g ON c.group_id = g.id
                ORDER BY c.last_name, c.first_name
                """)
    contacts = cur.fetchall()
    conn.close()
    if not contacts:
        print("Справочник пуст.")
        return
    print(f"{'ID':<5} {'Фамилия':<20} {'Имя':<15} {'Телефон':<15} {'Email':<25} {'Возраст':<8} {'Группа'}")
    print("-" * 110)
    for c in contacts:
        phone = c[3] if c[3] else "—"
        email = c[4] if c[4] else "—"
        age = calculate_age(c[5]) if c[5] else "—"
        group = c[6] if c[6] else "—"
        print(f"{c[0]:<5} {c[1][:19]:<20} {c[2][:14]:<15} {phone[:14]:<15} {email[:24]:<25} {str(age):<8} {group}")


def update_contact():
    """Изменяет данные контакта (телефон, email, дату рождения, группу)."""
    clear_screen()
    view_all_contacts_without_pause()
    contact_id = input("\nВведите ID контакта для редактирования: ").strip()
    if not contact_id.isdigit():
        print("Некорректный ID.")
        pause()
        return
    contact_id = int(contact_id)

    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT * FROM contacts WHERE id = ?", (contact_id,))
    if cur.fetchone() is None:
        conn.close()
        print("Контакт с таким ID не найден.")
        pause()
        return

    new_phone = input("Новый телефон (Enter, чтобы не менять): ").strip()
    new_email = input("Новый email (Enter, чтобы не менять): ").strip()
    new_bday = input("Новая дата рождения ГГГГ-ММ-ДД (Enter, чтобы не менять): ").strip()
    if new_bday:
        try:
            datetime.strptime(new_bday, "%Y-%m-%d")
        except ValueError:
            print("Неверный формат даты!")
            conn.close()
            pause()
            return
    show_groups()
    new_group = input("Новый ID группы (Enter, чтобы не менять): ").strip()

    fields = []
    values = []
    if new_phone:
        fields.append("phone = ?")
        values.append(new_phone)
    if new_email:
        fields.append("email = ?")
        values.append(new_email)
    if new_bday:
        fields.append("birthday = ?")
        values.append(new_bday)
    if new_group.isdigit():
        fields.append("group_id = ?")
        values.append(int(new_group))

    if fields:
        values.append(contact_id)
        cur.execute(f"UPDATE contacts SET {', '.join(fields)} WHERE id = ?", values)
        conn.commit()
        print("Контакт обновлён.")
    else:
        print("Нет изменений.")
    conn.close()
    pause()


def export_csv():
    """Экспортирует все контакты в файл contacts.csv."""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
                SELECT c.id, c.last_name, c.first_name, c.phone, c.email, c.birthday, g.name
                FROM contacts c
                         LEFT JOIN groups g ON c.group_id = g.id
                ORDER BY c.last_name, c.first_name
                """)
    contacts = cur.fetchall()
    conn.close()

    if not contacts:
        print("Нет данных для экспорта.")
        pause()
        return

    with open("contacts.csv", "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["ID", "Фамилия", "Имя", "Телефон", "Email", "Дата рождения", "Группа"])
        for c in contacts:
            writer.writerow([c[0], c[1], c[2], c[3] if c[3] else "", c[4] if c[4] else "", c[5] if c[5] else "",
                             c[6] if c[6] else ""])
    print("Данные экспортированы в файл contacts.csv")
    pause()


def main():
    init_db()
    while True:
        clear_screen()
        print("===== СПРАВОЧНИК КОНТАКТОВ =====")
        print("1. Добавить контакт")
        print("2. Показать все контакты")
        print("3. Поиск контактов")
        print("4. Фильтр по группе")
        print("5. Удалить контакт")
        print("6. Изменить контакт")
        print("7. Экспорт в CSV")
        print("8. Выход")
        choice = input("Ваш выбор: ").strip()

        if choice == "1":
            add_contact()
        elif choice == "2":
            view_contacts()
        elif choice == "3":
            search_contacts()
        elif choice == "4":
            filter_by_group()
        elif choice == "5":
            delete_contact()
        elif choice == "6":
            update_contact()
        elif choice == "7":
            clear_screen()
            export_csv()
        elif choice == "8":
            clear_screen()
            print("До свидания!")
            break
        else:
            print("Неверный пункт меню. Попробуйте снова.")
            pause()


if __name__ == "__main__":
    main()