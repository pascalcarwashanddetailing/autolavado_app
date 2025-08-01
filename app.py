from flask import Flask, render_template, request, redirect
app = Flask(__name__)
app.secret_key = 'Carwash&DetailingPascal2024'

import sqlite3
from datetime import datetime
from collections import defaultdict


def get_db_connection():
    conn = sqlite3.connect('autolavado.db')  # Asegúrate que el nombre sea correcto
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    conn = get_db_connection()
    query = "SELECT * FROM clientes WHERE 1=1"
    params = []

    placa = request.args.get('placa')
    nombre = request.args.get('nombre')
    telefono = request.args.get('telefono')
    modelo = request.args.get('modelo')
    tipo_vehiculo = request.args.get('tipo_vehiculo')

    if placa:
        query += " AND placa LIKE ?"
        params.append(f"%{placa}%")
    if nombre:
        query += " AND nombre LIKE ?"
        params.append(f"%{nombre}%")
    if telefono:
        query += " AND telefono LIKE ?"
        params.append(f"%{telefono}%")
    if modelo:
        query += " AND modelo LIKE ?"
        params.append(f"%{modelo}%")
    if tipo_vehiculo:
        query += " AND tipo_vehiculo LIKE ?"
        params.append(f"%{tipo_vehiculo}%")

    autos = conn.execute(query, params).fetchall()
    conn.close()
    return render_template('index.html', autos=autos)





@app.route('/registrar_auto', methods=['GET', 'POST'])
def registrar_auto():
    if request.method == 'POST':
        placa = request.form['placa']
        telefono = request.form['telefono']
        modelo = request.form['modelo']
        tipo_vehiculo = request.form['tipo_vehiculo']
        nombre = request.form['nombre']

        conn = get_db_connection()
        conn.execute('''
            INSERT INTO clientes (placa, telefono, modelo, tipo_vehiculo, nombre)
            VALUES (?, ?, ?, ?, ?)
        ''', (placa, telefono, modelo, tipo_vehiculo, nombre))
        conn.commit()
        conn.close()
        return redirect('/')

    return render_template('registrar_auto.html')

@app.route('/autos')
def ver_autos():
    conn = get_db_connection()
    autos = conn.execute('SELECT * FROM clientes ORDER BY nombre').fetchall()
    conn.close()
    return render_template('ver_autos.html', autos=autos)



@app.route('/servicios')
def servicios():
    conn = get_db_connection()  # Abrir conexión aquí, dentro del request
    servicios = conn.execute('''
        SELECT nombre, precio_auto, precio_cam_m, precio_cam_x, precio_cam_xxl,
               costo_moto_basica, costo_moto_acuatica, costo_razer, costo_urvan, costo_cuatrimoto
        FROM servicios
    ''').fetchall()
    conn.close()

    for s in servicios:
        print(dict(s))  # debug

    return render_template('servicios.html', servicios=servicios)









@app.route('/seleccionar_servicios', methods=['GET', 'POST'])
def seleccionar_servicios():
    conn = get_db_connection()

    if request.method == 'POST':
        placa = request.form['placa']
        lavador = request.form['lavador']
        servicios_ids = request.form.getlist('servicios[]')

        if not placa or not lavador or not servicios_ids:
            return "Faltan datos", 400

                # Obtener tipo de vehículo
        tipo_row = conn.execute("SELECT tipo_vehiculo FROM clientes WHERE placa = ?", (placa,)).fetchone()
        if not tipo_row:
            return "Vehículo no registrado", 400
        tipo = tipo_row['tipo_vehiculo']

        # Mapeo del tipo de vehículo a columna correcta
        tipo_columnas = {
            "auto": "precio_auto",
            "cam m": "precio_cam_m",
            "cam x": "precio_cam_x",
            "cam xxl": "precio_cam_xxl",
            "moto": "costo_moto_basica",
            "moto acuatica": "costo_moto_acuatica",
            "razer": "costo_razer",
            "urvan": "costo_urvan",
            "cuatrimoto": "costo_cuatrimoto"
        }

        if tipo not in tipo_columnas:
            return f"Tipo de vehículo no soportado: {tipo}", 400

        columna_precio = tipo_columnas[tipo]

        # Calcular total y nombres de servicios
        total = 0
        nombres = []

        for sid in servicios_ids:
            fila = conn.execute(f"SELECT nombre, {columna_precio} as precio FROM servicios WHERE id = ?", (sid,)).fetchone()
            if fila:
                nombres.append(fila['nombre'])
                total += fila['precio']


        lista_servicios = ', '.join(nombres)

        # Insertar en tabla lavados
        conn.execute("""
            INSERT INTO lavados (placa, lavador, servicios, total, estado, fecha)
            VALUES (?, ?, ?, ?, 'Recibido', ?)
        """, (placa, lavador, lista_servicios, total, datetime.now()))
        conn.commit()
        conn.close()
        return redirect('/procesos')

    # GET: mostrar formulario
    placas = [fila['placa'] for fila in conn.execute("SELECT placa FROM clientes").fetchall()]
    servicios = conn.execute("SELECT * FROM servicios").fetchall()
    lavadores = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '10']
    conn.close()
    return render_template('seleccionar_servicios.html', placas=placas, servicios=servicios, lavadores=lavadores)

