import mysql.connector

class base_datos:
    def __init__(self, datos):
        self.host=datos[0]
        self.user=datos[1]
        self.password=datos[2]
        self.database=datos[3]

    def conectar(self):
        return mysql.connector.connect(
            host=self.host,
            user=self.user,
            password=self.password,
            database=self.database
        )

    def crear_registro(self, campos, tabla, datos):
        conn = self.conectar()
        cursor = conn.cursor()
        cam = ", ".join(campos) 
        s = ", ".join(["%s"] * len(campos)) 
        
        sql = f"INSERT INTO {tabla} ({cam}) VALUES ({s})"
        
        cursor.execute(sql, datos)
        conn.commit()
        print("Se creó registro")
        cursor.close()
        conn.close()

    def leer_registro(self, tabla):
        conn = self.conectar()
        cursor = conn.cursor()
        cursor.execute(f"SELECT * FROM {tabla}")
        d = [datos for datos in cursor]
        cursor.close()
        conn.close()
        return d

    def borrar_registro(self, id_prod, tabla):
        conn = self.conectar()
        cursor = conn.cursor()
        sql = f"DELETE FROM {tabla} WHERE id = %s"
        cursor.execute(sql, (id_prod,))
        conn.commit()
        print("Se borró el registro")
        cursor.close()
        conn.close()

    def actualizar_registro(self, tabla, valores, campos):
        conn = self.conectar()
        cursor = conn.cursor()

        set_clause = ", ".join([c + " = %s" for c in campos[1:]])
        sql = f"UPDATE {tabla} SET {set_clause} WHERE id = %s"
        cursor.execute(sql, valores)
        
        conn.commit()
        print("Se actualizó el registro")
        cursor.close()
        conn.close()
        
    def obtener_producto_venta(self, id_prod):
        conn = self.conectar()
        cursor = conn.cursor()

        sql = "SELECT nombre_product, precio_venta, cantidad FROM inventario WHERE id = %s"
        cursor.execute(sql, (id_prod,))
        producto = cursor.fetchone()
        cursor.close()
        conn.close()
        return producto

    def realizar_venta(self, id_prod, nombre_prod, cantidad_vender, precio_unitario, total_venta, stock_actual):
        conn = self.conectar()
        cursor = conn.cursor()
        
        try:
            sql_insert = "INSERT INTO ventas (nombre_product, cantidad, precio_unitario, total) VALUES (%s, %s, %s, %s)"
            datos_venta = (nombre_prod, cantidad_vender, precio_unitario, total_venta)
            cursor.execute(sql_insert, datos_venta)
            
            nuevo_stock = stock_actual - cantidad_vender
            sql_update = "UPDATE inventario SET cantidad = %s WHERE id = %s"
            datos_update = (nuevo_stock, id_prod)
            cursor.execute(sql_update, datos_update)
            
            conn.commit()
            return True
            
        finally:
            cursor.close()
            conn.close()