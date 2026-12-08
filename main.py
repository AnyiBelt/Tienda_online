from flask import Flask, request, jsonify
from database import obtener_conexion
from product_tree import ArbolBTSProductos
from orderlist import Lista_pedidos

app = Flask(__name__)

arbol_productos = ArbolBTSProductos()
pedidos = Lista_pedidos()

@app.route("/productos", methods=["GET"])
def obtener_productos():
    try:
        productos=arbol_productos.obtener_todos_inorden()
        return jsonify(productos),200
    except Exception as e:
        print(f"Error interno en la consulta del arbol {e}")
        return jsonify({"error":"No se pudieron obtener los productos"}),500
    
@app.route("/productos/<int:id>", methods=["GET"])
def buscar_producto_id(id):
    try:
        producto=arbol_productos.buscar_por_id(id)
        if producto is None:
            return jsonify({"error":f"el producto {id} no fue encontrado"}),404
        
        datos_producto=producto.to_dict() if hasattr(producto, "to_dict") else producto
        return jsonify(datos_producto),200
    except Exception as e:
        print(f"Error interno en la consulta del arbol {e}")
        return jsonify({"error":"Error interno al buscar el producto"}),500
    
@app.route("/productos", methods=["POST"])
def agregar_producto():
    
    conexion = obtener_conexion() 
    if conexion is None: 
        return jsonify({"error": "No se pudo conectar a la base de datos"}), 500
    
    try:
        mycursor=conexion.cursor(dictionary=True)
        datos = request.get_json()
        if not datos:
            return jsonify({"error":"no se enviaron datos"}), 400
        
        product_name = datos.get("product_name")
        description = datos.get("description")
        price = datos.get("price")
        stock = datos.get("stock")
        
        if not product_name or not description or price is None or stock is None:
            return jsonify({"error":"Debes proporcionar el nombre, la descripcion, el precio y stock"}), 400
        
        sql="INSERT INTO productos (product_name, description, price, stock) VALUES (%s, %s, %s, %s)"
        valores = (product_name, description, float(price), int(stock))
        
        mycursor.execute(sql,valores)
        conexion.commit()
        
        nuevo_id = mycursor.lastrowid
            
        arbol_productos.insertar(nuevo_id, product_name, description, float(price), int(stock))
        
        return jsonify({
            "message": "producto agregado exitosamente",
            "producto":{
                "id_producto": nuevo_id,
                "nombre": product_name,
                "descripcion":description,
                "precio": float(price),
                "stock": int(stock)
            }
        }), 201
    except Exception as e:
        print(f"Error al crear producto: {e}")
        return jsonify({"error":"error interno al intentar agregar el producto"}), 500
    
    finally:
            if 'mycursor' in locals() and mycursor: 
                mycursor.close() 
            if conexion and conexion.is_connected(): 
                conexion.close()
    
@app.route("/pedidos", methods=["GET"])
def obtener_pedidos():
    try:
        pedidos_tablas=pedidos.obtener_todos()
        return jsonify(pedidos_tablas), 200
    except Exception as e:
        print(f"Error al obtener pedidos: {e}")
        return jsonify({"error":"error interno al intentar obtener pedido"}), 500
    
@app.route("/pedidos/<int:id>", methods=["GET"])
def buscar_pedido(id):
    try:
        pedido=pedidos.buscar_por_id(id)
        if pedido is None:
            return jsonify({"error":f"el pedido {id} no fue encontrado"}),404
            
        datos_pedido=pedido.to_dict() if hasattr(pedido, "to_dict") else pedido
        return jsonify(datos_pedido),200
    except Exception as e:
        print(f"Error interno en la consulta de la lista {e}")
        return jsonify({"error":"Error interno al buscar el pedido"}),500
    
@app.route("/pedidos/<int:id>", methods=["DELETE"])
def eliminar_pedidos(id):
    
    conexion = obtener_conexion() 
    if conexion is None: 
        return jsonify({"error": "No se pudo conectar a la base de datos"}), 500
    
    try:
        mycursor=conexion.cursor(dictionary=True)
        
        sql="DELETE FROM pedidos WHERE id = %s"

        pedido=pedidos.eliminar_pedido_id(id)
        if pedido is None:
            return jsonify({"error":f"el pedido {id} no fue encontrado"}),404
        
        mycursor.execute(sql,(id,))
        conexion.commit()    
        
        datos_pedido=pedido.to_dict() if hasattr(pedido, "to_dict") else pedido
        return jsonify(datos_pedido),200
    
    except Exception as e:
        print(f"Error interno en la consulta de la lista {e}")
        return jsonify({"error":"Error interno al eliminar el pedido"}),500
    
    finally:
        if 'mycursor' in locals() and mycursor: 
            mycursor.close() 
        if conexion and conexion.is_connected(): 
            conexion.close()
            
