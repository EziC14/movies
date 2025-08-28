# Movie Web - Instrucciones de Ejecución

Este proyecto es un sistema profesional para la gestión de películas y turnos, con frontend en Quasar y backend en Django REST. Puedes ejecutarlo de dos formas: con Docker o manualmente.

---

## 1. Ejecución con Docker

### Requisitos
- Docker instalado
- Docker Compose instalado
- Archivo `.env` configurado (ver ejemplo abajo)

### Pasos
1. Configura el archivo `.env` con tus variables (ver ejemplo).
2. Ejecuta:
   ```sh
   docker-compose up -d
   ```
3. Accede a la aplicación en tu navegador:
   - Frontend: [http://localhost:${PORT_WEB}](http://localhost:${PORT_WEB})
   - Backend API: [http://localhost:${PORT}](http://localhost:${PORT})

---

## 2. Ejecución Manual (sin Docker)

### Backend (Django)
1. Instala Python 3.12+ y pip.
2. Instala dependencias:
   ```sh
   cd Movies
   pip install -r requirements.txt
   ```
3. Configura el archivo `.env` y variables de entorno.
4. Ejecuta migraciones:
   ```sh
   python manage.py migrate
   ```
5. Inicia el servidor:
   ```sh
   python manage.py runserver
   ```

### Frontend (Quasar)
1. Instala Node.js y npm.
2. Instala dependencias:
   ```sh
   cd frontend
   npm install
   ```
3. Inicia el servidor de desarrollo:
   ```sh
   quasar dev
   ```

---

## Usuario de Prueba
- **Email:** juan@gmail.com
- **Contraseña:** 12345678

Utiliza este usuario para iniciar sesión y probar la aplicación.

---

## Ejemplo de archivo `.env`
```
PORT_WEB=9000
PORT=8000
DEBUG=True
SECRET_KEY='django-insecure-2v+%e+ltvd#u0&l(1)#1(qnv)ezi%j(!pg7fj8uaj%1j#*6+0x'
ALLOWED_HOSTS=127.0.0.1,localhost
DB_PASSWORD=tu_password
DB_NAME=movies_db
DB_HOST=host.docker.internal
DB_PORT=5432
```

---

## Notas
- Puedes personalizar los puertos y credenciales en el archivo `.env`.
- Si necesitas agregar una base de datos, consulta la documentación de Docker Compose.
- Para soporte, contacta al autor del repositorio.
