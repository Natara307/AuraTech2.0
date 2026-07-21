from flask import Flask, jsonify, render_template
import serial
from threading import Thread
import time
import csv
from datetime import datetime

app = Flask(__name__)

# 🔌 CONFIG SERIAL
PUERTO = 'COM11'
BAUDIOS = 115200

# 📊 VARIABLES GLOBALES
temperatura_actual = 0.0
velocidad_actual = 0.0
estado_actual = "CARGANDO"

# 📁 CSV
archivo_csv = open('datos.csv', mode='w', newline='')
writer = csv.writer(archivo_csv)
writer.writerow(["Fecha", "Temperatura", "PWM", "Estado"])


# 🔥 LECTURA SERIAL (HILO)
def leer_serial():
    global temperatura_actual, velocidad_actual, estado_actual

    while True:
        try:
            ser = serial.Serial(PUERTO, BAUDIOS, timeout=1)
            time.sleep(2)
            print("✅ Conectado a", PUERTO)

            while True:
                linea = ser.readline().decode('utf-8', errors='ignore').strip()

                if linea:
                    print("📥", linea)

                    partes = linea.split(",")

                    if len(partes) == 3:
                        try:
                            temp = float(partes[0])
                            vel = float(partes[1])
                            estado = partes[2]

                            temperatura_actual = temp
                            velocidad_actual = vel
                            estado_actual = estado

                            # 💾 Guardar en CSV
                            fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                            writer.writerow([fecha, temp, vel, estado])
                            archivo_csv.flush()

                        except Exception as e:
                            print("⚠️ Error procesando datos:", e)

        except Exception as e:
            print("❌ Error puerto:", e)
            print("🔄 Reintentando en 5 segundos...")
            time.sleep(5)


# 🌐 RUTAS
@app.route('/')
def index():
    return render_template('Resources.html')

@app.route('/resources')
def resources():
    return render_template('Resources.html')

@app.route('/house')
def house():
    return render_template('house.html')

@app.route('/datos')
def datos():
    return jsonify({
        "temperatura": temperatura_actual,
        "velocidad": velocidad_actual,
        "estado": estado_actual
    })


# ▶️ MAIN
if __name__ == '__main__':
    hilo = Thread(target=leer_serial)
    hilo.daemon = True
    hilo.start()

    app.run(host='0.0.0.0', port=8000, debug=True, use_reloader=False)