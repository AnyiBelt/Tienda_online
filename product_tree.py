class nodoProducto:
    def __init__(self, id_product:int , name:str, description:str, price:float, stock:int):
        self.id_product=id_product
        self.name=name
        self.description=description
        self.price=price
        self.stock=stock
        self.izquierdo = None
        self.derecho = None
        
    def to_dict(self) -> dict:
        return{
        "id_producto":self.id_product,
        "nombre":self.name,
        "descripción":self.description,
        "precio":self.price,
        "stock":self.stock
    }

class ArbolBTSProductos:
    def __init__(self):
        self.raiz=None
    
    def insertar(self,id_product:int, name: str, description:str, price: float, stock: int) -> bool:
        
        if not isinstance(id_product, int) or id_product <=0:
            print(f"Error: El ID del producto debe ser un entero positivo")
            return False
        if not name or not isinstance(name, str):
            print(f"Error: El nombre del producto no debe estar vacio")
            return False
        if not description or not isinstance(description,str):
            print(f"Error: la descripción del producto no debe estar vacia")
            return False
        if float(price) <=0 or int(stock) <0:
            print(f"Error: El precio y el stock del producto debe ser mayor a 0")
            return False
        
        nuevo_nodo=nodoProducto(id_product, name, description, price, stock)
        
        if self.raiz is None:
            self.raiz=nuevo_nodo
            return True
        
        return self._insertar_recursivo(self.raiz, nuevo_nodo)
    
    def _insertar_recursivo(self, actual:nodoProducto, nuevo:nodoProducto) -> bool:
        if nuevo.id_product==actual.id_product:
            print(f"el producto con id{nuevo.id_product} ya existe en el arbol")
            return False
        
        if nuevo.id_product < actual.id_product:
            if actual.izquierdo is None:
                actual.izquierdo=nuevo
                return True
            return self._insertar_recursivo(actual.izquierdo,nuevo)
        else:
            if actual.derecho is None:
                actual.derecho=nuevo
                return True
            return self._insertar_recursivo(actual.derecho,nuevo)
        
    def buscar_por_id(self, id_product:int) -> nodoProducto:
        if not isinstance(id_product,int):
            return None
        return self._buscar_recursivo(self.raiz, id_product)
    
    def _buscar_recursivo(self, actual: nodoProducto, id_product: int) -> nodoProducto:
        if actual is None or actual.id_product == id_product:
            return actual
        if id_product < actual.id_product:
            return self._buscar_recursivo( actual.izquierdo, id_product )
        return self._buscar_recursivo( actual.derecho, id_product )
    
    def obtener_todos_inorden(self) -> list:
        resultado=[]
        self._inorder_recursivo(self.raiz,resultado)
        return resultado
    
    def _inorder_recursivo(self, actual: nodoProducto, resultado: list):
        if actual is not None:
            self._inorder_recursivo(actual.izquierdo, resultado)
            resultado.append(actual.to_dict())
            self._inorder_recursivo(actual.derecho,resultado)
            