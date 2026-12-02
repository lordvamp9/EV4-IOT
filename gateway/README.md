# Credenciales locales del Gateway Python

Esta carpeta está reservada para almacenar localmente:

- Certificado de cliente X.509 del gateway (`*.pem.crt`), clave privada (`*.pem.key`) y CA raíz (`AmazonRootCA1.pem`) de AWS IoT Core.
- Archivo JSON de cuenta de servicio de Firebase Admin SDK referenciado por `GOOGLE_APPLICATION_CREDENTIALS` en `gateway_raspberrypi/.env`.

Todos los archivos de esta carpeta (excepto este `README.md`) están ignorados por `.gitignore` para evitar la publicación accidental de credenciales.