@app.route("/pedidos", methods=["POST"])
def agregar_pedidos():
    conexion = obtener_conexion() 
    if conexion is None: 
        return jsonify({"error": "No se pudo conectar a la base de datos"}), 500
    
    try:
        mycursor=conexion.cursor(dictionary=True)
        datos = request.get_json()
        if not datos:
            return jsonify({"error":"no se enviaron datos"}), 400
        
        client_name=datos.get("client_name")
        productos_recibidos=datos.get("productos",[])
        
        if not client_name or not productos_recibidos :
            return jsonify({"error":"Debes proporcionar el nombre del cliente y la lista de productos"}), 400
        
        
        total_calculado=0.0
        lista_detalle_productos=[]
        
        productos_respuesta = [] 
        
        for item in productos_recibidos:
            p_id=item.get("producto_id")
            cant=item.get("cantidad",1)
            if not p_id or cant <=0:
                return jsonify({"error":"Cada producto debe incluir producto_id y una cantidad valida"}),400
            
            producto_nodo=arbol_productos.buscar_por_id(p_id)
            if producto_nodo is None:
                return jsonify({"error":f"el producto con id {p_id} no exite en el catalogo"}),400
            
            precio=producto_nodo.get("price") if isinstance(producto_nodo,dict) else producto_nodo.price
            stock=producto_nodo.get("stock") if isinstance(producto_nodo,dict) else producto_nodo.stock
            
            if stock < cant:
                return jsonify({"error":f"stock insuficiente para el producto con id {p_id}"}),400
            
            subtotal=float(precio)* int(cant)
            total_calculado+=subtotal
            
            lista_detalle_productos.append((p_id,int(cant),float(precio)))
            productos_respuesta.append({ 
                "producto_id": p_id, 
                "cantidad": int(cant), 
                "precio_unitario": float(precio), 
                "subtotal": float(subtotal) 
            })
        
        sql_pedido="INSERT INTO pedidos (client_name, total) VALUES (%s, %s)"
        valores_pedido = (client_name, float(total_calculado))
        mycursor.execute(sql_pedido,valores_pedido)
        conexion.commit()
        
        nuevo_id = mycursor.lastrowid
        
        sql_detalle="INSERT INTO pedido_productos(pedido_id,producto_id,cantidad,precio_unitario) VALUES (%s, %s, %s, %s)"
        for p_id, cant, precio_u in lista_detalle_productos:
            valores_productos=(nuevo_id,p_id,int(cant),float(precio_u))
            mycursor.execute(sql_detalle,valores_productos)
        conexion.commit()
                    
        pedidos.agregar_nodo(nuevo_id, client_name, float(total_calculado))
            
        return jsonify({
            "message": "pedido agregado exitosamente",
            "pedido":{
                "id_pedido": nuevo_id,
                "nombre_cliente": client_name,
                "total": int(total_calculado),
                "productos": productos_respuesta
            }
        }), 200
    
    except Exception as e:
            print(f"Error al crear pedido: {e}")
            return jsonify({"error":"error interno al intentar crear el pedido"}), 500
        
    finally:
        if 'mycursor' in locals() and mycursor: 
            mycursor.close() 
        if conexion and conexion.is_connected(): 
            conexion.close()
            
