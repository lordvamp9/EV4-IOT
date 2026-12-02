# Política de Seguridad — IoTClimaRiego (EV4-IOT)

## Principio de cero credenciales en el repositorio

Este repositorio ha sido saneado para no incluir secretos, claves privadas ni archivos de configuración productivos. El archivo `.gitignore` bloquea explícitamente:

- Certificados X.509 y claves privadas (`*.pem`, `*.key`, `*.crt`, `*.p12`, `*.jks`, `*.keystore`).
- Credenciales de Firebase (`IoTClimaRiego/app/google-services.json`, `*firebase-adminsdk*.json`, `*serviceAccount*.json`).
- Variables de entorno locales y cabeceras con secretos (`gateway_raspberrypi/.env`, `wokwi_esp32/config.h`).
- Paquetes privados portátiles y compilaciones firmadas (`*.zip`, `*.apk`, `*.aab`).

## Buenas prácticas obligatorias para despliegue

1. **Identidades separadas en AWS IoT Core:** emitir un certificado X.509 y clave privada exclusivos para el nodo ESP32 y otro par independiente para el gateway Python. Nunca reutilizar la misma clave entre componentes ni incluir llaves privadas AWS dentro de la aplicación Android.
2. **Mínimo privilegio:** restringir las políticas de AWS IoT Core al `clientId` y a los tópicos estrictamente necesarios (`telemetria`, `control`, `ack`, `serial_tx`).
3. **Reglas de Cloud Firestore:** publicar reglas basadas en `firebase/firestore.rules.example` y verificar que las consultas anónimas respondan `HTTP 403` mediante `scripts/check_anon.py`.
4. **Rotación ante exposición:** si por error se expone una clave privada, certificado, API key o cuenta de servicio, revocarla inmediatamente en AWS IoT Core o Google Cloud IAM y regenerar credenciales nuevas antes de continuar operando.
5. **Higiene en commits:** antes de ejecutar `git push`, verificar `git status` y revisar que ningún archivo sensible haya quedado fuera de `.gitignore`.

## Reporte de incidentes

Si detectas una vulnerabilidad o configuración insegura en este proyecto, abre un aviso privado al mantenedor (`vamp9`) evitando publicar claves, endpoints reales o trazas con datos personales.
