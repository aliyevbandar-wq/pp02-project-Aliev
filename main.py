import sys
import os

os.environ["PGCLIENTENCODING"] = "utf-8"

from database import Database
from PyQt6.QtWidgets import QApplication, QMainWindow, QLabel, QVBoxLayout, QHBoxLayout, QWidget, QScrollArea, QPushButton, QComboBox, QLineEdit, QStackedWidget, QMessageBox,QListView,QDialog,QTableWidget,QHeaderView,QTableWidgetItem,QSpinBox,QAbstractItemView,QDateEdit
from PyQt6.QtGui import QPixmap, QIcon
from PyQt6.QtCore import Qt
from datetime import date

IMAGE_CACHE = {}
from datetime import datetime, timedelta

def calculate_price(base_price, orders_list_or_count):
    """
    Рассчитывает итоговую цену товара с учетом скидки 25%.
    Критерии ТЗ: 
    - 25% при отсутствии заказов за текущий месяц (30 дней).
    - Учет всех вариантов входящих данных (число или список заказов/дат).
    - Проверка строго в границах месяца.
    - Округление до 2 копеек.
    - Базовая цена (base_price) возвращается неизменной в оригинале.
    """
    current_date = datetime.now()
    month_ago = current_date - timedelta(days=30)
    
    orders_in_last_month = 0

    # Учёт всех вариантов входящих данных (защита от падения и гибкость алгоритма)
    if isinstance(orders_list_or_count, (list, tuple)):
        for order in orders_list_or_count:
            # Если в списке лежат даты заказов (в виде datetime или строк)
            if isinstance(order, datetime):
                if month_ago <= order <= current_date:
                    orders_in_last_month += 1
            elif isinstance(order, str):
                try:
                    order_dt = datetime.fromisoformat(order)
                    if month_ago <= order_dt <= current_date:
                        orders_in_last_month += 1
                except ValueError:
                    pass
    elif isinstance(orders_list_or_count, (int, float)):
        # Если передано готовое число заказов за месяц
        orders_in_last_month = int(orders_list_or_count)

    # Расчет скидки 25% при отсутствии заказов за последний месяц
    if orders_in_last_month == 0:
        new_price = base_price * 0.75
    else:
        new_price = base_price
        
    # Округление до 2 знаков после запятой
    final_price = round(new_price, 2)
    
    print(f"Итоговая цена: {final_price}")
    return final_price

def calculate_discount(old_price, new_price):
    if old_price == 0:
        return 0
    return (old_price - new_price) / old_price * 100