@app.route('/procesos')
def procesos():
    conn = get_db_connection()
    procesos = conn.execute("""
        SELECT lavados.id, lavados.placa, clientes.nombre, clientes.modelo, clientes.telefono,
               lavados.servicios, lavados.total, lavados.estado, lavados.fecha,
               lavados.hora_inicio, lavados.hora_fin
        FROM lavados
        JOIN clientes ON lavados.placa = clientes.placa
        ORDER BY lavados.fecha DESC
    """).fetchall()
    conn.close()

    # Agrupar por estado
    estados = {'Recibido': [], 'Lavando': [], 'Terminado': [], 'Pagado': []}
    for p in procesos:
        estados[p['estado']].append(p)

    return render_template('procesos.html', procesos=estados)




from flask import redirect, url_for

@app.route('/eliminar_servicio/<int:id>', methods=['POST'])
def eliminar_servicio(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM lavados WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('procesos'))




@app.route('/editar_lavado', methods=['GET', 'POST'])
def editar_lavado():
    conn = get_db_connection()

    if request.method == 'POST':
        lavado_id = request.form['id']
        nuevo_lavador = request.form['lavador']
        nuevo_estado = request.form['estado']
        nuevo_total = request.form['total']

        conn.execute("""
            UPDATE lavados
            SET lavador = ?, estado = ?, total = ?
            WHERE id = ?
        """, (nuevo_lavador, nuevo_estado, nuevo_total, lavado_id))
        conn.commit()
        conn.close()
        return redirect('/procesos')

    # GET
    lavado_id = request.args.get('id')
    lavado = conn.execute("SELECT * FROM lavados WHERE id = ?", (lavado_id,)).fetchone()
    conn.close()

    if not lavado:
        return "Lavado no encontrado", 404

    estados_posibles = ['Recibido', 'Lavando', 'Terminado', 'Pagado']
    return render_template('editar_lavado.html', lavado=lavado, estados=estados_posibles)


from flask import request, redirect, url_for

@app.route('/cambiar_estado/<int:id>', methods=['POST'])
def cambiar_estado(id):
    conn = get_db_connection()

    lavado = conn.execute('SELECT estado FROM lavados WHERE id = ?', (id,)).fetchone()
    if lavado is None:
        conn.close()
        return "Servicio no encontrado", 404

    estado_actual = lavado['estado']
    estados = ['Recibido', 'Lavando', 'Terminado', 'Pagado']

    try:
        indice = estados.index(estado_actual)
        nuevo_estado = estados[(indice + 1) % len(estados)]
    except ValueError:
        nuevo_estado = 'Recibido'

    ahora = datetime.now()

    if nuevo_estado == 'Lavando':
        conn.execute('UPDATE lavados SET estado = ?, hora_inicio = ? WHERE id = ?', (nuevo_estado, ahora, id))
    elif nuevo_estado == 'Terminado':
        conn.execute('UPDATE lavados SET estado = ?, hora_fin = ? WHERE id = ?', (nuevo_estado, ahora, id))
    else:
        conn.execute('UPDATE lavados SET estado = ? WHERE id = ?', (nuevo_estado, id))

    conn.commit()
    conn.close()

    return redirect(url_for('procesos'))




@app.route('/detalle/<int:lavado_id>')
def detalle_servicio(lavado_id):
    conn = get_db_connection()
    lavado = conn.execute("SELECT * FROM lavados WHERE id = ?", (lavado_id,)).fetchone()

    # Si no existe el lavado, error 404
    if lavado is None:
        return "Servicio no encontrado", 404

    # Obtener el cliente relacionado por placa
    cliente = conn.execute("SELECT * FROM clientes WHERE placa = ?", (lavado['placa'],)).fetchone()

    # Calcular duración si aplica
    duracion = None
    if lavado['hora_inicio'] and lavado['hora_fin']:
        inicio = datetime.fromisoformat(lavado['hora_inicio'])
        fin = datetime.fromisoformat(lavado['hora_fin'])
        duracion = fin - inicio

    conn.close()

    return render_template('detalle_servicio.html', lavado=lavado, cliente=cliente, duracion=duracion)

from datetime import date  # <--- agrega esta línea


from datetime import date

@app.route('/comisiones', methods=['GET'])
def comisiones():
    fecha = request.args.get('fecha')
    if not fecha:
        fecha = date.today().isoformat()  # 'YYYY-MM-DD'

    conn = get_db_connection()

    # Resumen de comisiones DIARIO (solo para la fecha filtrada)
    resumen_query = """
        SELECT lavador, SUM(total) AS total,
            SUM(total) * 0.30 AS comision
        FROM lavados
        WHERE date(fecha) = ?
        GROUP BY lavador
    """
    resumen = conn.execute(resumen_query, (fecha,)).fetchall()

    # Detalle por lavado también filtrado por fecha (coherente con resumen)
    detalle_query = """
        SELECT
            l.lavador,
            c.nombre AS cliente,
            c.modelo,
            l.servicios,
            l.total,
            l.estado,
            l.fecha
        FROM lavados l
        LEFT JOIN clientes c ON l.placa = c.placa
        WHERE date(l.fecha) = ?
        ORDER BY l.fecha DESC
    """
    comisiones = conn.execute(detalle_query, (fecha,)).fetchall()

    conn.close()

    return render_template('comisiones.html', resumen=resumen, comisiones=comisiones, fecha=fecha)


