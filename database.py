import sqlite3

DB_NAME = "dulcemania.db"

def get_connection():
    return sqlite3.connect(DB_NAME, check_same_thread=False)

def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS proveedores (
            id_proveedor INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            telefono TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS productos (
            id_producto INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT UNIQUE NOT NULL,
            nombre TEXT NOT NULL,
            categoria TEXT NOT NULL,
            precio_compra REAL NOT NULL,
            precio_venta REAL NOT NULL,
            stock_actual INTEGER NOT NULL,
            stock_minimo INTEGER NOT NULL,
            id_proveedor INTEGER,
            FOREIGN KEY (id_proveedor) REFERENCES proveedores(id_proveedor)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ventas (
            id_venta INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            cliente TEXT NOT NULL,
            metodo_pago TEXT NOT NULL,
            total REAL NOT NULL,
            estado TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS detalle_ventas (
            id_detalle INTEGER PRIMARY KEY AUTOINCREMENT,
            id_venta INTEGER,
            id_producto INTEGER,
            cantidad INTEGER NOT NULL,
            precio_unitario REAL NOT NULL,
            subtotal REAL NOT NULL,
            FOREIGN KEY (id_venta) REFERENCES ventas(id_venta),
            FOREIGN KEY (id_producto) REFERENCES productos(id_producto)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pedidos_proveedor (
            id_pedido_prov INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            id_proveedor INTEGER,
            id_producto INTEGER,
            cantidad INTEGER NOT NULL,
            estado TEXT NOT NULL,
            FOREIGN KEY (id_proveedor) REFERENCES proveedores(id_proveedor),
            FOREIGN KEY (id_producto) REFERENCES productos(id_producto)
        )
    """)

    cursor.execute("SELECT COUNT(*) FROM proveedores")
    if cursor.fetchone()[0] == 0:
        cursor.executemany("INSERT INTO proveedores (nombre, telefono) VALUES (?, ?)", [
            ("Distribuidora Golosinas Perú", "987654321"),
            ("Chocolates & Galletas S.A.C.", "912345678")
        ])

    cursor.execute("SELECT COUNT(*) FROM productos")
    if cursor.fetchone()[0] == 0:
        productos_iniciales = [
            ("DUL-001", "Galletas Rellenas", "Galletas", 0.60, 1.00, 25, 10, 2),
            ("DUL-002", "Chocolate Sublime", "Chocolates", 1.50, 2.50, 15, 8, 2),
            ("DUL-003", "Caramelos de Limón (Bolsa)", "Caramelos", 3.50, 5.00, 6, 10, 1),
            ("DUL-004", "Gomitas Frutales", "Gomitas", 1.20, 2.00, 18, 8, 1),
            ("DUL-005", "Chupetines Surtidos", "Caramelos", 0.30, 0.50, 4, 15, 1)
        ]
        cursor.executemany("""
            INSERT INTO productos (codigo, nombre, categoria, precio_compra, precio_venta, stock_actual, stock_minimo, id_proveedor)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, productos_iniciales)

    conn.commit()
    conn.close()
