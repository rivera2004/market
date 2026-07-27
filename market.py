#SISTEMA DE VENTAS MARKET

class EntidadBase:
    def __init__(self, id_entidad, nombre):
        self.__id_entidad = id_entidad
        self.__nombre = nombre

    def get_id_entidad(self):
        return self.__id_entidad

    def get_nombre(self):
        return self.__nombre

    def mostrar_info(self):
        # This method will be overridden by subclasses for specific details
        return f"ID: {self.__id_entidad}, Nombre: {self.__nombre}"


class Producto(EntidadBase):
    def __init__(self, id_producto, nombre, categoria, marca, precio, stock, fecha):
        super().__init__(id_producto, nombre)
        self.__categoria = categoria
        self.__marca = marca
        self.__precio = precio
        self.__stock = stock
        self.__fecha = fecha

    # Getters
    def get_categoria(self):
        return self.__categoria

    def get_marca(self):
        return self.__marca

    def get_precio(self):
        return self.__precio

    def get_stock(self):
        return self.__stock

    def get_fecha(self):
        return self.__fecha

    # Setters
    def set_precio(self, nuevo_precio):
        if nuevo_precio > 0:
            self.__precio = nuevo_precio
        else:
            print("El precio debe ser positivo.")

    def set_stock(self, nuevo_stock):
        if nuevo_stock >= 0:
            self.__stock = nuevo_stock
        else:
            print("El stock no puede ser negativo.")

    # Encapsulated methods using private attributes
    def actualizar_stock(self, cantidad):
        self.set_stock(self.__stock + cantidad)

    def aplicar_descuento(self, porcentaje):
        if 0 <= porcentaje <= 100:
            self.set_precio(self.__precio - self.__precio * (porcentaje / 100))
        else:
            print("El porcentaje de descuento debe estar entre 0 y 100.")

    # Polymorphic method
    def mostrar_info(self):
        return (f"  Producto ID: {self.get_id_entidad()}, Nombre: {self.get_nombre()}, Categoría: {self.get_categoria()}, "
                f"Marca: {self.get_marca()}, Precio: {self.get_precio()}, Stock: {self.get_stock()}, "
                f"Fecha: {self.get_fecha()}")


class Cliente(EntidadBase):
    def __init__(self, cedula, nombre, apellido, edad, direccion, telefono, correo):
        super().__init__(cedula, nombre)
        self.__apellido = apellido
        self.__edad = edad
        self.__direccion = direccion
        self.__telefono = telefono
        self.__correo = correo

    # Getters
    def get_apellido(self):
        return self.__apellido

    def get_edad(self):
        return self.__edad

    def get_direccion(self):
        return self.__direccion

    def get_telefono(self):
        return self.__telefono

    def get_correo(self):
        return self.__correo

    # Setters
    def set_direccion(self, nueva_direccion):
        self.__direccion = nueva_direccion

    def set_telefono(self, nuevo_telefono):
        self.__telefono = nuevo_telefono

    # Polymorphic method
    def mostrar_info(self):
        return (f"  Cliente Cédula: {self.get_id_entidad()}, Nombre: {self.get_nombre()} {self.get_apellido()}, "
                f"Edad: {self.get_edad()}, Dirección: {self.get_direccion()}, Teléfono: {self.get_telefono()}, "
                f"Correo: {self.get_correo()}")


class Proveedor(EntidadBase):
    def __init__(self, id_proveedor, ciudad, nombre, categoria, fecha_entrega, telefono, correo):
        super().__init__(id_proveedor, nombre)
        self.__ciudad = ciudad
        self.__categoria = categoria
        self.__fecha_entrega = fecha_entrega
        self.__telefono = telefono
        self.__correo = correo

    # Getters
    def get_ciudad(self):
        return self.__ciudad

    def get_categoria(self):
        return self.__categoria

    def get_fecha_entrega(self):
        return self.__fecha_entrega

    def get_telefono(self):
        return self.__telefono

    def get_correo(self):
        return self.__correo

    # Setters
    def set_fecha_entrega(self, nueva_fecha):
        self.__fecha_entrega = nueva_fecha

    def set_categoria(self, nueva_categoria):
        self.__categoria = nueva_categoria

    # Polymorphic method
    def mostrar_info(self):
        return (f"  Proveedor ID: {self.get_id_entidad()}, Nombre: {self.get_nombre()}, Ciudad: {self.get_ciudad()}, "
                f"Categoría: {self.get_categoria()}, Fecha de Entrega: {self.get_fecha_entrega()}, "
                f"Teléfono: {self.get_telefono()}, Correo: {self.get_correo()}")