@app.route('/editar_auto', methods=['GET', 'POST'])
def editar_auto():
    conn = get_db_connection()

    if request.method == 'POST':
        placa_original = request.form['placa_original']
        placa = request.form['placa']
        nombre = request.form['nombre']
        telefono = request.form['telefono']
        modelo = request.form['modelo']
        tipo_vehiculo = request.form['tipo_vehiculo']

        conn.execute("""
            UPDATE clientes
            SET placa = ?, nombre = ?, telefono = ?, modelo = ?, tipo_vehiculo = ?
            WHERE placa = ?
        """, (placa, nombre, telefono, modelo, tipo_vehiculo, placa_original))
        conn.commit()
        conn.close()
        return redirect('/')

    # GET
    placa = request.args.get('placa')
    auto = conn.execute("SELECT * FROM clientes WHERE placa = ?", (placa,)).fetchone()
    conn.close()

    if not auto:
        return "Auto no encontrado", 404

    return render_template('editar_auto.html', auto=auto)

@app.route('/eliminar_auto', methods=['POST'])
def eliminar_auto():
    placa = request.form.get('placa')
    if not placa:
        return "Error: No se recibió la placa en el formulario.", 400
    conn = get_db_connection()
    conn.execute("DELETE FROM lavados WHERE placa = ?", (placa,))
    conn.execute("DELETE FROM clientes WHERE placa = ?", (placa,))
    conn.commit()
    conn.close()
    return redirect('/')


from flask import request, redirect, url_for, flash

@app.route('/enviar_mensaje/<int:lavado_id>', methods=['POST'])
def enviar_mensaje(lavado_id):
    mensaje = request.form['mensaje']

    conn = get_db_connection()
    lavado = conn.execute("""
        SELECT l.placa, c.telefono
        FROM lavados l
        LEFT JOIN clientes c ON l.placa = c.placa
        WHERE l.id = ?
    """, (lavado_id,)).fetchone()
    conn.close()

    if lavado and lavado['telefono']:
        numero = lavado['telefono']
        # Aquí puedes usar print, enviar vía Twilio, WhatsApp, etc.
        print(f"Enviando a {numero}: {mensaje}")

        # Ejemplo: redirigir de regreso
        flash('Mensaje enviado correctamente.', 'success')
    else:
        flash('No se pudo encontrar el número de teléfono.', 'danger')

    return redirect(request.referrer or url_for('procesos'))




import sqlite3

conn = sqlite3.connect('autolavado.db')
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS autos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    placa TEXT NOT NULL UNIQUE,
    telefono TEXT,
    modelo TEXT,
    tipo TEXT,
    nombre_cliente TEXT
);
""")

conn.commit()
conn.close()
print("Tabla 'autos' creada correctamente.")

@app.route('/detalle/<int:id>')
def detalle(id):
    conn = get_db_connection()
    servicio = conn.execute("""
        SELECT lavados.*, autos.modelo, autos.placa, autos.nombre, autos.telefono
        FROM lavados
        JOIN autos ON lavados.placa = autos.placa
        WHERE lavados.id = ?
    """, (id,)).fetchone()
    conn.close()
    return render_template('detalle.html', servicio=servicio)

@app.route('/informe')
def informe():
    conn = get_db_connection()

    query = """
    SELECT lavados.*, clientes.modelo
    FROM lavados
    JOIN clientes ON lavados.placa = clientes.placa
    WHERE 1=1
    """
    params = []

    # Filtros
    if request.args.get("fecha"):
        query += " AND DATE(lavados.fecha) = ?"
        params.append(request.args["fecha"])

    if request.args.get("placa"):
        query += " AND lavados.placa LIKE ?"
        params.append(f"%{request.args['placa']}%")

    if request.args.get("modelo"):
        query += " AND clientes.modelo LIKE ?"
        params.append(f"%{request.args['modelo']}%")

    query += " ORDER BY lavados.fecha DESC"

    lavados = conn.execute(query, params).fetchall()
    conn.close()

    # Agrupar por fecha
    agrupado = defaultdict(lambda: {"registros": [], "contador": 0})
    for lavado in lavados:
        try:
            fecha_str = datetime.strptime(lavado["fecha"], "%Y-%m-%d %H:%M:%S.%f").strftime("%Y-%m-%d")
        except ValueError:
            fecha_str = datetime.strptime(lavado["fecha"], "%Y-%m-%d %H:%M:%S").strftime("%Y-%m-%d")

        agrupado[fecha_str]["registros"].append(lavado)
        agrupado[fecha_str]["contador"] += 1

    return render_template("informe.html", agrupado=agrupado)




if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5002, debug=True)
