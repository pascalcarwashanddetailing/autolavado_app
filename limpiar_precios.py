import sqlite3
import re

def convertir_a_promedio(valor):
    if isinstance(valor, str):
        # Busca rangos como 200-250 o 200 - 250
        match = re.match(r'^\$?(\d+(?:\.\d+)?)\s*[-–]\s*\$?(\d+(?:\.\d+)?)$', valor.strip())
        if match:
            num1 = float(match.group(1))
            num2 = float(match.group(2))
            return round((num1 + num2) / 2, 2)
        else:
            # Intenta convertir directamente si es número con símbolo de $
            try:
                return float(valor.replace("$", "").strip())
            except:
                return None
    elif isinstance(valor, (int, float)):
        return float(valor)
    return None

# Conexión
conn = sqlite3.connect('database.db')
cursor = conn.cursor()

# Obtiene todos los servicios
cursor.execute('SELECT id, precio_auto, precio_cam_chica, precio_cam_mediana, precio_cam_grande, precio_cam_extragrande FROM servicios')
servicios = cursor.fetchall()

for servicio in servicios:
    id_servicio = servicio[0]
    nuevos_precios = [convertir_a_promedio(p) for p in servicio[1:]]

    cursor.execute('''
        UPDATE servicios
        SET precio_auto = ?, 
            precio_cam_chica = ?, 
            precio_cam_mediana = ?, 
            precio_cam_grande = ?, 
            precio_cam_extragrande = ?
        WHERE id = ?
    ''', (*nuevos_precios, id_servicio))

conn.commit()
conn.close()

print("Precios limpiados y convertidos a promedio.")
