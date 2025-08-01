import sqlite3

conn = sqlite3.connect('database.db')
cursor = conn.cursor()

# Lista de columnas con precios
columnas_precio = [
    'precio_auto',
    'precio_cam_chica',
    'precio_cam_mediana',
    'precio_cam_grande',
    'precio_cam_extragrande'
]

for columna in columnas_precio:
    cursor.execute(f'''
        UPDATE servicios
        SET {columna} = 0.0
        WHERE {columna} IS NULL
    ''')

conn.commit()
conn.close()

print("✅ Precios None actualizados a 0.0.")
