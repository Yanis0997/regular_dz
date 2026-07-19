from pprint import pprint
import csv
import re


# читаем адресную книгу в формате CSV в список contacts_list
with open("phonebook_raw.csv", encoding="utf-8") as f:
    rows = csv.reader(f, delimiter=",")
    contacts_list = list(rows)


# -----------------------------
# Шаг 1. Нормализация ФИО
# -----------------------------
normalized_contacts = []

header = contacts_list[0]
data_rows = contacts_list[1:]


def normalize_name_part(s: str) -> str:
    """
    Нормализуем часть ФИО:
    - убираем лишние пробелы
    - приводим к нижнему регистру
    - первая буква заглавная
    - заменяем Ё -> Е
    """
    if not s:
        return ""
    s = s.strip()
    if not s:
        return ""
    s = s.replace("Ё", "Е").replace("ё", "е")
    return s.lower().capitalize()


for row in data_rows:
    # первые три поля могут быть как угодно набиты ФИО
    fio_raw = " ".join(row[0:3]).split()

    lastname = fio_raw[0] if len(fio_raw) > 0 else ""
    firstname = fio_raw[1] if len(fio_raw) > 1 else ""
    surname = fio_raw[2] if len(fio_raw) > 2 else ""

    # нормализуем регистр ФИО
    lastname = normalize_name_part(lastname)
    firstname = normalize_name_part(firstname)
    surname = normalize_name_part(surname)

    organization = row[3]
    position = row[4]
    phone = row[5]
    email = row[6]

    normalized_contacts.append([
        lastname,
        firstname,
        surname,
        organization,
        position,
        phone,
        email
    ])


# -----------------------------
# Шаг 2. Приведение телефонов
# -----------------------------

# Берём все цифры после +7 или 8, игнорируем скобки, пробелы, тире
phone_pattern = re.compile(
    r'(?:\+7|8)\D*'      # +7 или 8, дальше любые нецифровые символы
    r'(\d{3})\D*'        # код оператора/города
    r'(\d{3})\D*'        # первые 3 цифры номера
    r'(\d{2})\D*'        # следующие 2
    r'(\d{2})'           # последние 2
    r'(?:\D*(доб\.?)\D*(\d+))?'  # доб.номер (опционально)
)


def format_phone(phone: str) -> str:
    match = phone_pattern.search(phone)
    if not match:
        return phone

    code, part1, part2, part3, ext_label, ext_num = match.groups()

    base = f"+7({code}){part1}-{part2}-{part3}"
    if ext_num:
        base = f"{base} доб.{ext_num}"
    return base


for contact in normalized_contacts:
    phone = contact[5]
    if phone:
        contact[5] = format_phone(phone)


# -----------------------------
# Шаг 2.1. Очистка email от markdown (на всякий случай)
# -----------------------------

md_email_pattern = re.compile(r'\[([^\]]+)\]\(mailto:[^)]+\)', re.IGNORECASE)

for contact in normalized_contacts:
    email = contact[6]
    if not email:
        continue
    email_stripped = email.strip()
    m = md_email_pattern.fullmatch(email_stripped)
    if m:
        contact[6] = m.group(1)


# -----------------------------
# Шаг 3. Объединение дублей по Ф+И
# -----------------------------

merged = {}

for contact in normalized_contacts:
    lastname, firstname, surname, organization, position, phone, email = contact

    key = (lastname, firstname)

    if key not in merged:
        merged[key] = contact
    else:
        existing = merged[key]
        for i in range(len(existing)):
            if not existing[i] and contact[i]:
                existing[i] = contact[i]

result_contacts = [header] + list(merged.values())

pprint(result_contacts)


# -----------------------------
# Запись результата в CSV
# -----------------------------
with open("phonebook.csv", "w", encoding="utf-8", newline="") as f:
    datawriter = csv.writer(f, delimiter=",")
    datawriter.writerows(result_contacts)