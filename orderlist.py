class pedido_nodo ():
    def __init__(self, id_pedido:int, cliente:str, total:float):
        self.id_pedido=id_pedido
        self.cliente=cliente
        self.total=total
        self.next=None
    
    def to_dict(self) -> dict:
        return{
        "id_pedido":self.id_pedido,
        "cliente":self.cliente,
        "total":self.total
    }
    
class Lista_pedidos():
    def __init__(self):
        self.front=None
        self.rear=None
        self.length=0
        
    def agregar_nodo (self, id_pedido:int, cliente:str, total:float) -> bool:
        
        if not isinstance(id_pedido,int) or id_pedido<=0:
            print("Error: el id del producto debe ser un entero positivo")
            return False
        
        if not cliente or not isinstance(cliente,str):
            print("Error: el nombre del cliente no puede estar vacio")
            return False
        
        if float(total) <=0:
            print("Error: el precio debe ser mayor a cero")
            return False
            
        nuevo_nodo=pedido_nodo(id_pedido , cliente , total)
        
        if self.rear is None:
            self.front= self.rear = nuevo_nodo
        else:
            self.rear.next = nuevo_nodo
            self.rear = nuevo_nodo
        
        self.length+=1
        return True
        
    def eliminar_pedido_id (self, id_pedido:int):
        
        if not isinstance(id_pedido,int) or id_pedido<=0:
            print("El id del producto debe ser un numero entero positivo")
            return None
        if self.vacia():
            print(f"la lista de pedidos esta vacia")
            return None
        
        pedido_actual=self.front
        anterior=None

        while pedido_actual is not None:
            if pedido_actual.id_pedido==id_pedido:
                
                if anterior is None:
                    self.front=pedido_actual.next
                else:
                    anterior.next = pedido_actual.next
                if pedido_actual == self.rear:
                    self.rear = anterior
                self.length-=1
                return pedido_actual.to_dict()
            
            anterior=pedido_actual
            pedido_actual=pedido_actual.next
            
        print(f"No se encontro ningun pedido con el ID {id_pedido}.")
        return None
    
    def vacia (self) -> bool:
        return self.length == 0
    
    def tamaño(self) -> int:
        return self.length
    
    def buscar_por_id(self, id_pedido: int):
        
        if not isinstance(id_pedido,int):
            return None
        
        actual=self.front
        
        while actual:
            if actual.id_pedido==id_pedido:
                return actual.to_dict()
            actual=actual.next
        return None
        
    def obtener_todos(self) -> list:
        
        resultado=[]
        actual=self.front
        while actual:
            resultado.append(actual.to_dict())
            actual=actual.next
        return resultado        
