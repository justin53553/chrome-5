from flask import Flask, send_from_directory, request, redirect
import os
import threading
import sys
from attached_assets.app_1762408236650 import bot, BOT_TOKEN, app as bot_app

# Configurar Flask para servir la UI de React
app = Flask(__name__, static_folder='client/dist')

# Configurar el middleware CORS si es necesario
@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    return response

# Ruta para servir el archivo index.html de React
@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve(path):
    if path != "" and os.path.exists(app.static_folder + '/' + path):
        return send_from_directory(app.static_folder, path)
    return send_from_directory(app.static_folder, 'index.html')

# Registrar blueprints del bot
app.register_blueprint(bot_app)

if __name__ == "__main__":
    if not BOT_TOKEN:
        print("❌ ERROR: BOT_TOKEN no configurado!", flush=True)
        print("Por favor, configura las variables de entorno necesarias.", flush=True)
        sys.exit(1)

    # Mostrar información de inicio
    print("🚀 Iniciando servidor...", flush=True)
    print(f"📂 Sirviendo archivos estáticos desde: {app.static_folder}", flush=True)

    # Iniciar el bot en un hilo separado
    bot_thread = threading.Thread(target=bot.run, args=(BOT_TOKEN,), daemon=True)
    bot_thread.start()

    # Iniciar Flask (proceso principal)
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
