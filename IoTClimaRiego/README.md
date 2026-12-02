# IoTClimaRiego — Módulo Android (Kotlin)

Aplicación móvil nativa en Kotlin (`minSdk 24`, `targetSdk 36`) para supervisión ambiental y control remoto de ventilación (SG90) y riego lógico (relé) mediante Firebase Authentication y Cloud Firestore.

## Configuración local

1. Copiar `app/google-services.json.example` a `app/google-services.json` y completar los valores de tu proyecto Firebase.
2. Verificar que las reglas publicadas en Cloud Firestore coincidan con `../firebase/firestore.rules.example` y que el usuario operador cuente con su documento `operators/<uid>`.
3. Compilar desde Android Studio o mediante Gradle:
   ```bash
   ./gradlew assembleDebug
   ```

## Seguridad

- `app/google-services.json` está excluido en `.gitignore` y no debe subirse al repositorio.
- La aplicación no almacena ni utiliza claves privadas de AWS IoT Core; toda comunicación con el broker MQTT pasa a través del gateway Python autenticado.