@app.route ("/pedidos/<int:id>", methods=["PUT"])
def actualizar_pedido(id):
    conexion = obtener_conexion() 
    if conexion is None: 
        return jsonify({"error": "No se pudo conectar a la base de datos"}), 500
    
    try:
        mycursor=conexion.cursor(dictionary=True)
        datos = request.get_json()
        if not datos:
            return jsonify({"error":"no se enviaron datos"}), 400
        
        client_name=datos.get("client_name")
        productos_recibidos=datos.get("productos",[])
        
        if not client_name or not productos_recibidos:
            return jsonify({"error":"Tiene que proporcionar el nombre del cliente y la lista de productos"}), 400 
        
        pedido_nodo = pedidos.buscar_por_id(id)
        
        if pedido_nodo is None:
            return jsonify({"error":f"el pedido con ID {id} no fue encontrado"}), 404
        
        total_calculado = 0.0
        lista_detalle_productos = []
        productos_respuesta = []
        
        for item in productos_recibidos:
            p_id = item.get("producto_id")
            cant = item.get("cantidad",1)
            
            if not p_id or cant <=0:
                return jsonify({"error":"Cada producto debe incluir producto_id y una cantidad valida"}),400
            
            producto_nodo = arbol_productos.buscar_por_id(p_id)
            if producto_nodo is None:
                return jsonify({"error":f"el producto con id {p_id} no exite en el catalogo"}),404
            
            precio = producto_nodo.get("price") if isinstance(producto_nodo,dict) else producto_nodo.price
            stock = producto_nodo.get("stock") if isinstance(producto_nodo,dict) else producto_nodo.stock
            
            if stock < cant:
                return jsonify({"error":f"stock insuficiente para el producto con id {p_id}"}),400
            
            subtotal = float(precio)* int(cant)
            total_calculado+=subtotal
            
            lista_detalle_productos.append((p_id,int(cant),float(precio)))
            
            productos_respuesta.append({
                "producto_id":p_id,
                "cantidad":int(cant),
                "precio_unitario": float(precio),
                "subtotal":float(subtotal)
            })
        
        sql_pedido="UPDATE pedidos SET client_name=%s, total=%s WHERE id=%s"
        valores_pedido = (client_name, float(total_calculado), id)
        mycursor.execute(sql_pedido,valores_pedido)
        
        mycursor.execute("DELETE FROM pedido_productos WHERE pedido_id=%s",(id,))
        sql_detalle="INSERT INTO pedido_productos(pedido_id,producto_id,cantidad,precio_unitario) VALUES (%s, %s, %s, %s)"
        for p_id, cant, precio_u in lista_detalle_productos:
            valores_productos=(id,p_id,int(cant),float(precio_u))
            mycursor.execute(sql_detalle,valores_productos)
        
        conexion.commit()
        
        if isinstance (pedido_nodo, dict):
            pedido_nodo["cliente"] = client_name
            pedido_nodo["total"] = float(total_calculado)
        else:
            if hasattr(pedido_nodo, "cliente"):
                pedido_nodo.cliente= client_name
            elif hasattr(pedido_nodo, "client_name"):
                pedido_nodo.client_name=client_name
            pedido_nodo.total = float(total_calculado)
        
        return jsonify({
            "message": "pedido actualizado exitosamente",
            "pedido":{
                "id_pedido": id,
                "nombre_cliente": client_name,
                "total": float(total_calculado),
                "productos": productos_respuesta
            }
        }), 200
        
    except Exception as e:
        print(f"Error al actualizar pedido: {e}")
        return jsonify({"error":"error interno al actualizar el pedido"}), 500
    
    finally:
            if 'mycursor' in locals() and mycursor: 
                mycursor.close() 
            if conexion and conexion.is_connected(): 
                conexion.close()
                
def cargar_datos_iniciales():
    conexion = obtener_conexion() 
    if conexion is None: 
        print("No se pudo conectar a MySQL para cargar los datos iniciales.") 
        return 
    
    try: 
        mycursor = conexion.cursor(dictionary=True) 
        mycursor.execute("SELECT id, product_name, description, price, stock FROM productos") 
        productos_db = mycursor.fetchall() 
        
        for prod in productos_db: 
            arbol_productos.insertar( 
                int(prod["id"]), 
                prod["product_name"], 
                prod["description"], 
                float(prod["price"]), 
                int(prod["stock"]) 
            ) 
        print(f"Se cargaron {len(productos_db)} productos en el Árbol BST.") 
        
        mycursor.execute("SELECT id, client_name, total FROM pedidos") 
        pedidos_db = mycursor.fetchall() 
        
        for ped in pedidos_db: 
            pedidos.agregar_nodo( 
                int(ped["id"]), 
                ped["client\_name"], 
                float(ped["total"]) 
            ) 
        print(f"Se cargaron {len(pedidos_db)} pedidos en la Lista Enlazada.") 
        
    except Exception as e: 
        print(f"Error durante la carga inicial de datos: {e}") 
    
    finally: 
        if 'mycursor' in locals() and mycursor: 
            mycursor.close() 
        if conexion and conexion.is_connected(): 
            conexion.close()
            
if __name__ == "__main__": 
    cargar_datos_iniciales() 
    app.run(debug=True, port=5000)