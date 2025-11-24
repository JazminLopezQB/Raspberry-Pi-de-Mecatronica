#COMPLETAR LINEA 22
#!/usr/bin/env python
# -*- coding: utf-8 -*-

import face_recognition
import cv2
from imutils.video import WebcamVideoStream
import imutils
import numpy as np
import json
import time

# Importar funciones de base de datos del proyecto
import dbFunctions as DBwrap

# Importar funciones del sistema de acceso para abrir la puerta
import sys
sys.path.append('/home/pi/acceso')
from acceso import openDoor, log_ingresos_eventos

# URL de la ESP-CAM (cambiar por la IP real de tu ESP-CAM)
ESPCAM_URL = 'http://192.168.3.XXX:81/stream'  # Aca tengo entendido que hay que poner la ip de la espcam

# Tiempo mínimo entre reconocimientos de la misma persona (en segundos)
TIEMPO_ESPERA = 10

# Diccionario para trackear últimos accesos y evitar aperturas repetidas
ultimos_accesos = {}


def cargar_rostros_desde_db():
    """
    Carga todos los encodings de rostros autorizados desde la base de datos.
    Retorna dos listas: encodings y IDs de personas correspondientes.
    """
    print("Cargando rostros autorizados desde la base de datos...")

    con = DBwrap.openDB()
    cursor = con.cursor()

    # Consultar todos los rostros autorizados
    query = """
        SELECT r.rostros_id, r.rostros_id_persona, r.rostros_encoding, 
               p.personas_nombre, p.personas_apellido
        FROM rostros_autorizados r
        INNER JOIN personas p ON r.rostros_id_persona = p.personas_id
        WHERE p.personas_nivel > 0
    """

    cursor.execute(query)
    resultados = cursor.fetchall()

    known_face_encodings = []
    known_face_personas = []

    for resultado in resultados:
        rostro_id = resultado[0]
        persona_id = resultado[1]
        encoding_json = resultado[2]
        nombre = resultado[3]
        apellido = resultado[4]

        # Convertir el encoding de JSON a numpy array
        try:
            encoding = np.array(json.loads(encoding_json))
            known_face_encodings.append(encoding)
            known_face_personas.append({
                'id': persona_id,
                'nombre': nombre,
                'apellido': apellido,
                'rostro_id': rostro_id
            })
            print(f"  - Cargado: {nombre} {apellido} (ID: {persona_id})")
        except Exception as e:
            print(f"Error cargando encoding ID {rostro_id}: {e}")

    DBwrap.closeDB(con)

    print(f"\nTotal de rostros cargados: {len(known_face_encodings)}\n")
    return known_face_encodings, known_face_personas


def puede_acceder(persona_id):
    """
    Verifica si ha pasado suficiente tiempo desde el último acceso de esta persona.
    Evita aperturas repetidas de puerta en corto tiempo.
    """
    tiempo_actual = time.time()

    if persona_id in ultimos_accesos:
        tiempo_transcurrido = tiempo_actual - ultimos_accesos[persona_id]
        if tiempo_transcurrido < TIEMPO_ESPERA:
            return False

    ultimos_accesos[persona_id] = tiempo_actual
    return True


def registrar_acceso(persona_id, tarjeta_codigo=''):
    """
    Registra el acceso en la base de datos (similar a como lo hace acceso.py).
    """
    con = DBwrap.openDB()

    # Actualizar fecha de último acceso de la persona
    DBwrap.updateFechaPersona(con, persona_id)

    # Registrar en el log de ingresos (evento de reconocimiento facial)
    DBwrap.logIngreso(con, persona_id, tarjeta_codigo, log_ingresos_eventos["ingreso"])

    DBwrap.commitDB(con)
    DBwrap.closeDB(con)


def main():
    print("="*60)
    print("SISTEMA DE RECONOCIMIENTO FACIAL - ACCESO AL LABORATORIO")
    print("="*60)
    print("\nPresiona 'q' para salir\n")

    # Cargar rostros autorizados desde la base de datos
    known_face_encodings, known_face_personas = cargar_rostros_desde_db()

    if len(known_face_encodings) == 0:
        print("ERROR: No hay rostros autorizados en la base de datos.")
        print("Por favor, registra rostros primero usando el script de registro.")
        return

    # Abrir stream de video de la ESP-CAM
    print(f"Conectando a ESP-CAM en: {ESPCAM_URL}")
    try:
        cap = WebcamVideoStream(ESPCAM_URL).start()
        print("Conexión establecida. Sistema activo.\n")
    except Exception as e:
        print(f"ERROR: No se pudo conectar a la ESP-CAM: {e}")
        return

    # Variables para optimización
    frame_count = 0
    process_every_n_frames = 2  # Procesar cada 2 frames para mejorar rendimiento

    while True:
        frame = cap.read()
        frame_count += 1

        # Procesar solo cada N frames para mejorar rendimiento
        if frame_count % process_every_n_frames != 0:
            cv2.imshow('Reconocimiento Facial - Acceso Lab', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
            continue

        # Redimensionar frame para mejorar velocidad de procesamiento
        frame_small = imutils.resize(frame, width=400)

        # Detectar rostros en el frame
        face_locations = face_recognition.face_locations(frame_small)
        face_encodings = face_recognition.face_encodings(frame_small, face_locations)

        # Procesar cada rostro detectado
        for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
            # Escalar coordenadas de vuelta al tamaño original
            scale = frame.shape[1] / 400.0
            top = int(top * scale)
            right = int(right * scale)
            bottom = int(bottom * scale)
            left = int(left * scale)

            # Comparar con rostros conocidos
            matches = face_recognition.compare_faces(known_face_encodings, face_encoding, tolerance=0.6)
            name = "Desconocido"
            persona_info = None

            # Si hay coincidencia, obtener la mejor
            if True in matches:
                # Calcular distancias para encontrar la mejor coincidencia
                face_distances = face_recognition.face_distance(known_face_encodings, face_encoding)
                best_match_index = np.argmin(face_distances)

                if matches[best_match_index]:
                    persona_info = known_face_personas[best_match_index]
                    name = f"{persona_info['nombre']} {persona_info['apellido']}"

                    # Verificar si puede acceder (cooldown)
                    if puede_acceder(persona_info['id']):
                        print(f"\n{'='*60}")
                        print(f"ACCESO AUTORIZADO: {name}")
                        print(f"ID Persona: {persona_info['id']}")
                        print(f"{'='*60}\n")

                        # Registrar el acceso en la base de datos
                        registrar_acceso(persona_info['id'], tarjeta_codigo='FACIAL')

                        # ABRIR LA PUERTA
                        openDoor(3)  # 3 segundos de apertura

                        # Color verde para acceso autorizado
                        color = (0, 255, 0)
                    else:
                        print(f"Acceso reciente detectado para {name}, esperando cooldown...")
                        color = (255, 165, 0)  # Naranja para cooldown
                        name += " (Esperando...)"
            else:
                color = (0, 0, 255)  # Rojo para desconocido

            # Dibujar rectángulo y nombre en el frame
            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
            cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
            cv2.putText(frame, name, (left + 6, bottom - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)

        # Mostrar el frame con las detecciones
        cv2.imshow('Reconocimiento Facial - Acceso Lab', frame)

        # Salir con 'q'
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # Limpiar recursos
    print("\nCerrando sistema...")
    cap.stop()
    cv2.destroyAllWindows()
    print("Sistema cerrado correctamente.")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nSistema detenido por el usuario.")
    except Exception as e:
        print(f"\nERROR CRÍTICO: {e}")
        import traceback
        traceback.print_exc()