class Colaborador(EntidadBase):
    def __init__(self, id_colaborador, nombre, cargo, sueldo, horario, telefono):
        super().__init__(id_colaborador, nombre)
        self.__cargo = cargo
        self.__sueldo = sueldo
        self.__horario = horario
        self.__telefono = telefono

    # Getters
    def get_cargo(self):
        return self.__cargo

    def get_sueldo(self):
        return self.__sueldo

    def get_horario(self):
        return self.__horario

    def get_telefono(self):
        return self.__telefono

    # Setters
    def set_sueldo(self, nuevo_sueldo):
        if nuevo_sueldo > 0:
            self.__sueldo = nuevo_sueldo
        else:
            print("El sueldo debe ser positivo.")

    def set_horario(self, nuevo_horario):
        self.__horario = nuevo_horario

    # Encapsulated methods using private attributes
    def aumentar_sueldo(self, incremento):
        self.set_sueldo(self.__sueldo + incremento)

    # Polymorphic method
    def mostrar_info(self):
        return (f"  Colaborador ID: {self.get_id_entidad()}, Nombre: {self.get_nombre()}, Cargo: {self.get_cargo()}, "
                f"Sueldo: {self.get_sueldo()}, Horario: {self.get_horario()}, Teléfono: {self.get_telefono()}")


class Factura:
    def __init__(self, id_factura, cliente_obj, producto_obj=None, cantidad=0, fecha="", metodo_pago=""):
        self.__id_factura = id_factura
        self.__cliente = cliente_obj
        self.__producto = producto_obj
        self.__cantidad = cantidad
        self.__total = 0.0
        self.__fecha = fecha
        self.__metodo_pago = metodo_pago
        self.__detalles = []  # Lista de DetalleFactura para multi-producto

    # Getters
    def get_id_factura(self):
        return self.__id_factura

    def get_cliente(self):
        return self.__cliente

    def get_producto(self):
        return self.__producto

    def get_cantidad(self):
        return self.__cantidad

    def get_total(self):
        return self.__total

    def get_fecha(self):
        return self.__fecha

    def get_metodo_pago(self):
        return self.__metodo_pago

    def get_detalles(self):
        return self.__detalles

    # Setters
    def set_metodo_pago(self, nuevo_metodo):
        self.__metodo_pago = nuevo_metodo

    def set_total(self, nuevo_total):
        if nuevo_total >= 0:
            self.__total = nuevo_total
        else:
            print("El total no puede ser negativo.")

    def agregar_detalle(self, detalle_obj):
        self.__detalles.append(detalle_obj)

    # Encapsulated methods
    def calcular_total(self):
        if self.__detalles:
            total_sum = sum(d.get_subtotal() for d in self.__detalles)
            self.set_total(total_sum)
        elif self.__producto and self.__cantidad > 0:
            self.set_total(self.__producto.get_precio() * self.__cantidad)
        else:
            print("No se puede calcular el total. Producto o cantidad inválidos.")

    def mostrar_factura(self):
        lineas_items = ""
        if self.__detalles:
            lineas_items = "\n".join([
                f"    - {d.get_producto().get_nombre()} x{d.get_cantidad()} @ ${d.get_producto().get_precio():.2f} = ${d.get_subtotal():.2f}"
                for d in self.__detalles
            ])
        elif self.__producto:
            lineas_items = f"    - {self.get_producto().get_nombre()} x{self.get_cantidad()} = ${self.get_total():.2f}"

        cliente_nombre = f"{self.get_cliente().get_nombre()} {self.get_cliente().get_apellido()}" if self.get_cliente() else "N/A"

        return (
            f"  ================ FACTURA DE VENTA ================\n" +
            f"  ID Factura   : #{self.get_id_factura()}\n" +
            f"  Fecha        : {self.get_fecha()}\n" +
            f"  Método Pago  : {self.get_metodo_pago()}\n" +
            f"  Cliente      : {cliente_nombre}\n" +
            f"  --------------------------------------------------\n" +
            f"  ÍTEMS ADQUIRIDOS:\n" +
            f"{lineas_items}\n" +
            f"  --------------------------------------------------\n" +
            f"  TOTAL A PAGAR: ${self.get_total():.2f}\n" +
            f"  =================================================="
        )


