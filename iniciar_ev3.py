"""Prepara las herramientas, configura el ESP32 y ejecuta el puente IoT."""

import argparse
import getpass
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import venv


ROOT = Path(__file__).resolve().parent
FIRMWARE = ROOT / 'wokwi_esp32'
GATEWAY = ROOT / 'gateway_raspberrypi'
TOOLS = ROOT / '.ev3-tools'
PORTABLE = ROOT / 'runtime' / 'python.exe'
PORTABLE_READY = PORTABLE.is_file() and all((ROOT / 'vendor' / name).is_dir() for name in ('platformio', 'gateway'))
PYTHON = PORTABLE if PORTABLE_READY else TOOLS / 'venv' / 'Scripts' / 'python.exe'
CREDENTIAL_KEYS = ('GOOGLE_APPLICATION_CREDENTIALS', 'MQTT_CA_CERT', 'MQTT_CLIENT_CERT', 'MQTT_PRIVATE_KEY')


def preparar_herramientas():
    if PORTABLE_READY:
        return
    if not PYTHON.is_file():
        print('Preparando Python local para el proyecto.', flush=True)
        venv.create(PYTHON.parent.parent, with_pip=True)
    paquetes = [FIRMWARE / 'requirements-carga.txt', GATEWAY / 'requirements.txt']
    firma = '\n'.join(path.read_text(encoding='utf-8') for path in paquetes)
    marca = TOOLS / 'dependencias.txt'
    if not marca.is_file() or marca.read_text(encoding='utf-8') != firma:
        print('Instalando dependencias. Este paso requiere internet la primera vez.', flush=True)
        subprocess.run([PYTHON, '-m', 'pip', 'install', '-r', paquetes[0], '-r', paquetes[1]], check=True)
        marca.write_text(firma, encoding='utf-8')


def configurar_firmware():
    path = FIRMWARE / 'config.h'
    if not path.is_file():
        raise ValueError('Falta wokwi_esp32/config.h en la copia privada.')
    fuente = path.read_text(encoding='utf-8-sig')
    ssid = input('Nombre exacto de la red Wi-Fi de 2.4 GHz: ').strip()
    if not ssid or len(ssid.encode('utf-8')) > 32:
        raise ValueError('El nombre de la red debe tener entre 1 y 32 bytes.')
    clave = getpass.getpass('Clave del Wi-Fi (Enter si la red es abierta): ')
    polaridad = input('Polaridad del modulo de rele confirmada (LOW/HIGH): ').strip().upper()
    if polaridad not in ('LOW', 'HIGH'):
        raise ValueError('Indica LOW o HIGH segun el modulo de rele.')
    for nombre, valor in (('WIFI_SSID', ssid), ('WIFI_PASS', clave)):
        reemplazo = f'#define {nombre} {json.dumps(valor, ensure_ascii=False)}'
        fuente, cambios = re.subn(rf'^\s*#define[ \t]+{nombre}\b[^\n]*', lambda _: reemplazo, fuente, flags=re.M)
        if cambios != 1:
            raise ValueError(f'No se encontro una sola definicion de {nombre} en config.h.')
    fuente = re.sub(r'^#define[ \t]+RELE_ACTIVO_BAJO\b[^\n]*\n?', '', fuente, flags=re.M)
    # La definicion debe ir dentro del archivo incluso si usa #pragma once.
    path.write_text(f'#define RELE_ACTIVO_BAJO {int(polaridad == "LOW")}\n{fuente}', encoding='utf-8')


def entorno_platformio():
    datos_locales = os.environ.get('LOCALAPPDATA')
    # Xtensa repite la ruta del SDK en cientos de argumentos del compilador.
    cache = Path(datos_locales) / 'EV4PIO' if datos_locales else TOOLS / 'platformio'
    entorno = {**os.environ, 'PLATFORMIO_CORE_DIR': str(cache), 'PLATFORMIO_SETTING_ENABLE_TELEMETRY': 'No'}
    if PORTABLE_READY:
        entorno['PYTHONPATH'] = str(ROOT / 'vendor' / 'platformio')
    return entorno


def cargar_esp32():
    entorno = entorno_platformio()
    pio = [PYTHON, '-s', '-m', 'platformio']
    resultado = subprocess.run([*pio, 'device', 'list', '--json-output'], env=entorno, check=True, capture_output=True, text=True)
    puertos = json.loads(resultado.stdout)
    if not puertos:
        raise ValueError('Windows no detecta puertos COM. Revisa el cable USB de datos y el controlador de la placa.')
    candidatos_usb = [item for item in puertos if 'VID:PID' in item.get('hwid', '')]
    if len(candidatos_usb) == 1:
        puerto = candidatos_usb[0]['port']
        print(f'Puerto USB encontrado: {puerto}', flush=True)
    else:
        for item in puertos:
            print(f"{item['port']} - {item.get('description', '')}")
        puerto = input('Escribe el puerto COM de tu ESP32: ').strip().upper()
        if puerto not in {item['port'].upper() for item in puertos}:
            raise ValueError('El puerto indicado no aparece en Windows.')
    subprocess.run([*pio, 'run', '-e', 'esp32fisico', '-t', 'upload', '--upload-port', puerto], cwd=FIRMWARE, env=entorno, check=True)


def cargar_configuracion_gateway():
    env = os.environ.copy()
    path = GATEWAY / '.env'
    if not path.is_file():
        raise ValueError('Falta gateway_raspberrypi/.env en la copia privada.')
    for line in path.read_text(encoding='utf-8-sig').splitlines():
        if line.strip() and not line.lstrip().startswith('#') and '=' in line:
            key, value = line.split('=', 1)
            env[key.strip()] = value.strip().strip('"')
    for key in CREDENTIAL_KEYS:
        value = env.get(key)
        if not value or not (GATEWAY / value).is_file():
            raise ValueError(f'Falta el archivo de credenciales configurado para {key}.')
    if PORTABLE_READY:
        env['PYTHONPATH'] = str(ROOT / 'vendor' / 'gateway')
    return env


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    accion = parser.add_mutually_exclusive_group()
    accion.add_argument('--gateway', action='store_true', help='Inicia el gateway sin volver a cargar el ESP32.')
    accion.add_argument('--preparar', action='store_true', help='Descarga las herramientas ESP32 sin conectar la placa.')
    args = parser.parse_args()
    if sys.version_info < (3, 10):
        raise ValueError('Instala Python 3.10 o superior en este computador.')
    if not args.preparar:
        env = cargar_configuracion_gateway()
    preparar_herramientas()
    if args.preparar:
        subprocess.run([PYTHON, '-s', '-m', 'platformio', 'pkg', 'install', '-e', 'esp32fisico'], cwd=FIRMWARE, env=entorno_platformio(), check=True)
        return
    if not args.gateway:
        configurar_firmware()
        cargar_esp32()
    print('Iniciando el gateway. Deja abierta esta ventana durante la demostracion.', flush=True)
    subprocess.run([PYTHON, '-s', '-u', 'aws_firestore_bridge.py'], cwd=GATEWAY, env=env, check=True)


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f'Error: {error}', file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        sys.exit(130)
