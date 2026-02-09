from flask import Flask, flash, render_template, request, redirect, url_for, session
import json
import os

app = Flask(__name__)
app.secret_key = 'proyecto_key'


dias = ("Lunes", "Martes", "Miercoles", "Jueves", "Viernes", "Sabado")

horas = (
    "7:00-7:45", "7:45 - 8:30", "8:30 - 9:15", "9:15 - 10:00", 
    "10:00 - 10:45", "10:45 - 11:30", "11:30 - 12:15", "12:15 - 13:00", 
    "13:00 - 13:45", "13:45 - 14:30", "14:30 - 15:15", "15:15 - 16:00"
)

@app.route('/', methods=["POST", "GET"])
def iniciar_sesion():
    archivo_usuarios = "usuarios.json"
    
    if not os.path.exists(archivo_usuarios):
        usuarios_por_defecto = [
            {"user": "coordinador", "pass": "1234", "rol": "coordinador"},
            {"user": "profesor", "pass": "1234", "rol": "profesor"},
            {"user": "alumno", "pass": "1234", "rol": "alumno"} 
        ]
        with open(archivo_usuarios, 'w', encoding='utf-8') as f:
            json.dump(usuarios_por_defecto, f, indent=4)

    if request.method == 'POST':
        user_input = request.form.get("user")
        pass_input = request.form.get("pass")
        rol_input = request.form.get("rol")
        
        lista_usuarios = []
        with open(archivo_usuarios, 'r', encoding='utf-8') as f:
            try:
                lista_usuarios = json.load(f)
            except:
                lista_usuarios = []

        usuario_encontrado = None
        for u in lista_usuarios:
            if u['user'] == user_input and u['pass'] == pass_input and u['rol'] == rol_input:
                usuario_encontrado = u
                break
        
        if usuario_encontrado:
            session['usuario'] = user_input 
            session['rol'] = rol_input  
            
            if rol_input == "profesor":
                return redirect(url_for("guardar_propuesta"))
            elif rol_input == "alumno":
                return redirect(url_for("alumno_inscripcion"))
            elif rol_input == "coordinador":
                return redirect(url_for("ofertar_materias"))
        else:
            flash("Usuario, contraseña o rol incorrectos", "error")
            
    return render_template("login.html")


@app.route("/logout", methods=["POST","GET"])
def cerrar_sesion():
    session.pop('usuario', None)
    return redirect(url_for("iniciar_sesion"))


@app.route('/propuesta', methods=["POST", "GET"])
def guardar_propuesta():
    nombre_archivo = "datos_almacenados.json"
    lista_datos = []

    if os.path.exists(nombre_archivo):
        with open(nombre_archivo, 'r', encoding='utf-8') as f:
            try:
                lista_datos = json.load(f)
            except json.JSONDecodeError:
                lista_datos = []

    if request.method == 'POST':
        nueva_entrada = {
            "materia": request.form.get('materias'),
            "dia": request.form.get('dia'),
            "hora": request.form.get('bloques'),
            "profesor": session.get('usuario', 'Desconocido')
        }

        casilla_ocupada = False
        materia_existente = ""

        for dato in lista_datos:
            if dato['dia'] == nueva_entrada['dia'] and dato['hora'] == nueva_entrada['hora']:
                casilla_ocupada = True
                materia_existente = dato['materia']
                break
        
        if casilla_ocupada:
            mensaje = f"¡Error! Ese horario ya está ocupado por '{materia_existente}'."
            flash(mensaje, "error")
        else:
            lista_datos.append(nueva_entrada)
            with open(nombre_archivo, 'w', encoding='utf-8') as f:
                json.dump(lista_datos, f, indent=4, ensure_ascii=False)
            flash("Materia asignada correctamente", "success")
        
        return redirect(url_for('guardar_propuesta'))      

    archivo_materias = "materias_db.json"
    lista_materias_dinamica = []
    
    if os.path.exists(archivo_materias):
        with open(archivo_materias, 'r', encoding='utf-8') as f:
            try:
                lista_materias_dinamica = json.load(f)
            except json.JSONDecodeError:
                lista_materias_dinamica = []
    
    if not lista_materias_dinamica:
        lista_materias_dinamica = ["Sin materias registradas"]

    return render_template('profesor.html',materias_indv=lista_materias_dinamica,dias=dias, horas=horas, propuestas=lista_datos)

