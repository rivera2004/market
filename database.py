import sqlite3
import datetime


class DatabaseManager:
    def __init__(self, db_path="market.db"):
        self.db_path = db_path
        self.init_db()

    def get_connection(self):
        return sqlite3.connect(self.db_path)

    def init_db(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Tabla Productos
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS productos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    categoria TEXT NOT NULL,
                    marca TEXT NOT NULL,
                    precio REAL NOT NULL,
                    stock INTEGER NOT NULL,
                    fecha TEXT NOT NULL
                )
            """)

            # Tabla Clientes
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS clientes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    cedula TEXT NOT NULL,
                    nombre TEXT NOT NULL,
                    apellido TEXT NOT NULL,
                    edad INTEGER NOT NULL,
                    direccion TEXT NOT NULL,
                    telefono TEXT NOT NULL,
                    correo TEXT NOT NULL
                )
            """)

            # Tabla Proveedores
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS proveedores (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    ciudad TEXT NOT NULL,
                    categoria TEXT NOT NULL,
                    fecha_entrega TEXT NOT NULL,
                    telefono TEXT NOT NULL,
                    correo TEXT NOT NULL
                )
            """)

            # Tabla Colaboradores
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS colaboradores (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    cargo TEXT NOT NULL,
                    sueldo REAL NOT NULL,
                    horario TEXT NOT NULL,
                    telefono TEXT NOT NULL
                )
            """)

            # Tabla Facturas
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS facturas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    cliente_id INTEGER NOT NULL,
                    producto_id INTEGER NOT NULL,
                    cantidad INTEGER NOT NULL,
                    total REAL NOT NULL,
                    fecha TEXT NOT NULL,
                    metodo_pago TEXT NOT NULL,
                    FOREIGN KEY(cliente_id) REFERENCES clientes(id),
                    FOREIGN KEY(producto_id) REFERENCES productos(id)
                )
            """)

            # Tabla DetalleFactura
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS detalles_factura (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    factura_id INTEGER NOT NULL,
                    producto_id INTEGER NOT NULL,
                    cantidad INTEGER NOT NULL,
                    subtotal REAL NOT NULL,
                    FOREIGN KEY(factura_id) REFERENCES facturas(id),
                    FOREIGN KEY(producto_id) REFERENCES productos(id)
                )
            """)

            # Tabla VentaColaborador
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS ventas_colaborador (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    colaborador_id INTEGER NOT NULL,
                    factura_id INTEGER NOT NULL,
                    comision REAL NOT NULL,
                    FOREIGN KEY(colaborador_id) REFERENCES colaboradores(id),
                    FOREIGN KEY(factura_id) REFERENCES facturas(id)
                )
            """)

            conn.commit()

        self.seed_initial_data()

    def seed_initial_data(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Verificar si hay productos
            cursor.execute("SELECT COUNT(*) FROM productos")
            if cursor.fetchone()[0] == 0:
                fecha_hoy = datetime.date.today().strftime("%Y-%m-%d")

                cursor.executemany("""
                    INSERT INTO productos (nombre, categoria, marca, precio, stock, fecha)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, [
                    ("Laptop Dell", "Electrónica", "Dell", 1200.0, 10, fecha_hoy),
                    ("Mouse Inalámbrico", "Accesorios", "Logitech", 25.0, 50, fecha_hoy),
                    ("Teclado Mecánico", "Accesorios", "Redragon", 60.0, 30, fecha_hoy)
                ])

                cursor.executemany("""
                    INSERT INTO clientes (cedula, nombre, apellido, edad, direccion, telefono, correo)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, [
                    ("0701234567", "Andrés", "Ramírez", 25, "Machala", "0987654321", "andres@mail.com"),
                    ("0912345678", "Carolina", "Mendoza", 30, "Guayaquil", "0991234567", "caro@mail.com")
                ])

                cursor.executemany("""
                    INSERT INTO proveedores (nombre, ciudad, categoria, fecha_entrega, telefono, correo)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, [
                    ("TechSupplier", "Quito", "Electrónica", "2026-06-01", "022345678", "proveedor@tech.com")
                ])

                cursor.executemany("""
                    INSERT INTO colaboradores (nombre, cargo, sueldo, horario, telefono)
                    VALUES (?, ?, ?, ?, ?)
                """, [
                    ("María", "Vendedora", 800.0, "08:00-16:00", "0955123456"),
                    ("Carlos", "Cajero", 750.0, "12:00-20:00", "0988765432")
                ])

                conn.commit()

    # --- Métodos para Productos ---
    def get_productos(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, nombre, categoria, marca, precio, stock, fecha FROM productos")
            return cursor.fetchall()

    def insert_producto(self, nombre, categoria, marca, precio, stock, fecha):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO productos (nombre, categoria, marca, precio, stock, fecha)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (nombre, categoria, marca, precio, stock, fecha))
            conn.commit()
            return cursor.lastrowid

    def update_producto_stock(self, producto_id, nuevo_stock):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE productos SET stock = ? WHERE id = ?", (nuevo_stock, producto_id))
            conn.commit()

    def update_producto_precio(self, producto_id, nuevo_precio):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE productos SET precio = ? WHERE id = ?", (nuevo_precio, producto_id))
            conn.commit()

    # --- Métodos para Clientes ---
    def get_clientes(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, cedula, nombre, apellido, edad, direccion, telefono, correo FROM clientes")
            return cursor.fetchall()

    def insert_cliente(self, cedula, nombre, apellido, edad, direccion, telefono, correo):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO clientes (cedula, nombre, apellido, edad, direccion, telefono, correo)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (cedula, nombre, apellido, edad, direccion, telefono, correo))
            conn.commit()
            return cursor.lastrowid

    # --- Métodos para Proveedores ---
    def get_proveedores(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, nombre, ciudad, categoria, fecha_entrega, telefono, correo FROM proveedores")
            return cursor.fetchall()

    def insert_proveedor(self, nombre, ciudad, categoria, fecha_entrega, telefono, correo):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO proveedores (nombre, ciudad, categoria, fecha_entrega, telefono, correo)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (nombre, ciudad, categoria, fecha_entrega, telefono, correo))
            conn.commit()
            return cursor.lastrowid

    # --- Métodos para Colaboradores ---
    def get_colaboradores(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, nombre, cargo, sueldo, horario, telefono FROM colaboradores")
            return cursor.fetchall()

    def insert_colaborador(self, nombre, cargo, sueldo, horario, telefono):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO colaboradores (nombre, cargo, sueldo, horario, telefono)
                VALUES (?, ?, ?, ?, ?)
            """, (nombre, cargo, sueldo, horario, telefono))
            conn.commit()
            return cursor.lastrowid

    def update_colaborador_sueldo(self, colaborador_id, nuevo_sueldo):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE colaboradores SET sueldo = ? WHERE id = ?", (nuevo_sueldo, colaborador_id))
            conn.commit()

    # --- Métodos para Facturas y Ventas ---
    def get_facturas(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, cliente_id, producto_id, cantidad, total, fecha, metodo_pago FROM facturas")
            return cursor.fetchall()

    def insert_factura(self, cliente_id, producto_id, cantidad, total, fecha, metodo_pago):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO facturas (cliente_id, producto_id, cantidad, total, fecha, metodo_pago)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (cliente_id, producto_id, cantidad, total, fecha, metodo_pago))
            conn.commit()
            return cursor.lastrowid

    def insert_detalle_factura(self, factura_id, producto_id, cantidad, subtotal):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO detalles_factura (factura_id, producto_id, cantidad, subtotal)
                VALUES (?, ?, ?, ?)
            """, (factura_id, producto_id, cantidad, subtotal))
            conn.commit()
            return cursor.lastrowid

    def insert_venta_colaborador(self, colaborador_id, factura_id, comision):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO ventas_colaborador (colaborador_id, factura_id, comision)
                VALUES (?, ?, ?)
            """, (colaborador_id, factura_id, comision))
            conn.commit()
            return cursor.lastrowid

    def get_detalles_factura(self, factura_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, producto_id, cantidad, subtotal
                FROM detalles_factura
                WHERE factura_id = ?
            """, (factura_id,))
            return cursor.fetchall()

