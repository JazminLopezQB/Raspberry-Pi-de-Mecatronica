#!/usr/bin/env python
#!/usr/bin python

# from playsound import playsound
import sys
import os
import time
import logging
import threading  # para procesos (hilos) en paralelo

import dbFunctions as DBwrap
import face_recognition_db  # modulo de reconocimiento facial

try:
    import RPi.GPIO as GPIO
except Exception:
    print("Error importing RPi.GPIO!")

try:
    import serial
except Exception:
    print("Error importing pySerial")

try:
    serialPort = serial.Serial(
        port='/dev/ttyAMA0',
        baudrate=9600,
        bytesize=8,
        parity='N',
        stopbits=1,
        timeout=0
    )
except Exception:
    print("Error opening serial port")

# LOG_LEVEL = logging.INFO
LOG_LEVEL = logging.DEBUG

LOG_FILE = "/home/pi/acceso/acceso.log"
LOG_FORMAT = "%(asctime)s %(levelname)s \t%(message)s"

logging.basicConfig(filename=LOG_FILE, format=LOG_FORMAT, level=LOG_LEVEL)

time.sleep(15)

largoCodigo = 12
largoData = largoCodigo + 2

dias_semana_dict = {'0': 1, '1': 2, '2': 4, '3': 8, '4': 16, '5': 32, '6': 64}
tarjetas_estado = {"asignada": 1, "libre": 0, "bloqueada": 2}
log_ingresos_eventos = {
    "ingreso": 1,
    "nueva": 2,
    "bloqueada": 3,
    "libre": 4,
    "no autorizada": 5,
    "boton": 6
}
log_sys_eventos = {"inicio": 1, "cierre": 2}

# Diccionarios para definir pines.
pins_o_l = [37, 35, 33, 31, 29]
pins_o = {
    "led_rojo": 37,
    "led_azul": 33,
    "led_verde": 35,
    "rele": 29,
    "buzzer": 31
}
pins_i_l = [15]
pins_i = {"boton": 15}

notes = {
    'B0': 31,
    'C1': 33, 'CS1': 35,
    'D1': 37, 'DS1': 39,
    'EB1': 39,
    'E1': 41,
    'F1': 44, 'FS1': 46,
    'G1': 49, 'GS1': 52,
    'A1': 55, 'AS1': 58,
    'BB1': 58,
    'B1': 62,
    'C2': 65, 'CS2': 69,
    'D2': 73, 'DS2': 78,
    'EB2': 78,
    'E2': 82,
    'F2': 87, 'FS2': 93,
    'G2': 98, 'GS2': 104,
    'A2': 110, 'AS2': 117,
    'BB2': 123,
    'B2': 123,
    'C3': 131, 'CS3': 139,
    'D3': 147, 'DS3': 156,
    'EB3': 156,
    'E3': 165,
    'F3': 175, 'FS3': 185,
    'G3': 196, 'GS3': 208,
    'A3': 220, 'AS3': 233,
    'BB3': 233,
    'B3': 247,
    'C4': 262, 'CS4': 277,
    'D4': 294, 'DS4': 311,
    'EB4': 311,
    'E4': 330,
    'F4': 349, 'FS4': 370,
    'G4': 392, 'GS4': 415,
    'A4': 440, 'AS4': 466,
    'BB4': 466,
    'B4': 494,
    'C5': 523, 'CS5': 554,
    'D5': 587, 'DS5': 622,
    'EB5': 622,
    'E5': 659,
    'F5': 698, 'FS5': 740,
    'G5': 784, 'GS5': 831,
    'A5': 880, 'AS5': 932,
    'BB5': 932,
    'B5': 988,
    'C6': 1047, 'CS6': 1109,
    'D6': 1175, 'DS6': 1245,
    'EB6': 1245,
    'E6': 1319,
    'F6': 1397, 'FS6': 1480,
    'G6': 1568, 'GS6': 1661,
    'A6': 1760, 'AS6': 1865,
    'BB6': 1865,
    'B6': 1976,
    'C7': 2093, 'CS7': 2217,
    'D7': 2349, 'DS7': 2489,
    'EB7': 2489,
    'E7': 2637,
    'F7': 2794, 'FS7': 2960,
    'G7': 3136, 'GS7': 3322,
    'A7': 3520, 'AS7': 3729,
    'BB7': 3729,
    'B7': 3951,
    'C8': 4186, 'CS8': 4435,
    'D8': 4699, 'DS8': 4978
}