@app.route('/eliminar', methods=['POST'])
def eliminar_materia():
    materia = request.form.get('materia_eliminar')
    dia = request.form.get('dia_eliminar')
    hora = request.form.get('hora_eliminar')

    nombre_archivo = "datos_almacenados.json"
    lista_datos = []

    if os.path.exists(nombre_archivo):
        with open(nombre_archivo, 'r', encoding='utf-8') as f:
            try:
                lista_datos = json.load(f)
            except json.JSONDecodeError:
                lista_datos = []

    lista_actualizada = [
        dato for dato in lista_datos
        if not (dato['materia'] == materia and dato['dia'] == dia and dato['hora'] == hora)
    ]

    with open(nombre_archivo, 'w', encoding='utf-8') as f:
        json.dump(lista_actualizada, f, indent=4, ensure_ascii=False)

    flash("Materia eliminada correctamente", "success")
    return redirect(url_for('guardar_propuesta'))


@app.route("/cord", methods = ["POST","GET"])
def ofertar_materias():

    nombre_archivo = "datos_almacenados.json"
    lista_datos = []
    if os.path.exists(nombre_archivo):
        with open(nombre_archivo, 'r', encoding='utf-8') as f:
            try:
                lista_datos = json.load(f)
            except json.JSONDecodeError:
                lista_datos = []
    
    archivo_ofertas = "ofertas.json"
    ofertas_ids = set()

    if os.path.exists(archivo_ofertas):
        with open(archivo_ofertas, 'r', encoding='utf-8') as f:
            try:
                lista_ofertas = json.load(f)
                for o in lista_ofertas:
                    clave = f"{o['materia']}|{o['dia']}|{o['hora']}"
                    ofertas_ids.add(clave)
            except json.JSONDecodeError:
                pass

    return render_template("coordinador.html", propuestas=lista_datos, ofertas_realizadas=ofertas_ids,dias=dias,horas=horas)


@app.route('/ofertar', methods=['POST'])
def guardar_oferta():
    nueva_oferta = {
        "materia": request.form.get('materia_ofertar'),
        "dia": request.form.get('dia_ofertar'),
        "hora": request.form.get('hora_ofertar'),
        "profesor": request.form.get('profesor_ofertar')
    }

    nombre_archivo_oferta = "ofertas.json"
    lista_ofertas = []

    if os.path.exists(nombre_archivo_oferta):
        with open(nombre_archivo_oferta, 'r', encoding='utf-8') as f:
            try:
                lista_ofertas = json.load(f)
            except json.JSONDecodeError:
                lista_ofertas = []

    if nueva_oferta in lista_ofertas:
        flash(f"La materia '{nueva_oferta['materia']}' ya está en ofertas.", "error")
    else:
        lista_ofertas.append(nueva_oferta)
        with open(nombre_archivo_oferta, 'w', encoding='utf-8') as f:
            json.dump(lista_ofertas, f, indent=4, ensure_ascii=False)
        flash(f"'{nueva_oferta['materia']}' agregada a Ofertas Académicas.", "success")

    return redirect(url_for('ofertar_materias'))


@app.route('/crear_materia', methods=['POST'])
def crear_materia_coordinador():
    nueva_materia = request.form.get('nombre_materia')
    
    if not nueva_materia:
        flash("El nombre de la materia no puede estar vacío", "error")
        return redirect(url_for('ofertar_materias'))

    archivo_materias = "materias_db.json"
    lista_materias = []

    if os.path.exists(archivo_materias):
        with open(archivo_materias, 'r', encoding='utf-8') as f:
            try:
                lista_materias = json.load(f)
            except json.JSONDecodeError:
                lista_materias = []

    if nueva_materia in lista_materias:
        flash(f"La materia '{nueva_materia}' ya existe.", "error")
    else:
        lista_materias.append(nueva_materia)
        lista_materias.sort() 
        
        with open(archivo_materias, 'w', encoding='utf-8') as f:
            json.dump(lista_materias, f, indent=4, ensure_ascii=False)
        flash(f"Materia '{nueva_materia}' creada exitosamente.", "success")

    return redirect(url_for('ofertar_materias'))

@app.route('/crear_usuario', methods=['POST'])
def crear_usuario_nuevo():
    if session.get('rol') != 'coordinador':
        return redirect(url_for('iniciar_sesion'))

    nuevo_user = {
        "user": request.form.get('nuevo_user'),
        "pass": request.form.get('nuevo_pass'),
        "rol": request.form.get('nuevo_rol')
    }
    
    archivo_usuarios = "usuarios.json"
    lista_usuarios = []
    
    if os.path.exists(archivo_usuarios):
        with open(archivo_usuarios, 'r', encoding='utf-8') as f:
            try:
                lista_usuarios = json.load(f)
            except:
                lista_usuarios = []
    
    existe = any(u['user'] == nuevo_user['user'] for u in lista_usuarios)
    
    if existe:
        flash(f"El usuario '{nuevo_user['user']}' ya existe.", "error")
    else:
        lista_usuarios.append(nuevo_user)
        with open(archivo_usuarios, 'w', encoding='utf-8') as f:
            json.dump(lista_usuarios, f, indent=4)
        flash(f"Usuario '{nuevo_user['user']}' creado con éxito.", "success")
        
    return redirect(url_for('ofertar_materias'))


