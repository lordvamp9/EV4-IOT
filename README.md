<div align="center">
  <img src="docs/assets/logo.png" alt="IoTClimaRiego Logo" width="128" />
  <h1>IoTClimaRiego — EV4 IoT</h1>
  <p><strong>Sistema IoT de monitoreo ambiental y control remoto de ventilación y riego con ESP32, AWS IoT Core, Cloud Firestore y aplicación móvil Android</strong></p>

  <p>
    <img src="https://img.shields.io/badge/ESP32-PlatformIO%20%7C%20Arduino-E7352C?style=for-the-badge&logo=espressif&logoColor=white" alt="ESP32 PlatformIO" />
    <img src="https://img.shields.io/badge/Android-Kotlin%20(SDK%2024--36)-3DDC84?style=for-the-badge&logo=android&logoColor=1B263B" alt="Android Kotlin" />
    <img src="https://img.shields.io/badge/Gateway-Python%203-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python Gateway" />
    <img src="https://img.shields.io/badge/AWS-IoT%20Core%20(MQTT%20TLS%208883)-FF9900?style=for-the-badge&logo=amazonaws&logoColor=1B263B" alt="AWS IoT Core" />
    <img src="https://img.shields.io/badge/Firebase-Auth%20%26%20Firestore-DD2C00?style=for-the-badge&logo=firebase&logoColor=white" alt="Firebase" />
  </p>
  <p>
    <img src="https://img.shields.io/badge/Integridad-SHA--256%20Checksum-1F4E79?style=flat-square" alt="SHA-256" />
    <img src="https://img.shields.io/badge/Seguridad-Mutual%20TLS%20X.509-1B263B?style=flat-square" alt="Mutual TLS" />
    <img src="https://img.shields.io/badge/Est%C3%A1ndares-ISO%2027001%2F27002%20%7C%20ISA%2062443-4B5563?style=flat-square" alt="OT Standards" />
    <img src="https://img.shields.io/badge/Licencia-MIT-0E7C66?style=flat-square" alt="MIT License" />
    <img src="https://img.shields.io/badge/Autor-vamp9-C8102E?style=flat-square" alt="vamp9" />
  </p>
</div>

---

## Descripción general

**IoTClimaRiego** es una solución extremo a extremo de monitoreo climático y actuación remota diseñada para la asignatura **Aplicaciones Móviles para IoT (TI3042 — Unidad 4)**. El sistema integra un nodo físico basado en **ESP32** con sensor ambiental **DHT11**, servomotor **SG90** (compuerta de ventilación) y módulo **relé de 5 V** (orden lógica de riego con contactos libres de carga), enlazado mediante **MQTT sobre TLS mutuo (AWS IoT Core)**, un **gateway en Python**, **Cloud Firestore / Firebase Authentication** y una aplicación móvil nativa en **Kotlin** con gemelo digital 3D interactivo y consola de trazabilidad TX/RX.

> **Nota de seguridad:** Este repositorio contiene únicamente código fuente, diagramas, reglas de ejemplo y plantillas de configuración (`*.example*`). Ninguna clave privada, certificado X.509, credencial de Firebase ni contraseña forma parte del historial de Git. Consulta [SECURITY.md](SECURITY.md) antes de desplegar.

---

## Arquitectura del sistema

<div align="center">
  <img src="docs/assets/arquitectura.png" alt="Arquitectura bidireccional de telemetría y comandos" width="100%" />
</div>

- **Telemetría ascendente:** El ESP32 muestrea el sensor DHT11 cada 5 s, calcula un checksum SHA-256 truncado a 8 caracteres hexadecimales y publica por MQTT/TLS (puerto 8883) en AWS IoT Core. El gateway en Python valida estructura, rangos e integridad, y escribe en Cloud Firestore (`telemetria`, `historial` y `actuadores`). Opcionalmente, AWS IoT Core replica en DynamoDB mediante regla `DynamoDBv2`.
- **Control descendente y ACK:** La aplicación Android crea una orden autenticada en `commands/<id>` (con TTL de 30 s). El gateway verifica formato y vigencia, publica hacia el broker MQTT (`SENT`) y registra el `ACK` devuelto por el ESP32 con el mismo identificador.
- **Diagnóstico serial local:** El firmware expone consola USB a `115 200` baudios (`SERIAL_TX`, `SERIAL_ACK`) y acepta comandos locales (`CMD:PING=1`, `CMD:VENT=1/0`, `CMD:BOMBA=1/0`).

