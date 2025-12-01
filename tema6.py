import sqlite3
import pandas as pd
from datetime import datetime

# Створення підключення до бази даних
conn = sqlite3.connect('software_inventory.db')
cursor = conn.cursor()

# 1. Створення таблиці ПРИМІЩЕННЯ
cursor.execute('''
CREATE TABLE IF NOT EXISTS приміщення (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    номер_приміщення VARCHAR(10) NOT NULL,
    поверх INTEGER NOT NULL,
    тип_приміщення VARCHAR(50) NOT NULL,
    площа REAL,
    відділ VARCHAR(100),
    UNIQUE(номер_приміщення)
)
''')

# 2. Створення таблиці РОБОЧЕ_МІСЦЕ
cursor.execute('''
CREATE TABLE IF NOT EXISTS робоче_місце (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    номер_робочого_місця VARCHAR(20) NOT NULL,
    приміщення_id INTEGER NOT NULL,
    співробітник VARCHAR(100),
    посада VARCHAR(50),
    телефон VARCHAR(15),
    FOREIGN KEY (приміщення_id) REFERENCES приміщення(id) ON DELETE CASCADE,
    UNIQUE(номер_робочого_місця)
)
''')

# 3. Створення таблиці КОМПЮТЕР
cursor.execute('''
CREATE TABLE IF NOT EXISTS компютер (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    інвентарний_номер VARCHAR(30) NOT NULL,
    робоче_місце_id INTEGER NOT NULL,
    тип_компютера VARCHAR(30) NOT NULL,
    виробник VARCHAR(50),
    модель VARCHAR(50),
    процесор VARCHAR(100),
    оперативна_память VARCHAR(20),
    жорсткий_диск VARCHAR(50),
    відеокарта VARCHAR(100),
    операційна_система VARCHAR(50),
    дата_введення_в_експлуатацію DATE,
    FOREIGN KEY (робоче_місце_id) REFERENCES робоче_місце(id) ON DELETE CASCADE,
    UNIQUE(інвентарний_номер)
)
''')

# 4. Створення таблиці ПРОГРАМНЕ_ЗАБЕЗПЕЧЕННЯ
cursor.execute('''
CREATE TABLE IF NOT EXISTS програмне_забезпечення (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    назва VARCHAR(100) NOT NULL,
    виробник VARCHAR(100),
    тип_програми VARCHAR(50) NOT NULL,
    категорія VARCHAR(50),
    опис TEXT,
    веб_сайт VARCHAR(200),
    мінімальні_вимоги TEXT,
    UNIQUE(назва, виробник)
)
''')

# 5. Створення таблиці ВЕРСІЯ_ПРОГРАМИ
cursor.execute('''
CREATE TABLE IF NOT EXISTS версія_програми (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    програмне_забезпечення_id INTEGER NOT NULL,
    номер_версії VARCHAR(20) NOT NULL,
    дата_випуску DATE,
    зміни TEXT,
    стабільна_версія BOOLEAN DEFAULT 1,
    FOREIGN KEY (програмне_забезпечення_id) REFERENCES програмне_забезпечення(id) ON DELETE CASCADE,
    UNIQUE(програмне_забезпечення_id, номер_версії)
)
''')

# 6. Створення таблиці ЛІЦЕНЗІЯ
cursor.execute('''
CREATE TABLE IF NOT EXISTS ліцензія (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    програмне_забезпечення_id INTEGER NOT NULL,
    тип_ліцензії VARCHAR(50) NOT NULL,
    ключ_ліцензії VARCHAR(100),
    дата_активації DATE,
    дата_закінчення DATE,
    кількість_користувачів INTEGER DEFAULT 1,
    вартість REAL,
    постачальник VARCHAR(100),
    FOREIGN KEY (програмне_забезпечення_id) REFERENCES програмне_забезпечення(id) ON DELETE CASCADE,
    UNIQUE(ключ_ліцензії)
)
''')

# 7. Створення таблиці КОРИСТУВАЧ
cursor.execute('''
CREATE TABLE IF NOT EXISTS користувач (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ім_я VARCHAR(50) NOT NULL,
    прізвище VARCHAR(50) NOT NULL,
    посада VARCHAR(50),
    відділ VARCHAR(100),
    рівень_доступу VARCHAR(30) NOT NULL,
    обліковий_запис VARCHAR(50) NOT NULL,
    електронна_пошта VARCHAR(100),
    телефон VARCHAR(15),
    UNIQUE(обліковий_запис)
)
''')