@app.route('/alumno', methods=["POST", "GET"])
def alumno_inscripcion():
    archivo_ofertas = "ofertas.json"
    ofertas_dict = {}
    
    if os.path.exists(archivo_ofertas):
        with open(archivo_ofertas, 'r', encoding='utf-8') as f:
            try: 
                lista_raw = json.load(f)

                for o in lista_raw:
                    mat = o['materia']
                    dia = o['dia']
                    hora = o['hora']
                    
                    if mat not in ofertas_dict:
                        ofertas_dict[mat] = {}
                    
                    if dia not in ofertas_dict[mat]:
                        ofertas_dict[mat][dia] = []
                    
                    if hora not in ofertas_dict[mat][dia]:
                        ofertas_dict[mat][dia].append(hora)
                        
            except: 
                ofertas_dict = {}


    lista_materias_menu = sorted(list(ofertas_dict.keys()))

    usuario_actual = session.get('usuario', 'alumno_invitado')
    archivo_inscripciones = "inscripciones.json"
    todas_inscripciones = []
    if os.path.exists(archivo_inscripciones):
        with open(archivo_inscripciones, 'r', encoding='utf-8') as f:
            try: todas_inscripciones = json.load(f)
            except: todas_inscripciones = []


    if request.method == 'POST':
        req_materia = request.form.get('materia')
        req_dia = request.form.get('dia')
        req_hora = request.form.get('hora')


        profesor_asignado = "Sin Asignar"
        if os.path.exists(archivo_ofertas):
             with open(archivo_ofertas, 'r', encoding='utf-8') as f:
                temp_ofertas = json.load(f)
                for o in temp_ofertas:
                    if o['materia'] == req_materia and o['dia'] == req_dia and o['hora'] == req_hora:
                        profesor_asignado = o.get('profesor', 'Sin Asignar')
                        break

        for insc in todas_inscripciones:
            if insc['alumno'] == usuario_actual:
                if insc['materia'] == req_materia and insc['dia'] == req_dia and insc['hora'] == req_hora:
                    flash(f"Ya tienes inscrita '{req_materia}' en este horario.", "error")
                    return redirect(url_for('alumno_inscripcion'))
                
                if insc['dia'] == req_dia and insc['hora'] == req_hora:
                     flash(f"¡CHOQUE DE HORARIO! Ya tienes '{insc['materia']}' inscrita el {req_dia} a las {req_hora}.", "error")
                     return redirect(url_for('alumno_inscripcion'))

        todas_inscripciones.append({
            "alumno": usuario_actual,
            "materia": req_materia,
            "dia": req_dia,
            "hora": req_hora,
            "profesor": profesor_asignado
        })
        
        with open(archivo_inscripciones, 'w', encoding='utf-8') as f:
            json.dump(todas_inscripciones, f, indent=4, ensure_ascii=False)

        flash(f"Inscripción exitosa: {req_materia}", "success")
        return redirect(url_for('alumno_inscripcion'))

    mis_inscripciones = [x for x in todas_inscripciones if x['alumno'] == usuario_actual]

    return render_template("alumno.html", 
                           materias_menu=lista_materias_menu,
                           ofertas_data=ofertas_dict,
                           dias=dias, 
                           horas=horas,
                           mis_inscripciones=mis_inscripciones)


@app.route('/mi_horario')
def ver_horario_alumno():
    usuario_actual = session.get('usuario')
    archivo = "inscripciones.json"
    mis_materias = []
    
    if os.path.exists(archivo):
        with open(archivo, 'r', encoding='utf-8') as f:
            try: mis_materias = [x for x in json.load(f) if x.get('alumno') == usuario_actual]
            except: pass
            
    resumen_diccionario = {}
    
    for m in mis_materias:
        nombre = m['materia']

        if nombre not in resumen_diccionario:
            resumen_diccionario[nombre] = {
                "materia": nombre,
                "profesor": m.get('profesor', 'Por asignar') 
            }
    
    lista_unica = list(resumen_diccionario.values())

    return render_template("horario_final.html", 
                           mis_materias=mis_materias,
                           resumen_materias=lista_unica, 
                           dias=dias, 
                           horas=horas)

if __name__ == '__main__':
    app.run(debug=True)