---

## Hardware y esquema de conexión

<div align="center">
  <img src="docs/assets/esquema_conexion.png" alt="Esquema de conexión física del prototipo ESP32" width="100%" />
</div>

| Componente | Rol | Pin ESP32 | Alimentación | Comportamiento en firmware |
| :--- | :--- | :--- | :--- | :--- |
| **Sensor DHT11** | Adquisición ambiental | `GPIO 15` (DATA) | 3,3 V desde ESP32 + GND | Muestreo cada 5 s; descarte automático de lecturas inválidas |
| **Servomotor SG90** | Compuerta de ventilación | `GPIO 18` (PWM) | Fuente externa 5 V + GND común | Apertura entre 0° y 90° en modo automático o manual |
| **Módulo relé 5 V** | Orden lógica de riego | `GPIO 19` (IN) | Fuente externa 5 V + GND común | Polaridad `LOW`/`HIGH` configurable; bornes `COM`, `NO`, `NC` libres |
| **ESP32 DevKit / NodeMCU** | Microcontrolador Wi-Fi | USB de datos | 5 V por USB (lógica 3,3 V) | Perfil `esp32fisico` (PlatformIO) y perfil `esp32dev` (Wokwi) |

**Umbrales del modo automático (con histéresis):**
- **Ventilación (SG90):** enciende desde `30 °C` y apaga en `28 °C` o menos.
- **Riego lógico (Relé):** enciende en `40 % HR` o menos y apaga desde `45 % HR`.

Para precauciones eléctricas detalladas, revisar [wokwi_esp32/GUIA_HARDWARE_FISICO.md](wokwi_esp32/GUIA_HARDWARE_FISICO.md).

---

## Interfaz móvil Android

<div align="center">
  <img src="docs/assets/interfaz_android.png" alt="Vistas de la aplicación móvil Android IoTClimaRiego" width="100%" />
</div>

- **Stack:** Kotlin nativo (`minSdk 24` / Android 7.0, `targetSdk 36`), Firebase Authentication y Cloud Firestore con persistencia offline.
- **Módulos principales:** acceso autenticado por operador, tarjetas en vivo de temperatura y humedad, gemelo digital 3D interactivo, control manual independiente de ventilación y riego, verificación de checksum SHA-256 y consola bidireccional TX/RX con seguimiento `PENDING` / `SENT` / `ACK`.

---

## Estructura del repositorio

```text
EV4-IOT/
├── IoTClimaRiego/                 # Aplicación Android en Kotlin (Gradle)
│   └── app/
│       ├── google-services.json.example
│       └── src/
├── wokwi_esp32/                   # Firmware ESP32 (PlatformIO: esp32fisico / esp32dev)
│   ├── config.example.h
│   ├── GUIA_HARDWARE_FISICO.md
│   ├── platformio.ini
│   └── sketch.ino
├── gateway_raspberrypi/           # Puente Python AWS IoT Core <-> Cloud Firestore
│   ├── aws_firestore_bridge.py
│   ├── config.example.env
│   ├── requirements.txt
│   └── test_bridge.py
├── firebase/                      # Plantillas de reglas de seguridad (Firestore / RTDB)
├── aws/                           # Plantilla de regla AWS IoT Core -> DynamoDBv2
├── scripts/                       # Verificador de bloqueo de acceso anónimo (HTTP 403)
├── docs/                          # Documentación técnica y diagramas (docs/assets/)
├── esp32/                         # Carpeta local para certificados X.509 del ESP32 (ignorada)
├── gateway/                       # Carpeta local para credenciales del gateway (ignorada)
├── INICIAR_EV3.bat                # Lanzador Windows: configura red, compila/carga y abre gateway
├── INICIAR_GATEWAY.bat            # Lanzador Windows: inicia solo el gateway local
├── iniciar_ev3.py                 # Orquestador de carga PlatformIO y puente Python
├── SECURITY.md                    # Política de seguridad y manejo de credenciales
└── LICENSE                        # Licencia MIT
```

