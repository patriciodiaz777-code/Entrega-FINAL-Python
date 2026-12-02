import sqlite3
from colorama import Fore, Style, init

# Reseteo Color
init(autoreset=True)

# --- CONFIGURACIÓN ---
RUTA_DB = "inventario.db"
ANCHO = 50


# --- MENSAJES CON COLOR ---
def mostrar_exito(texto):
    print(Fore.GREEN + texto)


def mostrar_error(texto):
    print(Fore.RED + f"  [Error]: {texto}")


def mostrar_aviso(texto):
    print(Fore.YELLOW + texto)


def mostrar_titulo(texto):
    print(Fore.CYAN + Style.BRIGHT + texto.center(ANCHO))


# --- SQL ---
def ejecutar_consulta(sql, parametros=(), traer_datos=False):
    
    conexion = sqlite3.connect(RUTA_DB)
    try:
        cursor = conexion.cursor()
        cursor.execute(sql, parametros)

        if traer_datos:
            return cursor.fetchall()

        conexion.commit()
        return cursor.rowcount
    except sqlite3.Error as error:
        mostrar_error(f"Falló la base de datos: {error}")
        return [] if traer_datos else 0
    finally:
        conexion.close()


def crear_tabla():
    """Alta tabla productos."""
    sql = """
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            descripcion TEXT,
            cantidad INTEGER NOT NULL,
            precio REAL NOT NULL,
            categoria TEXT
        )
    """
    ejecutar_consulta(sql)


def obtener_producto_por_id(id_producto):
    """Muestra Fila del Produco."""
    resultado = ejecutar_consulta(
        "SELECT * FROM productos WHERE id = ?", (id_producto,), traer_datos=True
    )
    return resultado[0] if resultado else None


# --- VALIDACIONES ---

def armar_prompt(mensaje, actual):
    """Agrega el valor actual entre corchetes al texto que se le muestra al usuario."""
    if actual is None:
        return mensaje
    return mensaje.rstrip(": ") + f" [{actual}]: "


def pedir_texto(mensaje, mensaje_error, actual=None):
    """Pide un texto y repite hasta que no esté vacío."""
    texto = input(armar_prompt(mensaje, actual)).strip()
    if texto == "" and actual is not None:
        return actual
    while texto == "":
        mostrar_error(f"{mensaje_error}")
        texto = input(armar_prompt(mensaje, actual)).strip()
    return texto


def pedir_entero(mensaje, actual=None):
    """Pide un número entero positivo y repite hasta que sea válido."""
    texto = input(armar_prompt(mensaje, actual)).strip()
    if texto == "" and actual is not None:
        return actual
    while not texto.isdigit():
        mostrar_error("Ingresá solo números enteros positivos.")
        texto = input(armar_prompt(mensaje, actual)).strip()
        if texto == "" and actual is not None:
            return actual
    return int(texto)


def pedir_decimal(mensaje, actual=None):
    """Pide un precio (acepta coma o punto) y repite hasta que sea válido."""
    while True:
        texto = input(armar_prompt(mensaje, actual)).strip().replace(",", ".")
        if texto == "" and actual is not None:
            return actual
        try:
            numero = float(texto)
            if numero < 0:
                mostrar_error("El precio no puede ser negativo.")
                continue
            return numero
        except ValueError:
            mostrar_error("Ingresá un número válido (ej: 1500.50).")


