from flask import Flask, render_template, request, redirect, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy
import json, csv, os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database/usuarios.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Modelo de la base de datos
class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    correo = db.Column(db.String(120), nullable=False)

# Se ejecuta antes de la primera petición
@app.before_first_request
def setup():
    os.makedirs('datos', exist_ok=True)
    os.makedirs('database', exist_ok=True)
    db.create_all()

# Ruta principal
@app.route('/')
def index():
    return render_template('index.html')

# Formulario
@app.route('/formulario')
def formulario():
    return render_template('formulario.html')

# Guardar datos
@app.route('/guardar', methods=['POST'])
def guardar():
    nombre = request.form.get('nombre','').strip()
    correo = request.form.get('correo','').strip()

    if not nombre or not correo:
        return "Faltan datos", 400

    # Guardar en TXT
    with open('datos/datos.txt','a', encoding='utf-8') as f:
        f.write(f"{nombre},{correo}\n")

    # Guardar en JSON
    json_path = 'datos/datos.json'
    data = []
    if os.path.exists(json_path):
        try:
            with open(json_path,'r', encoding='utf-8') as jf:
                data = json.load(jf)
        except:
            data = []
    data.append({'nombre': nombre, 'correo': correo})
    with open(json_path,'w', encoding='utf-8') as jf:
        json.dump(data, jf, ensure_ascii=False, indent=2)

    # Guardar en CSV
    csv_path = 'datos/datos.csv'
    write_header = not os.path.exists(csv_path)
    with open(csv_path,'a', newline='', encoding='utf-8') as cf:
        writer = csv.writer(cf)
        if write_header:
            writer.writerow(['nombre','correo'])
        writer.writerow([nombre, correo])

    # Guardar en SQLite
    nuevo = Usuario(nombre=nombre, correo=correo)
    db.session.add(nuevo)
    db.session.commit()

    return redirect(url_for('resultado'))

# Página de resultado
@app.route('/resultado')
def resultado():
    return render_template('resultado.html')

# Leer TXT
@app.route('/leer_txt')
def leer_txt():
    path = 'datos/datos.txt'
    if not os.path.exists(path): return 'No hay datos guardados (TXT).'
    with open(path,'r', encoding='utf-8') as f:
        return f.read().replace('\n','<br>')

# Leer JSON
@app.route('/leer_json')
def leer_json():
    path = 'datos/datos.json'
    if not os.path.exists(path): return jsonify([])
    with open(path,'r', encoding='utf-8') as jf:
        return jsonify(json.load(jf))

# Leer CSV
@app.route('/leer_csv')
def leer_csv():
    path = 'datos/datos.csv'
    if not os.path.exists(path): return 'No hay datos (CSV).'
    rows = []
    with open(path,'r', encoding='utf-8') as cf:
        reader = csv.DictReader(cf)
        for r in reader: rows.append(r)
    return jsonify(rows)

# Leer desde SQLite
@app.route('/usuarios')
def usuarios_db():
    usuarios = Usuario.query.all()
    return jsonify([{'id':u.id,'nombre':u.nombre,'correo':u.correo} for u in usuarios])

if __name__ == '__main__':
    app.run(debug=True)
