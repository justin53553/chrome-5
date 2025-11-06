import importlib.util
import os
import threading
import sys
from flask import send_from_directory

# Cargar el módulo del bot desde attached_assets (mismo enfoque que antes)
SCRIPT_PATH = os.path.join(os.path.dirname(__file__), "attached_assets", "app_1762408236650.py")

if not os.path.exists(SCRIPT_PATH):
    print(f"❌ No se encontró el archivo esperado: {SCRIPT_PATH}")
    sys.exit(2)

spec = importlib.util.spec_from_file_location("botapp", SCRIPT_PATH)
botapp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(botapp)

# Mostrar info básica
try:
    print(f"🚀 Iniciando {getattr(botapp, '__app__', 'Bot App')} {getattr(botapp, '__version__', '')}", flush=True)
    print(f"Guild ID: {getattr(botapp, 'GUILD_ID', 'None')}", flush=True)
    print(f"Verified Role ID: {getattr(botapp, 'VERIFIED_ROLE_ID', 'None')}", flush=True)
    print(f"Log Channel ID: {getattr(botapp, 'LOG_CHANNEL_ID', 'None')}", flush=True)
except Exception:
    pass

# Validación básica del token
BOT_TOKEN = getattr(botapp, 'BOT_TOKEN', '')
if not BOT_TOKEN:
    print("❌ ERROR: BOT_TOKEN no configurado!", flush=True)
    print("Por favor, configura las variables de entorno necesarias.", flush=True)
    sys.exit(1)

# Intentamos servir el build de React si existe: busca en client/dist/public o client/dist
root = os.path.dirname(__file__)
possible_paths = [
    os.path.join(root, 'client', 'dist', 'public'),
    os.path.join(root, 'client', 'dist'),
    os.path.join(root, 'client', 'build'),
]

static_folder = None
for p in possible_paths:
    if os.path.isdir(p):
        static_folder = p
        break

if static_folder:
    try:
        print(f"📂 Configurando archivos estáticos desde: {static_folder}", flush=True)
        # Ajustar la carpeta estática del Flask interno del módulo del bot
        botapp.app.static_folder = static_folder

        # Servir index.html para la SPA
        @botapp.app.route('/', defaults={'path': ''})
        @botapp.app.route('/<path:path>')
        def serve_spa(path):
            full_path = os.path.join(static_folder, path)
            if path != '' and os.path.exists(full_path):
                return send_from_directory(static_folder, path)
            # Fallback a index.html
            return send_from_directory(static_folder, 'index.html')
    except Exception as e:
        print(f"⚠️  No se pudo configurar la entrega de estáticos: {e}", flush=True)

# Iniciar Flask en hilo demonio (usa la función proporcionada en el módulo)
flask_thread = threading.Thread(target=botapp.run_flask, daemon=True)
flask_thread.start()

# Ejecutar el bot (bloqueante) usando la función existente
botapp.run_bot()
