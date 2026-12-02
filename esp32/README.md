# Certificados locales del nodo ESP32

Esta carpeta está reservada para almacenar localmente los certificados X.509 emitidos por AWS IoT Core para el dispositivo ESP32 (`AmazonRootCA1.pem`, certificado de dispositivo y clave privada) antes de incrustarlos en `wokwi_esp32/config.h`.

Todos los archivos de esta carpeta (excepto este `README.md`) están ignorados por `.gitignore` para evitar la publicación accidental de material criptográfico.
