# 🛍️ OnlineShop – Tienda Online en Django

OnlineShop es una tienda online de ropa desarrollada con Django, que permite a los usuarios registrados navegar por productos, gestionarlos mediante un carrito de compra y realizar pedidos a través de una pasarela de pago ficticia.
El proyecto incluye gestión de pedidos, roles de usuario y un panel de administración para el control del estado de los pedidos.

🔗 Demo en producción:
👉 https://onlineshop.tonybesaymh.com/

## ✅ Requisitos

- Python 3.x
- pip
- (Opcional) MySQL/MariaDB para producción

---

## 🚀 Funcionalidades principales

### 👤 Usuarios

- Registro y autenticación de usuarios
- Inicio y cierre de sesión
- Solo los usuarios registrados pueden realizar pedidos
- Vista de historial de pedidos del usuario
- Visualización del estado de cada pedido:
  - Pagado (simulado)
  - Enviado
  - Cancelado

---

### 🛒 Carrito de compra

- Añadir productos al carrito
- Ver listado de artículos añadidos
- Modificar cantidades
- Eliminar productos del carrito
- Cálculo automático del total del pedido

---

### 💳 Pasarela de pago (simulada)

- Simulación del proceso de pago
- Cambio de estado del pedido a pagado
- Pensada como base para una futura integración real

---

### 👕 Catálogo de productos

- Productos organizados por categorías
- Filtro por categoría
- Buscador por palabras clave
- Productos con:
- Nombre
- Descripción
- Precio
- Imagen
- Stock
- Estado activo/inactivo

---

### 🧑‍💼 Administración

- Panel de administración de Django
- Gestión de:
- Categorías
- Productos
- Pedidos
- El administrador puede:
- Cambiar el estado de los pedidos
- Marcar pedidos como enviados o cancelados

---

## 🏗️ Tecnologías utilizadas

- Python 3
- Django
- Django ORM
- Templates con Django Templates
- Base de datos:
  - SQLite (desarrollo)
  - MySQL (producción)
- Gunicorn
- Nginx (via CloudPanel)
- HTML / CSS
- Gestión de variables de entorno con .env

---

## 📂 Estructura del proyecto (simplificada)

```txt
online_shop/
├── catalog/        # Categorías y productos
├── orders/         # Pedidos y líneas de pedido
├── core/           # Vistas base (home, contacto, legal)
├── accounts/       # Registro y autenticación de usuarios
├── templates/      # Plantillas HTML
├── static/         # Archivos estáticos
├── media/          # Imágenes subidas
├── manage.py
└── online_shop/
    └── settings.py
```

---

## ⚙️ Instalación en local

1. Clonar el repositorio:
```bash
git clone https://github.com/tonybesay/django_onlineshop.git
cd django_onlineshop
```

2. Crear y activar entorno virtual:
```bash
python -m venv env
source env/bin/activate
```

3. Instalar dependencias:
```bash
pip install -r requirements.txt
```

4. Configurar variables de entorno (.env):
```env
DEBUG=True
SECRET_KEY=tu_clave_secreta
DB_ENGINE=django.db.backends.sqlite3
```

5. Migraciones y arranque:
```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

---

## 🌐 Despliegue

- CloudPanel
- Gunicorn + systemd
- Nginx como reverse proxy
- Certificado SSL (HTTPS)
- Producción: https://onlineshop.tonybesaymh.com/

---

## 🔐 Roles y permisos

- Usuario registrado: puede añadir al carrito, iniciar el checkout y realizar pedidos.
- Administrador: puede gestionar productos/categorías y cambiar el estado de los pedidos (enviado/cancelado).

---

## 📝 Estado del proyecto

- ✅ Funcional
- ✅ Desplegado en producción
- 🚧 Pensado como proyecto formativo y base para ampliaciones futuras (pagos reales, envíos, etc.)

---

## 📌 Autor

**Tony Mendoza**  
Desarrollador Full Stack (Django / Python)