from base_datos import base_datos
from appJar import gui

datos = ['localhost', 'root', 'unipoli1', 'punto_venta']

campos_db = ['id', 'nombre_product', 'precio_venta', 'precio_compra', 'cantidad'] 
campos_in = ['nombre_product', 'precio_venta', 'precio_compra', 'cantidad']
tabla = "inventario"

bd = base_datos(datos)
app = gui()


def presionar(btn):
    row = app.getTableRow("table_data", btn)
    app.setEntry("ID", row[0])
    app.setEntry("Producto", row[1])
    app.setEntry("Precio de Venta", row[2])
    app.setEntry("Precio de compra", row[3])
    app.setEntry("Cantidad", row[4])

def actualizat_tabla():
    
    inventario_data = bd.leer_registro(tabla)
    ventas_data = bd.leer_registro("ventas")
    
    app.replaceAllTableRows("table_data", inventario_data, deleteHeader=False)
    app.replaceAllTableRows("ReporteInventario", inventario_data, deleteHeader=False)
    app.replaceAllTableRows("ReporteVentas", ventas_data, deleteHeader=False)

def crud(btn):
    match btn:
        case "Save":
            valores = app.getAllEntries()
            registros = [valores['Producto'], valores['Precio de Venta'], valores['Precio de compra'], valores['Cantidad']]
            bd.crear_registro(campos_in, tabla, registros) 
            
            actualizat_tabla()
            app.clearAllEntries()
            app.infoBox("Info", "Registro guardado")

        case "Delete":
            id_prod = app.getEntry("ID")
            bd.borrar_registro(id_prod, tabla)
            app.infoBox("Info", "Registro eliminado")
            actualizat_tabla()

        case "Query":
            actualizat_tabla()

        case "Update":
            valores = app.getAllEntries()
            registros = [valores['Producto'], valores['Precio de Venta'], valores['Precio de compra'], valores['Cantidad'], valores['ID']]
            
            bd.actualizar_registro(tabla, registros, campos_db) 
            
            actualizat_tabla()
            app.clearAllEntries()
            app.infoBox("Info", "Registro actualizado")

def registrar_venta(btn):
    try:
        id_prod = app.getEntry("ID Producto Venta")
        cantidad_vender = int(app.getEntry("Cantidad a Vender"))
        
        if not id_prod or cantidad_vender <= 0:
            app.infoBox("Error", "ID o Cantidad no válidos.")
            return
            
        producto = bd.obtener_producto_venta(id_prod)
        
        if producto is None:
            app.infoBox("Error", "ID de Producto no encontrado en inventario.")
            return

        nombre_prod, precio_unitario, stock_actual = producto
        
        if stock_actual < cantidad_vender:
            app.infoBox("Error", f"Stock insuficiente para {nombre_prod}. Disponible: {stock_actual}")
            return
            
        total_venta = cantidad_vender * precio_unitario
        
        bd.realizar_venta(id_prod, nombre_prod, cantidad_vender, precio_unitario, total_venta, stock_actual)
        
        app.infoBox("Venta Exitosa", f"Venta de {nombre_prod} registrada. Total: ${total_venta:.2f}")
        app.clearAllEntries()
        app.setEntry("ID Producto Venta", "")
        app.setEntry("Cantidad a Vender", "")
        actualizat_tabla()

    except ValueError:
        app.infoBox("Error", "Asegúrate de que la Cantidad a Vender sea un número entero válido.")

app.setTitle("Punto de Venta")
app.startTabbedFrame("Punto de Venta")


app.startTab("Inventario")
app.addLabel( "--- INVENTARIO ---")
app.addLabelEntry("ID")
app.addLabelEntry("Producto")
app.addLabelEntry("Precio de Venta")
app.addLabelEntry("Precio de compra")
app.addLabelEntry("Cantidad")
app.addButtons(["Save", "Delete", "Query", "Update"], crud)

app.addTable("table_data", [["ID", "Producto", "Precio de Venta", "Precio de compra", "Cantidad"]], action=presionar, rowHeader=False)

app.stopTab()


app.startTab("Ventas")
app.addLabel("--- VENTAs ---")
app.addLabelEntry("ID Producto Venta") 
app.addLabelEntry("Cantidad a Vender")
app.addButtons(["Registrar Venta"], registrar_venta)
app.stopTab()


app.startTab("Reportes")
app.addLabel("--- INVENTARIO REPORTE ---")
app.addTable("ReporteInventario", [["ID", "Producto", "Precio de Venta", "Precio de compra", "Cantidad"]], action=None, rowHeader=False)

app.addHorizontalSeparator()

app.addLabel("--- VENTAS REGISTRADAS ---")
app.addTable("ReporteVentas", [["ID Venta", "Producto", "Cantidad", "Precio Unitario", "Fecha", "Total"]], action=None, rowHeader=False)

app.stopTab()
app.stopTabbedFrame()


actualizat_tabla()

app.go()