class DetalleFactura:
    def __init__(self, id_detalle, factura_obj, producto_obj, cantidad):
        self.__id_detalle = id_detalle
        self.__factura = factura_obj  # Store the factura object
        self.__producto = producto_obj  # Store the product object
        self.__cantidad = cantidad
        self.__subtotal = 0  # Initialize subtotal to 0, calculate later

    # Getters
    def get_id_detalle(self):
        return self.__id_detalle

    def get_factura(self):
        return self.__factura

    def get_producto(self):
        return self.__producto

    def get_cantidad(self):
        return self.__cantidad

    def get_subtotal(self):
        return self.__subtotal

    # Setters
    def set_subtotal(self, nuevo_subtotal):
        if nuevo_subtotal >= 0:
            self.__subtotal = nuevo_subtotal
        else:
            print("El subtotal no puede ser negativo.")

    # Encapsulated methods
    def calcular_subtotal(self):
        if self.__producto and self.__cantidad > 0:
            self.set_subtotal(self.__producto.get_precio() * self.__cantidad)
        else:
            print("No se puede calcular el subtotal. Producto o cantidad inválidos.")

    def mostrar_detalle(self):
        return (f"  Detalle Factura ID: {self.get_id_detalle()}, Factura ID: {self.get_factura().get_id_factura()}, "
                f"Producto: {self.get_producto().get_nombre()}, Cantidad: {self.get_cantidad()}, "
                f"Subtotal: {self.get_subtotal()}")


class ProductoProveedor:
    def __init__(self, id_relacion, producto_obj, proveedor_obj, precio, fecha_suministro):
        self.__id_relacion = id_relacion
        self.__producto = producto_obj  # Store product object
        self.__proveedor = proveedor_obj  # Store proveedor object
        self.__precio = precio
        self.__fecha_suministro = fecha_suministro

    # Getters
    def get_id_relacion(self):
        return self.__id_relacion

    def get_producto(self):
        return self.__producto

    def get_proveedor(self):
        return self.__proveedor

    def get_precio(self):
        return self.__precio

    def get_fecha_suministro(self):
        return self.__fecha_suministro

    # Setters
    def set_precio(self, nuevo_precio):
        if nuevo_precio > 0:
            self.__precio = nuevo_precio
        else:
            print("El precio debe ser positivo.")

    # Encapsulated methods
    def actualizar_precio_compra(self, nuevo_precio):
        self.set_precio(nuevo_precio)

    def mostrar_relacion(self):
        return (f"  Relación Producto-Proveedor ID: {self.get_id_relacion()}, "
                f"Producto: {self.get_producto().get_nombre()}, Proveedor: {self.get_proveedor().get_nombre()}, "
                f"Precio: {self.get_precio()}, Fecha Suministro: {self.get_fecha_suministro()}")


class VentaColaborador:
    def __init__(self, id_venta_colaborador, colaborador_obj, factura_obj, comision):
        self.__id_venta_colaborador = id_venta_colaborador
        self.__colaborador = colaborador_obj  # Store colaborador object
        self.__factura = factura_obj  # Store factura object
        self.__comision = comision

    # Getters
    def get_id_venta_colaborador(self):
        return self.__id_venta_colaborador

    def get_colaborador(self):
        return self.__colaborador

    def get_factura(self):
        return self.__factura

    def get_comision(self):
        return self.__comision

    # Setters
    def set_comision(self, nueva_comision):
        if nueva_comision >= 0:
            self.__comision = nueva_comision
        else:
            print("La comisión no puede ser negativa.")

    # Encapsulated methods
    def calcular_comision(self, porcentaje_total):
        if 0 <= porcentaje_total <= 100 and self.__factura and self.__factura.get_total() is not None:
            self.set_comision(self.__factura.get_total() * (porcentaje_total / 100))
        else:
            print("Porcentaje de comisión inválido o factura sin total calculado.")

    def mostrar_ventas(self):
        return (f"  Venta Colaborador ID: {self.get_id_venta_colaborador()}, "
                f"Colaborador: {self.get_colaborador().get_nombre()}, Factura ID: {self.get_factura().get_id_factura()}, "
                f"Comisión: {self.get_comision()}")


class ClienteProducto:
    def __init__(self, id_relacion, cliente_obj, producto_obj, fecha_compra):
        self.__id_relacion = id_relacion
        self.__cliente = cliente_obj  # Store client object
        self.__producto = producto_obj  # Store product object
        self.__fecha_compra = fecha_compra

    # Getters
    def get_id_relacion(self):
        return self.__id_relacion

    def get_cliente(self):
        return self.__cliente

    def get_producto(self):
        return self.__producto

    def get_fecha_compra(self):
        return self.__fecha_compra

    def mostrar_compra(self):
        return (f"  Compra ID: {self.get_id_relacion()}, Cliente: {self.get_cliente().get_nombre()}, "
                f"Producto: {self.get_producto().get_nombre()}, Fecha de Compra: {self.get_fecha_compra()}")


