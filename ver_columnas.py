import sqlite3

conn = sqlite3.connect('database.db')
cursor = conn.cursor()

# Mostrar nombres de columnas de la tabla servicios
cursor.execute('PRAGMA table_info(servicios)')
columnas = cursor.fetchall()

print("Columnas en la tabla 'servicios':")
for columna in columnas:
    print(columna)

conn.close()