# 8. Створення таблиці зв'язку КОМПЮТЕР_ПРОГРАМА (багато-до-багатьох)
cursor.execute('''
CREATE TABLE IF NOT EXISTS компютер_програма (
    компютер_id INTEGER NOT NULL,
    програмне_забезпечення_id INTEGER NOT NULL,
    версія_id INTEGER,
    дата_встановлення DATE NOT NULL,
    статус VARCHAR(20) DEFAULT 'активна',
    PRIMARY KEY (компютер_id, програмне_забезпечення_id),
    FOREIGN KEY (компютер_id) REFERENCES компютер(id) ON DELETE CASCADE,
    FOREIGN KEY (програмне_забезпечення_id) REFERENCES програмне_забезпечення(id) ON DELETE CASCADE,
    FOREIGN KEY (версія_id) REFERENCES версія_програми(id) ON DELETE SET NULL
)
''')

# 9. Створення таблиці зв'язку ПРОГРАМА_КОРИСТУВАЧ (багато-до-багатьох)
cursor.execute('''
CREATE TABLE IF NOT EXISTS програма_користувач (
    програмне_забезпечення_id INTEGER NOT NULL,
    користувач_id INTEGER NOT NULL,
    пароль VARCHAR(100),
    дата_надання_доступу DATE NOT NULL,
    дата_закінчення_доступу DATE,
    коментар TEXT,
    PRIMARY KEY (програмне_забезпечення_id, користувач_id),
    FOREIGN KEY (програмне_забезпечення_id) REFERENCES програмне_забезпечення(id) ON DELETE CASCADE,
    FOREIGN KEY (користувач_id) REFERENCES користувач(id) ON DELETE CASCADE
)
''')

# 10. Створення таблиці ПАРОЛЬ_МЕНЕДЖЕР
cursor.execute('''
CREATE TABLE IF NOT EXISTS пароль_менеджер (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    програмне_забезпечення_id INTEGER NOT NULL,
    користувач_id INTEGER NOT NULL,
    зашифрований_пароль TEXT NOT NULL,
    алгоритм_шифрування VARCHAR(50),
    дата_зміни_пароля DATE NOT NULL,
    коментар TEXT,
    FOREIGN KEY (програмне_забезпечення_id) REFERENCES програмне_забезпечення(id) ON DELETE CASCADE,
    FOREIGN KEY (користувач_id) REFERENCES користувач(id) ON DELETE CASCADE,
    UNIQUE(програмне_забезпечення_id, користувач_id)
)
''')

print("Таблиці успішно створено!")

