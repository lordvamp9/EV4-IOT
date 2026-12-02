# Implementación del esquema proporcionado

El esquema recibido se toma como referencia. Firebase Authentication verifica al usuario Android; no recibe MQTT ni actúa como broker. La lectura simulada en Wokwi procede del DHT22 virtual conectado al ESP32. El firmware la publica por MQTT TLS en AWS IoT Core. Una regla de AWS la guarda en DynamoDB. El gateway suscrito al mismo tópico valida el checksum y copia el mensaje a Cloud Firestore. La app autentica con Firebase Auth y consulta Firestore. La ruta de control vuelve desde Android a Firestore, gateway, AWS IoT Core y ESP32, y el ACK regresa por el mismo camino.

```mermaid
flowchart LR
  A[Android: Firebase Auth] --> F[Cloud Firestore]
  F <--> G[Gateway Python]
  G <--> I[AWS IoT Core]
  E[ESP32 virtual / DHT22] <--> I
  I --> R[Regla IoT]
  R --> D[DynamoDB]
```

## Recursos por configurar en las cuentas

1. **AWS IoT Core:** endpoint ATS de la región, dos certificados X.509, objetos `ESP32_AGRO_01` y `vamp9_gateway`, políticas y tópicos con prefijo exclusivo. Las claves privadas nunca van a Android ni a un repositorio público.
2. **DynamoDB:** tabla `TI3042Telemetria` (o cambiar plantilla) con clave de partición `dispositivoId` de tipo String y clave de orden `timestamp` de tipo Number. Crear un rol IAM asumible por AWS IoT con permiso `dynamodb:PutItem` solo sobre esta tabla. Sustituir cuenta, rol y tópico en `aws/iot_to_dynamodb.rule.example.json`; crear la regla en AWS IoT Core. La acción DynamoDBv2 necesita que ambas claves estén en la raíz del mensaje.
3. **Firebase:** habilitar Authentication por correo y Cloud Firestore. Publicar `firebase/firestore.rules.example`; crear documento `operators/<uid>` del usuario operador. Configurar cuenta de servicio solo en el gateway y `google-services.json` solo en la app. El servidor con SDK Admin usa IAM y puede saltarse reglas Firestore; restringir su credencial.
4. **Gateway:** instalar `gateway_raspberrypi/requirements.txt`, copiar `config.example.env` a `.env` con tus rutas locales y ejecutar `aws_firestore_bridge.py`.
5. **App y nodo:** compilar un nuevo APK tras la migración a Firestore, completar `wokwi_esp32/config.h` y verificar TLS, comandos, telemetría y ACK.

## Evidencia de evaluación

- Mostrar el mismo `dispositivoId` y `timestamp` en el monitor del ESP32, AWS IoT Core, DynamoDB, Firestore y Android.
- Verificar que DynamoDB conserva lecturas con claves distintas; Firestore guarda la lectura actual en `telemetria/ESP32_AGRO_01` y el historial en `historial/<dispositivoId>_<timestamp>`.
- Enviar órdenes desde Android y mostrar respuesta del actuador y ACK. El esquema original dibuja lectura de telemetría; este retorno agrega el control bidireccional requerido en la guía.
- Probar desconexión y reconexión en conjunto. Ni certificados, ni reglas, ni bases se han desplegado todavía.

Fuentes oficiales: [acción DynamoDBv2 de AWS IoT Core](https://docs.aws.amazon.com/iot/latest/developerguide/dynamodb-v2-rule-action.html), [caché offline de Firestore en Android](https://firebase.google.com/docs/firestore/manage-data/enable-offline), [bibliotecas servidor Firestore](https://firebase.google.com/docs/firestore/client/libraries).
