# ESP32 físico: DHT11, servo y relé

El entorno predeterminado de PlatformIO es `esp32fisico`: DHT11 en GPIO 15, servo SG90 en GPIO 18 y salida del relé en GPIO 19. El entorno `esp32dev` conserva el DHT22 y LED de Wokwi. Para recompilar Wokwi selecciona explícitamente `esp32dev`; sus archivos siguen en `.pio/build/esp32dev/`.

## Antes de cargar

1. En `config.h`, configura `WIFI_SSID` y `WIFI_PASS` con la red real de 2,4 GHz. Conserva el broker, certificados, clave y tópicos existentes. No publiques ni compartas ese archivo.
2. En VS Code abre esta carpeta con PlatformIO, selecciona `esp32fisico`, el puerto de la placa y ejecuta Build y Upload. Monitor serial: 115200 baudios.
3. El perfil físico usa LOW como valor predeterminado. Comprueba el modelo del relé y su compatibilidad con señales de 3,3 V antes de conectarlo. El iniciador pregunta la polaridad. Si configuras a mano un módulo activo en HIGH, agrega `#define RELE_ACTIVO_BAJO 0` en `config.h`.

## Conexión y prueba

- DHT11: VCC a 3V3, GND a GND y DATA a GPIO 15; comprueba los pines y la resistencia pull-up del módulo real.
- Servo: señal a GPIO 18, alimentación de 5 V externa adecuada y tierra común con ESP32. No lo alimentes desde GPIO ni desde 3V3.
- Relé: señal prevista GPIO 19; alimentación 5 V adecuada y GND común según módulo. Conectar la entrada solo después de verificar compatibilidad con 3,3 V. COM, NO y NC quedan vacíos.
- No unas el positivo de una fuente externa a VIN/5V mientras alimentas el ESP32 por USB sin comprobar el diseño de ambas fuentes. Cablea con la alimentación desconectada.
- El programa pone la salida en inactivo al iniciar `setup`, pero no puede garantizar el estado de la salida durante reset o antes de que arranque el firmware. El accionamiento real y la ausencia de pulsos deben verificarse con el módulo concreto.
- Comprueba lectura real del DHT11, movimiento del servo, clic del relé y comandos con ACK en la app; no se ha ejecutado una prueba física. La humedad de aire se usa como indicador de riego simulado, no mide humedad del suelo ni flujo de agua.