---

## Configuración rápida (sin exponer credenciales)

1. **Clonar el repositorio:**
   ```bash
   git clone https://github.com/lordvamp9/EV4-IOT.git
   cd EV4-IOT
   ```

2. **Configurar el firmware del ESP32:**
   - Copiar `wokwi_esp32/config.example.h` a `wokwi_esp32/config.h` (ignorado por Git).
   - Completar `WIFI_SSID`, `WIFI_PASS`, `MQTT_BROKER`, `MQTT_TOPIC_PREFIX` y los certificados PEM de cliente X.509 propios del dispositivo.

3. **Configurar el gateway Python:**
   - Guardar el certificado X.509 del gateway y la clave de cuenta de servicio de Firebase en `gateway/` (ignorado por Git).
   - Copiar `gateway_raspberrypi/config.example.env` a `gateway_raspberrypi/.env` y definir las rutas locales y el endpoint de AWS IoT Core.
   - Instalar dependencias:
     ```bash
     pip install -r gateway_raspberrypi/requirements.txt
     ```

4. **Configurar la aplicación Android:**
   - Copiar `IoTClimaRiego/app/google-services.json.example` a `IoTClimaRiego/app/google-services.json` con los datos reales de tu proyecto Firebase (ignorado por Git).
   - Publicar las reglas basadas en `firebase/firestore.rules.example` y crear el documento `operators/<uid>` para el usuario autorizado.

5. **Arranque asistido en Windows:**
   - Ejecutar `INICIAR_EV3.bat` para configurar la red Wi-Fi de 2,4 GHz, definir la polaridad del relé (`LOW`/`HIGH`), compilar y cargar el perfil `esp32fisico` e iniciar el gateway.
   - Si la placa ya está programada, ejecutar directamente `INICIAR_GATEWAY.bat`.

---

## Validación y pruebas locales

Las pruebas unitarias del gateway verifican aceptación de tramas válidas y recuperadas (`offline_cache_resync`), rechazo de checksums alterados o ausentes, validación de rangos de humedad y caducidad de órdenes (30 s) sin requerir credenciales externas:

```bash
python -m unittest discover -s gateway_raspberrypi -p "test_*.py" -v
```

---

## Seguridad y alineación con estándares

- **Transporte cifrado y autenticación mutua:** MQTT sobre TLS en puerto `8883` con certificados X.509 diferenciados para ESP32 y gateway, más políticas de mínimo privilegio por tópico en AWS IoT Core.
- **Control de acceso en Firebase:** autenticación por operador y reglas en `firebase/firestore.rules.example` que restringen lectura y emisión de comandos al `UID` registrado en `operators`.
- **Integridad y resiliencia:** checksum SHA-256 truncado en telemetría, cola en RAM de hasta 20 muestras (~100 s) en el ESP32, caché persistente en Android y vencimiento de comandos a los 30 s (`EXPIRED`).
- **Referencias normativas:** diseño alineado con controles de ISO/IEC 27001:2022, ISO/IEC 27002:2022 y criterios de segmentación OT de ISA/IEC 62443.

Más detalles en [docs/AWS_FIREBASE_CONFIGURACION.md](docs/AWS_FIREBASE_CONFIGURACION.md) y [docs/ESQUEMA_AWS_FIRESTORE.md](docs/ESQUEMA_AWS_FIRESTORE.md).

---

## Autoría y licencia

Desarrollado por **vamp9** en el marco de la evaluación integradora Unidad 4 — *Aplicaciones Móviles para IoT (TI3042)*.  
Distribuido bajo licencia [MIT](LICENSE).
