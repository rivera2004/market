import datetime
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext

from database import DatabaseManager
from market import (
    Producto, Cliente, Proveedor, Colaborador,
    Factura, DetalleFactura, ProductoProveedor, VentaColaborador, ClienteProducto
)


class MarketGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Ventas Market - GUI con SQLite3 (Auto-Increment)")
        self.root.geometry("1100x720")
        self.root.minsize(950, 600)

        # Inicializar Administrador de Base de Datos SQLite3
        self.db = DatabaseManager()

        # Estructuras de datos en memoria para almacenar las entidades
        self.productos = {}      # id -> Producto
        self.clientes = {}       # id -> Cliente
        self.proveedores = {}    # id -> Proveedor
        self.colaboradores = {}  # id -> Colaborador
        self.facturas = {}       # id -> Factura

        # Configuración de estilos
        self.setup_styles()

        # Crear contenedores de la interfaz (Notebook con Pestañas)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # Crear pestañas
        self.tab_productos = ttk.Frame(self.notebook)
        self.tab_clientes = ttk.Frame(self.notebook)
        self.tab_proveedores = ttk.Frame(self.notebook)
        self.tab_colaboradores = ttk.Frame(self.notebook)
        self.tab_ventas = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_productos, text=" 🛒 Productos ")
        self.notebook.add(self.tab_clientes, text=" 👤 Clientes ")
        self.notebook.add(self.tab_proveedores, text=" 🚚 Proveedores ")
        self.notebook.add(self.tab_colaboradores, text=" 👔 Colaboradores ")
        self.notebook.add(self.tab_ventas, text=" 🧾 Facturación y Ventas ")

        # Construir cada pestaña
        self.build_productos_tab()
        self.build_clientes_tab()
        self.build_proveedores_tab()
        self.build_colaboradores_tab()
        self.build_ventas_tab()

        # Cargar datos desde SQLite3
        self.cargar_datos_db()

        # Barra de estado
        self.status_var = tk.StringVar(value="Base de datos SQLite3 conectada. Sistema listo.")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief="sunken", anchor="w", padding=(5, 3))
        status_bar.pack(side="bottom", fill="x")

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        BG_COLOR = "#f4f6f9"
        PRIMARY_COLOR = "#2c3e50"
        ACCENT_COLOR = "#3498db"
        TEXT_COLOR = "#2c3e50"

        self.root.configure(bg=BG_COLOR)

        style.configure("TFrame", background=BG_COLOR)
        style.configure("TLabelframe", background=BG_COLOR, foreground=TEXT_COLOR, font=("Segoe UI", 10, "bold"))
        style.configure("TLabelframe.Label", background=BG_COLOR, foreground=TEXT_COLOR, font=("Segoe UI", 10, "bold"))
        style.configure("TLabel", background=BG_COLOR, foreground=TEXT_COLOR, font=("Segoe UI", 9))

        style.configure("TButton", font=("Segoe UI", 9, "bold"), background=PRIMARY_COLOR, foreground="white", padding=6)
        style.map("TButton", background=[("active", ACCENT_COLOR)])

        style.configure("TNotebook", background=BG_COLOR)
        style.configure("TNotebook.Tab", font=("Segoe UI", 10, "bold"), padding=[12, 6], background="#dcdcdc")
        style.map("TNotebook.Tab", background=[("selected", PRIMARY_COLOR)], foreground=[("selected", "white")])

        style.configure("Treeview", font=("Segoe UI", 9), rowheight=26)
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"), background=PRIMARY_COLOR, foreground="white")
        style.map("Treeview.Heading", background=[("active", ACCENT_COLOR)])

    def cargar_datos_db(self):
        # 1. Cargar Productos
        self.productos.clear()
        for row in self.db.get_productos():
            p_id, nombre, cat, marca, precio, stock, fecha = row
            prod = Producto(p_id, nombre, cat, marca, precio, stock, fecha)
            self.productos[p_id] = prod
        self.listar_productos()

        # 2. Cargar Clientes
        self.clientes.clear()
        for row in self.db.get_clientes():
            c_id, cedula, nombre, apellido, edad, direccion, telefono, correo = row
            cli = Cliente(c_id, nombre, apellido, edad, direccion, telefono, correo)
            cli._cedula = cedula
            self.clientes[c_id] = cli
        self.listar_clientes()

        # 3. Cargar Proveedores
        self.proveedores.clear()
        for row in self.db.get_proveedores():
            pr_id, nombre, ciudad, cat, fecha, tel, correo = row
            prov = Proveedor(pr_id, ciudad, nombre, cat, fecha, tel, correo)
            self.proveedores[pr_id] = prov
        self.listar_proveedores()

        # 4. Cargar Colaboradores
        self.colaboradores.clear()
        for row in self.db.get_colaboradores():
            col_id, nombre, cargo, sueldo, horario, tel = row
            colab = Colaborador(col_id, nombre, cargo, sueldo, horario, tel)
            self.colaboradores[col_id] = colab
        self.listar_colaboradores()

        # 5. Cargar Facturas
        self.facturas.clear()
        for i in self.tree_facturas.get_children():
            self.tree_facturas.delete(i)

        for row in self.db.get_facturas():
            f_id, cliente_id, producto_id, cantidad, total, fecha, metodo_pago = row
            cliente_obj = self.clientes.get(cliente_id)
            producto_obj = self.productos.get(producto_id)

            if cliente_obj and producto_obj:
                fact = Factura(f_id, cliente_obj, producto_obj, cantidad, fecha, metodo_pago)
                fact.set_total(total)
                self.facturas[f_id] = fact

                self.tree_facturas.insert("", "end", values=(
                    f_id,
                    f"{cliente_obj.get_nombre()} {cliente_obj.get_apellido()}",
                    producto_obj.get_nombre(),
                    cantidad,
                    metodo_pago,
                    f"${total:.2f}",
                    fecha
                ))

        self.actualizar_combos_ventas()

    # -------------------------------------------------------------------------
    # TAB 1: PRODUCTOS
    # -------------------------------------------------------------------------
    def build_productos_tab(self):
        form_frame = ttk.LabelFrame(self.tab_productos, text=" Registrar Nuevo Producto (ID Automático) ")
        form_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(form_frame, text="Nombre:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.ent_prod_nombre = ttk.Entry(form_frame, width=20)
        self.ent_prod_nombre.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(form_frame, text="Categoría:").grid(row=0, column=2, sticky="w", padx=5, pady=5)
        self.ent_prod_cat = ttk.Entry(form_frame, width=18)
        self.ent_prod_cat.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(form_frame, text="Marca:").grid(row=0, column=4, sticky="w", padx=5, pady=5)
        self.ent_prod_marca = ttk.Entry(form_frame, width=15)
        self.ent_prod_marca.grid(row=0, column=5, padx=5, pady=5)

        ttk.Label(form_frame, text="Precio ($):").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.ent_prod_precio = ttk.Entry(form_frame, width=20)
        self.ent_prod_precio.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(form_frame, text="Stock:").grid(row=1, column=2, sticky="w", padx=5, pady=5)
        self.ent_prod_stock = ttk.Entry(form_frame, width=18)
        self.ent_prod_stock.grid(row=1, column=3, padx=5, pady=5)

        btn_add_prod = ttk.Button(form_frame, text="➕ Agregar Producto", command=self.agregar_producto)
        btn_add_prod.grid(row=0, column=6, rowspan=2, padx=15, pady=5, sticky="nesw")

        # Operaciones
        ops_frame = ttk.LabelFrame(self.tab_productos, text=" Acciones sobre Producto Seleccionado ")
        ops_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(ops_frame, text="Ajustar Stock (+/-):").grid(row=0, column=0, padx=5, pady=5)
        self.ent_stock_adjust = ttk.Entry(ops_frame, width=10)
        self.ent_stock_adjust.grid(row=0, column=1, padx=5, pady=5)
        btn_stock = ttk.Button(ops_frame, text="📦 Actualizar Stock", command=self.actualizar_stock_producto)
        btn_stock.grid(row=0, column=2, padx=5, pady=5)

        ttk.Label(ops_frame, text="Descuento (%):").grid(row=0, column=3, padx=15, pady=5)
        self.ent_desc = ttk.Entry(ops_frame, width=10)
        self.ent_desc.grid(row=0, column=4, padx=5, pady=5)
        btn_desc = ttk.Button(ops_frame, text="🏷️ Aplicar Descuento", command=self.aplicar_descuento_producto)
        btn_desc.grid(row=0, column=5, padx=5, pady=5)

        # Tabla
        cols = ("ID", "Nombre", "Categoría", "Marca", "Precio", "Stock", "Fecha")
        self.tree_prod = ttk.Treeview(self.tab_productos, columns=cols, show="headings", height=12)
        for c in cols:
            self.tree_prod.heading(c, text=c)
            self.tree_prod.column(c, anchor="center" if c in ("ID", "Stock", "Precio") else "w", width=120)

        scrollbar_prod = ttk.Scrollbar(self.tab_productos, orient="vertical", command=self.tree_prod.yview)
        self.tree_prod.configure(yscrollcommand=scrollbar_prod.set)
        self.tree_prod.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=5)
        scrollbar_prod.pack(side="right", fill="y", padx=(0, 10), pady=5)

    def listar_productos(self):
        for i in self.tree_prod.get_children():
            self.tree_prod.delete(i)
        for p in self.productos.values():
            self.tree_prod.insert("", "end", values=(
                p.get_id_entidad(),
                p.get_nombre(),
                p.get_categoria(),
                p.get_marca(),
                f"${p.get_precio():.2f}",
                p.get_stock(),
                p.get_fecha()
            ))

    def agregar_producto(self):
        try:
            nombre = self.ent_prod_nombre.get().strip()
            cat = self.ent_prod_cat.get().strip()
            marca = self.ent_prod_marca.get().strip()
            precio = float(self.ent_prod_precio.get().strip())
            stock = int(self.ent_prod_stock.get().strip())
            fecha = datetime.date.today().strftime("%Y-%m-%d")

            if not nombre or not cat or not marca:
                messagebox.showwarning("Atención", "Todos los campos de texto son obligatorios.")
                return

            # Insertar en SQLite (ID Auto-incrementable)
            auto_id = self.db.insert_producto(nombre, cat, marca, precio, stock, fecha)

            nuevo_prod = Producto(auto_id, nombre, cat, marca, precio, stock, fecha)
            self.productos[auto_id] = nuevo_prod
            self.listar_productos()
            self.actualizar_combos_ventas()
            self.status_var.set(f"Producto '{nombre}' agregado en SQLite con ID #{auto_id}.")

            self.ent_prod_nombre.delete(0, tk.END)
            self.ent_prod_cat.delete(0, tk.END)
            self.ent_prod_marca.delete(0, tk.END)
            self.ent_prod_precio.delete(0, tk.END)
            self.ent_prod_stock.delete(0, tk.END)
        except ValueError:
            messagebox.showerror("Error", "Asegúrese de ingresar números válidos para Precio y Stock.")

    def actualizar_stock_producto(self):
        selected = self.tree_prod.selection()
        if not selected:
            messagebox.showwarning("Atención", "Seleccione un producto de la tabla.")
            return
        item = self.tree_prod.item(selected[0])
        prod_id = item["values"][0]
        prod = self.productos.get(prod_id)

        try:
            cant = int(self.ent_stock_adjust.get().strip())
            nuevo_stock = prod.get_stock() + cant
            if nuevo_stock < 0:
                messagebox.showerror("Error", "El stock resultante no puede ser negativo.")
                return
            prod.set_stock(nuevo_stock)
            self.db.update_producto_stock(prod_id, nuevo_stock)
            self.listar_productos()
            self.actualizar_combos_ventas()
            self.ent_stock_adjust.delete(0, tk.END)
            self.status_var.set(f"Stock actualizado en SQLite para {prod.get_nombre()}. Nuevo stock: {prod.get_stock()}")
        except ValueError:
            messagebox.showerror("Error", "Ingrese una cantidad entera válida para el stock.")

    def aplicar_descuento_producto(self):
        selected = self.tree_prod.selection()
        if not selected:
            messagebox.showwarning("Atención", "Seleccione un producto de la tabla.")
            return
        item = self.tree_prod.item(selected[0])
        prod_id = item["values"][0]
        prod = self.productos.get(prod_id)

        try:
            porcentaje = float(self.ent_desc.get().strip())
            prod.aplicar_descuento(porcentaje)
            self.db.update_producto_precio(prod_id, prod.get_precio())
            self.listar_productos()
            self.actualizar_combos_ventas()
            self.ent_desc.delete(0, tk.END)
            self.status_var.set(f"Descuento de {porcentaje}% guardado en SQLite para {prod.get_nombre()}. Nuevo precio: ${prod.get_precio():.2f}")
        except ValueError:
            messagebox.showerror("Error", "Ingrese un porcentaje numérico válido.")

    # -------------------------------------------------------------------------
    # TAB 2: CLIENTES
    # -------------------------------------------------------------------------
    def build_clientes_tab(self):
        form_frame = ttk.LabelFrame(self.tab_clientes, text=" Registrar Nuevo Cliente (ID Automático) ")
        form_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(form_frame, text="Cédula:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.ent_cli_cedula = ttk.Entry(form_frame, width=15)
        self.ent_cli_cedula.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(form_frame, text="Nombre:").grid(row=0, column=2, sticky="w", padx=5, pady=5)
        self.ent_cli_nombre = ttk.Entry(form_frame, width=18)
        self.ent_cli_nombre.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(form_frame, text="Apellido:").grid(row=0, column=4, sticky="w", padx=5, pady=5)
        self.ent_cli_apellido = ttk.Entry(form_frame, width=18)
        self.ent_cli_apellido.grid(row=0, column=5, padx=5, pady=5)

        ttk.Label(form_frame, text="Edad:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.ent_cli_edad = ttk.Entry(form_frame, width=15)
        self.ent_cli_edad.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(form_frame, text="Dirección:").grid(row=1, column=2, sticky="w", padx=5, pady=5)
        self.ent_cli_dir = ttk.Entry(form_frame, width=18)
        self.ent_cli_dir.grid(row=1, column=3, padx=5, pady=5)

        ttk.Label(form_frame, text="Teléfono:").grid(row=1, column=4, sticky="w", padx=5, pady=5)
        self.ent_cli_tel = ttk.Entry(form_frame, width=18)
        self.ent_cli_tel.grid(row=1, column=5, padx=5, pady=5)

        ttk.Label(form_frame, text="Correo:").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        self.ent_cli_correo = ttk.Entry(form_frame, width=25)
        self.ent_cli_correo.grid(row=2, column=1, columnspan=3, sticky="w", padx=5, pady=5)

        btn_add_cli = ttk.Button(form_frame, text="➕ Registrar Cliente", command=self.agregar_cliente)
        btn_add_cli.grid(row=2, column=4, columnspan=2, padx=15, pady=5, sticky="ew")

        # Tabla de Clientes
        cols = ("ID", "Cédula", "Nombre", "Apellido", "Edad", "Dirección", "Teléfono", "Correo")
        self.tree_cli = ttk.Treeview(self.tab_clientes, columns=cols, show="headings", height=14)
        for c in cols:
            self.tree_cli.heading(c, text=c)
            self.tree_cli.column(c, anchor="center" if c in ("ID", "Cédula", "Edad", "Teléfono") else "w", width=110)

        scrollbar_cli = ttk.Scrollbar(self.tab_clientes, orient="vertical", command=self.tree_cli.yview)
        self.tree_cli.configure(yscrollcommand=scrollbar_cli.set)
        self.tree_cli.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=5)
        scrollbar_cli.pack(side="right", fill="y", padx=(0, 10), pady=5)

    def listar_clientes(self):
        for i in self.tree_cli.get_children():
            self.tree_cli.delete(i)
        for c in self.clientes.values():
            cedula_val = getattr(c, '_cedula', 'N/A')
            self.tree_cli.insert("", "end", values=(
                c.get_id_entidad(),
                cedula_val,
                c.get_nombre(),
                c.get_apellido(),
                c.get_edad(),
                c.get_direccion(),
                c.get_telefono(),
                c.get_correo()
            ))

    def agregar_cliente(self):
        try:
            cedula = self.ent_cli_cedula.get().strip()
            nombre = self.ent_cli_nombre.get().strip()
            apellido = self.ent_cli_apellido.get().strip()
            edad = int(self.ent_cli_edad.get().strip())
            direccion = self.ent_cli_dir.get().strip()
            telefono = self.ent_cli_tel.get().strip()
            correo = self.ent_cli_correo.get().strip()

            if not cedula or not nombre or not apellido or not direccion:
                messagebox.showwarning("Atención", "Complete los campos obligatorios del cliente.")
                return

            # Insertar en SQLite3 (ID Auto-incrementable)
            auto_id = self.db.insert_cliente(cedula, nombre, apellido, edad, direccion, telefono, correo)

            nuevo_cli = Cliente(auto_id, nombre, apellido, edad, direccion, telefono, correo)
            nuevo_cli._cedula = cedula
            self.clientes[auto_id] = nuevo_cli
            self.listar_clientes()
            self.actualizar_combos_ventas()
            self.status_var.set(f"Cliente '{nombre} {apellido}' registrado en SQLite con ID #{auto_id}.")

            self.ent_cli_cedula.delete(0, tk.END)
            self.ent_cli_nombre.delete(0, tk.END)
            self.ent_cli_apellido.delete(0, tk.END)
            self.ent_cli_edad.delete(0, tk.END)
            self.ent_cli_dir.delete(0, tk.END)
            self.ent_cli_tel.delete(0, tk.END)
            self.ent_cli_correo.delete(0, tk.END)
        except ValueError:
            messagebox.showerror("Error", "Edad debe ser un valor entero.")

    # -------------------------------------------------------------------------
    # TAB 3: PROVEEDORES
    # -------------------------------------------------------------------------
    def build_proveedores_tab(self):
        form_frame = ttk.LabelFrame(self.tab_proveedores, text=" Registrar Nuevo Proveedor (ID Automático) ")
        form_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(form_frame, text="Nombre:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.ent_prov_nombre = ttk.Entry(form_frame, width=18)
        self.ent_prov_nombre.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(form_frame, text="Ciudad:").grid(row=0, column=2, sticky="w", padx=5, pady=5)
        self.ent_prov_ciudad = ttk.Entry(form_frame, width=15)
        self.ent_prov_ciudad.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(form_frame, text="Categoría:").grid(row=0, column=4, sticky="w", padx=5, pady=5)
        self.ent_prov_cat = ttk.Entry(form_frame, width=15)
        self.ent_prov_cat.grid(row=0, column=5, padx=5, pady=5)

        ttk.Label(form_frame, text="Fecha Entrega:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.ent_prov_fecha = ttk.Entry(form_frame, width=18)
        self.ent_prov_fecha.insert(0, datetime.date.today().strftime("%Y-%m-%d"))
        self.ent_prov_fecha.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(form_frame, text="Teléfono:").grid(row=1, column=2, sticky="w", padx=5, pady=5)
        self.ent_prov_tel = ttk.Entry(form_frame, width=15)
        self.ent_prov_tel.grid(row=1, column=3, padx=5, pady=5)

        ttk.Label(form_frame, text="Correo:").grid(row=1, column=4, sticky="w", padx=5, pady=5)
        self.ent_prov_correo = ttk.Entry(form_frame, width=18)
        self.ent_prov_correo.grid(row=1, column=5, padx=5, pady=5)

        btn_add_prov = ttk.Button(form_frame, text="➕ Registrar Proveedor", command=self.agregar_proveedor)
        btn_add_prov.grid(row=2, column=4, columnspan=2, padx=15, pady=5, sticky="ew")

        # Tabla de Proveedores
        cols = ("ID", "Nombre", "Ciudad", "Categoría", "Fecha Entrega", "Teléfono", "Correo")
        self.tree_prov = ttk.Treeview(self.tab_proveedores, columns=cols, show="headings", height=14)
        for c in cols:
            self.tree_prov.heading(c, text=c)
            self.tree_prov.column(c, anchor="center" if c in ("ID", "Teléfono") else "w", width=120)

        scrollbar_prov = ttk.Scrollbar(self.tab_proveedores, orient="vertical", command=self.tree_prov.yview)
        self.tree_prov.configure(yscrollcommand=scrollbar_prov.set)
        self.tree_prov.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=5)
        scrollbar_prov.pack(side="right", fill="y", padx=(0, 10), pady=5)

    def listar_proveedores(self):
        for i in self.tree_prov.get_children():
            self.tree_prov.delete(i)
        for p in self.proveedores.values():
            self.tree_prov.insert("", "end", values=(
                p.get_id_entidad(),
                p.get_nombre(),
                p.get_ciudad(),
                p.get_categoria(),
                p.get_fecha_entrega(),
                p.get_telefono(),
                p.get_correo()
            ))

    def agregar_proveedor(self):
        nombre = self.ent_prov_nombre.get().strip()
        ciudad = self.ent_prov_ciudad.get().strip()
        cat = self.ent_prov_cat.get().strip()
        fecha = self.ent_prov_fecha.get().strip()
        tel = self.ent_prov_tel.get().strip()
        correo = self.ent_prov_correo.get().strip()

        if not nombre or not ciudad or not cat:
            messagebox.showwarning("Atención", "Complete los campos obligatorios del proveedor.")
            return

        # Insertar en SQLite3 (ID Auto-incrementable)
        auto_id = self.db.insert_proveedor(nombre, ciudad, cat, fecha, tel, correo)

        nuevo_prov = Proveedor(auto_id, ciudad, nombre, cat, fecha, tel, correo)
        self.proveedores[auto_id] = nuevo_prov
        self.listar_proveedores()
        self.status_var.set(f"Proveedor '{nombre}' guardado en SQLite con ID #{auto_id}.")

        self.ent_prov_nombre.delete(0, tk.END)
        self.ent_prov_ciudad.delete(0, tk.END)
        self.ent_prov_cat.delete(0, tk.END)
        self.ent_prov_tel.delete(0, tk.END)
        self.ent_prov_correo.delete(0, tk.END)

    # -------------------------------------------------------------------------
    # TAB 4: COLABORADORES
    # -------------------------------------------------------------------------
    def build_colaboradores_tab(self):
        form_frame = ttk.LabelFrame(self.tab_colaboradores, text=" Registrar Nuevo Colaborador (ID Automático) ")
        form_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(form_frame, text="Nombre:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.ent_col_nombre = ttk.Entry(form_frame, width=18)
        self.ent_col_nombre.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(form_frame, text="Cargo:").grid(row=0, column=2, sticky="w", padx=5, pady=5)
        self.ent_col_cargo = ttk.Entry(form_frame, width=15)
        self.ent_col_cargo.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(form_frame, text="Sueldo ($):").grid(row=0, column=4, sticky="w", padx=5, pady=5)
        self.ent_col_sueldo = ttk.Entry(form_frame, width=15)
        self.ent_col_sueldo.grid(row=0, column=5, padx=5, pady=5)

        ttk.Label(form_frame, text="Horario:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.ent_col_horario = ttk.Entry(form_frame, width=18)
        self.ent_col_horario.insert(0, "08:00-16:00")
        self.ent_col_horario.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(form_frame, text="Teléfono:").grid(row=1, column=2, sticky="w", padx=5, pady=5)
        self.ent_col_tel = ttk.Entry(form_frame, width=15)
        self.ent_col_tel.grid(row=1, column=3, padx=5, pady=5)

        btn_add_col = ttk.Button(form_frame, text="➕ Registrar Colaborador", command=self.agregar_colaborador)
        btn_add_col.grid(row=0, column=6, rowspan=2, padx=15, pady=5, sticky="nesw")

        # Acciones
        ops_frame = ttk.LabelFrame(self.tab_colaboradores, text=" Acciones sobre Colaborador Seleccionado ")
        ops_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(ops_frame, text="Incremento de Sueldo ($):").grid(row=0, column=0, padx=5, pady=5)
        self.ent_col_inc = ttk.Entry(ops_frame, width=12)
        self.ent_col_inc.grid(row=0, column=1, padx=5, pady=5)
        btn_inc = ttk.Button(ops_frame, text="💵 Aumentar Sueldo", command=self.aumentar_sueldo_colaborador)
        btn_inc.grid(row=0, column=2, padx=10, pady=5)

        # Tabla de Colaboradores
        cols = ("ID", "Nombre", "Cargo", "Sueldo", "Horario", "Teléfono")
        self.tree_col = ttk.Treeview(self.tab_colaboradores, columns=cols, show="headings", height=12)
        for c in cols:
            self.tree_col.heading(c, text=c)
            self.tree_col.column(c, anchor="center" if c in ("ID", "Sueldo", "Teléfono") else "w", width=120)

        scrollbar_col = ttk.Scrollbar(self.tab_colaboradores, orient="vertical", command=self.tree_col.yview)
        self.tree_col.configure(yscrollcommand=scrollbar_col.set)
        self.tree_col.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=5)
        scrollbar_col.pack(side="right", fill="y", padx=(0, 10), pady=5)

    def listar_colaboradores(self):
        for i in self.tree_col.get_children():
            self.tree_col.delete(i)
        for c in self.colaboradores.values():
            self.tree_col.insert("", "end", values=(
                c.get_id_entidad(),
                c.get_nombre(),
                c.get_cargo(),
                f"${c.get_sueldo():.2f}",
                c.get_horario(),
                c.get_telefono()
            ))

    def agregar_colaborador(self):
        try:
            nombre = self.ent_col_nombre.get().strip()
            cargo = self.ent_col_cargo.get().strip()
            sueldo = float(self.ent_col_sueldo.get().strip())
            horario = self.ent_col_horario.get().strip()
            tel = self.ent_col_tel.get().strip()

            if not nombre or not cargo:
                messagebox.showwarning("Atención", "Complete los campos obligatorios del colaborador.")
                return

            # Insertar en SQLite3 (ID Auto-incrementable)
            auto_id = self.db.insert_colaborador(nombre, cargo, sueldo, horario, tel)

            nuevo_col = Colaborador(auto_id, nombre, cargo, sueldo, horario, tel)
            self.colaboradores[auto_id] = nuevo_col
            self.listar_colaboradores()
            self.actualizar_combos_ventas()
            self.status_var.set(f"Colaborador '{nombre}' guardado en SQLite con ID #{auto_id}.")

            self.ent_col_nombre.delete(0, tk.END)
            self.ent_col_cargo.delete(0, tk.END)
            self.ent_col_sueldo.delete(0, tk.END)
            self.ent_col_tel.delete(0, tk.END)
        except ValueError:
            messagebox.showerror("Error", "Sueldo debe ser un valor numérico.")

    def aumentar_sueldo_colaborador(self):
        selected = self.tree_col.selection()
        if not selected:
            messagebox.showwarning("Atención", "Seleccione un colaborador de la tabla.")
            return
        item = self.tree_col.item(selected[0])
        col_id = item["values"][0]
        colab = self.colaboradores.get(col_id)

        try:
            inc = float(self.ent_col_inc.get().strip())
            colab.aumentar_sueldo(inc)
            self.db.update_colaborador_sueldo(col_id, colab.get_sueldo())
            self.listar_colaboradores()
            self.ent_col_inc.delete(0, tk.END)
            self.status_var.set(f"Sueldo actualizado en SQLite para {colab.get_nombre()}. Nuevo sueldo: ${colab.get_sueldo():.2f}")
        except ValueError:
            messagebox.showerror("Error", "Ingrese una cantidad numérica válida para el incremento.")

    # -------------------------------------------------------------------------
    # TAB 5: FACTURACIÓN Y VENTAS
    # -------------------------------------------------------------------------
    def build_ventas_tab(self):
        left_frame = ttk.Frame(self.tab_ventas)
        left_frame.pack(side="left", fill="both", expand=True, padx=5, pady=5)

        right_frame = ttk.LabelFrame(self.tab_ventas, text=" Vista Previa de Comprobante / Factura ")
        right_frame.pack(side="right", fill="both", expand=False, padx=5, pady=5)

        # Formulario de Facturación
        form_frame = ttk.LabelFrame(left_frame, text=" Generar Nueva Venta / Factura ")
        form_frame.pack(fill="x", padx=5, pady=5)

        ttk.Label(form_frame, text="Cliente:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.combo_cli = ttk.Combobox(form_frame, state="readonly", width=30)
        self.combo_cli.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(form_frame, text="Producto:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.combo_prod = ttk.Combobox(form_frame, state="readonly", width=30)
        self.combo_prod.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(form_frame, text="Vendedor / Colaborador:").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        self.combo_col = ttk.Combobox(form_frame, state="readonly", width=30)
        self.combo_col.grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(form_frame, text="Cantidad:").grid(row=3, column=0, sticky="w", padx=5, pady=5)
        self.ent_venta_cant = ttk.Entry(form_frame, width=12)
        self.ent_venta_cant.insert(0, "1")
        self.ent_venta_cant.grid(row=3, column=1, sticky="w", padx=5, pady=5)

        ttk.Label(form_frame, text="Método de Pago:").grid(row=4, column=0, sticky="w", padx=5, pady=5)
        self.combo_pago = ttk.Combobox(form_frame, state="readonly", values=["Efectivo", "Tarjeta", "Transferencia"], width=28)
        self.combo_pago.current(0)
        self.combo_pago.grid(row=4, column=1, padx=5, pady=5)

        btn_facturar = ttk.Button(form_frame, text="⚡ Generar Factura y Procesar Venta", command=self.procesar_venta)
        btn_facturar.grid(row=5, column=0, columnspan=2, padx=5, pady=10, sticky="ew")

        # Tabla de Historial
        table_frame = ttk.LabelFrame(left_frame, text=" Historial de Facturas Emitidas (SQLite) ")
        table_frame.pack(fill="both", expand=True, padx=5, pady=5)

        cols = ("ID Factura", "Cliente", "Producto", "Cant.", "Método", "Total", "Fecha")
        self.tree_facturas = ttk.Treeview(table_frame, columns=cols, show="headings", height=8)
        for c in cols:
            self.tree_facturas.heading(c, text=c)
            self.tree_facturas.column(c, anchor="center" if c in ("ID Factura", "Cant.", "Total", "Fecha") else "w", width=100)

        scrollbar_fact = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree_facturas.yview)
        self.tree_facturas.configure(yscrollcommand=scrollbar_fact.set)
        self.tree_facturas.pack(side="left", fill="both", expand=True, padx=(5, 0), pady=5)
        scrollbar_fact.pack(side="right", fill="y", padx=(0, 5), pady=5)

        # Texto del comprobante
        self.txt_factura = scrolledtext.ScrolledText(right_frame, width=42, height=30, font=("Consolas", 9))
        self.txt_factura.pack(fill="both", expand=True, padx=5, pady=5)

    def actualizar_combos_ventas(self):
        cli_list = [f"{c.get_id_entidad()} - {c.get_nombre()} {c.get_apellido()}" for c in self.clientes.values()]
        self.combo_cli["values"] = cli_list
        if cli_list:
            self.combo_cli.current(0)

        prod_list = [f"{p.get_id_entidad()} - {p.get_nombre()} (${p.get_precio():.2f} | Stock: {p.get_stock()})" for p in self.productos.values()]
        self.combo_prod["values"] = prod_list
        if prod_list:
            self.combo_prod.current(0)

        col_list = [f"{col.get_id_entidad()} - {col.get_nombre()} ({col.get_cargo()})" for col in self.colaboradores.values()]
        self.combo_col["values"] = col_list
        if col_list:
            self.combo_col.current(0)

    def procesar_venta(self):
        if not self.combo_cli.get() or not self.combo_prod.get() or not self.combo_col.get():
            messagebox.showwarning("Atención", "Debe seleccionar un cliente, producto y colaborador.")
            return

        try:
            cli_id = int(self.combo_cli.get().split(" - ")[0])
            prod_id = int(self.combo_prod.get().split(" - ")[0])
            col_id = int(self.combo_col.get().split(" - ")[0])
            cant = int(self.ent_venta_cant.get().strip())
            metodo_pago = self.combo_pago.get()

            if cant <= 0:
                messagebox.showwarning("Atención", "La cantidad debe ser mayor a 0.")
                return

            cliente_obj = self.clientes.get(cli_id)
            producto_obj = self.productos.get(prod_id)
            colaborador_obj = self.colaboradores.get(col_id)

            if producto_obj.get_stock() < cant:
                messagebox.showerror("Error de Stock", f"Stock insuficiente para {producto_obj.get_nombre()}. Stock actual: {producto_obj.get_stock()}")
                return

            # Descontar stock en objeto y en SQLite
            nuevo_stock = producto_obj.get_stock() - cant
            producto_obj.set_stock(nuevo_stock)
            self.db.update_producto_stock(prod_id, nuevo_stock)

            # Insertar Factura en SQLite (ID Auto-incrementable)
            fecha_hoy = datetime.date.today().strftime("%Y-%m-%d")
            total = producto_obj.get_precio() * cant

            factura_id = self.db.insert_factura(cli_id, prod_id, cant, total, fecha_hoy, metodo_pago)

            factura = Factura(factura_id, cliente_obj, producto_obj, cant, fecha_hoy, metodo_pago)
            factura.set_total(total)
            self.facturas[factura_id] = factura

            # Insertar DetalleFactura en SQLite
            self.db.insert_detalle_factura(factura_id, prod_id, cant, total)

            # Insertar VentaColaborador (comisión del 5%)
            comision = total * 0.05
            self.db.insert_venta_colaborador(col_id, factura_id, comision)

            # Refrescar tablas
            self.listar_productos()
            self.actualizar_combos_ventas()

            # Insertar en tabla de historial
            self.tree_facturas.insert("", "end", values=(
                factura_id,
                f"{cliente_obj.get_nombre()} {cliente_obj.get_apellido()}",
                producto_obj.get_nombre(),
                cant,
                metodo_pago,
                f"${total:.2f}",
                fecha_hoy
            ))

            # Mostrar comprobante en el cuadro de texto
            self.txt_factura.delete("1.0", tk.END)
            self.txt_factura.insert(tk.END, factura.mostrar_factura() + "\n\n")
            self.txt_factura.insert(tk.END, f"  Vendedor: {colaborador_obj.get_nombre()}\n")
            self.txt_factura.insert(tk.END, f"  Comisión Vendedor (5%): ${comision:.2f}\n")
            self.txt_factura.insert(tk.END, f"  -----------------\n")

            self.status_var.set(f"Factura #{factura_id} guardada en SQLite3. Total: ${total:.2f}")
            messagebox.showinfo("Venta Exitosa", f"Factura #{factura_id} registrada con éxito en SQLite3.")

        except ValueError:
            messagebox.showerror("Error", "Ingrese una cantidad válida.")


if __name__ == "__main__":
    root = tk.Tk()
    app = MarketGUI(root)
    root.mainloop()
