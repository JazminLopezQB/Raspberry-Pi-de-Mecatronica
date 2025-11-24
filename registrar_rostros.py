#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Script para registrar rostros de personas en la base de datos.
Toma fotos de una carpeta y guarda los encodings en la tabla rostros_autorizados.
"""

import face_recognition
import json
import os
import sys
from datetime import datetime

# Importar funciones de base de datos
import dbFunctions as DBwrap


def registrar_rostros_desde_carpeta(carpeta_fotos):
    """
    Lee todas las fotos de una carpeta y registra los encodings en la base de datos.
    El nombre del archivo debe ser: ID_PERSONA_nombre.jpg
    Ejemplo: 5_foto1.jpg, 5_foto2.jpg (para persona con ID 5)
    """

    print("="*60)
    print("REGISTRO DE ROSTROS EN BASE DE DATOS")
    print("="*60)
    print(f"\nCarpeta de fotos: {carpeta_fotos}\n")

    if not os.path.exists(carpeta_fotos):
        print(f"ERROR: La carpeta '{carpeta_fotos}' no existe.")
        return

    # Obtener lista de archivos de imagen
    archivos_imagen = [f for f in os.listdir(carpeta_fotos)
                       if f.lower().endswith((".png", ".jpg", ".jpeg"))]

    if len(archivos_imagen) == 0:
        print("ERROR: No se encontraron imágenes en la carpeta.")
        return

    print(f"Se encontraron {len(archivos_imagen)} imágenes.\n")

    con = DBwrap.openDB()
    cursor = con.cursor()

    registrados = 0
    errores = 0

    for archivo in archivos_imagen:
        print(f"Procesando: {archivo}...")

        try:
            # Extraer ID de persona del nombre del archivo (formato: ID_nombre.jpg)
            id_persona = int(archivo.split('_')[0])

            # Verificar que la persona existe en la base de datos
            query_persona = "SELECT personas_id, personas_nombre, personas_apellido FROM personas WHERE personas_id = %s"
            cursor.execute(query_persona, (id_persona,))
            persona = cursor.fetchone()

            if not persona:
                print(f"  ERROR: No existe persona con ID {id_persona} en la base de datos.")
                errores += 1
                continue

            nombre_completo = f"{persona[1]} {persona[2]}"

            # Cargar la imagen y obtener el encoding
            ruta_imagen = os.path.join(carpeta_fotos, archivo)
            imagen = face_recognition.load_image_file(ruta_imagen)
            encodings = face_recognition.face_encodings(imagen)

            if len(encodings) == 0:
                print(f"  ERROR: No se detectó ningún rostro en la imagen.")
                errores += 1
                continue

            if len(encodings) > 1:
                print(f"  ADVERTENCIA: Se detectaron {len(encodings)} rostros. Usando el primero.")

            # Tomar el primer encoding detectado
            encoding = encodings[0]

            # Convertir el encoding a JSON para guardarlo en la BD
            encoding_json = json.dumps(encoding.tolist())

            # Insertar en la base de datos
            query_insert = """
                INSERT INTO rostros_autorizados 
                (rostros_id_persona, rostros_encoding, rostros_nombre_imagen, rostros_fecha_registro)
                VALUES (%s, %s, %s, %s)
            """

            fecha_actual = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            cursor.execute(query_insert, (id_persona, encoding_json, archivo, fecha_actual))

            print(f"  ✓ Registrado exitosamente para: {nombre_completo} (ID: {id_persona})")
            registrados += 1

        except ValueError:
            print(f"  ERROR: Nombre de archivo inválido. Debe empezar con ID_persona (ej: 5_foto1.jpg)")
            errores += 1
        except Exception as e:
            print(f"  ERROR: {e}")
            errores += 1

    # Guardar cambios en la base de datos
    DBwrap.commitDB(con)
    DBwrap.closeDB(con)

    # Resumen
    print("\n" + "="*60)
    print("RESUMEN DEL REGISTRO")
    print("="*60)
    print(f"Total de imágenes procesadas: {len(archivos_imagen)}")
    print(f"Rostros registrados exitosamente: {registrados}")
    print(f"Errores: {errores}")
    print("="*60 + "\n")


def listar_rostros_registrados():
    """
    Muestra todos los rostros registrados en la base de datos.
    """
    print("\n" + "="*60)
    print("ROSTROS REGISTRADOS EN LA BASE DE DATOS")
    print("="*60 + "\n")

    con = DBwrap.openDB()
    cursor = con.cursor()

    query = """
        SELECT r.rostros_id, r.rostros_id_persona, p.personas_nombre, p.personas_apellido,
               r.rostros_nombre_imagen, r.rostros_fecha_registro
        FROM rostros_autorizados r
        INNER JOIN personas p ON r.rostros_id_persona = p.personas_id
        ORDER BY r.rostros_id_persona, r.rostros_id
    """

    cursor.execute(query)
    resultados = cursor.fetchall()

    if len(resultados) == 0:
        print("No hay rostros registrados en la base de datos.\n")
    else:
        persona_actual = None
        contador = 0

        for resultado in resultados:
            rostro_id = resultado[0]
            persona_id = resultado[1]
            nombre = resultado[2]
            apellido = resultado[3]
            imagen = resultado[4]
            fecha = resultado[5]

            if persona_id != persona_actual:
                if persona_actual is not None:
                    print()
                persona_actual = persona_id
                contador += 1
                print(f"{contador}. {nombre} {apellido} (ID: {persona_id})")

            print(f"   - Rostro ID: {rostro_id} | Imagen: {imagen} | Fecha: {fecha}")

        print(f"\nTotal de personas con rostros registrados: {contador}")
        print(f"Total de encodings: {len(resultados)}\n")

    DBwrap.closeDB(con)


def main():
    if len(sys.argv) < 2:
        print("\nUSO DEL SCRIPT:")
        print("  Para registrar rostros:")
        print("    python registrar_rostros.py /ruta/a/carpeta/fotos")
        print("\n  Para listar rostros registrados:")
        print("    python registrar_rostros.py --listar")
        print("\nFormato de nombres de archivo: ID_nombre.jpg")
        print("Ejemplo: 5_foto1.jpg, 5_foto2.jpg (para persona con ID 5)\n")
        return

    if sys.argv[1] == "--listar":
        listar_rostros_registrados()
    else:
        carpeta = sys.argv[1]
        registrar_rostros_desde_carpeta(carpeta)


if __name__ == '__main__':
    main()