melody = [
    notes['E7'], notes['E7'], 0, notes['E7'],
    0, notes['C7'], notes['E7'], 0,
    notes['G7'], 0, 0, 0,
    notes['G6'], 0, 0, 0,

    notes['C7'], 0, 0, notes['G6'],
    0, 0, notes['E6'], 0,
    0, notes['A6'], 0, notes['B6'],
    0, notes['AS6'], notes['A6'], 0,

    notes['G6'], notes['E7'], notes['G7'],
    notes['A7'], 0, notes['F7'], notes['G7'],
    0, notes['E7'], 0, notes['C7'],
    notes['D7'], notes['B6'], 0, 0,

    notes['C7'], 0, 0, notes['G6'],
    0, 0, notes['E6'], 0,
    0, notes['A6'], 0, notes['B6'],
    0, notes['AS6'], notes['A6'], 0,

    notes['G6'], notes['E7'], notes['G7'],
    notes['A7'], 0, notes['F7'], notes['G7'],
    0, notes['E7'], 0, notes['C7'],
    notes['D7'], notes['B6'], 0, 0
]
tempo = [
    12, 12, 12, 12,
    12, 12, 12, 12,
    12, 12, 12, 12,
    12, 12, 12, 12,

    12, 12, 12, 12,
    12, 12, 12, 12,
    12, 12, 12, 12,
    12, 12, 12, 12,

    9, 9, 9,
    12, 12, 12, 12,
    12, 12, 12, 12,
    12, 12, 12, 12,

    12, 12, 12, 12,
    12, 12, 12, 12,
    12, 12, 12, 12,
    12, 12, 12, 12,

    9, 9, 9,
    12, 12, 12, 12,
    12, 12, 12, 12,
    12, 12, 12, 12,
]

underworld_melody = [
    notes['C4'], notes['C5'], notes['A3'], notes['A4'],
    notes['AS3'], notes['AS4'], 0,
    0,
    notes['C4'], notes['C5'], notes['A3'], notes['A4'],
    notes['AS3'], notes['AS4'], 0,
    0,
    notes['F3'], notes['F4'], notes['D3'], notes['D4'],
    notes['DS3'], notes['DS4'], 0,
    0,
    notes['F3'], notes['F4'], notes['D3'], notes['D4'],
    notes['DS3'], notes['DS4'], 0,
    0, notes['DS4'], notes['CS4'], notes['D4'],
    notes['CS4'], notes['DS4'],
    notes['DS4'], notes['GS3'],
    notes['G3'], notes['CS4'],
    notes['C4'], notes['FS4'], notes['F4'], notes['E3'], notes['AS4'], notes['A4'],
    notes['GS4'], notes['DS4'], notes['B3'],
    notes['AS3'], notes['A3'], notes['GS3'],
    0, 0, 0
]

underworld_tempo = [
    12, 12, 12, 12,
    12, 12, 6,
    3,
    12, 12, 12, 12,
    12, 12, 6,
    3,
    12, 12, 12, 12,
    12, 12, 6,
    3,
    12, 12, 12, 12,
    12, 12, 6,
    6, 18, 18, 18,
    6, 6,
    6, 6,
    6, 6,
    18, 18, 18, 18, 18, 18,
    10, 10, 10,
    10, 10, 10,
    3, 3, 3
]

