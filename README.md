# Cerradura Electrónica con RFID y Reconocimiento Facial

### Conexión a la Raspberry Pi de Mecatrónica

- **Usuario de la Raspberry**: pi
- **Contraseña**: generalsavio
- **ip en Mecatrónica**: 192.168.3.11

> Para conectarse mediante ssh en terminal escribir `ssh pi@192.168.3.11`, ingresar la contraseña y `yes` en caso de que pregunte que hacer.
---
### Colaboradores

|Configurar ESP Cam | Modificar Código de Reconocimiento Facial| Ajustar Base de Datos |
| --- | --- | --- |
|[Luciana Galvan](https://github.com/LucianaGalvan)|[Thiago Marino](https://github.com/ThiagoHMarino)| [Matias Tassi](https://github.com/mmtassi) |
|[Agostina Lopez](https://github.com/Eceam5)|[Carolina Ladislao](https://github.com/carolinaladislao) | [Jonathan Miños](https://github.com/JONAMI04) |

---
### Tareas Pendientes

- [x] Crear replica del sistema para pruebas: Conectar una Raspberry Pi, la Esp-cam y un relé además de los componentes necesarios.
- [x] Configurar la Esp-cam: Cargar a la ESP el código necesario para la cámara y asegurar su funcionamiento.
- [ ] Ajustar la base de datos `acceso-lab.sql': Agregarle una tabla que almacene las codificaciones de los rostros admitidos en el laboratorio, pudiendo tener una persona de una a varias (Se pueden tomar varias fotos de una misma persona para ampliar la presición) 
- [ ] Configurar procesos paralelos: Modificar 'acceso.py' para que el sistema del reconocimiento de rostro se ejecute en paralelo al sistema de las tarjetas.
- [ ] Ajustar el código de [Face_reconition_with_espcam](https://github.com/bouwazradhia/Face_reconition_with_espcam) para que compare los rostros detectados con las codificaciones de la base de datos y envié una señal a 'acceso.py' en caso de encontrar una coincidencia (permitiendo abrir la puerta)
- [ ] Realizar el Informe: Elaborar el informe final con imágenes y detalles del proceso.

---
### Consigna en el Campus

>**Nota**: Está desactualizada pero aún así hay datos que considerar.

Objetivo: Desarrollar una cerradura magnética con RFID, para ser aplicada en el laboratorio de mecatrónica (Emulado con Sistemas Embebidos) utilizando Arduino UNO, Raspberry Pi 4,  sensores y actuadores. El sistema deberá recolectar datos de los sensores conectados al Arduino, almacenarlos en una base de datos gestionada por la Raspberry Pi y aplicar técnicas de inteligencia artificial (IA) para procesar los datos y tomar decisiones en tiempo real.

Requisitos del proyecto:

Para los sensores y la recolección de datos, se utilizara el sensor del lector RFID para leer la tarjeta de ingreso y recolectar el identificador único de esa tarjeta. 

Los datos recolectados son:
- Fecha y hora del intento de acceso.
- Estado del acceso (autorizado/denegado).
- Estado de la puerta (abierta/cerrada).
- Duración de apertura de la puerta.

En el caso de la Base de datos y almacenamiento utilizaríamos una Raspberry PI, donde se investigara como posibilidades de bases de datos  el uso de SQLite (base de datos local ligera).

El Análisis con IA podría implementarse en la detección de anomalías para identificar patrones de acceso inusuales (horarios atípicos, accesos repetitivos). Sin IA almacena:

- Estadísticas de accesos por usuario.
- Horarios de tráfico por usuario.
- Detección de intentos de acceso no autorizados.
- Alertas por patrones inusuales (ej: múltiples intentos fallidos).

En la interacción (Actuadores) se usara:

- Electroimán (cerradura electromagnética): Se activa cuando la tarjeta es válida.
- LED indicador: Verde (acceso concedido), Rojo (acceso denegado).
- Buzzer: Señal sonora de puerta abierta. A los 10 segundos sonará.