# --- AUXILIARES DE PANTALLA ---
def mostrar_producto(prod):
    """Imprime un producto."""
    id_, nombre, descripcion, cantidad, precio, categoria = prod
    print(f"  • ID: {id_}")
    print(f"  • Nombre:      {nombre}")
    print(f"  • Descripción: {descripcion or '-'}")
    print(f"  • Cantidad:    {cantidad}")
    print(f"  • Precio:      ${precio:.2f}")
    print(f"  • Categoría:   {categoria or '-'}")
    print("-" * (ANCHO // 2))


def confirmar(mensaje):
    """Pregunta s/n. 's'=true."""
    respuesta = input(f"{mensaje} (s/n): ").strip().lower()
    while respuesta not in ("s", "n"):
        mostrar_error("Respondé con 's' o 'n'.")
        respuesta = input(f"{mensaje} (s/n): ").strip().lower()
    return respuesta == "s"


def pausa():
    print("\n" + "-" * ANCHO)
    input("Presioná ENTER para continuar...")


# --- OPCIÓN 1: AGREGAR PRODUCTO ---
def agregar_producto():
    mostrar_titulo("--- AGREGAR PRODUCTO ---")
    print()

    nombre = pedir_texto("• Nombre del producto: ", "El nombre no puede estar vacío.")
    descripcion = input("• Descripción (opcional): ").strip()
    cantidad = pedir_entero("• Cantidad disponible: ")
    precio = pedir_decimal("• Precio: ")
    categoria = pedir_texto("• Categoría del producto: ", "La categoría no puede estar vacía.")

    sql = """
        INSERT INTO productos (nombre, descripcion, cantidad, precio, categoria)
        VALUES (?, ?, ?, ?, ?)
    """
    filas = ejecutar_consulta(sql, (nombre, descripcion, cantidad, precio, categoria))
    if filas > 0:
        print()
        mostrar_exito("*** Producto agregado correctamente ***")


# --- OPCIÓN 2: MOSTRAR PRODUCTOS ---
def mostrar_productos():
    mostrar_titulo("--- LISTA DE PRODUCTOS ---")
    print()

    productos = ejecutar_consulta("SELECT * FROM productos ORDER BY id", traer_datos=True)

    if len(productos) == 0:
        mostrar_aviso("La lista de productos está vacía.")
    else:
        for prod in productos:
            mostrar_producto(prod)


# --- OPCIÓN 3: BUSCAR PRODUCTOS ---
def buscar_por_id():
    id_producto = pedir_entero("ID del producto a buscar: ")
    producto = obtener_producto_por_id(id_producto)

    print()
    if producto is None:
        mostrar_aviso(f"No existe un producto con ID {id_producto}.")
    else:
        mostrar_producto(producto)


def buscar_por_nombre():
    busqueda = pedir_texto(
        "Nombre del producto a buscar: ", "Ingresá un texto válido para buscar."
    ).lower()

    # LIKE con % busca el texto en cualquier parte del nombre
    resultados = ejecutar_consulta(
        "SELECT * FROM productos WHERE LOWER(nombre) LIKE ?",
        (f"%{busqueda}%",),
        traer_datos=True,
    )

    print()
    if len(resultados) == 0:
        mostrar_aviso("No se encontraron resultados para tu búsqueda.")
    else:
        for prod in resultados:
            mostrar_producto(prod)


def buscar_producto():
    mostrar_titulo("--- BUSCAR PRODUCTOS ---")
    print()
    print("    1. Buscar por ID")
    print("    2. Buscar por nombre")
    print()

    opcion = input("Elegí cómo buscar (1 o 2): ").strip()
    while opcion not in ("1", "2"):
        mostrar_error("Elegí 1 o 2.")
        opcion = input("Elegí cómo buscar (1 o 2): ").strip()
    print()

    if opcion == "1":
        buscar_por_id()
    else:
        buscar_por_nombre()


# --- OPCIÓN 4: ACTUALIZAR PRODUCTOS ---
def actualizar_producto():
    mostrar_titulo("--- ACTUALIZAR PRODUCTO ---")
    print()

    id_producto = pedir_entero("ID del producto a actualizar: ")
    producto = obtener_producto_por_id(id_producto)

    if producto is None:
        print()
        mostrar_aviso(f"No existe un producto con ID {id_producto}.")
        return

    print("\nDatos actuales:")
    mostrar_producto(producto)

    # Se separan los valores actuales para ofrecerlos como opción por defecto
    _, nombre, descripcion, cantidad, precio, categoria = producto

    mostrar_aviso("Presioná ENTER para mantener el valor actual.")
    print()
    nuevo_nombre = pedir_texto("• Nombre: ", "El nombre no puede estar vacío.", actual=nombre)
    nueva_descripcion = input(armar_prompt("• Descripción: ", descripcion or "-")).strip()
    if nueva_descripcion == "":
        nueva_descripcion = descripcion
    nueva_cantidad = pedir_entero("• Cantidad: ", actual=cantidad)
    nuevo_precio = pedir_decimal("• Precio: ", actual=precio)
    nueva_categoria = pedir_texto(
        "• Categoría: ", "La categoría no puede estar vacía.", actual=categoria or "-"
    )
    if nueva_categoria == "-" and not categoria:
        nueva_categoria = categoria

    sql = """
        UPDATE productos
        SET nombre = ?, descripcion = ?, cantidad = ?, precio = ?, categoria = ?
        WHERE id = ?
    """
    filas = ejecutar_consulta(
        sql,
        (nuevo_nombre, nueva_descripcion, nueva_cantidad, nuevo_precio, nueva_categoria, id_producto),
    )
    if filas > 0:
        print()
        mostrar_exito("*** Producto actualizado correctamente ***")


# --- OPCIÓN 5: ELIMINAR PRODUCTOS ---
def eliminar_producto():
    mostrar_titulo("--- ELIMINAR PRODUCTO ---")
    print()

    productos = ejecutar_consulta("SELECT * FROM productos ORDER BY id", traer_datos=True)

    if len(productos) == 0:
        mostrar_aviso("No hay productos registrados para eliminar.")
        return

    print("Productos disponibles:")
    for prod in productos:
        print(f"  {prod[0]}. {prod[1]} ({prod[5]}) - ${prod[4]:.2f}")
    print()

    
    ids_validos = [prod[0] for prod in productos]
    id_producto = pedir_entero("Ingresá el número (ID) del producto a eliminar: ")
    while id_producto not in ids_validos:
        mostrar_error("No existe un producto con ese ID.")
        id_producto = pedir_entero("Ingresá el número (ID) del producto a eliminar: ")

    # Se muestra el producto y se pide confirmacion
    seleccionado = next(prod for prod in productos if prod[0] == id_producto)
    nombre = seleccionado[1]
    print()
    mostrar_producto(seleccionado)
    if not confirmar("Seguro que querés eliminarlo?"):
        mostrar_aviso("Eliminación cancelada.")
        return

    filas = ejecutar_consulta("DELETE FROM productos WHERE id = ?", (id_producto,))
    if filas > 0:
        print()
        mostrar_exito(f"*** El producto '{nombre}' fue eliminado correctamente ***")


# --- OPCIÓN 6: REPORTE DE STOCK BAJO ---
def reporte_stock_bajo():
    mostrar_titulo("--- REPORTE DE STOCK BAJO ---")
    print()

    limite = pedir_entero("Mostrar productos con cantidad igual o inferior a: ")

    # <= incluye a los productos que tienen exactamente el límite
    resultados = ejecutar_consulta(
        "SELECT * FROM productos WHERE cantidad <= ? ORDER BY cantidad",
        (limite,),
        traer_datos=True,
    )

    print()
    if len(resultados) == 0:
        mostrar_aviso(f"No hay productos con cantidad igual o inferior a {limite}.")
    else:
        print(f"Productos con {limite} unidad(es) o menos: {len(resultados)}\n")
        for prod in resultados:
            mostrar_producto(prod)


# --- MENÚ PRINCIPAL ---
def mostrar_menu():
    print()
    print(Fore.MAGENTA + Style.BRIGHT + "=" * ANCHO)
    print(Fore.MAGENTA + Style.BRIGHT + "SISTEMA DE GESTIÓN DE PRODUCTOS".center(ANCHO))
    print(Fore.MAGENTA + Style.BRIGHT + "=" * ANCHO)
    print("""
    1. Agregar producto
    2. Mostrar productos
    3. Buscar producto
    4. Actualizar producto
    5. Eliminar producto
    6. Reporte de stock bajo
    0. Salir
    """)
    print("-" * ANCHO)


def main():
    crear_tabla()

    # Cada opción del menú apunta a su función
    acciones = {
        "1": agregar_producto,
        "2": mostrar_productos,
        "3": buscar_producto,
        "4": actualizar_producto,
        "5": eliminar_producto,
        "6": reporte_stock_bajo,
    }

    while True:
        mostrar_menu()
        opcion = input("Elegí una opción (del 0 al 6): ").strip()
        print()

        if opcion == "0":
            print(Fore.CYAN + "¡Gracias por usar nuestro sistema!")
            break
        elif opcion in acciones:
            acciones[opcion]()
        else:
            mostrar_aviso("Opción no válida. Por favor, intentá nuevamente.")

        pausa()


# Solo ejecuta main() si el archivo se corre directamente (no si se importa)
if __name__ == "__main__":
    main()