star_wars_melody = [
    notes['G4'], notes['G4'], notes['G4'],
    notes['EB4'], 0, notes['BB4'], notes['G4'],
    notes['EB4'], 0, notes['BB4'], notes['G4'], 0,

    notes['D4'], notes['D4'], notes['D4'],
    notes['EB4'], 0, notes['BB3'], notes['FS3'],
    notes['EB3'], 0, notes['BB3'], notes['G3'], 0,

    notes['G4'], 0, notes['G3'], notes['G3'], 0,
    notes['G4'], 0, notes['FS4'], notes['F4'],
    notes['E4'], notes['EB4'], notes['E4'], 0,
    notes['GS3'], notes['CS3'], 0,

    notes['C3'], notes['B3'], notes['BB3'], notes['A3'], notes['BB3'], 0,
    notes['EB3'], notes['FS3'], notes['EB3'], notes['FS3'],
    notes['BB3'], 0, notes['G3'], notes['BB3'], notes['D4'], 0,

    notes['G4'], 0, notes['G3'], notes['G3'], 0,
    notes['G4'], 0, notes['FS4'], notes['F4'],
    notes['E4'], notes['EB4'], notes['E4'], 0,
    notes['GS3'], notes['CS3'], 0,

    notes['C3'], notes['B3'], notes['BB3'], notes['A3'], notes['BB3'], 0,

    notes['EB3'], notes['FS3'], notes['EB3'],
    notes['BB3'], notes['G3'], notes['EB3'], 0, notes['BB3'], notes['G3'],
]

star_wars_tempo = [
    2, 2, 2,
    4, 8, 6, 2,
    4, 8, 6, 2, 8,

    2, 2, 2,
    4, 8, 6, 2,
    4, 8, 6, 2, 8,

    2, 16, 4, 4, 8,
    2, 8, 4, 6,
    6, 4, 4, 8,
    4, 2, 8,
    4, 4, 6, 4, 2, 8,
    4, 2, 4, 4,
    2, 8, 4, 6, 2, 8,

    2, 16, 4, 4, 8,
    2, 8, 4, 6,
    6, 4, 4, 8,
    4, 2, 8,
    4, 4, 6, 4, 2, 8,
    4, 2, 2,
    4, 2, 4, 8, 4, 2,
]

# BUCLE PRINCIPAL DEL SISTEMA DE TARJETAS (RFID)
def loop_tarjetas():
    global serialPort

    while True:
        if serialPort.in_waiting >= largoData:
            data = readData(serialPort)
            print("Recibi por serial:\n" + data)
            logging.info("Recibi una tarjeta por serial.")
            logging.debug("data=%s", data)

            con = DBwrap.openDB()
            tarjeta = DBwrap.buscarTarjeta(con, data)

            if tarjeta is not None:  # Obtuve una respuesta no vacía
                if tarjeta["tarjetas_estado"] == tarjetas_estado["asignada"]:
                    print("Recibi una tarjeta asignada.")
                    logging.info("La tarjeta recibida esta asignada.")
                    if tarjeta["tarjetas_id_persona"] != 0:
                        persona = DBwrap.buscarPersona(con, tarjeta["tarjetas_id_persona"])
                        if persona is not None:
                            print("Encontre a la persona asignada.")
                            logging.info("La persona esta en la base de datos.")
                            if persona["personas_nivel"] & dias_semana_dict[time.strftime("%w")]:
                                print("La persona esta autorizada.")
                                logging.info("La persona tiene acceso.")

                                DBwrap.updateFechaPersona(con, persona["personas_id"])
                                DBwrap.updateFechaTarjeta(con, tarjeta["tarjetas_codigo"])
                                DBwrap.logIngreso(
                                    con,
                                    persona["personas_id"],
                                    tarjeta["tarjetas_codigo"],
                                    log_ingresos_eventos["ingreso"]
                                )
                                DBwrap.commitDB(con)

                                openDoor()
                            else:
                                print("La persona no esta autorizada.")
                                logging.info("La persona no esta autorizada.")

                                DBwrap.updateFechaTarjeta(con, tarjeta["tarjetas_codigo"])
                                DBwrap.logIngreso(
                                    con,
                                    persona["personas_id"],
                                    tarjeta["tarjetas_codigo"],
                                    log_ingresos_eventos["no autorizada"]
                                )
                                DBwrap.commitDB(con)

                                notAuthorized()

                elif tarjeta["tarjetas_estado"] == tarjetas_estado["libre"]:
                    print("Recibi una tarjeta libre.")
                    logging.info("La tarjeta recibida esta libre.")
                    DBwrap.updateFechaTarjeta(con, tarjeta["tarjetas_codigo"])
                    DBwrap.logIngreso(
                        con,
                        '',
                        tarjeta["tarjetas_codigo"],
                        log_ingresos_eventos["libre"]
                    )
                    DBwrap.commitDB(con)

                    notAuthorized()

                elif tarjeta["tarjetas_estado"] == tarjetas_estado["bloqueada"]:
                    print("Recibi una tarjeta bloqueada.")
                    logging.info("La tarjeta recibida esta bloqueada.")
                    DBwrap.logIngreso(
                        con,
                        '',
                        tarjeta["tarjetas_codigo"],
                        log_ingresos_eventos["bloqueada"]
                    )
                    DBwrap.commitDB(con)

                    notAuthorized()

            else:
                # La tarjeta no esta en la base de datos. La agrego y termino.
                print("Recibi una tarjeta nueva, la guardo.")
                logging.info("La tarjeta recibida es nueva.")
                DBwrap.altaTarjeta(con, data)
                DBwrap.commitDB(con)
                newRFID()

            DBwrap.closeDB(con)

            data = ''
            time.sleep(1)
            serialPort.reset_input_buffer()


