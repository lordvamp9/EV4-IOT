# AWS IoT Core y Firebase: certificados

**No se incluye ningún certificado real en este repositorio.** `wokwi_esp32/config.example.h` contiene bloques PEM de muestra y `gateway_raspberrypi/config.example.env` contiene rutas de ejemplo.

## Material que se genera en AWS IoT Core

Crear dos certificados X.509 de cliente con claves privadas diferentes: uno para el ESP32 y otro para el gateway. Activarlos y asociar políticas IoT. Usar el endpoint de datos ATS de la región de la cuenta, puerto 8883, y la CA raíz correspondiente para verificar el servidor (habitualmente Amazon Root CA 1 para ese endpoint). El objeto y cliente ESP32 usan ID `ESP32_AGRO_01`; el objeto y cliente gateway, `vamp9_gateway` (o el identificador definido en tu consola AWS). No reutilizar las claves.

| Identidad | Publica | Se suscribe y recibe |
|---|---|---|
| ESP32 | `<prefijo>/telemetria`, `<prefijo>/ack`, opcional `<prefijo>/serial_tx` | `<prefijo>/control` |
| Gateway | `<prefijo>/control` | `<prefijo>/telemetria`, `<prefijo>/ack`, opcional `<prefijo>/serial_tx` |

Cada política necesita también `iot:Connect` limitado a su client ID. En AWS, `iot:Subscribe` usa ARN `topicfilter`, mientras `iot:Publish` y `iot:Receive` usan ARN `topic`. Región, cuenta y prefijo dependen de tu consola; no se han supuesto valores.

Para el gateway, asignar rutas locales a `MQTT_CA_CERT`, `MQTT_CLIENT_CERT` y `MQTT_PRIVATE_KEY`. Para el ESP32, completar `MQTT_CA_CERT`, `MQTT_DEVICE_CERT` y `MQTT_DEVICE_PRIVATE_KEY` en un `config.h` local. **No compartir ese archivo ni publicar una simulación Wokwi que contenga la clave privada.** Si se usa Wokwi en línea, emplear solo credenciales de prueba revocables. Firebase usa aparte `google-services.json` en Android y una cuenta de servicio para el gateway; estos no sustituyen los certificados X.509 de AWS. La app no debe llevar una clave privada de dispositivo AWS.

Para la evaluación, demostrar certificados activos y políticas por identidad en AWS, mensajes en el cliente MQTT de prueba de AWS, telemetría en Firebase y una prueba de acceso denegado. La secuencia completa es Android → Firebase → gateway → AWS IoT Core → ESP32 → ACK → gateway → Firebase → Android. Ocultar claves, tokens y datos personales en el video. Usar AWS no demuestra por sí solo cumplimiento ISO.

Fuentes oficiales: [autenticación AWS IoT Core](https://docs.aws.amazon.com/iot/latest/developerguide/client-authentication.html), [políticas IoT Core](https://docs.aws.amazon.com/iot/latest/developerguide/iot-authorization.html), [certificados de cliente](https://docs.aws.amazon.com/iot/latest/developerguide/device-certs-create.html), [autenticación de servidor](https://docs.aws.amazon.com/iot/latest/developerguide/server-authentication.html), [cuentas de servicio Firebase](https://firebase.google.com/docs/database/admin/start).
