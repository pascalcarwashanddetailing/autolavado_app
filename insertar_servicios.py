import sqlite3

conn = sqlite3.connect('database.db')

servicios_data = [
    ("Lavado exterior", 70, 80, 95, 110, None, None, None, None, None),
    ("Lavado básico", 100, 120, 150, 225, 70, 150, 350, 200, 150),
    ("Cera líquida", 80, 100, 120, 225, None, None, None, None, None),
    ("Lavado con detallado", 120, 150, 180, 275, None, None, None, None, None),
    ("Lavado de rines (por rin)", 75, 75, 75, 75, None, None, None, None, None),
    ("Lavado de motor clásico", 100, 100, 120, 150, None, None, None, None, None),
    ("Lavado de motor premium", 200, 200, 240, 300, None, None, None, None, None),
    ("Lavado de motor (vapor)", 200, 200, 240, 300, None, None, None, None, None),
    ("Pulida de faros", 100, 100, 100, 135, None, None, None, None, None),
    ("Lavado de tapetes de tela", 10, 10, 10, 10, None, None, None, None, None),
    ("Hidratación de asientos", 250, 250, 250, 250, None, None, None, None, None),
    ("Vestiduras", 200, 200, 200, 200, None, None, None, None, None),
    ("Cielo", 600, 600, 700, 900, None, None, None, None, None),
    ("Alfombra", 600, 600, 800, 1100, None, None, None, None, None),
    ("Hidratación de plásticos", 100, 120, 150, 225, None, None, None, None, None),
    ("Pulido o encerado", 1500, 1600, 1800, 2000, None, None, None, None, None),
    ("Aspirado", 50, 60, 75, 100, None, None, None, None, None),
    ("Lavado de forros", 200, 200, 200, 200, None, None, None, None, None),
    ("Lavado completo interiores", 2250, 2350, 3000, 3500, None, None, None, None, None),
    ("Desinfección y Purificación de ventilas", 150, 150, 150, 150, None, None, None, None, None),
    ("Limpieza profunda", 100, 100, 100, 100, None, None, None, None, None),
]

conn.execute('''
INSERT INTO servicios (
    nombre, precio_auto, precio_cam_m, precio_cam_x, precio_cam_xxl, 
    costo_moto_basica, costo_moto_acuatica, costo_razer, costo_urvan, costo_cuatrimoto)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
''', servicios_data)

conn.commit()
conn.close()

print("Servicios insertados.")