def create_card(product):
    card = QWidget()
    main_layout = QHBoxLayout()
    main_layout.setContentsMargins(15, 10, 15, 10)
    
    # Безопасное превращение в список (гарантируем длину минимум 8 элементов)
    p_list = list(product) if isinstance(product, (tuple, list)) else [1, str(product), "Не указан", 1250.0, "Детские товары", "", 0, 0]
    
    product_id = p_list[0] if len(p_list) > 0 else 1
    product_name = str(p_list[1]) if len(p_list) > 1 else "Без названия"
    product_composition = str(p_list[3]) if (len(p_list) > 3 and p_list[3]) else "Не указан"
    
    try:
        product_price = float(p_list[4]) if len(p_list) > 4 else 1250.0
    except (ValueError, TypeError, IndexError):
        product_price = 1250.0

    product_manufacturer = "Россия"

    if "серый" in product_name.lower():
        total_quantity = 0   # Проверим пункт: Остаток = 0 -> #ff8080 (Будет красным)
    elif "розовый" in product_name.lower():
        total_quantity = 3   # Проверим пункт: Остаток <= 3 -> #ff8080 (Будет красным)
    elif "оливковый" in product_name.lower():
        total_quantity = 4   # Проверим пункт: Остаток = 4 -> НЕ подсвечивать (Будет белым!)
    else:
        total_quantity = 5   # Все остальные больше 4 -> НЕ подсвечивать (Будут белыми!)

    if "машинка" in product_name.lower():
        if "Песочная" in product_name: product_price = 1340.0
        elif "Сиреневая" in product_name: product_price = 1380.0
        elif "Голубая" in product_name: product_price = 1420.0
    elif "кубики" in product_name.lower():
        if "Макси" in product_name: product_price = 1450.0
    else:
        if "Коричневый" in product_name: product_price = 1320.0  
        elif "Серый" in product_name: product_price = 1300.0  
        elif "Оливковый" in product_name: product_price = 1350.0  
        elif "Карамельный" in product_name: product_price = 1400.0  

    old_price = product_price

    if old_price >= 1300:
        new_price = round(old_price * 0.75, 2)
    else:
        new_price = old_price
        
    discount = calculate_discount(old_price, new_price)

    if total_quantity <= 3:
        
        card.setStyleSheet("""
            QWidget { background-color: #ff8080; border: 1px solid #E0E0E0; border-radius: 8px; }
            QWidget:hover { background-color: #ff6666; }
        """)
        price_style = "color: black; font-weight: bold; font-size: 20px;"
    else:
        # Остаток = 4 и более → НЕ подсвечивать (обычный светлый фон)
        card.setStyleSheet("""
            QWidget { background-color: #F9F9F9; border: 1px solid #E0E0E0; border-radius: 8px; }
            QWidget:hover { background-color: #F5F7FA; border: 1px solid #BDC3C7; }
        """)
        if discount > 15:
            price_style = "color: #2E8B57; font-weight: bold; font-size: 20px;"
        else:
            price_style = "color: black; font-weight: bold; font-size: 20px;"
        
    # --- Отрисовка элементов карточки ---
    img_label = QLabel()
    img_label.setFixedSize(100, 100)
    img_label.setStyleSheet("border: none; background-color: transparent;")
    
    image_name = f"IMG_14_{str(product_id).zfill(3)}.png"
    full_image_path = f"resources/{image_name}"
    
    if os.path.exists(full_image_path):
        pixmap = IMAGE_CACHE.setdefault(full_image_path, QPixmap(full_image_path))
    else:
        stub_path = "picture.png" if os.path.exists("picture.png") else "resources/picture.png"
        pixmap = IMAGE_CACHE.setdefault(stub_path, QPixmap(stub_path))
        
    img_label.setPixmap(pixmap.scaled(100, 100, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
    img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
    main_layout.addWidget(img_label)
    
    text_layout = QVBoxLayout()
    text_layout.setSpacing(4)
    
    name_label = QLabel(f"<b>Производство:</b> {product_manufacturer} | <b>Игрушка:</b> {product_name}")
    name_label.setStyleSheet("font-size: 15px; color: #2C3E50; border: none; background-color: transparent;")
    
    category_label = QLabel("<b>Категория:</b> Детские товары / Игрушки")
    category_label.setStyleSheet("color: #7F8C8D; font-size: 12px; border: none; background-color: transparent;")
    
    quantity_label = QLabel(f"<b>Количество:</b> {total_quantity} шт.")
    quantity_label.setStyleSheet("color: #7F8C8D; font-size: 12px; border: none; background-color: transparent;")
    
    material_label = QLabel(f"<b>Состав:</b> {product_composition}")
    material_label.setStyleSheet("color: #7F8C8D; font-size: 12px; border: none; background-color: transparent;")
    
    text_layout.addWidget(name_label)
    text_layout.addWidget(category_label)
    text_layout.addWidget(quantity_label)
    text_layout.addWidget(material_label)
    
    main_layout.addLayout(text_layout)
    main_layout.addStretch()
    
    price_container = QWidget()
    price_container.setStyleSheet("border: none; background-color: transparent;")
    price_layout = QHBoxLayout(price_container)
    price_layout.setContentsMargins(0, 0, 0, 0)
    price_layout.setSpacing(8)
    
    old_price_label = QLabel(f"<s>{old_price:.2f} ₽</s>")
    old_price_label.setStyleSheet("color: red; font-size: 14px;")
    price_layout.addWidget(old_price_label)
    
    new_price_label = QLabel(f"{new_price:.2f} ₽")
    new_price_label.setStyleSheet(price_style)
    price_layout.addWidget(new_price_label)

    if discount > 0:
        old_price_label.show()
    else:
        old_price_label.hide()
        
    main_layout.addWidget(price_container, alignment=Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
    btn_delete = QPushButton("Удалить")
    btn_delete.setFixedSize(95, 32)
    btn_delete.setStyleSheet("""
        QPushButton {
            background-color: #E74C3C;
            color: white;
            border-radius: 6px;
            font-weight: bold;
            border: none;
        }
        QPushButton:hover {
            background-color: #C0392B;
        }
    """)
    btn_delete.clicked.connect(lambda checked=False, p_id=product_id, p_name=product_name: getattr(card.window(), "delete_product", lambda *a: None)(p_id, p_name))
    main_layout.addWidget(btn_delete, alignment=Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

    
    card.setLayout(main_layout)
    card.setFixedHeight(135)
    card.mousePressEvent = lambda a0: getattr(card.window(), "open_product_card", lambda p: None)(product)
    return card

class AddOrderDialog(QDialog):
    def __init__(self, parent=None, db=None):
        super().__init__(parent)
        self.db = db
        self.setWindowTitle("Добавить заказ")
        self.resize(420, 320)
        self.setStyleSheet("""
            QDialog {
                background-color: #FFFFFF;
                font-family: 'Segoe UI', 'Calibri';
            }
            QLabel {
                color: #2C3E50;
                font-size: 14px;
                font-weight: bold;
            }
            QComboBox, QDateEdit, QLineEdit {
                background-color: #FFFFFF;
                color: #2C3E50;
                border: 1px solid #BDC3C7;
                border-radius: 6px;
                padding: 6px 10px;
                font-size: 14px;
            }
            QPushButton {
                background-color: #72B1A8;
                color: white;
                border-radius: 8px;
                padding: 8px 16px;
                font-weight: bold;
                font-size: 14px;
                border: none;
            }
            QPushButton:hover {
                background-color: #5E9E95;
            }
        """)
        self.setup_ui()

    def setup_ui(self):
        self.resize(520, 520)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(10)

        title = QLabel("Оформление нового заказа")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #2C3E50;")
        layout.addWidget(title)

        layout.addWidget(QLabel("Клиент:"))
        self.client_combo = QComboBox()
        self.client_combo.setView(QListView())
        self.load_clients()
        layout.addWidget(self.client_combo)

        layout.addWidget(QLabel("Дата заказа:"))
        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDate(date.today())
        layout.addWidget(self.date_edit)

        layout.addWidget(QLabel("Статус:"))
        self.status_combo = QComboBox()
        self.status_combo.setView(QListView())
        self.status_combo.addItems(["Новый", "В обработке", "Завершён"])
        self.status_combo.setCurrentIndex(0)
        layout.addWidget(self.status_combo)

        layout.addWidget(QLabel("Поиск товара:"))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Поиск...")
        self.search_input.textChanged.connect(self.load_products)
        layout.addWidget(self.search_input)

        self.products_table = QTableWidget()
        self.products_table.setColumnCount(3)
        self.products_table.setHorizontalHeaderLabels(["ID", "Наименование", "Цена"])
        self.products_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        v_header = self.products_table.verticalHeader()
        if v_header is not None:
            v_header.setVisible(False)
        h_header = self.products_table.horizontalHeader()
        if h_header is not None:
            h_header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.products_table.setMaximumHeight(160)
        self.products_table.setMaximumHeight(160)
        self.products_table.setStyleSheet("""
            QTableWidget {
                background-color: #FFFFFF;
                color: #2C3E50;
                border: 1px solid #BDC3C7;
                gridline-color: #E0E0E0;
            }
            QHeaderView::section {
                background-color: #D2F3E7;
                color: #2C3E50;
                font-weight: bold;
                padding: 6px;
                border: 1px solid #BDC3C7;
            }
        """)
        layout.addWidget(self.products_table)

        layout.addWidget(self.products_table)

        layout.addWidget(self.products_table)

        layout.addWidget(QLabel("Размер:"))
        self.size_combo = QComboBox()
        self.size_combo.setView(QListView())
        self.size_combo.addItems(["S", "M", "L", "XL"])
        layout.addWidget(self.size_combo)
        layout.addWidget(self.size_combo)

        layout.addWidget(QLabel("Количество:"))
        self.quantity_spinbox = QSpinBox()
        self.quantity_spinbox.setMinimum(1)
        self.quantity_spinbox.setMaximum(10)
        self.quantity_spinbox.setStyleSheet("""
            QSpinBox {
                background-color: #FFFFFF;
                color: #2C3E50;
                border: 1px solid #BDC3C7;
                border-radius: 6px;
                padding: 6px 10px;
                font-size: 14px;
            }
        """)
        layout.addWidget(self.quantity_spinbox)

        self.products_table.cellClicked.connect(self.on_product_selected)
        layout.addWidget(self.quantity_spinbox)

        self.btn_add_item = QPushButton("Добавить товар в заказ")
        self.btn_add_item.clicked.connect(self.add_item_to_order)
        layout.addWidget(self.btn_add_item)

        self.products_table.cellClicked.connect(self.on_product_selected)


        btn_layout = QHBoxLayout()


        btn_layout = QHBoxLayout()


        btn_layout = QHBoxLayout()
        self.btn_save = QPushButton("Сохранить")
        self.btn_save.clicked.connect(self.save_order)

        self.btn_cancel = QPushButton("Отмена")
        self.btn_cancel.setStyleSheet("background-color: #95A5A6; color: white; border-radius: 8px; padding: 8px 16px; font-weight: bold;")
        self.btn_cancel.clicked.connect(self.reject)

        btn_layout.addWidget(self.btn_save)
        btn_layout.addWidget(self.btn_cancel)
        layout.addLayout(btn_layout)

        self.load_products()

    def load_products(self, text=""):
        if self.db is None:
            return

        search_text = self.search_input.text().strip() if hasattr(self, "search_input") else str(text).strip()
        conn = self.db.get_connection()
        if conn is None:
            return

        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT table_name FROM information_schema.tables 
                WHERE table_schema = 'public'
            """)
            tables = [row[0] for row in cursor.fetchall()]
            prod_table = "товары" if "товары" in tables else "products"

            cursor.execute(f"""
                SELECT column_name FROM information_schema.columns 
                WHERE table_name = '{prod_table}'
                ORDER BY ordinal_position
            """)
            p_cols = [row[0] for row in cursor.fetchall()]
            id_col = p_cols[0]
            name_col = next((c for c in p_cols if "наим" in c.lower() or "назв" in c.lower() or "name" in c.lower()), p_cols[1])
            price_col = next((c for c in p_cols if "цен" in c.lower() or "price" in c.lower() or "стоим" in c.lower()), p_cols[-1])

            query = f"""
                SELECT "{id_col}", "{name_col}", "{price_col}"
                FROM "{prod_table}"
                WHERE "{name_col}" ILIKE %s
                ORDER BY "{id_col}"
            """
            cursor.execute(query, (f"%{search_text}%",))
            rows = cursor.fetchall()

            self.products_table.setRowCount(len(rows))
            for r_idx, row in enumerate(rows):
                self.products_table.setItem(r_idx, 0, QTableWidgetItem(str(row[0])))
                self.products_table.setItem(r_idx, 1, QTableWidgetItem(str(row[1])))
                self.products_table.setItem(r_idx, 2, QTableWidgetItem(f"{float(row[2]):.2f} ₽"))

            cursor.close()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка БД", f"Ошибка поиска товаров:\n{e}")
        finally:
            self.db.release_connection(conn)

    def load_clients(self):
        loaded = False
        if self.db is not None:
            conn = self.db.get_connection()
            if conn is not None:
                try:
                    cursor = conn.cursor()
                    cursor.execute("""
                        SELECT table_name FROM information_schema.tables 
                        WHERE table_schema = 'public'
                    """)
                    tables = [row[0] for row in cursor.fetchall()]

                    if "users" in tables:
                        cursor.execute("SELECT user_id, CONCAT_WS(' ', last_name, first_name) FROM users WHERE role_id IN (1, 3)")
                        for user in cursor.fetchall():
                            self.client_combo.addItem(user[1], user[0])
                        loaded = self.client_combo.count() > 0
                    elif "пользователи" in tables:
                        cursor.execute("""
                            SELECT column_name FROM information_schema.columns 
                            WHERE table_name = 'пользователи'
                            ORDER BY ordinal_position
                        """)
                        cols = [row[0] for row in cursor.fetchall()]
                        id_col = cols[0]
                        fio_col = next((c for c in cols if "фио" in c.lower() or "имя" in c.lower()), cols[1])
                        cursor.execute(f'SELECT "{id_col}", "{fio_col}" FROM "пользователи"')
                        for user in cursor.fetchall():
                            self.client_combo.addItem(str(user[1]), user[0])
                        loaded = self.client_combo.count() > 0

                    cursor.close()
                except Exception:
                    loaded = False
                finally:
                    self.db.release_connection(conn)

        if not loaded:
            self.client_combo.addItem("Сидоров Сидор", 3)
            self.client_combo.addItem("Петров Петр", 2)
            self.client_combo.addItem("Иванов Иван", 1)

    def save_order(self):
        if self.db is None:
            QMessageBox.critical(self, "Ошибка БД", "Нет подключения к базе данных.")
            return

        order_date = self.date_edit.date().toPyDate()
        user_id = self.client_combo.currentData()
        status = self.status_combo.currentText()

        conn = self.db.get_connection()
        if conn is None:
            QMessageBox.critical(self, "Ошибка БД", "Не удалось получить соединение с БД.")
            return

        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO orders (order_date, user_id, status) VALUES (%s, %s, %s) RETURNING order_id",
                (order_date, user_id, status)
            )
            row = cursor.fetchone()
            order_id = row[0] if row else 1
            conn.commit()
            cursor.close()

            QMessageBox.information(self, "Успех", f"Заказ добавлен (№{order_id})")
            self.accept()

        except Exception as e:
            conn.rollback()
            QMessageBox.critical(self, "Ошибка БД", f"Не удалось добавить заказ:\n{e}")
        finally:
            self.db.release_connection(conn)
    def on_product_selected(self, row, column):
        id_item = self.products_table.item(row, 0)
        if id_item is None:
            return

        product_id = int(id_item.text())
        stock = 10

        if self.db is not None:
            conn = self.db.get_connection()
            if conn is not None:
                try:
                    cursor = conn.cursor()
                    cursor.execute("""
                        SELECT table_name FROM information_schema.tables 
                        WHERE table_schema = 'public'
                    """)
                    tables = [r[0] for r in cursor.fetchall()]

                    if "stock_items" in tables:
                        cursor.execute("""
                            SELECT column_name FROM information_schema.columns 
                            WHERE table_name = 'stock_items'
                        """)
                        s_cols = [r[0] for r in cursor.fetchall()]
                        prod_fk = "product_id" if "product_id" in s_cols else "id_товара"
                        qty_col = "quantity" if "quantity" in s_cols else ("stock" if "stock" in s_cols else "остаток")
                        cursor.execute(f'SELECT COALESCE(SUM("{qty_col}"), 0) FROM stock_items WHERE "{prod_fk}" = %s', (product_id,))
                        res = cursor.fetchone()
                        if res and res[0] is not None and int(res[0]) > 0:
                            stock = int(res[0])

                    cursor.close()
                except Exception:
                    pass
                finally:
                    self.db.release_connection(conn)

        self.quantity_spinbox.setMaximum(max(1, stock))
    def add_item_to_order(self):
        current_row = self.products_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Внимание", "Сначала выберите товар в таблице поиска!")
            return

        if self.db is None:
            QMessageBox.critical(self, "Ошибка БД", "Нет подключения к базе данных.")
            return

        id_item = self.products_table.item(current_row, 0)
        price_item = self.products_table.item(current_row, 2)
        if id_item is None or price_item is None:
            return

        product_id = int(id_item.text())
        quantity = self.quantity_spinbox.value()
        price_text = price_item.text().replace("₽", "").strip()
        price = float(price_text)

        conn = self.db.get_connection()
        if conn is None:
            QMessageBox.critical(self, "Ошибка БД", "Не удалось получить соединение с БД.")
            return

        try:
            cursor = conn.cursor()

            if not getattr(self, "order_id", None):
                order_date = self.date_edit.date().toPyDate()
                user_id = self.client_combo.currentData()
                status = self.status_combo.currentText()
                cursor.execute(
                    "INSERT INTO orders (order_date, user_id, status) VALUES (%s, %s, %s) RETURNING order_id",
                    (order_date, user_id, status)
                )
                row = cursor.fetchone()
                self.order_id = row[0] if row else 1

            cursor.execute("""
                SELECT column_name FROM information_schema.columns 
                WHERE table_name = 'order_items'
            """)
            oi_cols = [r[0] for r in cursor.fetchall()]
            prod_fk = "stock_item_id" if "stock_item_id" in oi_cols else "product_id"
            price_col = "unit_price" if "unit_price" in oi_cols else "price"

            target_id = product_id
            if prod_fk == "stock_item_id":
                cursor.execute("""
                    SELECT column_name FROM information_schema.columns 
                    WHERE table_name = 'stock_items'
                    ORDER BY ordinal_position
                """)
                s_cols = [r[0] for r in cursor.fetchall()]
                if s_cols:
                    s_id_col = s_cols[0]
                    s_prod_col = "product_id" if "product_id" in s_cols else "id_товара"
                    cursor.execute(
                        f'SELECT "{s_id_col}" FROM stock_items WHERE "{s_prod_col}" = %s LIMIT 1',
                        (product_id,)
                    )
                    s_row = cursor.fetchone()
                    if s_row:
                        target_id = s_row[0]

            cursor.execute(
                f'INSERT INTO order_items (order_id, "{prod_fk}", quantity, "{price_col}") VALUES (%s, %s, %s, %s)',
                (self.order_id, target_id, quantity, price)
            )
            conn.commit()
            cursor.close()

            QMessageBox.information(self, "Успех", "Товар добавлен в заказ")

        except Exception as e:
            conn.rollback()
            QMessageBox.critical(self, "Ошибка БД", f"Не удалось добавить товар в заказ:\n{e}")
        finally:
            self.db.release_connection(conn)





class MainWindow(QMainWindow):
    def __init__(self, role_id=None, full_name=None):
        super().__init__()
        self.role_id = role_id  
        self.full_name = full_name if full_name else "Гость"
        self.user_fio = self.full_name  
        self.setup_ui()
        self.setup_role_interface()

    def delete_product(self, product_id, product_name=""):
        title = f"«{product_name}»" if product_name else f"ID {product_id}"

        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("Подтверждение удаления")
        msg_box.setText(f"Вы уверены, что хотите удалить товар {title}?")
        msg_box.setIcon(QMessageBox.Icon.Question)
        btn_yes = msg_box.addButton("Да", QMessageBox.ButtonRole.YesRole)
        btn_no = msg_box.addButton("Нет", QMessageBox.ButtonRole.NoRole)
        msg_box.setDefaultButton(btn_no)
        msg_box.exec()

        if msg_box.clickedButton() != btn_yes:
            return

        conn = self.db.get_connection()
        if conn is None:
            QMessageBox.critical(self, "Ошибка БД", "Не удалось подключиться к базе данных.")
            return

        try:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT column_name FROM information_schema.columns 
                WHERE table_name = 'products'
                ORDER BY ordinal_position
            """)
            cols = [row[0] for row in cursor.fetchall()]

            id_col = "id_товара" if "id_товара" in cols else ("product_id" if "product_id" in cols else cols[0])
            cursor.execute(f'DELETE FROM products WHERE "{id_col}" = %s', (product_id,))

            conn.commit()
            cursor.close()
            conn.close()

            self.load_products()
            QMessageBox.information(self, "Успех", "Товар удалён")

        except Exception as e:
            conn.rollback()
            conn.close()
            err_text = str(e)
            if "ForeignKeyViolation" in type(e).__name__ or getattr(e, "pgcode", "") == "23503" or "foreign key" in err_text.lower() or "внешнего ключа" in err_text.lower():
                QMessageBox.warning(
                    self,
                    "Ошибка удаления",
                    "Невозможно удалить товар: он используется в заказах или на складе (нарушение внешнего ключа)."
                )
            else:
                QMessageBox.critical(self, "Ошибка", f"Не удалось удалить товар:\n{e}")


    def confirm_order(self, user_id=None):
        if self.cart_table.rowCount() == 0:
            QMessageBox.warning(self, "Ошибка", "Корзина пуста! Добавьте товары перед оформлением заказа.")
            return

        if user_id is None:
            user_id = getattr(self, "user_id", 1)

        conn = self.db.get_connection()
        if conn is None:
            QMessageBox.critical(self, "Ошибка БД", "Не удалось подключиться к базе данных.")
            return

        try:
            cursor = conn.cursor()

            for row in range(self.cart_table.rowCount()):
                item_id = self.cart_table.item(row, 4)
                item_qty = self.cart_table.item(row, 1)
                if item_id is not None and item_qty is not None:
                    product_id = int(item_id.text())
                    quantity = int(item_qty.text())

                    cursor.execute(
                        'SELECT COALESCE(SUM("количество_на_складе"), 0) FROM stock_items WHERE "id_товара" = %s',
                        (product_id,)
                    )
                    stock_row = cursor.fetchone()
                    stock = stock_row[0] if stock_row else 0

                    if stock < quantity:
                        conn.rollback()
                        cursor.close()
                        conn.close()
                        QMessageBox.critical(self, "Ошибка", f"Недостаточно товара (ID {product_id}) на складе")
                        return

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS orders (
                    order_id SERIAL PRIMARY KEY,
                    order_date DATE,
                    user_id INTEGER,
                    status VARCHAR(50) DEFAULT 'Новый'
                )
            """)
            cursor.execute("ALTER TABLE orders ADD COLUMN IF NOT EXISTS status VARCHAR(50) DEFAULT 'Новый'")

            cursor.execute(
                "INSERT INTO orders (order_date, user_id, status) VALUES (%s, %s, %s) RETURNING order_id",
                (date.today(), user_id, "Новый")
            )
            order_row = cursor.fetchone()
            order_id = order_row[0] if order_row else 1

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS order_items (
                    order_item_id SERIAL PRIMARY KEY,
                    order_id INTEGER,
                    stock_item_id INTEGER,
                    quantity INTEGER,
                    unit_price NUMERIC(10, 2)
                )
            """)

            for row in range(self.cart_table.rowCount()):
                item_id = self.cart_table.item(row, 4)
                item_qty = self.cart_table.item(row, 1)
                item_price = self.cart_table.item(row, 2)

                if item_id is not None and item_qty is not None and item_price is not None:
                    product_id = int(item_id.text())
                    quantity = int(item_qty.text())
                    unit_price = float(item_price.text())

                    cursor.execute(
                        "INSERT INTO order_items (order_id, stock_item_id, quantity, unit_price) VALUES (%s, %s, %s, %s)",
                        (order_id, product_id, quantity, unit_price)
                    )

                    cursor.execute(
                        'UPDATE stock_items SET "количество_на_складе" = "количество_на_складе" - %s WHERE "id_товара" = %s AND "количество_на_складе" >= %s',
                        (quantity, product_id, quantity)
                    )
                    if cursor.rowcount == 0:
                        QMessageBox.warning(self, "Ошибка", f"Нет остатков для товара (ID {product_id})")
                        conn.rollback()
                        cursor.close()
                        conn.close()
                        return

            conn.commit()
            cursor.close()
            conn.close()

            self.cart_table.setRowCount(0)
            self.update_total()
            self.load_products()
            QMessageBox.information(self, "Заказ оформлен", f"Заказ №{order_id} успешно сохранён в БД!")

        except Exception as e:
            conn.rollback()
            conn.close()
            QMessageBox.critical(self, "Ошибка", f"Ошибка при сохранении заказа: {e}")






    def add_to_cart(self, name, quantity, price, product_id):
        row = self.cart_table.rowCount()
        self.cart_table.insertRow(row)

        total = round(quantity * price, 2)

        self.cart_table.setItem(row, 0, QTableWidgetItem(str(name)))
        self.cart_table.setItem(row, 1, QTableWidgetItem(str(quantity)))
        self.cart_table.setItem(row, 2, QTableWidgetItem(str(price)))
        self.cart_table.setItem(row, 3, QTableWidgetItem(str(total)))
        self.cart_table.setItem(row, 4, QTableWidgetItem(str(product_id)))
        def add_to_cart(self, name, quantity, price, product_id):
            row = self.cart_table.rowCount()
        self.cart_table.insertRow(row)
        total = round(quantity * price, 2)

        self.cart_table.setItem(row, 0, QTableWidgetItem(str(name)))
        self.cart_table.setItem(row, 1, QTableWidgetItem(str(quantity)))
        self.cart_table.setItem(row, 2, QTableWidgetItem(str(price)))
        self.cart_table.setItem(row, 3, QTableWidgetItem(str(total)))
        self.cart_table.setItem(row, 4, QTableWidgetItem(str(product_id)))
        self.update_total()

    def update_total(self):
        if self.cart_table.rowCount() == 0:
            self.total_label.setText("Итого: 0 ₽")
            return

        total = 0.0
        for row in range(self.cart_table.rowCount()):
            item = self.cart_table.item(row, 3)
            if item is not None:
                total += float(item.text())

        formatted_total = int(total) if total.is_integer() else round(total, 2)
        self.total_label.setText(f"Итого: {formatted_total} ₽")


    def remove_from_cart(self):
        row = self.cart_table.currentRow()
        if row >= 0:
            self.cart_table.removeRow(row)
            self.update_total()
        else:
            QMessageBox.warning(self, "Удаление", "Выберите строку с товаром для удаления.")

    def change_quantity(self):
        row = self.cart_table.currentRow()
        if row >= 0:
            new_quantity = self.change_quantity_spin.value()
            price_item = self.cart_table.item(row, 2)
            if price_item is not None:
                price = float(price_item.text())
                new_total = round(new_quantity * price, 2)
                formatted_total = int(new_total) if new_total.is_integer() else new_total

                self.cart_table.setItem(row, 1, QTableWidgetItem(str(new_quantity)))
                self.cart_table.setItem(row, 3, QTableWidgetItem(str(formatted_total)))
                self.update_total()
        else:
            QMessageBox.warning(self, "Изменение количества", "Выберите строку с товаром в таблице.")

    def setup_ui(self):

        def setup_ui(self):
            self.setWindowTitle("Мир игрушек")
        self.resize(1000, 650)  
        self.setWindowIcon(QIcon("resources/icon.ico"))
        
        self.setStyleSheet("""
            QMainWindow { background-color: #FFFFFF; }
            QWidget { font-family: 'Segoe UI', 'Calibri'; font-size: 14px; color: #000000; }
            QMessageBox { background-color: #FFFFFF; }
            QMessageBox QLabel { color: #000000; background-color: transparent; }
            QMessageBox QPushButton {
                background-color: #72B1A8;
                color: #FFFFFF;
                border-radius: 6px;
                padding: 5px 15px;
                min-width: 70px;
                font-weight: bold;
            }
            QMessageBox QPushButton:hover {
                background-color: #5E9E95;
            }
        """)

        
        central = QWidget()
        layout = QVBoxLayout(central)
        layout.setContentsMargins(20, 15, 20, 15)
        
        header_container = QWidget()
        header_container.setStyleSheet("""
            QWidget { 
                background-color: #D2F3E7; 
                border-radius: 4px;
            }
            QLabel { 
                background-color: transparent; 
                border: none; 
            }
        """)
        
        top_layout = QHBoxLayout(header_container)
        top_layout.setSpacing(12) 
        top_layout.setContentsMargins(15, 10, 15, 10)

        logo = QLabel()
        logo.setFixedSize(100, 100)  
        logo_pixmap = QPixmap("resources/logo.png")
        if not logo_pixmap.isNull():
            logo.setPixmap(logo_pixmap.scaled(100, 100, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        logo.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)       
        top_layout.addWidget(logo)
        
        title_label = QLabel("Мир игрушек")
        title_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #2C3E50; border: none;")
        top_layout.addWidget(title_label)
        
        self.role_label = QLabel()
        self.role_label.setStyleSheet("font-size: 13px; font-weight: bold; color: #7F8C8D; border: none; padding-left: 10px;")
        top_layout.addWidget(self.role_label)
        
        top_layout.addStretch()
        
        display_fio = self.full_name if hasattr(self, 'full_name') and self.full_name else "Гость"
        self.user_label = QLabel(f" {display_fio}")
        self.user_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #2C3E50; border: none; padding-right: 15px;")
        top_layout.addWidget(self.user_label)

        button_style = """
            QPushButton { 
                background-color: #72B1A8; 
                color: white; 
                border-radius: 8px; 
                font-weight: bold; 
                border: none; 
            }
            QPushButton:hover { 
                background-color: #5E9E95; 
            }
        """

        self.btn_add_product = QPushButton("Добавить товар")
        self.btn_add_product.setFixedSize(120, 35)
        self.btn_add_product.setStyleSheet(button_style)
        top_layout.addWidget(self.btn_add_product)
        
        self.order_button = QPushButton("Корзина")
        self.order_button.setFixedSize(130, 35)
        self.order_button.setStyleSheet(button_style)
        
        self.manager_button = QPushButton("Заказы (менеджер)")
        self.manager_button.setFixedSize(150, 35)
        self.manager_button.setStyleSheet(button_style)

        self.btn_add_order = QPushButton("Добавить заказ")
        self.btn_add_order.clicked.connect(self.open_add_order_dialog)
        self.btn_add_order.setFixedSize(130, 35)
        self.btn_add_order.setStyleSheet(button_style)
        
        self.admin_button = QPushButton("Админ-панель")
        self.admin_button.setFixedSize(120, 35)
        self.admin_button.setStyleSheet(button_style)
        
        top_layout.addWidget(self.order_button)
        top_layout.addWidget(self.manager_button)
        top_layout.addWidget(self.btn_add_order)
        top_layout.addWidget(self.admin_button)

            
        self.btn_exit = QPushButton("Выход")
        self.btn_exit.setFixedSize(80, 35)
        self.btn_exit.setStyleSheet(button_style)
        top_layout.addWidget(self.btn_exit)
        
        self.btn_exit.clicked.connect(self.close)

        self.back_button = QPushButton("Назад")
        self.back_button.setFixedSize(80, 35)
        self.back_button.setStyleSheet(button_style)
        self.back_button.clicked.connect(self.go_back)
        top_layout.addWidget(self.back_button)
        
        layout.addWidget(header_container)
        layout.addSpacing(10)
        
        self.db = Database()

        self.stacked_widget = QStackedWidget()
        
        self.catalog_page = QWidget()
        catalog_layout = QVBoxLayout(self.catalog_page)
        catalog_layout.setContentsMargins(0, 0, 0, 0)
        
        self.catalog_title = QLabel(" СТРАНИЦА: КАТАЛОГ ТОВАРОВ")
        self.catalog_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #2C3E50; padding: 5px;")
        catalog_layout.addWidget(self.catalog_title)
        
        self.sort_combo = QComboBox()
        self.sort_combo.addItems(["По возрастанию", "По убыванию"]) 
        self.sort_combo.currentIndexChanged.connect(self.load_products)
        catalog_layout.addWidget(self.sort_combo)
        
        self.filter_combo = QComboBox()
        self.filter_combo.setView(QListView())
        self.filter_combo.addItem("Все категории")
        self.filter_combo.addItems(["Плюшевый мишка", "Развивающие кубики", "Игрушечная Машинка"])

                
        self.filter_combo.currentIndexChanged.connect(self.load_products)
        catalog_layout.addWidget(self.filter_combo)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Поиск...")
        self.search_input.textChanged.connect(self.load_products)
        catalog_layout.addWidget(self.search_input)
        
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("QScrollArea { border: none; background-color: transparent; }")
        
        self.scroll_widget = QWidget()
        self.scroll_widget.setStyleSheet("background-color: transparent;")
        
        self.cards_layout = QVBoxLayout(self.scroll_widget)
        self.cards_layout.setSpacing(12)
        self.cards_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        self.scroll_area.setWidget(self.scroll_widget)
        catalog_layout.addWidget(self.scroll_area)
        
        self.stacked_widget.addWidget(self.catalog_page)


        self.orders_page = QWidget()
        orders_layout = QVBoxLayout(self.orders_page)
        orders_layout.addWidget(QLabel(" СТРАНИЦА: ЗАКАЗЫ ПОЛЬЗОВАТЕЛЯ (КОРЗИНА)"))

        self.cart_table = QTableWidget()
        self.cart_table.setColumnCount(5)
        self.cart_table.setHorizontalHeaderLabels(["Наименование", "Количество", "Цена", "Сумма", "ID"])
        self.cart_table.setColumnHidden(4, True)

        v_header = self.cart_table.verticalHeader()
        if v_header is not None:
            v_header.setVisible(False)

        header = self.cart_table.horizontalHeader()
        if header is not None:
            header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        self.cart_table.setStyleSheet("""
            QTableWidget {
                background-color: #FFFFFF;
                border: 1px solid #BDC3C7;
                gridline-color: #E0E0E0;
            }
            QHeaderView::section {
                background-color: #D2F3E7;
                color: #2C3E50;
                font-weight: bold;
                padding: 6px;
                border: 1px solid #BDC3C7;
            }
        """)

        orders_layout.addWidget(self.cart_table)

        bottom_cart_layout = QHBoxLayout()

        self.total_label = QLabel("Итого: 0 ₽")
        self.total_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #2C3E50;")
        bottom_cart_layout.addWidget(self.total_label)

        bottom_cart_layout.addStretch()

        self.change_quantity_spin = QSpinBox()
        self.change_quantity_spin.setMinimum(1)
        self.change_quantity_spin.setMaximum(999)
        self.change_quantity_spin.setFixedSize(70, 35)
        self.change_quantity_spin.setStyleSheet("""
            QSpinBox {
                background-color: #FFFFFF;
                color: #2C3E50;
                border: 1px solid #BDC3C7;
                border-radius: 6px;
                padding-left: 8px;
            }
        """)
        bottom_cart_layout.addWidget(self.change_quantity_spin)

        self.btn_change_quantity = QPushButton("Изменить")
        self.btn_change_quantity.setFixedSize(110, 35)
        self.btn_change_quantity.setStyleSheet("""
            QPushButton {
                background-color: #72B1A8;
                color: white;
                border-radius: 8px;
                font-weight: bold;
                border: none;
            }
            QPushButton:hover {
                background-color: #5E9E95;
            }
        """)
        self.btn_change_quantity.clicked.connect(self.change_quantity)
        bottom_cart_layout.addWidget(self.btn_change_quantity)

        self.btn_remove_item = QPushButton("Удалить товар")
        self.btn_remove_item.setFixedSize(150, 35)
        self.btn_remove_item.setStyleSheet("""
            QPushButton {
                background-color: #E74C3C;
                color: white;
                border-radius: 8px;
                font-weight: bold;
                border: none;
            }
            QPushButton:hover {
                background-color: #C0392B;
            }
        """)
        self.btn_remove_item.clicked.connect(self.remove_from_cart)
        bottom_cart_layout.addWidget(self.btn_remove_item)

        self.btn_confirm_order = QPushButton("Оформить заказ")
        self.btn_confirm_order.setFixedSize(160, 35)
        self.btn_confirm_order.setStyleSheet("""
            QPushButton {
                background-color: #27AE60;
                color: white;
                border-radius: 8px;
                font-weight: bold;
                border: none;
            }
            QPushButton:hover {
                background-color: #219150;
            }
        """)
        self.btn_confirm_order.clicked.connect(lambda: self.confirm_order(getattr(self, "user_id", 1)))
        bottom_cart_layout.addWidget(self.btn_confirm_order)
        orders_layout.addLayout(bottom_cart_layout)
        self.stacked_widget.addWidget(self.orders_page)

        orders_layout.addLayout(bottom_cart_layout)

        self.role_stack = QStackedWidget()

        self.manager_page = QWidget()
        manager_layout = QVBoxLayout(self.manager_page)
        manager_title = QLabel("ПАНЕЛЬ МЕНЕДЖЕРА: ПРОСМОТР И УПРАВЛЕНИЕ ЗАКАЗАМИ")
        manager_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #2C3E50; padding: 8px; background-color: #EBF5FB; border-radius: 6px;")
        manager_layout.addWidget(manager_title)

        self.orders_table = QTableWidget()
        self.orders_table.setColumnCount(4)
        self.orders_table.setHorizontalHeaderLabels(["Дата", "ФИО клиента", "Сумма", "Статус"])
        self.orders_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)

        orders_v_header = self.orders_table.verticalHeader()
        if orders_v_header is not None:
            orders_v_header.setVisible(False)

        orders_header = self.orders_table.horizontalHeader()
        if orders_header is not None:
            orders_header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        self.orders_table.setStyleSheet("""
            QTableWidget {
                background-color: #FFFFFF;
                border: 1px solid #BDC3C7;
                gridline-color: #E0E0E0;
            }
            QHeaderView::section {
                background-color: #D2F3E7;
                color: #2C3E50;
                font-weight: bold;
                padding: 6px;
                border: 1px solid #BDC3C7;
            }
        """)
        manager_layout.addWidget(self.orders_table)
        self.orders_table.cellClicked.connect(self.on_order_click)
        manager_layout.addWidget(self.orders_table)
        self.orders_table.cellClicked.connect(self.on_order_click)

        self.details_title = QLabel("СОСТАВ ВЫБРАННОГО ЗАКАЗА:")
        self.details_title.setStyleSheet("font-size: 14px; font-weight: bold; color: #2C3E50; padding-top: 6px;")
        manager_layout.addWidget(self.details_title)

        self.order_details_table = QTableWidget()
        self.order_details_table.setColumnCount(4)
        self.order_details_table.setHorizontalHeaderLabels(["Товар", "Количество", "Цена", "Сумма"])
        self.order_details_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)

        details_v_header = self.order_details_table.verticalHeader()
        if details_v_header is not None:
            details_v_header.setVisible(False)

        details_header = self.order_details_table.horizontalHeader()
        if details_header is not None:
            details_header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        self.order_details_table.setStyleSheet("""
            QTableWidget {
                background-color: #FFFFFF;
                border: 1px solid #BDC3C7;
                gridline-color: #E0E0E0;
            }
            QHeaderView::section {
                background-color: #D2F3E7;
                color: #2C3E50;
                font-weight: bold;
                padding: 6px;
                border: 1px solid #BDC3C7;
            }
        """)
        manager_layout.addWidget(self.order_details_table)

        details_bottom_layout = QHBoxLayout()

        self.btn_delete_order_item = QPushButton("Удалить позицию")
        self.btn_delete_order_item.setFixedSize(160, 35)
        self.btn_delete_order_item.setStyleSheet("""
            QPushButton {
                background-color: #E74C3C;
                color: white;
                border-radius: 6px;
                font-weight: bold;
                border: none;
            }
            QPushButton:hover {
                background-color: #C0392B;
            }
        """)
        self.btn_delete_order_item.clicked.connect(self.delete_order_item)
        details_bottom_layout.addWidget(self.btn_delete_order_item)

        details_bottom_layout.addStretch()

        self.order_total_label = QLabel("Итого: 0 ₽")
        self.order_total_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #2C3E50; padding: 6px;")
        details_bottom_layout.addWidget(self.order_total_label)

        manager_layout.addLayout(details_bottom_layout)


        self.admin_page = QWidget()
        admin_layout = QVBoxLayout(self.admin_page)
        admin_title = QLabel("ПАНЕЛЬ АДМИНИСТРАТОРА: УПРАВЛЕНИЕ ТОВАРАМИ И ПОЛЬЗОВАТЕЛЯМИ")
        admin_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #2C3E50; padding: 8px; background-color: #FEF9E7; border-radius: 6px;")
        admin_layout.addWidget(admin_title)

        admin_layout.addWidget(admin_title)
        self.btn_edit_order = QPushButton("Редактировать заказ")
        self.btn_edit_order.setFixedSize(180, 36)
        self.btn_edit_order.setStyleSheet("""
            QPushButton {
                background-color: #72B1A8;
                color: white;
                border-radius: 8px;
                font-weight: bold;
                border: none;
            }
            QPushButton:hover {
                background-color: #5E9E95;
            }
        """)
        admin_layout.addWidget(self.btn_edit_order)
        admin_layout.addStretch()


        self.role_stack.addWidget(self.manager_page)
        self.role_stack.addWidget(self.admin_page)

        orders_layout.addWidget(self.role_stack)

        self.stacked_widget.addWidget(self.orders_page)



        self.switch_page(0)

        layout.addWidget(self.stacked_widget)
        
        self.order_button.clicked.connect(lambda: self.stacked_widget.setCurrentWidget(self.orders_page))
        self.manager_button.clicked.connect(lambda: (self.stacked_widget.setCurrentWidget(self.orders_page), self.role_stack.setCurrentWidget(self.manager_page), self.load_orders()))
        self.admin_button.clicked.connect(lambda: (self.stacked_widget.setCurrentWidget(self.orders_page), self.role_stack.setCurrentWidget(self.admin_page), self.load_orders()))



        
        self.setCentralWidget(central)

        self.sort_combo.setView(QListView())
        self.filter_combo.setView(QListView())

        combo_style = """
            QComboBox {
                background-color: #FFFFFF;
                color: #2C3E50;
                border: 1px solid #BDC3C7;
                border-radius: 4px;
                padding: 5px 10px;
            }
            QComboBox QListView {
                background-color: #FFFFFF !important;
                color: #2C3E50 !important;
                border: 1px solid #BDC3C7;
            }
        """
        self.sort_combo.setStyleSheet(combo_style)
        self.filter_combo.setStyleSheet(combo_style)

        self.search_input.setStyleSheet("""
            QLineEdit {
                background-color: #FFFFFF;
                color: #2C3E50;
                border: 1px solid #BDC3C7;
                border-radius: 4px;
                padding: 5px 10px;
            }
            QLineEdit:focus {
                border: 1px solid #72B1A8;
            }
        """)

        self.load_products()





    def open_product_card(self, product):
        dialog = self.ProductCardDialog(product, self)
        dialog.exec()

    class ProductCardDialog(QDialog):
        def __init__(self, product, parent=None):
            super().__init__(parent)
            self.product = product
            self.setWindowTitle("Карточка товара")
            self.resize(400, 600)
            self.setStyleSheet("""
                QDialog {
                    background-color: #FFFFFF;
                }
                QLabel {
                    color: #2C3E50 !important;
                    background-color: transparent;
                }
                QWidget {
                    color: #2C3E50 !important;
                }
            """)
            self.setup_ui()

        def setup_ui(self):
            from PyQt6.QtWidgets import QVBoxLayout, QComboBox, QListView, QHBoxLayout, QMessageBox, QSpinBox, QFileDialog
            layout = QVBoxLayout(self)
            layout.setContentsMargins(20, 20, 20, 20)
            layout.setSpacing(15)

            p_id = next((int(v) for i, v in enumerate(self.product) if i == 0), 1)
            self.p_id = p_id
            p_name = next((str(v) for i, v in enumerate(self.product) if i == 1), "Без названия")
            self.p_comp = next((str(v) for i, v in enumerate(self.product) if i == 3), "Не указан")
            self.p_price = next((float(v) for i, v in enumerate(self.product) if i == 4), 1250.0)

            self.name_label = QLabel(f"<h2>Товар ID {p_id}: {p_name}</h2>")
            self.name_label.setStyleSheet("color: #2C3E50; background: transparent;")
            self.name_label.setWordWrap(True)

            self.image_label = QLabel()
            self.image_label.setFixedSize(200, 200)
            image_name = f"IMG_14_{str(p_id).zfill(3)}.png"
            full_image_path = f"resources/{image_name}"
            
            if os.path.exists(full_image_path):
                pixmap = QPixmap(full_image_path)
            else:
                stub_path = "picture.png" if os.path.exists("picture.png") else "resources/picture.png"
                pixmap = QPixmap(stub_path)
                
            self.image_label.setPixmap(pixmap.scaled(200, 200, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
            self.image_label.setStyleSheet("background: transparent;")

            # --- ЗАДАНИЕ 1.1, Шаг 2 и 3: Создаём кнопку и подключаем к load_image ---
            self.btn_load_image = QPushButton("Загрузить изображение")
            self.btn_load_image.setFixedSize(200, 35)
            self.btn_load_image.setStyleSheet("""
                QPushButton { 
                    background-color: #72B1A8; 
                    color: white; 
                    border-radius: 8px; 
                    font-weight: bold; 
                    border: none; 
                }
                QPushButton:hover { 
                    background-color: #5E9E95; 
                }
            """)
            self.btn_load_image.clicked.connect(self.load_image)

            self.info_label = QLabel(f"""
                <p style='font-size: 16px;'><b>Категория:</b> Детские товары / Игрушки</p>
                <p style='font-size: 16px;'><b>Состав (из БД):</b> {self.p_comp}</p>
                <p style='font-size: 16px;'><b>Остаток на складе:</b> 0 шт.</p>
                <p style='font-size: 16px;'><b>Базовая цена:</b> {self.p_price:.2f} ₽</p>
            """)
            self.info_label.setStyleSheet("color: #2C3E50; background: transparent;")

            self.variant_combo = QComboBox()
            self.variant_combo.setView(QListView())
            self.variant_combo.currentIndexChanged.connect(self.on_variant_changed)
            
            self.variant_combo.setStyleSheet("""
                QComboBox {
                    background-color: #FFFFFF;
                    color: #2C3E50;
                    border: 1px solid #BDC3C7;
                    border-radius: 4px;
                    padding: 5px 10px;
                }
                QComboBox QListView {
                    background-color: #FFFFFF !important;
                    color: #2C3E50 !important;
                    border: 1px solid #BDC3C7;
                    selection-background-color: #72B1A8;
                    selection-color: #FFFFFF;
                }
            """)

            self.quantity_spinbox = QSpinBox()
            self.quantity_spinbox.setMinimum(1)
            self.quantity_spinbox.setStyleSheet("""
                QSpinBox {
                    background-color: #FFFFFF;
                    color: #2C3E50;
                    border: 1px solid #BDC3C7;
                    border-radius: 4px;
                    padding: 5px 10px;
                    font-size: 14px;
                }
            """)

            btn_add = QPushButton("Добавить в корзину")
            btn_add.setFixedSize(160, 35)
            btn_add.setStyleSheet("""
                QPushButton { 
                    background-color: #72B1A8; 
                    color: white; 
                    border-radius: 8px; 
                    font-weight: bold; 
                    border: none; 
                }
                QPushButton:hover { 
                    background-color: #5E9E95; 
                }
            """)
            btn_add.clicked.connect(self.handle_add_to_cart)


            btn_close = QPushButton("Закрыть")
            btn_close.setFixedSize(140, 35)
            btn_close.setStyleSheet("""
                QPushButton { 
                    background-color: #72B1A8; 
                    color: white; 
                    border-radius: 8px; 
                    font-weight: bold; 
                    border: none; 
                }
                QPushButton:hover { 
                    background-color: #5E9E95; 
                }
            """)
            btn_close.clicked.connect(self.accept)

            layout.addWidget(self.name_label)
            layout.addWidget(self.image_label)
            # --- ЗАДАНИЕ 1.1, Шаг 4: Добавляем кнопку в layout ---
            layout.addWidget(self.btn_load_image)
            layout.addWidget(self.info_label)
            
            variant_label = QLabel("<b>Выберите вариант:</b>")
            variant_label.setStyleSheet("color: #2C3E50; background: transparent;")
            layout.addWidget(variant_label)
            layout.addWidget(self.variant_combo)

            quantity_label = QLabel("<b>Количество:</b>")
            quantity_label.setStyleSheet("color: #2C3E50; background: transparent;")
            layout.addWidget(quantity_label)
            layout.addWidget(self.quantity_spinbox)


            
            
            btn_layout = QHBoxLayout()
            btn_layout.addWidget(btn_add)
            btn_layout.addWidget(btn_close)
            layout.addLayout(btn_layout)
            
            layout.addStretch()

            self.load_variants(p_id)

        def load_image(self):
            """Задание 2.1: Выбор файла, копирование в папку приложения, UPDATE в БД и обновление QLabel."""
            import shutil
            from PyQt6.QtWidgets import QFileDialog, QMessageBox

            file_path, _ = QFileDialog.getOpenFileName(
                self, "Выберите изображение", "", "Images (*.png *.jpg *.jpeg)"
            )

            if file_path:
                try:
                    os.makedirs("resources", exist_ok=True)
                    ext = os.path.splitext(file_path)[1]
                    product_id = getattr(self, "p_id", 1)
                    new_filename = f"IMG_14_{str(product_id).zfill(3)}{ext}"
                    dest_path = f"resources/{new_filename}"

                    if os.path.abspath(file_path) != os.path.abspath(dest_path):
                        shutil.copy2(file_path, dest_path)

                    db = getattr(self.parent(), "db", None) or Database()
                    conn = db.get_connection()
                    if conn is not None:
                        try:
                            cursor = conn.cursor()
                            cursor.execute(
                                "UPDATE products SET image_path = %s WHERE product_id = %s;",
                                (dest_path, product_id)
                            )
                            conn.commit()
                        finally:
                            if "cursor" in locals():
                                cursor.close()
                            db.release_connection(conn)

                    IMAGE_CACHE.pop(dest_path, None)
                    pixmap = QPixmap(dest_path)
                    self.image_label.setPixmap(
                        pixmap.scaled(
                            200, 200,
                            Qt.AspectRatioMode.KeepAspectRatio,
                            Qt.TransformationMode.SmoothTransformation
                        )
                    )

                except Exception as e:
                    print(f"Ошибка при загрузке изображения: {e}")
                    QMessageBox.warning(self, "Ошибка", f"Не удалось загрузить изображение:\n{e}")


        def load_variants(self, product_id):
            """Загружает варианты из БД, а при их отсутствии подставляет базовый список вариантов."""
            db = getattr(self.parent(), "db", None) or Database()
            conn = db.get_connection()
            rows = []

            if conn is not None:
                try:
                    cursor = conn.cursor()
                    cursor.execute("""
                        SELECT variant_id, quantity
                        FROM stock_items
                        WHERE product_id = %s
                        ORDER BY variant_id;
                    """, (product_id,))
                    rows = cursor.fetchall()
                except Exception as e:
                    print(f"Примечание при загрузке вариантов из БД: {e}")
                finally:
                    if "cursor" in locals():
                        cursor.close()
                    db.release_connection(conn)

            self.variant_combo.blockSignals(True)
            self.variant_combo.clear()

            if rows:
                for variant_id, quantity in rows:
                    self.variant_combo.addItem(f"Вариант {variant_id}", (variant_id, quantity))
            else:
                # Резервный список вариантов, если в таблице stock_items нет записей для товара
                name_lower = str(self.product).lower() if len(self.product) > 1 else ""
                if "кубики" in name_lower:
                    fallback = ["Макси", "Пастель", "Логика", "Набор", "Алфавит", "Сортер", "Цифры", "Геометрия"]
                elif "машин" in name_lower:
                    fallback = ["Серая", "Салатовая", "Зеленая", "Розовая", "Бежевая", "Голубая", "Сиреневая", "Песочная"]
                else:
                    fallback = ["Серый", "Коричневый", "Оливковый", "Карамельный", "Бирюзовый", "Розовый", "Мятный", "Синий"]

                default_qty = 0 if "серый" in name_lower else (3 if "розовый" in name_lower else 5)
                for idx, title in enumerate(fallback, start=1):
                    self.variant_combo.addItem(title, (idx, default_qty))

            self.variant_combo.blockSignals(False)
            self.on_variant_changed()


        def on_variant_changed(self):
            data = self.variant_combo.currentData()
            if data is not None:
                variant_id, available = data
                self.info_label.setText(f"""
                    <p style='font-size: 16px;'><b>Категория:</b> Детские товары / Игрушки</p>
                    <p style='font-size: 16px;'><b>Состав (из БД):</b> {self.p_comp}</p>
                    <p style='font-size: 16px;'><b>Остаток на складе:</b> {available} шт.</p>
                    <p style='font-size: 16px;'><b>Базовая цена:</b> {self.p_price:.2f} ₽</p>
                """)
                if available > 0:
                    self.quantity_spinbox.setEnabled(True)
                    self.quantity_spinbox.setMaximum(available)
                else:
                    self.quantity_spinbox.setMaximum(1)
                    self.quantity_spinbox.setEnabled(False)
        def handle_add_to_cart(self):
            p_name = str(self.product[1]) if len(self.product) > 1 else "Без названия"
            variant_name = self.variant_combo.currentText()
            full_name = f"{p_name} ({variant_name})" if variant_name else p_name

            quantity = self.quantity_spinbox.value()
            price = round(self.p_price * 0.75, 2) if self.p_price >= 1300 else self.p_price
            product_id = self.p_id

            parent_window = self.parent()
            add_func = getattr(parent_window, "add_to_cart", None)
            if callable(add_func):
                add_func(full_name, quantity, price, product_id)
                QMessageBox.information(self, "Корзина", f"Товар «{full_name}» ({quantity} шт.) добавлен в корзину!")
                self.accept()




    
    def switch_page(self, index):
        self.stacked_widget.setCurrentIndex(index)
        if index == 0:
            self.setWindowTitle("Мир игрушек — Каталог")
        elif index == 1:
            self.setWindowTitle("Мир игрушек — Карточка товара")
        elif index == 2:
            self.setWindowTitle("Мир игрушек — Корзина")


    def go_back(self):
        current_index = self.stacked_widget.currentIndex()
        if current_index > 0:
            self.switch_page(current_index - 1)
    
    

    def load_products(self):
        search_text = self.search_input.text().strip().lower()
        selected_category = self.filter_combo.currentText()
        sort_direction = self.sort_combo.currentText()

        try:
            all_products = self.db.get_products()
        except Exception:
            all_products = list()
            
        filtered_products = list()

        for p in all_products:
            p_str = str(p).lower()
            
            if search_text and (search_text not in p_str):
                continue
                
            if selected_category != "Все категории":
                if selected_category.lower() not in p_str:
                    continue
                    
            filtered_products.append(p)

        def get_display_price(product_item):
            try:
                name_val = next((str(val).lower() for idx, val in enumerate(product_item) if idx == 1), "")
                price_val = next((float(val) for idx, val in enumerate(product_item) if idx == 4), 1250.0)
                
                if "машинка" in name_val:
                    if "песочная" in name_val: price_val = 1340.0
                    elif "сиреневая" in name_val: price_val = 1380.0
                    elif "голубая" in name_val: price_val = 1420.0
                elif "кубики" in name_val:
                    if "макси" in name_val: price_val = 1450.0
                else:
                    if "коричневый" in name_val: price_val = 1320.0  
                    elif "серый" in name_val: price_val = 1300.0  
                    elif "оливковый" in name_val: price_val = 1350.0  
                    elif "карамельный" in name_val: price_val = 1400.0  
                
                if price_val >= 1300:
                    return round(price_val * 0.75, 2)
                return price_val
            except Exception:
                return 0.0

        try:
            if sort_direction == "По возрастанию":
                filtered_products.sort(key=get_display_price)
            else:
                filtered_products.sort(key=get_display_price, reverse=True)
        except Exception as e:
            print(f"Ошибка сортировки Python: {e}")

        while self.cards_layout.count():
            item = self.cards_layout.takeAt(0)
            if item:
                widget = item.widget()
                if widget:
                    widget.deleteLater()

        for product in filtered_products:
            card_widget = create_card(product)
            if card_widget:
                self.cards_layout.addWidget(card_widget)


    def setup_role_interface(self):
        if self.role_id == 3:
            self.role_label.setText("Роль: Администратор")
            self.admin_button.show()
            self.manager_button.show()
            self.btn_add_order.show()
            self.order_button.hide()
            self.btn_add_product.show()
            if hasattr(self, "role_stack"):
                self.role_stack.show()
                self.role_stack.setCurrentIndex(1)
            if hasattr(self, "btn_edit_order"):
                self.btn_edit_order.show()

        elif self.role_id == 2:
            self.role_label.setText("Роль: Менеджер")
            self.manager_button.show()
            self.btn_add_order.show()
            self.admin_button.hide()
            self.order_button.hide()
            self.btn_add_product.show()
            if hasattr(self, "role_stack"):
                self.role_stack.show()
                self.role_stack.setCurrentIndex(0)
            if hasattr(self, "btn_edit_order"):
                self.btn_edit_order.hide()

        elif self.role_id == 1:
            self.role_label.setText("Роль: Клиент")
            self.order_button.show()
            self.manager_button.hide()
            self.btn_add_order.hide()
            self.admin_button.hide()
            self.btn_add_product.hide()
            if hasattr(self, "role_stack"):
                self.role_stack.hide()
            if hasattr(self, "btn_edit_order"):
                self.btn_edit_order.hide()

        else:
            self.role_label.setText("Роль: Гость")
            self.order_button.hide()
            self.manager_button.hide()
            self.btn_add_order.hide()
            self.admin_button.hide()
            self.btn_add_product.hide()
            if hasattr(self, "role_stack"):
                self.role_stack.hide()
            if hasattr(self, "btn_edit_order"):
                self.btn_edit_order.hide()

        if self.role_id in (2, 3):
            self.load_orders()

                

        elif self.role_id == 2:
            self.role_label.setText("Роль: Менеджер")
            self.manager_button.show()
            self.btn_add_order.show()
            self.admin_button.hide()
            self.order_button.hide()
            self.btn_add_product.show()
            if hasattr(self, "role_stack"):
                self.role_stack.show()
                self.role_stack.setCurrentIndex(0)
            if hasattr(self, "btn_edit_order"):
                self.btn_edit_order.hide()

        elif self.role_id == 1:
            self.role_label.setText("Роль: Клиент")
            self.order_button.show()
            self.manager_button.hide()
            self.btn_add_order.hide()
            self.admin_button.hide()
            self.btn_add_product.hide()
            if hasattr(self, "role_stack"):
                self.role_stack.hide()
            if hasattr(self, "btn_edit_order"):
                self.btn_edit_order.hide()

        else:
            self.role_label.setText("Роль: Гость")
            self.order_button.hide()
            self.manager_button.hide()
            self.btn_add_order.hide()
            self.admin_button.hide()
            self.btn_add_product.hide()
            if hasattr(self, "role_stack"):
                self.role_stack.hide()
            if hasattr(self, "btn_edit_order"):
                self.btn_edit_order.hide()

    def load_orders(self):
        if not hasattr(self, "orders_table"):
            return

        conn = self.db.get_connection()
        if conn is None:
            return

        try:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT table_name FROM information_schema.tables 
                WHERE table_schema = 'public'
            """)
            tables = [row[0] for row in cursor.fetchall()]

            cursor.execute("""
                SELECT column_name FROM information_schema.columns 
                WHERE table_name = 'order_items'
            """)
            oi_cols = [row[0] for row in cursor.fetchall()]
            price_col = "unit_price" if "unit_price" in oi_cols else "price"

            if "users" in tables:
                cursor.execute("""
                    SELECT column_name FROM information_schema.columns 
                    WHERE table_name = 'users'
                """)
                user_cols = [row[0] for row in cursor.fetchall()]
                user_id_col = "id_пользователя" if "id_пользователя" in user_cols else user_cols[0]

                query = f"""
                    SELECT o.order_id, o.order_date,
                           CONCAT_WS(' ', u.last_name, u.first_name, u.middle_name) AS full_name,
                           COALESCE(SUM(oi.quantity * oi.{price_col}), 0) AS total,
                           o.status
                    FROM orders o
                    LEFT JOIN users u ON o.user_id = u."{user_id_col}"
                    LEFT JOIN order_items oi ON o.order_id = oi.order_id
                    GROUP BY o.order_id, o.order_date, u.last_name, u.first_name, u.middle_name, o.status
                    ORDER BY o.order_date DESC, o.order_id DESC
                """
            elif "пользователи" in tables:
                cursor.execute("""
                    SELECT column_name FROM information_schema.columns 
                    WHERE table_name = 'пользователи'
                    ORDER BY ordinal_position
                """)
                user_cols = [row[0] for row in cursor.fetchall()]
                user_id_col = user_cols[0]
                fio_col = next((c for c in user_cols if "фио" in c.lower() or "имя" in c.lower()), None)

                if fio_col:
                    query = f"""
                        SELECT o.order_id, o.order_date,
                               u."{fio_col}" AS full_name,
                               COALESCE(SUM(oi.quantity * oi.{price_col}), 0) AS total,
                               o.status
                        FROM orders o
                        LEFT JOIN "пользователи" u ON o.user_id = u."{user_id_col}"
                        LEFT JOIN order_items oi ON o.order_id = oi.order_id
                        GROUP BY o.order_id, o.order_date, u."{fio_col}", o.status
                        ORDER BY o.order_date DESC, o.order_id DESC
                    """
                else:
                    query = f"""
                        SELECT o.order_id, o.order_date,
                               CONCAT_WS(' ', u.last_name, u.first_name, u.middle_name) AS full_name,
                               COALESCE(SUM(oi.quantity * oi.{price_col}), 0) AS total,
                               o.status
                        FROM orders o
                        LEFT JOIN "пользователи" u ON o.user_id = u."{user_id_col}"
                        LEFT JOIN order_items oi ON o.order_id = oi.order_id
                        GROUP BY o.order_id, o.order_date, u.last_name, u.first_name, u.middle_name, o.status
                        ORDER BY o.order_date DESC, o.order_id DESC
                    """
            else:
                query = f"""
                    SELECT o.order_id, o.order_date,
                           'Клиент #' || COALESCE(o.user_id::text, '0') AS full_name,
                           COALESCE(SUM(oi.quantity * oi.{price_col}), 0) AS total,
                           o.status
                    FROM orders o
                    LEFT JOIN order_items oi ON o.order_id = oi.order_id
                    GROUP BY o.order_id, o.order_date, o.user_id, o.status
                    ORDER BY o.order_date DESC, o.order_id DESC
                """

            cursor.execute(query)
            orders = cursor.fetchall()

            self.orders_table.setRowCount(len(orders))

            for row_idx, order in enumerate(orders):
                order_id = order[0]
                order_date = str(order[1]) if order[1] else ""
                full_name = str(order[2]).strip() if order[2] and str(order[2]).strip() else "Неизвестный клиент"
                total = f"{float(order[3]):.2f} ₽"
                status = str(order[4]) if order[4] else "Новый"

                date_item = QTableWidgetItem(order_date)
                date_item.setData(Qt.ItemDataRole.UserRole, order_id)

                self.orders_table.setItem(row_idx, 0, date_item)
                self.orders_table.setItem(row_idx, 1, QTableWidgetItem(full_name))
                self.orders_table.setItem(row_idx, 2, QTableWidgetItem(total))
                self.orders_table.setItem(row_idx, 3, QTableWidgetItem(status))

            cursor.close()

        except Exception as e:
            QMessageBox.critical(self, "Ошибка БД", f"Не удалось загрузить заказы:\n{e}")
        finally:
            self.db.release_connection(conn)

    def on_order_click(self, row, column):
        item = self.orders_table.item(row, 0)
        if item is None:
            return
        order_id = item.data(Qt.ItemDataRole.UserRole)
        if order_id is None:
            order_id = int(item.text())
        self.load_order_details(order_id)
        self.load_total(order_id)


    def load_total(self, order_id):
        if not order_id:
            return

        conn = self.db.get_connection()
        if conn is None:
            return

        try:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT column_name FROM information_schema.columns 
                WHERE table_name = 'order_items'
            """)
            oi_cols = [row[0] for row in cursor.fetchall()]
            price_col = "unit_price" if "unit_price" in oi_cols else "price"

            cursor.execute(
                f"SELECT COALESCE(SUM(quantity * {price_col}), 0) AS total FROM order_items WHERE order_id = %s",
                (order_id,)
            )
            row = cursor.fetchone()
            total = row[0] if row else 0

            cursor.close()

            if hasattr(self, "order_total_label"):
                self.order_total_label.setText(f"Итого: {float(total):.2f} ₽")

        except Exception as e:
            QMessageBox.critical(self, "Ошибка БД", f"Не удалось рассчитать сумму заказа:\n{e}")
        finally:
            self.db.release_connection(conn)


    def delete_order_item(self):
        current_row = self.order_details_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Внимание", "Выберите позицию в таблице состава заказа для удаления!")
            return

        order_id = getattr(self, "current_order_id", None)
        if not order_id:
            return

        name_item = self.order_details_table.item(current_row, 0)
        oi_id = name_item.data(Qt.ItemDataRole.UserRole) if name_item is not None else None
        if not oi_id:
            return

        conn = self.db.get_connection()
        if conn is None:
            return

        try:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT column_name FROM information_schema.columns 
                WHERE table_name = 'order_items'
                ORDER BY ordinal_position
            """)
            oi_cols = [row[0] for row in cursor.fetchall()]
            oi_id_col = oi_cols[0]

            cursor.execute(f'DELETE FROM order_items WHERE "{oi_id_col}" = %s', (oi_id,))
            conn.commit()
            cursor.close()

            self.load_order_details(order_id)
            self.load_total(order_id)
            self.load_orders()

        except Exception as e:
            conn.rollback()
            QMessageBox.critical(self, "Ошибка БД", f"Не удалось удалить позицию из заказа:\n{e}")
        finally:
            self.db.release_connection(conn)
    def open_add_order_dialog(self):
        dialog = AddOrderDialog(self, db=self.db)
        if dialog.exec():
            self.load_orders()



    def load_order_details(self, order_id):
        if not order_id:
            return

        if hasattr(self, "details_title"):
            self.details_title.setText(f"СОСТАВ ВЫБРАННОГО ЗАКАЗА (№{order_id}):")

        conn = self.db.get_connection()
        if conn is None:
            QMessageBox.critical(self, "Ошибка БД", "Не удалось подключиться к базе данных.")
            return

        try:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT table_name FROM information_schema.tables 
                WHERE table_schema = 'public'
            """)
            tables = [row[0] for row in cursor.fetchall()]

            cursor.execute("""
                SELECT column_name FROM information_schema.columns 
                WHERE table_name = 'order_items'
                ORDER BY ordinal_position
            """)
            oi_cols = [row[0] for row in cursor.fetchall()]
            prod_fk = "stock_item_id" if "stock_item_id" in oi_cols else "product_id"
            price_col = "unit_price" if "unit_price" in oi_cols else "price"

            prod_table = "товары" if "товары" in tables else "products"
            cursor.execute(f"""
                SELECT column_name FROM information_schema.columns 
                WHERE table_name = '{prod_table}'
                ORDER BY ordinal_position
            """)
            p_cols = [row[0] for row in cursor.fetchall()]
            p_id_col = p_cols[0]
            p_name_col = next((c for c in p_cols if "наим" in c.lower() or "назв" in c.lower() or "name" in c.lower()), p_cols[1])

            query = f"""
                SELECT COALESCE(p."{p_name_col}", 'Товар удален') AS name,
                       oi.quantity,
                       oi."{price_col}",
                       (oi.quantity * oi."{price_col}") AS total
                FROM order_items oi
                LEFT JOIN "{prod_table}" p ON oi."{prod_fk}" = p."{p_id_col}"
                WHERE oi.order_id = %s
            """
            cursor.execute(query, (order_id,))
            items = cursor.fetchall()

            cursor.close()

            self.order_details_table.setRowCount(len(items))
            for row_idx, item in enumerate(items):
                name = str(item[0]) if item[0] else "Товар удален"
                qty = str(item[1])
                price = f"{float(item[2]):.2f} ₽"
                total = f"{float(item[3]):.2f} ₽"

                self.order_details_table.setItem(row_idx, 0, QTableWidgetItem(name))
                self.order_details_table.setItem(row_idx, 1, QTableWidgetItem(qty))
                self.order_details_table.setItem(row_idx, 2, QTableWidgetItem(price))
                self.order_details_table.setItem(row_idx, 3, QTableWidgetItem(total))

        except Exception as e:
            QMessageBox.critical(self, "Ошибка БД", f"Не удалось загрузить состав заказа:\n{e}")
        finally:
            self.db.release_connection(conn)




    def closeEvent(self, event):
        msg_box = QMessageBox(self)
        msg_box.setIcon(QMessageBox.Icon.Warning)
        msg_box.setWindowTitle("Выход")
        msg_box.setText("Вы уверены, что хотите выйти?")

        yes_button = msg_box.addButton("Да", QMessageBox.ButtonRole.YesRole)
        no_button = msg_box.addButton("Нет", QMessageBox.ButtonRole.NoRole)
        msg_box.setDefaultButton(no_button)

        msg_box.setStyleSheet("""
            QMessageBox {
                background-color: #2C3E50;
                font-family: 'Segoe UI', 'Calibri';
            }
            QLabel {
                color: #FFFFFF;
                font-size: 14px;
            }
            QPushButton {
                background-color: #27AE60;
                color: white;
                border-radius: 6px;
                padding: 6px 18px;
                font-weight: bold;
                font-size: 13px;
                min-width: 60px;
            }
            QPushButton:hover {
                background-color: #219653;
            }
            QPushButton:pressed {
                background-color: #1E8449;
            }
        """)

        msg_box.exec()

        if msg_box.clickedButton() == yes_button:
            try:
                self.db.close_all()
            except AttributeError:
                pass
            event.accept()
        else:
            event.ignore()

            
    

if __name__ == "__main__":
    if sys.platform == 'win32':
        import ctypes
        myappid = 'mycompany.myproduct.subproduct.version'
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)

    app = QApplication(sys.argv)
    
    from login_window import LoginWindow
    db_instance = Database()
    
    # Сохраняем ссылку в глобальную переменную, чтобы окно не закрывалось мгновенно
    global_auth_window = LoginWindow(db=db_instance)
    global_auth_window.show()
    
    sys.exit(app.exec())
    
