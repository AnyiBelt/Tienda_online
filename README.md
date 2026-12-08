# 🛒 Sistema Integrador de Gestión de Pedidos e Inventario (Backend REST API) 

Sistema backend desarrollado en **Python** con el framework **Flask**, que combina persistencia de datos relacional en **MySQL** con estructuras de datos eficientes en memoria (**Árbol Binario de Búsqueda - BST** para el catálogo de productos y **Lista Enlazada** para la administración de pedidos).

 --- 
 ## Características Principales 
 * **Búsquedas Eficientes en Catálogo:** Productos organizados en un Árbol Binario de Búsqueda (BST) ordenado por `id`, permitiendo consultas en tiempo promedio \\(O(\log n)\\). 
 * **Gestión de Pedidos en Memoria:** Registro de compras en una Lista Enlazada donde cada nodo almacena la información del cliente, productos adquiridos y el total calculado. 
 * **Persistencia Relacional en MySQL:** Tablas de `productos`, `pedidos` y la tabla intermedia `pedido_productos` para la relación muchos a muchos (N:M). 
 * **Carga Inicial Automática (Hidratación):** Al encender el servidor Flask, la función `cargar_datos_iniciales()` lee la base de datos MySQL y puebla automáticamente las estructuras de memoria. 
 * **API RESTful Completa:** Endpoints con métodos HTTP `GET`, `POST`, `PUT` y `DELETE` con respuestas en formato JSON y manejo defensivo de errores HTTP (`200`, `201`, `400`, `404`, `500`). 
 
 --- 
 ## Estructura del Proyecto 
 ```text 
 Tienda/ 
 ├── .env                       # Variables de entorno (credenciales MySQL) 
 ├── .env.template              # Plantilla de variables de entorno 
 ├── .gitignore                 # Archivos ignorados por Git 
 ├── database.py                # Conexión a MySQL con mysql-connector-python 
 ├── main.py                    # Servidor Flask, endpoints REST y carga inicial 
 ├── orderlist.py               # Implementación de la Lista Enlazada para pedidos 
 ├── product\_tree.py           # Implementación del Árbol BST para productos 
 └── requirements.txt           # Dependencias del proyecto (Flask, python-dotenv, etc.)