# -------------------------------------------------------------------
# FUNCIÓN PRINCIPAL: coordina todo y lanza los hilos en paralelo
# -------------------------------------------------------------------
def main():
    # FLUSH SERIAL I/O BUFFER
    serialPort.reset_input_buffer()
    serialPort.reset_output_buffer()

    logging.info("Inicio del Sistema.")

    con = DBwrap.openDB()
    DBwrap.logSys(con, log_sys_eventos["inicio"])
    DBwrap.commitDB(con)
    DBwrap.closeDB(con)

    GPIO.setmode(GPIO.BOARD)
    GPIO.setwarnings(True)  # podría ser False

    for p in pins_i_l:
        GPIO.setup(p, GPIO.IN)

    for p in pins_o_l:
        GPIO.setup(p, GPIO.OUT, initial=GPIO.LOW)

    # GPIO.add_event_detect(pins_i["boton"], GPIO.RISING,
    #                      callback=botonI, bouncetime=5000)

    GPIO.output(pins_o["led_rojo"], GPIO.HIGH)
    GPIO.output(pins_o["led_verde"], GPIO.LOW)

    GPIO.output(pins_o["buzzer"], GPIO.HIGH)
    time.sleep(0.1)
    GPIO.output(pins_o["buzzer"], GPIO.LOW)

    # ---------------------------
    # LANZAR PROCESOS EN PARALELO
    # ---------------------------

    # Hilo para sistema de tarjetas (RFID)
    hilo_tarjetas = threading.Thread(target=loop_tarjetas, daemon=True)

    # Hilo para sistema de reconocimiento facial
    # Usa la función main() del script face_recognition_db.py
    hilo_rostros = threading.Thread(target=face_recognition_db.main, daemon=True)

    # Iniciar hilos
    hilo_tarjetas.start()
    hilo_rostros.start()

    # Mantener el programa principal vivo y manejar Ctrl+C
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        GPIO.output(pins_o["led_rojo"], GPIO.LOW)
        GPIO.output(pins_o["led_verde"], GPIO.LOW)
        GPIO.output(pins_o["led_azul"], GPIO.LOW)
        GPIO.output(pins_o["rele"], GPIO.LOW)
        GPIO.output(pins_o["buzzer"], GPIO.LOW)

        GPIO.cleanup()
        serialPort.close()
        logging.info("Cierre del Sistema.")

        con = DBwrap.openDB()
        DBwrap.logSys(con, log_sys_eventos["cierre"])
        DBwrap.commitDB(con)
        DBwrap.closeDB(con)


def botonI(arg):
    con = DBwrap.openDB()
    DBwrap.logIngreso(con, '', '', log_ingresos_eventos["boton"])
    DBwrap.commitDB(con)
    DBwrap.closeDB(con)
    print("interr")
    openDoor(2.5)