# Заповнення таблиць тестовими даними
def insert_test_data():
    # Приміщення
    приміщення_data = [
        ('101', 1, 'офіс', 25.5, 'Відділ розробки'),
        ('102', 1, 'офіс', 20.0, 'Відділ розробки'),
        ('201', 2, 'офіс', 30.0, 'Відділ маркетингу'),
        ('301', 3, 'серверна', 15.0, 'IT-відділ'),
        ('103', 1, 'конференц-зал', 40.0, 'Загальний'),
    ]
    
    cursor.executemany('''
    INSERT INTO приміщення (номер_приміщення, поверх, тип_приміщення, площа, відділ)
    VALUES (?, ?, ?, ?, ?)
    ''', приміщення_data)
    
    # Робочі місця
    робочі_місця_data = [
        ('RM-101-01', 1, 'Іваненко Іван', 'Розробник', '+380501234567'),
        ('RM-101-02', 1, 'Петренко Петро', 'Тестувальник', '+380501234568'),
        ('RM-102-01', 2, 'Сидоренко Марія', 'Дизайнер', '+380501234569'),
        ('RM-201-01', 3, 'Коваленко Олена', 'Менеджер', '+380501234570'),
        ('RM-301-01', 4, 'Бондаренко Андрій', 'Системний адміністратор', '+380501234571'),
    ]
    
    cursor.executemany('''
    INSERT INTO робоче_місце (номер_робочого_місця, приміщення_id, співробітник, посада, телефон)
    VALUES (?, ?, ?, ?, ?)
    ''', робочі_місця_data)
    
    # Комп'ютери
    компютери_data = [
        ('INV-PC-001', 1, 'стаціонарний', 'Dell', 'OptiPlex 7080', 
         'AMD Ryzen 7 7800X3D', '32 GB', '1TB SSD', 'NVIDIA GeForce RTX 5060 Ti 16 GB', 
         'Windows 11 Pro', '2025-01-15'),
        ('INV-PC-002', 2, 'стаціонарний', 'HP', 'EliteDesk 800 G6', 
         'AMD Ryzen 5 9600X', '16 GB', '512 GB SSD', 'NVIDIA GeForce RTX 4060 Ti 16 GB', 
         'Windows 10 Pro', '2025-02-10'),
        ('INV-LT-001', 3, 'ноутбук', 'Lenovo', 'ThinkPad X1 Carbon', 
         'Intel Core i7-1165G7', '16 GB', '1 TB SSD', 'Intel Iris Xe Graphics', 
         'Windows 11 Pro', '2025-03-05'),
        ('INV-SRV-001', 5, 'сервер', 'Dell', 'PowerEdge R740', 
         '2x Intel Xeon Gold 6248R', '128 GB', '4x 1 TB SSD RAID 10', 
         'NVIDIA T4', 'Ubuntu Server 20.04', '2024-11-20'),
    ]
    
    cursor.executemany('''
    INSERT INTO компютер (інвентарний_номер, робоче_місце_id, тип_компютера, 
                          виробник, модель, процесор, оперативна_память, 
                          жорсткий_диск, відеокарта, операційна_система, 
                          дата_введення_в_експлуатацію)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', компютери_data)
    
    # Програмне забезпечення
    програмне_забезпечення_data = [
        ('Microsoft Office 365', 'Microsoft', 'офісний пакет', 'Продуктивність', 
         'Пакет офісних програм для роботи з документами', 'https://www.microsoft.com',
         'Windows 10/11, 4 GB RAM, 128 GB storage'),
        ('Visual Studio Code', 'Microsoft', 'IDE', 'Розробка', 
         'Редактор коду з підтримкою багатьох мов програмування', 'https://code.visualstudio.com',
         'Windows 7+, macOS 10.10+, Linux'),
        ('Adobe Photoshop', 'Adobe', 'графічний редактор', 'Дизайн', 
         'Професійний редактор растрової графіки', 'https://www.adobe.com/products/photoshop.html',
         'Windows 10, 8 GB RAM, 4 GB GPU memory'),
        ('Autodesk AutoCAD', 'Autodesk', 'CAD', 'Інженерія', 
         'Система автоматизованого проектування', 'https://www.autodesk.com/products/autocad',
         'Windows 10, 8 GB RAM, 7 GB disk space'),
        ('MySQL Workbench', 'Oracle', 'база даних', 'Розробка', 
         'Інструмент для проектування та адміністрування баз даних MySQL', 'https://www.mysql.com/products/workbench',
         'Windows, macOS, Linux'),
    ]
    
    cursor.executemany('''
    INSERT INTO програмне_забезпечення (назва, виробник, тип_програми, категорія, 
                                         опис, веб_сайт, мінімальні_вимоги)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', програмне_забезпечення_data)
    
    # Версії програм
    версії_data = [
        (1, '2023', '2025-01-10', 'Оновлення безпеки, нові функції Excel', 1),
        (2, '1.78.2', '2025-06-15', 'Покращення продуктивності, нові розширення', 1),
        (3, '24.5', '2025-05-01', 'Нові інструменти для AI, покращення продуктивності', 1),
        (4, '2024', '2025-03-20', 'Покращення 3D моделювання, нові інструменти', 1),
        (5, '8.0.33', '2025-04-10', 'Покращення продуктивності, виправлення помилок', 1),
    ]
    
    cursor.executemany('''
    INSERT INTO версія_програми (програмне_забезпечення_id, номер_версії, 
                                  дата_випуску, зміни, стабільна_версія)
    VALUES (?, ?, ?, ?, ?)
    ''', версії_data)
    
    # Ліцензії
    ліцензії_data = [
        (1, 'корпоративна', 'OFF365-CORP-001', '2024-01-15', '2025-01-15', 50, 2999.99, 'Microsoft'),
        (2, 'вільна', None, None, None, None, 0.0, 'Open Source'),
        (3, 'індивідуальна', 'ADOBE-PS-IND-001', '2024-02-01', '2025-02-01', 1, 899.99, 'Adobe'),
        (4, 'освітня', 'AUTODESK-EDU-001', '2024-03-10', '2025-03-10', 10, 1499.99, 'Autodesk'),
        (5, 'вільна', None, None, None, None, 0.0, 'Open Source'),
    ]
    
    cursor.executemany('''
    INSERT INTO ліцензія (програмне_забезпечення_id, тип_ліцензії, ключ_ліцензії,
                          дата_активації, дата_закінчення, кількість_користувачів,
                          вартість, постачальник)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', ліцензії_data)
    
    # Користувачі
    користувачі_data = [
        ('Іван', 'Іваненко', 'Розробник', 'Відділ розробки', 'повний', 'iivanenko', 
         'i.ivanenko@company.com', '+380501234567'),
        ('Петро', 'Петренко', 'Тестувальник', 'Відділ розробки', 'повний', 'ppetrenko', 
         'p.petrenko@company.com', '+380501234568'),
        ('Марія', 'Сидоренко', 'Дизайнер', 'Відділ розробки', 'обмежений', 'msydorenko', 
         'm.sydorenko@company.com', '+380501234569'),
        ('Олена', 'Коваленко', 'Менеджер', 'Відділ маркетингу', 'обмежений', 'okovalenko', 
         'o.kovalenko@company.com', '+380501234570'),
        ('Андрій', 'Бондаренко', 'Системний адміністратор', 'IT-відділ', 'адміністратор', 'abondarenko', 
         'a.bondarenko@company.com', '+380501234571'),
    ]
    
    cursor.executemany('''
    INSERT INTO користувач (ім_я, прізвище, посада, відділ, рівень_доступу, 
                            обліковий_запис, електронна_пошта, телефон)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', користувачі_data)
    
    # Комп'ютер-Програма (встановлене ПЗ)
    компютер_програма_data = [
        (1, 1, 1, '2025-01-20', 'активна'),
        (1, 2, 2, '2025-01-25', 'активна'),
        (1, 5, 5, '2025-01-25', 'активна'),
        (2, 1, 1, '2025-02-15', 'активна'),
        (2, 2, 2, '2025-02-15', 'активна'),
        (3, 1, 1, '2025-03-10', 'активна'),
        (3, 3, 3, '2025-03-12', 'активна'),
        (4, 2, 2, '2025-03-20', 'активна'),
        (4, 4, 4, '2025-03-22', 'активна'),
        (4, 5, 5, '2025-03-22', 'активна'),
    ]
    
    cursor.executemany('''
    INSERT INTO компютер_програма (компютер_id, програмне_забезпечення_id, 
                                    версія_id, дата_встановлення, статус)
    VALUES (?, ?, ?, ?, ?)
    ''', компютер_програма_data)
    
    # Програма-Користувач (доступ до ПЗ)
    програма_користувач_data = [
        (1, 1, 'OfficePass123', '2024-01-20', '2025-01-20', 'Доступ до всіх програм Office'),
        (1, 2, 'OfficePass456', '2024-02-15', '2025-02-15', 'Доступ до Word та Excel'),
        (1, 3, 'OfficePass789', '2024-03-10', '2025-03-10', 'Доступ до всіх програм Office'),
        (2, 1, None, '2023-01-25', None, 'Відкритий доступ'),
        (2, 2, None, '2023-02-15', None, 'Відкритий доступ'),
        (3, 3, 'PhotoPass001', '2024-03-12', '2025-03-12', 'Доступ до Photoshop'),
        (4, 5, None, '2023-01-25', None, 'Відкритий доступ'),
        (5, 1, 'OfficePass321', '2024-03-20', '2025-03-20', 'Доступ до всіх програм Office'),
        (5, 4, 'AutoCADPass001', '2024-03-22', '2025-03-22', 'Доступ до AutoCAD'),
    ]
    
    cursor.executemany('''
    INSERT INTO програма_користувач (програмне_забезпечення_id, користувач_id, 
                                      пароль, дата_надання_доступу, 
                                      дата_закінчення_доступу, коментар)
    VALUES (?, ?, ?, ?, ?, ?)
    ''', програма_користувач_data)
    
    # Менеджер паролів
    пароль_менеджер_data = [
        (1, 1, 'encrypted_pass_001', 'AES-256', '2025-01-20', 'Пароль до Microsoft Office'),
        (1, 2, 'encrypted_pass_002', 'AES-256', '2025-02-15', 'Пароль до Microsoft Office'),
        (3, 3, 'encrypted_pass_003', 'AES-256', '2025-03-12', 'Пароль до Adobe Photoshop'),
        (4, 5, 'encrypted_pass_004', 'AES-256', '2025-03-22', 'Пароль до AutoCAD'),
    ]
    
    cursor.executemany('''
    INSERT INTO пароль_менеджер (програмне_забезпечення_id, користувач_id, 
                                 зашифрований_пароль, алгоритм_шифрування, 
                                 дата_зміни_пароля, коментар)
    VALUES (?, ?, ?, ?, ?, ?)
    ''', пароль_менеджер_data)
    
    conn.commit()
    print("Тестові дані успішно додано!")

# Виклик функції для заповнення тестовими даними
insert_test_data()

# Приклад запитів для перевірки даних
print("\n--- Приклад SQL-запитів для перевірки ---")

# 1. Запит: Список комп'ютерів з встановленим програмним забезпеченням
query1 = '''
SELECT 
    к.інвентарний_номер,
    к.модель,
    к.операційна_система,
    пз.назва AS програмне_забезпечення,
    вп.номер_версії,
    кп.дата_встановлення
FROM компютер к
JOIN компютер_програма кп ON к.id = кп.компютер_id
JOIN програмне_забезпечення пз ON кп.програмне_забезпечення_id = пз.id
LEFT JOIN версія_програми вп ON кп.версія_id = вп.id
ORDER BY к.інвентарний_номер, пз.назва
'''

print("\n1. Комп'ютери з встановленим програмним забезпеченням:")
df1 = pd.read_sql_query(query1, conn)
print(df1.to_string())

# 2. Запит: Ліцензії на програмне забезпечення
query2 = '''
SELECT 
    пз.назва,
    пз.виробник,
    л.тип_ліцензії,
    л.ключ_ліцензії,
    л.дата_активації,
    л.дата_закінчення,
    л.кількість_користувачів,
    л.вартість
FROM програмне_забезпечення пз
LEFT JOIN ліцензія л ON пз.id = л.програмне_забезпечення_id
WHERE л.ключ_ліцензії IS NOT NULL
ORDER BY пз.назва
'''

print("\n\n2. Ліцензії на програмне забезпечення:")
df2 = pd.read_sql_query(query2, conn)
print(df2.to_string())

# 3. Запит: Доступ користувачів до програмного забезпечення
query3 = '''
SELECT 
    к.ім_я || ' ' || к.прізвище AS користувач,
    к.посада,
    к.відділ,
    пз.назва AS програмне_забезпечення,
    пк.дата_надання_доступу,
    пк.дата_закінчення_доступу,
    пк.коментар
FROM користувач к
JOIN програма_користувач пк ON к.id = пк.користувач_id
JOIN програмне_забезпечення пз ON пк.програмне_забезпечення_id = пз.id
ORDER BY к.прізвище, пз.назва
'''

print("\n\n3. Доступ користувачів до програмного забезпечення:")
df3 = pd.read_sql_query(query3, conn)
print(df3.to_string())

# 4. Запит: Програмне забезпечення за категоріями
query4 = '''
SELECT 
    категорія,
    COUNT(*) AS кількість_програм,
    GROUP_CONCAT(назва, ', ') AS список_програм
FROM програмне_забезпечення
GROUP BY категорія
ORDER BY кількість_програм DESC
'''

print("\n\n4. Програмне забезпечення за категоріями:")
df4 = pd.read_sql_query(query4, conn)
print(df4.to_string())

# Закриття з'єднання
conn.close()

print("\n\nБазу даних успішно створено та заповнено тестовими даними!")
print("Файл бази даних: 'software_inventory.db'")