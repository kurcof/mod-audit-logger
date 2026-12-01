# 🗄️ Mod Audit Logger

Utilidad modular en **Python** y **SQLite** diseñada para almacenar, filtrar y exportar historiales de moderación y auditoría de comunidades en formatos CSV y JSON.

## ✨ Características

* **Persistencia en SQLite:** Base de datos relacional local sin necesidad de servidores externos.
* **Registro estructurado (`add`):** Almacena marca temporal UTC, moderador responsable, usuario afectado, tipo de sanción y motivo.
* **Exportación filtrable (`export`):** Genera reportes limpios en `.csv` o `.json` filtrados por tipo de acción (`WARN`, `TIMEOUT`, `KICK`, `BAN`).

## 🚀 Instalación y Uso

1. Clona el repositorio y entra a la carpeta:

   ```bash
   git clone [https://github.com/kurcof/mod-audit-logger.git](https://github.com/kurcof/mod-audit-logger.git)
   cd mod-audit-logger

2. Instalar dependencias
   
   ```bash
   pip install -r requirements.txt

3. Configura la ruta de la base de datos en un archivo `.env` (opcional):

   ```bash
   AUDIT_DB_PATH=audit_logs.db

4. Registra acciones o exporta reportes desde la terminal:

   ```bash
   python audit_logger.py add --mod 700069915536785519 --target 123456789012345678 --action TIMEOUT --reason "Spam en general"
   python audit_logger.py export --out reporte.csv --format csv