def notAuthorized(t=3):
    GPIO.output(pins_o["led_rojo"], GPIO.HIGH)
    GPIO.output(pins_o["led_verde"], GPIO.LOW)
    GPIO.output(pins_o["buzzer"], GPIO.HIGH)
    time.sleep(0.1)
    GPIO.output(pins_o["buzzer"], GPIO.LOW)
    time.sleep(0.3)
    GPIO.output(pins_o["buzzer"], GPIO.HIGH)
    time.sleep(0.1)
    GPIO.output(pins_o["buzzer"], GPIO.LOW)
    time.sleep(0.3)
    GPIO.output(pins_o["buzzer"], GPIO.HIGH)
    time.sleep(0.1)
    GPIO.output(pins_o["buzzer"], GPIO.LOW)
    time.sleep(t - 0.9)
    GPIO.output(pins_o["led_rojo"], GPIO.HIGH)
    GPIO.output(pins_o["led_verde"], GPIO.LOW)
    logging.debug("notAuthorized")


def newRFID(t=1.5):
    GPIO.output(pins_o["led_rojo"], GPIO.HIGH)
    GPIO.output(pins_o["led_verde"], GPIO.HIGH)
    time.sleep(t / 4.0)
    GPIO.output(pins_o["led_rojo"], GPIO.LOW)
    GPIO.output(pins_o["led_verde"], GPIO.LOW)
    time.sleep(t / 4.0)
    GPIO.output(pins_o["led_rojo"], GPIO.HIGH)
    GPIO.output(pins_o["led_verde"], GPIO.HIGH)
    time.sleep(t / 4.0)
    GPIO.output(pins_o["led_rojo"], GPIO.LOW)
    GPIO.output(pins_o["led_verde"], GPIO.LOW)
    time.sleep(t / 4.0)
    GPIO.output(pins_o["led_rojo"], GPIO.HIGH)
    logging.debug("newRFID")


def openDoor(t=3):
    GPIO.output(pins_o["rele"], GPIO.HIGH)
    GPIO.output(pins_o["led_verde"], GPIO.HIGH)
    GPIO.output(pins_o["led_rojo"], GPIO.LOW)
    GPIO.output(pins_o["buzzer"], GPIO.HIGH)
    # playsound("../clarinete.wav")
    time.sleep(0.1)
    GPIO.output(pins_o["buzzer"], GPIO.LOW)
    time.sleep(t - 0.1)
    GPIO.output(pins_o["rele"], GPIO.LOW)
    GPIO.output(pins_o["led_verde"], GPIO.LOW)
    GPIO.output(pins_o["led_rojo"], GPIO.HIGH)
    logging.debug("openDoor")
    # play(underworld_melody, underworld_tempo, 1.3, 0.800)
    # play(star_wars_melody, star_wars_tempo, 0.50, 1.000)


def play(melody, tempo, pause, pace=0.800):
    for i in range(len(melody)):  # Play song
        noteDuration = pace / tempo[i]
        buzz(melody[i], noteDuration)  # Change the frequency along the song note
        pauseBetweenNotes = noteDuration * pause
        time.sleep(pauseBetweenNotes)


def buzz(frequency, length):
    """Genera un tono en el buzzer."""

    if frequency == 0:
        time.sleep(length)
        return

    period = 1.0 / frequency
    delayValue = period / 2
    numCycles = int(length * frequency)

    for _ in range(numCycles):
        GPIO.output(31, True)
        time.sleep(delayValue)
        GPIO.output(31, False)
        time.sleep(delayValue)


def readData(s):
    data = ''
    while s.in_waiting or len(data) < largoCodigo:
        c = s.read()
        if c.isdigit() or c.isalpha():
            # en Python3 read() devuelve bytes; si hace falta:
            # c = c.decode('ascii', errors='ignore')
            data += c

    if len(data) > largoCodigo:  # recorto al largo del código
        data = data[0:largoCodigo]
    return data


if __name__ == "__main__":
    main()
