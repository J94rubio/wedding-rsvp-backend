from flask import Flask
from flask_cors import CORS
from routes.confirmaciones import confirmaciones_bp
from routes.invitados import invitados_bp

app = Flask(__name__)
CORS(app)

app.register_blueprint(confirmaciones_bp, url_prefix='/api/confirmaciones')
app.register_blueprint(invitados_bp, url_prefix='/api/invitados')

if __name__ == '__main__':
    app.run(debug=True, port=5000)