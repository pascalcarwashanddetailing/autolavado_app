import sqlite3

conn = sqlite3.connect('database.db')
cursor = conn.cursor()

cursor.execute('SELECT * FROM servicios')
servicios = cursor.fetchall()

columnas = [col[0] for col in cursor.description]

print("Servicios con datos problemáticos:\n")
for servicio in servicios:
    id_servicio = servicio[0]
    errores = []
    for i, valor in enumerate(servicio[2:], start=2):  # Ignorar 'id' y 'nombre'
        try:
            float(valor)
        except:
            errores.append((columnas[i], valor))
    if errores:
        print(f"ID {id_servicio} ({servicio[1]}):")
        for campo, val in errores:
            print(f"  ❌ {campo}: {val}")
        print()

conn.close()
