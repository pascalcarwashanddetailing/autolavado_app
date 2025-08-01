import sqlite3

conn = sqlite3.connect('autolavado.db')

conn.execute('''
CREATE TABLE IF NOT EXISTS clientes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    placa TEXT UNIQUE,
    telefono TEXT,
    modelo TEXT,
    tipo_vehiculo TEXT,
    nombre TEXT
);
''')

conn.execute('''
CREATE TABLE IF NOT EXISTS servicios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    precio_auto REAL,
    precio_cam_chica REAL,
    precio_cam_mediana REAL,
    precio_cam_grande REAL,
    precio_cam_extragrande REAL
);
''')

conn.execute('''
CREATE TABLE IF NOT EXISTS lavados (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    placa TEXT NOT NULL,
    lavador TEXT,
    servicios TEXT,
    total REAL,
    estado TEXT DEFAULT 'Recibido',
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
''')

conn.commit()
conn.close()

print("Base de datos inicializada.")