# --- Demostraciones actualizadas con Encapsulamiento Abierto y Privado, Herencia y Polimorfismo ---

if __name__ == "__main__":
    # Crear un producto
    print("\n--- Demostración de Producto (Encapsulamiento) ---")
    producto1 = Producto(1, "Laptop", "Electrónica", "Dell", 1200, 10, "2026-05-26")
    print("Producto creado inicialmente:")
    print(producto1.mostrar_info())
    producto1.aplicar_descuento(10) # Using encapsulated method
    print("Producto después de aplicar descuento:")
    print(producto1.mostrar_info())
    print(f"Precio del producto usando getter: {producto1.get_precio()}")

    # Crear un cliente
    print("\n--- Demostración de Cliente (Encapsulamiento e Herencia) ---")
    cliente1 = Cliente(101, "Andrés", "Ramírez", 25, "Machala", 987654321, "andres@mail.com")
    print("Cliente creado inicialmente:")
    print(cliente1.mostrar_info()) # Polymorphic call
    cliente1.set_direccion("Guayaquil") # Using setter
    print("Cliente después de actualizar dirección:")
    print(cliente1.mostrar_info())
    print(f"Dirección del cliente usando getter: {cliente1.get_direccion()}")

    # Crear un proveedor
    print("\n--- Demostración de Proveedor (Encapsulamiento e Herencia) ---")
    proveedor1 = Proveedor(201, "Quito", "TechSupplier", "Electrónica", "2026-06-01", 123456789, "proveedor@mail.com")
    print("Proveedor creado inicialmente:")
    print(proveedor1.mostrar_info()) # Polymorphic call
    proveedor1.set_fecha_entrega("2026-06-10") # Using setter
    print("Proveedor después de cambiar fecha de entrega:")
    print(proveedor1.mostrar_info())

    # Crear un colaborador
    print("\n--- Demostración de Colaborador (Encapsulamiento e Herencia) ---")
    colaborador1 = Colaborador(301, "María", "Vendedora", 800, "08:00-16:00", 5551234)
    print("Colaborador creado inicialmente:")
    print(colaborador1.mostrar_info()) # Polymorphic call
    colaborador1.aumentar_sueldo(100) # Using encapsulated method
    print("Colaborador después de aumentar sueldo:")
    print(colaborador1.mostrar_info())

    # Demostración de Polimorfismo con EntidadBase
    print("\n--- Demostración de Polimorfismo ---")
    entidades = [cliente1, proveedor1, colaborador1, producto1]
    for entidad in entidades:
        print(f"Tipo: {type(entidad).__name__} - {entidad.mostrar_info()}")

    # Crear una factura (usando objetos directamente)
    print("\n--- Demostración de Factura (Encapsulamiento) ---")
    factura1 = Factura(401, cliente1, producto1, 2, "2026-05-26", "Tarjeta")
    factura1.calcular_total() # Using encapsulated method
    print("Factura creada y total calculado:")
    print(factura1.mostrar_factura())
    print(f"Total de factura usando getter: {factura1.get_total()}")

    # Crear detalle de factura
    print("\n--- Demostración de Detalle de Factura (Encapsulamiento) ---")
    detalle1 = DetalleFactura(501, factura1, producto1, 2)
    detalle1.calcular_subtotal() # Using encapsulated method
    print("Detalle de factura creado y subtotal calculado:")
    print(detalle1.mostrar_detalle())

    # Relación producto-proveedor
    print("\n--- Demostración de Relación Producto-Proveedor (Encapsulamiento) ---")
    relacion1 = ProductoProveedor(601, producto1, proveedor1, 950, "2026-05-20")
    print("Relación producto-proveedor creada inicialmente:")
    print(relacion1.mostrar_relacion())
    relacion1.actualizar_precio_compra(900) # Using encapsulated method
    print("Relación producto-proveedor después de actualizar precio de compra:")
    print(relacion1.mostrar_relacion())

    # Venta colaborador
    print("\n--- Demostración de Venta Colaborador (Encapsulamiento) ---")
    venta1 = VentaColaborador(701, colaborador1, factura1, 50) # Initial commission doesn't matter much now
    print("Venta colaborador creada inicialmente:")
    print(venta1.mostrar_ventas())
    venta1.calcular_comision(5) # Calculate 5% of factura total
    print("Venta colaborador después de calcular comisión:")
    print(venta1.mostrar_ventas())

    # Relación cliente-producto
    print("\n--- Demostración de Compra Cliente-Producto (Encapsulamiento) ---")
    compra1 = ClienteProducto(801, cliente1, producto1, "2026-05-26")
    print("Compra cliente-producto creada:")
    print(compra1.mostrar_compra())