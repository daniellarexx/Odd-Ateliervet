# Odd Atelier Vet — módulos codificados y probados (Django + MySQL)

Aplicación web **única** de Odd Atelier Vet. El diseño y el menú lateral se sirven con **Django**. Los módulos **Citas, Propietarios, Mascotas y Veterinarios** tienen CRUD completo con persistencia en **MySQL** y están integrados entre sí (llaves foráneas + contratos `servicios.py`). Medicamentos y Consultas conservan la interfaz HTML/JS original con **localStorage** (siguiente fase).

**Evidencia SENA:** GA8-220501096-AA1-EV01 · Módulos de software codificados y probados  
**Proyecto:** Odd Atelier Vet · Clínica veterinaria  
**Repositorio:** https://github.com/daniellarexx/Odd-Ateliervet  
**Aplicación en línea:** https://daniellarexx.pythonanywhere.com  
**Puerto de demo local:** http://127.0.0.1:8000/

## Sitio HTML anterior

La carga estática original de este repositorio (Index.html, app.js, estilos.css, logos) se conserva en `legacy-html/` para no perder el historial del upload previo. La aplicación principal ahora es Django (raíz del repo).

## Qué usa MySQL y qué no

| Menú | Tecnología | Persistencia |
|------|------------|--------------|
| Inicio | Plantilla Django | Totales de los 4 módulos desde MySQL (vía contratos) |
| **Citas** | Django CRUD + reglas de agenda | **MySQL** (FK a Mascota y Veterinario) |
| **Propietarios** | Django CRUD | **MySQL** |
| **Mascotas** | Django CRUD | **MySQL** (FK a Propietario) |
| **Veterinarios** | Django CRUD + activo/inactivo | **MySQL** |
| Medicamentos, Consultas | Interfaz Odd Atelier HTML/JS | **localStorage** |

Cada app tiene `servicios.py`: es su contrato público. Los demás módulos solo usan esas funciones (nunca el modelo de otro módulo).

## Aplicación publicada

https://daniellarexx.pythonanywhere.com — el plan gratuito de PythonAnywhere no incluye MySQL, así que esa copia usa `DB_ENGINE=sqlite` (mismo código). El motor principal del proyecto es MySQL.

## Requisitos

- Python 3.12 o superior
- Docker Compose **o** MySQL/Laragon local
- Navegador moderno

## 1. Instalación

```bash
cd Odd-Ateliervet
cp .env.example .env
# Edita .env y cambia las contraseñas (no subas .env al repositorio)

python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## 2. Configuración de MySQL

Con Docker (recomendado; puerto host **3307**):

```bash
docker compose --env-file .env up -d
```

Variables relevantes en `.env` / `.env.example`:

- `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_ROOT_PASSWORD`
- `MYSQL_HOST=127.0.0.1`, `MYSQL_PORT=3307`
- `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`

Si usas Laragon/MySQL nativo, ajusta `MYSQL_HOST` y `MYSQL_PORT` (suele ser `3306`) y crea la base y el usuario con los mismos nombres.

Privilegios para pruebas automatizadas:

```sql
GRANT ALL PRIVILEGES ON `test_odd_atelier_vet`.* TO 'odd_user'@'%';
FLUSH PRIVILEGES;
```

## 3. Ejecutar Django

```bash
python manage.py migrate
python manage.py cargar_veterinarios     # veterinarios iniciales
python manage.py seed_citas              # opcional: datos de demo conectados (>10 citas)
python manage.py createsuperuser         # opcional: usuario para /admin/
python manage.py runserver 8000
```

Abre: **http://127.0.0.1:8000/**

- Inicio: http://127.0.0.1:8000/
- Citas (MySQL): http://127.0.0.1:8000/citas/
- Nueva cita: http://127.0.0.1:8000/citas/nueva/
- Propietarios: http://127.0.0.1:8000/propietarios/
- Mascotas: http://127.0.0.1:8000/mascotas/
- Veterinarios: http://127.0.0.1:8000/veterinarios/
- Medicamentos / Consultas: menú lateral (misma app, localStorage)

> Si tu base ya tenía citas del modelo anterior (propietario y mascota en texto), `migrate` las convierte sin perderlas (migración `citas/0002_integracion_modulos`). Haz un respaldo antes: `mysqldump -u odd_user -p odd_atelier_vet > respaldo.sql`.

## 4. Pruebas automatizadas

```bash
python manage.py test -v 2        # 48 pruebas
```

Cubren: CRUD de los 4 módulos, validaciones, reglas de negocio (RN-01 a RN-13), integridad referencial, paginación de **10**, búsqueda, bajo acoplamiento entre módulos, flujo de integración completo y la migración de datos antiguos.

## Estructura del proyecto

```
Odd-Ateliervet/
  manage.py
  requirements.txt
  README.md
  .gitignore
  .env.example
  docker-compose.yml
  config/          # settings, urls raíz
  atelier/         # shell Odd Atelier: inicio, módulos legado, núcleo compartido (formularios.py, vistas.py)
  propietarios/    # módulo Propietarios (models, servicios, forms, views, tests)
  mascotas/        # módulo Mascotas
  veterinarios/    # módulo Veterinarios (+ comando cargar_veterinarios)
  citas/           # módulo Citas + reglas de agenda (servicios.py)
  templates/       # plantillas del shell
  static/          # CSS/JS/assets Odd Atelier
  legacy-html/     # upload HTML estático previo (conservado)
```

## Documentación de la evidencia GA8

El PDF `Documentacion_GA8-220501096-AA1-EV01.pdf` (en la carpeta de entrega) contiene análisis, módulos, mapa de conexiones, requerimientos, reglas de negocio, criterios de aceptación, matriz de trazabilidad, pruebas y conclusiones. Las evidencias reales (salidas de pruebas, capturas y video) están en la carpeta `evidencias/` de la entrega.
