import sqlite3

conn = sqlite3.connect('database.db')
cursor = conn.cursor()

# Borra la tabla si existe
cursor.execute("DROP TABLE IF EXISTS servicios")

# Crea la tabla de nuevo
cursor.execute("""
CREATE TABLE servicios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    precio_auto TEXT,
    precio_cam_chica TEXT,
    precio_cam_mediana TEXT,
    precio_cam_grande TEXT,
    precio_cam_extragrande TEXT
)
""")

conn.commit()
conn.close()
print("Tabla 'servicios' reiniciada.")
