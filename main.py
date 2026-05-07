"""
Gestor de Tareas y Hábitos - Proyecto Final Python Ucademy
Autor: Jenifer González Branco
Sin persistencia: al salir se pierde todo.
"""

from datetime import date, datetime
import sys

# ──────────────────────────────────────────────
# ALMACENAMIENTO EN MEMORIA
# ──────────────────────────────────────────────
tareas = []
habitos = []
log_sesion = []

_id_tarea = 0
_id_habito = 0


def _nuevo_id_tarea():
    global _id_tarea
    _id_tarea += 1
    return _id_tarea


def _nuevo_id_habito():
    global _id_habito
    _id_habito += 1
    return _id_habito


# ──────────────────────────────────────────────
# LOG
# ──────────────────────────────────────────────
def registrar_log(accion: str, detalle: str):
    log_sesion.append({
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "accion": accion,
        "detalle": detalle,
    })


# ──────────────────────────────────────────────
# FUNCIONES DE ENTRADA REUTILIZABLES
# ──────────────────────────────────────────────
def pedir_entero(prompt: str, minimo: int = None, maximo: int = None) -> int:
    """Pide un entero con rango opcional. Repite hasta obtener uno válido."""
    while True:
        entrada = input(prompt).strip()
        try:
            valor = int(entrada)
            if minimo is not None and valor < minimo:
                print(f"  ✗ El valor mínimo es {minimo}.")
                continue
            if maximo is not None and valor > maximo:
                print(f"  ✗ El valor máximo es {maximo}.")
                continue
            return valor
        except ValueError:
            print("  ✗ Por favor, introduce un número entero válido.")


def pedir_texto_obligatorio(prompt: str, max_len: int = None) -> str:
    """Pide texto no vacío. Repite hasta obtenerlo."""
    while True:
        valor = input(prompt).strip()
        if not valor:
            print("  ✗ Este campo es obligatorio, no puede estar vacío.")
            continue
        if max_len and len(valor) > max_len:
            print(f"  ✗ Máximo {max_len} caracteres (tienes {len(valor)}).")
            continue
        return valor


def pedir_fecha_opcional(prompt: str) -> str:
    """Pide fecha YYYY-MM-DD opcional. Devuelve '' si Enter."""
    while True:
        entrada = input(prompt).strip()
        if not entrada:
            return ""
        try:
            datetime.strptime(entrada, "%Y-%m-%d")
            return entrada
        except ValueError:
            print("  ✗ Formato inválido. Usa YYYY-MM-DD (ej: 2025-12-31).")


def pedir_etiquetas(prompt: str) -> list:
    """Pide etiquetas separadas por coma, normaliza a minúsculas."""
    entrada = input(prompt).strip()
    if not entrada:
        return []
    partes = [e.strip().lower() for e in entrada.split(",")]
    return [e for e in partes if e]


def pedir_confirmacion(prompt: str, palabra: str) -> bool:
    """Pide que se escriba exactamente `palabra` para confirmar."""
    entrada = input(prompt).strip()
    return entrada == palabra


# ──────────────────────────────────────────────
# UTILIDADES
# ──────────────────────────────────────────────
HOY = date.today().strftime("%Y-%m-%d")

PRIORIDAD_TEXTO = {1: "Baja", 2: "Media", 3: "Alta"}
ESTADOS_VALIDOS = ["pendiente", "en_progreso", "hecha", "cancelada"]
ORDEN_ESTADO = {"pendiente": 0, "en_progreso": 1, "hecha": 2, "cancelada": 3}


def separador(char="─", ancho=60):
    print(char * ancho)


def titulo_seccion(texto: str):
    separador("═")
    print(f"  {texto}")
    separador("═")


def buscar_tarea(tid: int):
    for t in tareas:
        if t["id"] == tid:
            return t
    return None


def buscar_habito(hid: int):
    for h in habitos:
        if h["id"] == hid:
            return h
    return None


def semana_iso(fecha_str: str) -> tuple:
    """Devuelve (año, semana_iso) de una fecha string."""
    d = datetime.strptime(fecha_str, "%Y-%m-%d").date()
    return d.isocalendar()[:2]


# ──────────────────────────────────────────────
# PAGINACIÓN GENÉRICA
# ──────────────────────────────────────────────
def paginar(items: list, tamano: int, cabecera_fn, fila_fn):
    """Muestra items paginados. cabecera_fn() imprime encabezado, fila_fn(item) imprime fila."""
    if not items:
        print("  (Sin resultados)")
        input("  Pulsa Enter para volver...")
        return

    total = len(items)
    paginas = (total + tamano - 1) // tamano
    pagina = 0

    while True:
        inicio = pagina * tamano
        fin = min(inicio + tamano, total)
        cabecera_fn()
        for item in items[inicio:fin]:
            fila_fn(item)
        separador()
        print(f"  Página {pagina + 1}/{paginas}  |  Total: {total}")
        print("  [n] Siguiente  [p] Anterior  [0] Volver")
        cmd = input("  > ").strip().lower()
        if cmd == "n":
            if pagina < paginas - 1:
                pagina += 1
            else:
                print("  Ya estás en la última página.")
        elif cmd == "p":
            if pagina > 0:
                pagina -= 1
            else:
                print("  Ya estás en la primera página.")
        elif cmd == "0":
            break
        else:
            print("  Opción no válida.")


# ──────────────────────────────────────────────
# GESTIÓN DE TAREAS
# ──────────────────────────────────────────────
def crear_tarea():
    titulo_seccion("CREAR TAREA")
    titulo = pedir_texto_obligatorio("  Título (máx 60): ", max_len=60)
    descripcion = input("  Descripción (opcional): ").strip()
    prioridad = pedir_entero("  Prioridad [1=Baja / 2=Media / 3=Alta]: ", 1, 3)
    fecha_vencimiento = pedir_fecha_opcional("  Fecha vencimiento YYYY-MM-DD (Enter=sin fecha): ")
    etiquetas = pedir_etiquetas("  Etiquetas (ej: casa,urgente,python): ")
    tiempo_estimado = None
    entrada_te = input("  Tiempo estimado en minutos (Enter=sin datos): ").strip()
    if entrada_te:
        try:
            te = int(entrada_te)
            if te >= 0:
                tiempo_estimado = te
            else:
                print("  ✗ Debe ser >= 0. Se omite.")
        except ValueError:
            print("  ✗ Valor no válido. Se omite.")

    tarea = {
        "id": _nuevo_id_tarea(),
        "titulo": titulo,
        "descripcion": descripcion,
        "prioridad": prioridad,
        "estado": "pendiente",
        "fecha_creacion": HOY,
        "fecha_vencimiento": fecha_vencimiento,
        "etiquetas": etiquetas,
        "tiempo_estimado_min": tiempo_estimado,
        "tiempo_real_min": None,
    }
    tareas.append(tarea)
    registrar_log("CREAR_TAREA", f"ID={tarea['id']} Título='{titulo}'")
    print(f"\n  ✓ Tarea #{tarea['id']} creada correctamente.")
    input("  Pulsa Enter para continuar...")


def _cabecera_lista_tareas():
    separador()
    print(f"  {'ID':>4}  {'Prior':6}  {'Estado':12}  {'Vence':12}  Título")
    separador()


def _fila_tarea(t):
    pri = PRIORIDAD_TEXTO.get(t["prioridad"], "?")
    vence = t["fecha_vencimiento"] if t["fecha_vencimiento"] else "—"
    titulo = t["titulo"][:38]
    print(f"  {t['id']:>4}  {pri:6}  {t['estado']:12}  {vence:12}  {titulo}")


def listar_tareas(lista=None, titulo="LISTAR TAREAS"):
    titulo_seccion(titulo)
    if lista is None:
        lista = list(tareas)

    if not lista:
        print("  No hay tareas.")
        input("  Pulsa Enter para continuar...")
        return

    print("  Ordenar por:")
    print("  1) Prioridad (alta→baja)  2) Fecha vencimiento  3) Estado  4) Título  0) Sin orden")
    op = input("  > ").strip()
    if op == "1":
        lista = sorted(lista, key=lambda t: -t["prioridad"])
    elif op == "2":
        lista = sorted(lista, key=lambda t: (t["fecha_vencimiento"] == "", t["fecha_vencimiento"]))
    elif op == "3":
        lista = sorted(lista, key=lambda t: ORDEN_ESTADO.get(t["estado"], 9))
    elif op == "4":
        lista = sorted(lista, key=lambda t: t["titulo"].lower())

    paginar(lista, 10, _cabecera_lista_tareas, _fila_tarea)


def ver_detalle_tarea():
    titulo_seccion("DETALLE DE TAREA")
    while True:
        entrada = input("  ID de la tarea (0=volver): ").strip()
        if entrada == "0":
            return
        try:
            tid = int(entrada)
        except ValueError:
            print("  ✗ Introduce un número válido.")
            continue
        t = buscar_tarea(tid)
        if not t:
            print(f"  ✗ No existe la tarea con ID {tid}.")
            print("  [r] Reintentar  [0] Volver")
            if input("  > ").strip().lower() == "0":
                return
            continue

        separador()
        print(f"  ID              : {t['id']}")
        print(f"  Título          : {t['titulo']}")
        print(f"  Descripción     : {t['descripcion'] or '(sin descripción)'}")
        print(f"  Prioridad       : {PRIORIDAD_TEXTO[t['prioridad']]}")
        print(f"  Estado          : {t['estado']}")
        print(f"  Creación        : {t['fecha_creacion']}")
        print(f"  Vencimiento     : {t['fecha_vencimiento'] or '—'}")
        print(f"  Etiquetas       : {', '.join(t['etiquetas']) if t['etiquetas'] else '(ninguna)'}")
        print(f"  T. estimado     : {t['tiempo_estimado_min']} min" if t['tiempo_estimado_min'] is not None else "  T. estimado     : —")
        print(f"  T. real         : {t['tiempo_real_min']} min" if t['tiempo_real_min'] is not None else "  T. real         : —")
        separador()
        input("  Pulsa Enter para continuar...")
        return


def cambiar_estado_tarea(tid=None):
    titulo_seccion("CAMBIAR ESTADO")
    if tid is None:
        entrada = input("  ID de la tarea (0=volver): ").strip()
        if entrada == "0":
            return
        try:
            tid = int(entrada)
        except ValueError:
            print("  ✗ ID inválido.")
            input("  Pulsa Enter para continuar...")
            return

    t = buscar_tarea(tid)
    if not t:
        print(f"  ✗ No existe la tarea con ID {tid}.")
        input("  Pulsa Enter para continuar...")
        return

    estado_actual = t["estado"]
    print(f"  Tarea: {t['titulo']}")
    print(f"  Estado actual: {estado_actual}")
    separador()
    print("  1) pendiente   2) en_progreso   3) hecha   4) cancelada   5) Cancelar")
    op = input("  > ").strip()
    mapa = {"1": "pendiente", "2": "en_progreso", "3": "hecha", "4": "cancelada"}
    if op == "5" or op not in mapa:
        print("  Operación cancelada.")
        input("  Pulsa Enter para continuar...")
        return

    nuevo_estado = mapa[op]

    # Reglas de transición
    if estado_actual == "cancelada" and nuevo_estado == "en_progreso":
        print("  ✗ No puedes pasar de 'cancelada' a 'en_progreso' directamente.")
        print("  Primero debes volver a 'pendiente'.")
        input("  Pulsa Enter para continuar...")
        return

    if estado_actual == "hecha" and nuevo_estado == "en_progreso":
        print("  ⚠ La tarea ya está hecha. ¿Seguro que quieres volver a en_progreso?")
        confirmacion = input("  Escribe SI para confirmar: ").strip()
        if confirmacion != "SI":
            print("  Operación cancelada.")
            input("  Pulsa Enter para continuar...")
            return

    tiempo_real = None
    if nuevo_estado == "hecha":
        entrada_tr = input("  ¿Tiempo real (min)? (Enter para 0): ").strip()
        try:
            tiempo_real = int(entrada_tr) if entrada_tr else 0
            if tiempo_real < 0:
                tiempo_real = 0
        except ValueError:
            tiempo_real = 0

    t["estado"] = nuevo_estado
    if tiempo_real is not None:
        t["tiempo_real_min"] = tiempo_real

    registrar_log("CAMBIAR_ESTADO", f"ID={tid} '{estado_actual}'→'{nuevo_estado}'")
    print(f"  ✓ Estado actualizado a '{nuevo_estado}'.")
    input("  Pulsa Enter para continuar...")


def editar_tarea():
    titulo_seccion("EDITAR TAREA")
    entrada = input("  ID de la tarea (0=volver): ").strip()
    if entrada == "0":
        return
    try:
        tid = int(entrada)
    except ValueError:
        print("  ✗ ID inválido.")
        input("  Pulsa Enter para continuar...")
        return

    t = buscar_tarea(tid)
    if not t:
        print(f"  ✗ No existe la tarea con ID {tid}.")
        input("  Pulsa Enter para continuar...")
        return

    cambios = []

    # Título
    nuevo = input(f"  Título [{t['titulo']}] (Enter=mantener): ").strip()
    if nuevo:
        if len(nuevo) > 60:
            print("  ✗ Título demasiado largo. Se mantiene el anterior.")
        else:
            cambios.append(f"titulo: '{t['titulo']}'→'{nuevo}'")
            t["titulo"] = nuevo

    # Descripción
    nuevo = input(f"  Descripción [{t['descripcion'] or ''}] (Enter=mantener): ").strip()
    if nuevo != "":
        cambios.append(f"descripcion actualizada")
        t["descripcion"] = nuevo

    # Prioridad
    nuevo = input(f"  Prioridad [{t['prioridad']}] 1/2/3 (Enter=mantener): ").strip()
    if nuevo:
        if nuevo in ("1", "2", "3"):
            cambios.append(f"prioridad: {t['prioridad']}→{nuevo}")
            t["prioridad"] = int(nuevo)
        else:
            print("  ✗ Prioridad inválida. Se mantiene.")

    # Fecha vencimiento
    nuevo = input(f"  Fecha vencimiento [{t['fecha_vencimiento'] or '—'}] YYYY-MM-DD (Enter=mantener, '-'=borrar): ").strip()
    if nuevo == "-":
        cambios.append("fecha_vencimiento: eliminada")
        t["fecha_vencimiento"] = ""
    elif nuevo:
        try:
            datetime.strptime(nuevo, "%Y-%m-%d")
            cambios.append(f"fecha_vencimiento: '{t['fecha_vencimiento']}'→'{nuevo}'")
            t["fecha_vencimiento"] = nuevo
        except ValueError:
            print("  ✗ Fecha inválida. Se mantiene.")

    # Etiquetas
    ets_actuales = ", ".join(t["etiquetas"]) if t["etiquetas"] else ""
    nuevo = input(f"  Etiquetas [{ets_actuales}] (Enter=mantener): ").strip()
    if nuevo != "":
        nuevas = [e.strip().lower() for e in nuevo.split(",") if e.strip()]
        cambios.append(f"etiquetas actualizadas")
        t["etiquetas"] = nuevas

    # Tiempo estimado
    te_actual = str(t["tiempo_estimado_min"]) if t["tiempo_estimado_min"] is not None else "—"
    nuevo = input(f"  Tiempo estimado min [{te_actual}] (Enter=mantener): ").strip()
    if nuevo:
        try:
            val = int(nuevo)
            if val >= 0:
                cambios.append(f"tiempo_estimado_min: {te_actual}→{val}")
                t["tiempo_estimado_min"] = val
            else:
                print("  ✗ Debe ser >= 0. Se mantiene.")
        except ValueError:
            print("  ✗ Valor no válido. Se mantiene.")

    if cambios:
        registrar_log("EDITAR_TAREA", f"ID={tid} Cambios: {'; '.join(cambios)}")
        print(f"  ✓ Tarea #{tid} editada. Campos modificados: {len(cambios)}.")
    else:
        print("  Sin cambios.")
    input("  Pulsa Enter para continuar...")


def eliminar_tarea():
    titulo_seccion("ELIMINAR TAREA")
    entrada = input("  ID de la tarea (0=volver): ").strip()
    if entrada == "0":
        return
    try:
        tid = int(entrada)
    except ValueError:
        print("  ✗ ID inválido.")
        input("  Pulsa Enter para continuar...")
        return

    t = buscar_tarea(tid)
    if not t:
        print(f"  ✗ No existe la tarea con ID {tid}.")
        input("  Pulsa Enter para continuar...")
        return

    print(f"\n  Resumen: ID={t['id']} | Título='{t['titulo']}' | Estado={t['estado']}")
    print("  Para confirmar, escribe exactamente: ELIMINAR")
    if pedir_confirmacion("  > ", "ELIMINAR"):
        tareas.remove(t)
        registrar_log("ELIMINAR_TAREA", f"ID={tid} Título='{t['titulo']}'")
        print("  ✓ Tarea eliminada.")
    else:
        print("  Operación cancelada. La tarea NO fue eliminada.")
    input("  Pulsa Enter para continuar...")


def plan_del_dia():
    titulo_seccion("PLAN DEL DÍA")
    hoy = HOY

    urgentes = [t for t in tareas if t["estado"] in ("pendiente", "en_progreso")
                and t["fecha_vencimiento"] and t["fecha_vencimiento"] <= hoy]
    urgentes.sort(key=lambda t: (t["fecha_vencimiento"], -t["prioridad"]))

    pendientes_resto = [t for t in tareas if t["estado"] == "pendiente"
                        and (not t["fecha_vencimiento"] or t["fecha_vencimiento"] > hoy)]
    pendientes_resto.sort(key=lambda t: -t["prioridad"])

    en_progreso = [t for t in tareas if t["estado"] == "en_progreso"
                   and (not t["fecha_vencimiento"] or t["fecha_vencimiento"] > hoy)]

    def imprimir_grupo(nombre, lista):
        if lista:
            print(f"\n  ── {nombre} ──")
            for t in lista:
                vence = t["fecha_vencimiento"] or "—"
                pri = PRIORIDAD_TEXTO[t["prioridad"]]
                print(f"    [{t['id']:>3}] [{pri}] {t['titulo'][:40]}  (vence: {vence})")

    imprimir_grupo("🔴 URGENTES / VENCIDAS", urgentes)
    imprimir_grupo("🟡 PENDIENTES", pendientes_resto)
    imprimir_grupo("🔵 EN PROGRESO", en_progreso)

    separador()
    print("  Escribe el ID para cambiar el estado de una tarea, o 0 para volver.")
    entrada = input("  > ").strip()
    if entrada != "0":
        try:
            tid = int(entrada)
            cambiar_estado_tarea(tid)
        except ValueError:
            pass


def menu_tareas():
    while True:
        titulo_seccion("GESTIÓN DE TAREAS")
        print("  1) Crear tarea")
        print("  2) Listar tareas")
        print("  3) Ver detalle de una tarea")
        print("  4) Cambiar estado")
        print("  5) Editar tarea")
        print("  6) Eliminar tarea")
        print("  7) Plan del día")
        print("  8) Volver")
        op = input("  > ").strip()
        if op == "1":
            crear_tarea()
        elif op == "2":
            listar_tareas()
        elif op == "3":
            ver_detalle_tarea()
        elif op == "4":
            cambiar_estado_tarea()
        elif op == "5":
            editar_tarea()
        elif op == "6":
            eliminar_tarea()
        elif op == "7":
            plan_del_dia()
        elif op == "8":
            break
        else:
            print("  Opción no válida.")


# ──────────────────────────────────────────────
# GESTIÓN DE HÁBITOS
# ──────────────────────────────────────────────
def crear_habito():
    titulo_seccion("CREAR HÁBITO")
    nombre = pedir_texto_obligatorio("  Nombre: ")

    while True:
        frec = input("  Frecuencia [diaria/semanal]: ").strip().lower()
        if frec in ("diaria", "semanal"):
            break
        print("  ✗ Solo 'diaria' o 'semanal'.")

    objetivo = pedir_entero("  Objetivo (veces por periodo, mín 1): ", 1)

    habito = {
        "id": _nuevo_id_habito(),
        "nombre": nombre,
        "frecuencia": frec,
        "objetivo": objetivo,
        "registros": [],
    }
    habitos.append(habito)
    registrar_log("CREAR_HABITO", f"ID={habito['id']} Nombre='{nombre}' Frec={frec}")
    print(f"\n  ✓ Hábito #{habito['id']} creado correctamente.")
    input("  Pulsa Enter para continuar...")


def listar_habitos():
    titulo_seccion("LISTAR HÁBITOS")
    if not habitos:
        print("  No hay hábitos registrados.")
        input("  Pulsa Enter para continuar...")
        return
    separador()
    print(f"  {'ID':>4}  {'Nombre':25}  {'Freq':8}  {'Objetivo':8}  {'Registros':9}")
    separador()
    for h in habitos:
        print(f"  {h['id']:>4}  {h['nombre'][:25]:25}  {h['frecuencia']:8}  {h['objetivo']:8}  {len(h['registros']):9}")
    separador()
    input("  Pulsa Enter para continuar...")


def marcar_habito():
    titulo_seccion("MARCAR HÁBITO COMO REALIZADO")
    if not habitos:
        print("  No hay hábitos.")
        input("  Pulsa Enter para continuar...")
        return

    listar_habitos()
    entrada = input("  ID del hábito (0=volver): ").strip()
    if entrada == "0":
        return
    try:
        hid = int(entrada)
    except ValueError:
        print("  ✗ ID inválido.")
        input("  Pulsa Enter para continuar...")
        return

    h = buscar_habito(hid)
    if not h:
        print(f"  ✗ No existe el hábito con ID {hid}.")
        input("  Pulsa Enter para continuar...")
        return

    fecha = pedir_fecha_opcional(f"  Fecha YYYY-MM-DD (Enter=hoy [{HOY}]): ")
    if not fecha:
        fecha = HOY

    if h["frecuencia"] == "diaria" and fecha in h["registros"]:
        print(f"  ✗ El hábito '{h['nombre']}' ya fue registrado el {fecha}.")
        input("  Pulsa Enter para continuar...")
        return

    h["registros"].append(fecha)
    registrar_log("MARCAR_HABITO", f"ID={hid} Nombre='{h['nombre']}' Fecha={fecha}")
    print(f"  ✓ Hábito marcado para el {fecha}.")
    input("  Pulsa Enter para continuar...")


def detalle_habito():
    titulo_seccion("DETALLE DE HÁBITO")
    entrada = input("  ID del hábito (0=volver): ").strip()
    if entrada == "0":
        return
    try:
        hid = int(entrada)
    except ValueError:
        print("  ✗ ID inválido.")
        input("  Pulsa Enter para continuar...")
        return

    h = buscar_habito(hid)
    if not h:
        print(f"  ✗ No existe el hábito con ID {hid}.")
        input("  Pulsa Enter para continuar...")
        return

    separador()
    print(f"  Nombre     : {h['nombre']}")
    print(f"  Frecuencia : {h['frecuencia']}")
    print(f"  Objetivo   : {h['objetivo']} veces por periodo")
    print(f"  Total regs.: {len(h['registros'])}")
    separador()

    hoy_date = date.today()

    if h["frecuencia"] == "diaria":
        print("  Últimos 7 días:")
        for i in range(6, -1, -1):
            from datetime import timedelta
            dia = (hoy_date - timedelta(days=i)).strftime("%Y-%m-%d")
            marca = "✓" if dia in h["registros"] else "✗"
            print(f"    {dia}  {marca}")
    else:
        semana_actual = hoy_date.isocalendar()[:2]
        registros_semana = [r for r in h["registros"] if semana_iso(r) == semana_actual]
        print(f"  Semana actual: {len(registros_semana)} / {h['objetivo']}")
        for r in sorted(registros_semana):
            print(f"    {r}  ✓")

    separador()
    input("  Pulsa Enter para continuar...")


def editar_habito():
    titulo_seccion("EDITAR HÁBITO")
    entrada = input("  ID del hábito (0=volver): ").strip()
    if entrada == "0":
        return
    try:
        hid = int(entrada)
    except ValueError:
        print("  ✗ ID inválido.")
        input("  Pulsa Enter para continuar...")
        return

    h = buscar_habito(hid)
    if not h:
        print(f"  ✗ No existe el hábito con ID {hid}.")
        input("  Pulsa Enter para continuar...")
        return

    cambios = []

    nuevo = input(f"  Nombre [{h['nombre']}] (Enter=mantener): ").strip()
    if nuevo:
        cambios.append(f"nombre: '{h['nombre']}'→'{nuevo}'")
        h["nombre"] = nuevo

    nuevo = input(f"  Frecuencia [{h['frecuencia']}] diaria/semanal (Enter=mantener): ").strip().lower()
    if nuevo:
        if nuevo in ("diaria", "semanal"):
            cambios.append(f"frecuencia: {h['frecuencia']}→{nuevo}")
            h["frecuencia"] = nuevo
        else:
            print("  ✗ Valor inválido. Se mantiene.")

    nuevo = input(f"  Objetivo [{h['objetivo']}] (Enter=mantener): ").strip()
    if nuevo:
        try:
            val = int(nuevo)
            if val >= 1:
                cambios.append(f"objetivo: {h['objetivo']}→{val}")
                h["objetivo"] = val
            else:
                print("  ✗ Debe ser >= 1. Se mantiene.")
        except ValueError:
            print("  ✗ Valor no válido. Se mantiene.")

    if cambios:
        registrar_log("EDITAR_HABITO", f"ID={hid} Cambios: {'; '.join(cambios)}")
        print(f"  ✓ Hábito #{hid} editado.")
    else:
        print("  Sin cambios.")
    input("  Pulsa Enter para continuar...")


def eliminar_habito():
    titulo_seccion("ELIMINAR HÁBITO")
    entrada = input("  ID del hábito (0=volver): ").strip()
    if entrada == "0":
        return
    try:
        hid = int(entrada)
    except ValueError:
        print("  ✗ ID inválido.")
        input("  Pulsa Enter para continuar...")
        return

    h = buscar_habito(hid)
    if not h:
        print(f"  ✗ No existe el hábito con ID {hid}.")
        input("  Pulsa Enter para continuar...")
        return

    print(f"\n  Hábito: '{h['nombre']}' | Frec: {h['frecuencia']} | Registros: {len(h['registros'])}")
    print("  Escribe ELIMINAR para confirmar:")
    if pedir_confirmacion("  > ", "ELIMINAR"):
        habitos.remove(h)
        registrar_log("ELIMINAR_HABITO", f"ID={hid} Nombre='{h['nombre']}'")
        print("  ✓ Hábito eliminado.")
    else:
        print("  Operación cancelada.")
    input("  Pulsa Enter para continuar...")


def menu_habitos():
    while True:
        titulo_seccion("GESTIÓN DE HÁBITOS")
        print("  1) Crear hábito")
        print("  2) Listar hábitos")
        print("  3) Marcar hábito como realizado")
        print("  4) Ver detalle de hábito")
        print("  5) Editar hábito")
        print("  6) Eliminar hábito")
        print("  7) Volver")
        op = input("  > ").strip()
        if op == "1":
            crear_habito()
        elif op == "2":
            listar_habitos()
        elif op == "3":
            marcar_habito()
        elif op == "4":
            detalle_habito()
        elif op == "5":
            editar_habito()
        elif op == "6":
            eliminar_habito()
        elif op == "7":
            break
        else:
            print("  Opción no válida.")


# ──────────────────────────────────────────────
# BÚSQUEDA Y FILTROS
# ──────────────────────────────────────────────
def menu_busqueda():
    filtros = {
        "estado": None,
        "prioridad_min": None,
        "etiqueta": None,
        "palabra": None,
        "solo_vencidas": False,
        "vencen_hoy": False,
        "sin_fecha": False,
    }

    while True:
        titulo_seccion("BÚSQUEDA Y FILTROS")
        print(f"  Filtros activos: {_resumen_filtros(filtros)}")
        separador()
        print("  1) Por estado")
        print("  2) Por prioridad mínima")
        print("  3) Por etiqueta (contiene)")
        print("  4) Por palabra en título (contiene)")
        print("  5) Solo vencidas")
        print("  6) Vencen hoy")
        print("  7) Sin fecha de vencimiento")
        print("  8) Restablecer filtros")
        print("  9) Volver")
        op = input("  > ").strip()

        if op == "1":
            print("  Estados: pendiente / en_progreso / hecha / cancelada")
            v = input("  Estado: ").strip().lower()
            if v in ESTADOS_VALIDOS:
                filtros["estado"] = v
            else:
                print("  ✗ Estado no válido.")

        elif op == "2":
            v = input("  Prioridad mínima [1/2/3]: ").strip()
            if v in ("1", "2", "3"):
                filtros["prioridad_min"] = int(v)
            else:
                print("  ✗ Valor no válido.")

        elif op == "3":
            filtros["etiqueta"] = input("  Etiqueta: ").strip().lower()

        elif op == "4":
            filtros["palabra"] = input("  Palabra en título: ").strip().lower()

        elif op == "5":
            filtros["solo_vencidas"] = True
            filtros["vencen_hoy"] = False
            filtros["sin_fecha"] = False

        elif op == "6":
            filtros["vencen_hoy"] = True
            filtros["solo_vencidas"] = False
            filtros["sin_fecha"] = False

        elif op == "7":
            filtros["sin_fecha"] = True
            filtros["solo_vencidas"] = False
            filtros["vencen_hoy"] = False

        elif op == "8":
            filtros = {k: None if isinstance(v, str) else False for k, v in filtros.items()}
            filtros["prioridad_min"] = None
            print("  Filtros restablecidos.")

        elif op == "9":
            break
        else:
            print("  Opción no válida.")
            continue

        # Aplicar y mostrar resultados
        resultado = _aplicar_filtros(filtros)
        print(f"\n  Resultados: {len(resultado)}")
        if resultado:
            listar_tareas(resultado, titulo=f"RESULTADOS ({len(resultado)})")


def _resumen_filtros(f):
    partes = []
    if f["estado"]:
        partes.append(f"estado={f['estado']}")
    if f["prioridad_min"]:
        partes.append(f"prioridad>={f['prioridad_min']}")
    if f["etiqueta"]:
        partes.append(f"etiqueta='{f['etiqueta']}'")
    if f["palabra"]:
        partes.append(f"título contiene '{f['palabra']}'")
    if f["solo_vencidas"]:
        partes.append("solo vencidas")
    if f["vencen_hoy"]:
        partes.append("vencen hoy")
    if f["sin_fecha"]:
        partes.append("sin fecha")
    return ", ".join(partes) if partes else "(ninguno)"


def _aplicar_filtros(f):
    resultado = list(tareas)
    if f["estado"]:
        resultado = [t for t in resultado if t["estado"] == f["estado"]]
    if f["prioridad_min"]:
        resultado = [t for t in resultado if t["prioridad"] >= f["prioridad_min"]]
    if f["etiqueta"]:
        resultado = [t for t in resultado if f["etiqueta"] in t["etiquetas"]]
    if f["palabra"]:
        resultado = [t for t in resultado if f["palabra"] in t["titulo"].lower()]
    if f["solo_vencidas"]:
        resultado = [t for t in resultado if t["fecha_vencimiento"] and t["fecha_vencimiento"] < HOY
                     and t["estado"] not in ("hecha", "cancelada")]
    if f["vencen_hoy"]:
        resultado = [t for t in resultado if t["fecha_vencimiento"] == HOY]
    if f["sin_fecha"]:
        resultado = [t for t in resultado if not t["fecha_vencimiento"]]
    return resultado


# ──────────────────────────────────────────────
# ESTADÍSTICAS
# ──────────────────────────────────────────────
def estadisticas_estado():
    titulo_seccion("CONTEO POR ESTADO")
    conteo = {e: 0 for e in ESTADOS_VALIDOS}
    for t in tareas:
        conteo[t["estado"]] = conteo.get(t["estado"], 0) + 1
    for estado, n in conteo.items():
        barra = "█" * n
        print(f"  {estado:15} : {n:3}  {barra}")
    separador()
    print(f"  TOTAL: {len(tareas)}")
    input("  Pulsa Enter para continuar...")


def estadisticas_prioridad():
    titulo_seccion("CONTEO POR PRIORIDAD")
    conteo = {1: 0, 2: 0, 3: 0}
    for t in tareas:
        conteo[t["prioridad"]] = conteo.get(t["prioridad"], 0) + 1
    for pri, n in sorted(conteo.items(), reverse=True):
        barra = "█" * n
        print(f"  {PRIORIDAD_TEXTO[pri]:6} : {n:3}  {barra}")
    input("  Pulsa Enter para continuar...")


def estadisticas_vencidas():
    titulo_seccion("TAREAS VENCIDAS")
    vencidas = [t for t in tareas if t["fecha_vencimiento"] and t["fecha_vencimiento"] < HOY
                and t["estado"] not in ("hecha", "cancelada")]
    print(f"  Total vencidas: {len(vencidas)}")
    separador()
    for t in vencidas:
        print(f"  [{t['id']:>3}] {t['titulo'][:40]}  (venció: {t['fecha_vencimiento']})")
    input("  Pulsa Enter para continuar...")


def estadisticas_tiempo():
    titulo_seccion("TIEMPO ESTIMADO vs REAL")
    hechas_con_datos = [t for t in tareas if t["estado"] == "hecha"
                        and t["tiempo_estimado_min"] is not None and t["tiempo_real_min"] is not None]
    if not hechas_con_datos:
        print("  No hay tareas hechas con ambos tiempos registrados.")
        input("  Pulsa Enter para continuar...")
        return
    total_est = sum(t["tiempo_estimado_min"] for t in hechas_con_datos)
    total_real = sum(t["tiempo_real_min"] for t in hechas_con_datos)
    separador()
    print(f"  {'ID':>4}  {'Título':30}  {'Estim':6}  {'Real':6}  {'Diff':6}")
    separador()
    for t in hechas_con_datos:
        diff = t["tiempo_real_min"] - t["tiempo_estimado_min"]
        signo = "+" if diff >= 0 else ""
        print(f"  {t['id']:>4}  {t['titulo'][:30]:30}  {t['tiempo_estimado_min']:6}  {t['tiempo_real_min']:6}  {signo}{diff:5}")
    separador()
    diff_total = total_real - total_est
    signo = "+" if diff_total >= 0 else ""
    print(f"  {'TOTAL':>36}  {total_est:6}  {total_real:6}  {signo}{diff_total:5}")
    input("  Pulsa Enter para continuar...")


def estadisticas_etiquetas():
    titulo_seccion("TOP 5 ETIQUETAS MÁS USADAS")
    conteo = {}
    for t in tareas:
        for e in t["etiquetas"]:
            conteo[e] = conteo.get(e, 0) + 1
    if not conteo:
        print("  No hay etiquetas registradas.")
        input("  Pulsa Enter para continuar...")
        return
    top = sorted(conteo.items(), key=lambda x: -x[1])[:5]
    for i, (etiqueta, n) in enumerate(top, 1):
        barra = "█" * n
        print(f"  {i}. {etiqueta:20} : {n}  {barra}")
    input("  Pulsa Enter para continuar...")


def estadisticas_habitos():
    titulo_seccion("PROGRESO DE HÁBITOS")
    if not habitos:
        print("  No hay hábitos registrados.")
        input("  Pulsa Enter para continuar...")
        return
    hoy_date = date.today()
    semana_actual = hoy_date.isocalendar()[:2]

    for h in habitos:
        print(f"\n  ── {h['nombre']} ({h['frecuencia']}, objetivo: {h['objetivo']}) ──")
        if h["frecuencia"] == "diaria":
            from datetime import timedelta
            completados = sum(
                1 for i in range(7)
                if (hoy_date - timedelta(days=i)).strftime("%Y-%m-%d") in h["registros"]
            )
            print(f"  Últimos 7 días: {completados}/7")
            for i in range(6, -1, -1):
                dia = (hoy_date - timedelta(days=i)).strftime("%Y-%m-%d")
                marca = "✓" if dia in h["registros"] else "✗"
                print(f"    {dia} {marca}", end="  ")
            print()
        else:
            regs = [r for r in h["registros"] if semana_iso(r) == semana_actual]
            pct = min(100, int(len(regs) / h["objetivo"] * 100)) if h["objetivo"] else 0
            print(f"  Semana actual: {len(regs)}/{h['objetivo']} ({pct}%)")

    separador()
    input("  Pulsa Enter para continuar...")


def menu_estadisticas():
    while True:
        titulo_seccion("ESTADÍSTICAS")
        print("  1) Conteo de tareas por estado")
        print("  2) Conteo de tareas por prioridad")
        print("  3) Tareas vencidas")
        print("  4) Tiempo estimado vs real")
        print("  5) Top 5 etiquetas más usadas")
        print("  6) Progreso de hábitos")
        print("  7) Volver")
        op = input("  > ").strip()
        if op == "1":
            estadisticas_estado()
        elif op == "2":
            estadisticas_prioridad()
        elif op == "3":
            estadisticas_vencidas()
        elif op == "4":
            estadisticas_tiempo()
        elif op == "5":
            estadisticas_etiquetas()
        elif op == "6":
            estadisticas_habitos()
        elif op == "7":
            break
        else:
            print("  Opción no válida.")


# ──────────────────────────────────────────────
# REGISTRO DE SESIÓN
# ──────────────────────────────────────────────
def menu_log():
    while True:
        titulo_seccion("REGISTRO DE SESIÓN")
        print("  1) Ver log")
        print("  2) Limpiar log")
        print("  3) Volver")
        op = input("  > ").strip()
        if op == "1":
            def cab_log():
                separador()
                print(f"  {'Timestamp':20}  {'Acción':20}  Detalle")
                separador()

            def fila_log(entrada):
                ts = entrada["timestamp"]
                ac = entrada["accion"][:20]
                det = entrada["detalle"][:50]
                print(f"  {ts:20}  {ac:20}  {det}")

            paginar(log_sesion, 15, cab_log, fila_log)
        elif op == "2":
            print("  Escribe LIMPIAR para confirmar:")
            if pedir_confirmacion("  > ", "LIMPIAR"):
                log_sesion.clear()
                print("  ✓ Log limpiado.")
            else:
                print("  Cancelado.")
            input("  Pulsa Enter para continuar...")
        elif op == "3":
            break
        else:
            print("  Opción no válida.")


# ──────────────────────────────────────────────
# MENÚ PRINCIPAL
# ──────────────────────────────────────────────
def menu_principal():
    while True:
        titulo_seccion("GESTOR DE TAREAS Y HÁBITOS")
        print("  1) Gestión de tareas")
        print("  2) Gestión de hábitos")
        print("  3) Búsqueda y filtros")
        print("  4) Estadísticas")
        print("  5) Registro de sesión")
        print("  6) Salir")
        op = input("  > ").strip()
        if op == "1":
            menu_tareas()
        elif op == "2":
            menu_habitos()
        elif op == "3":
            menu_busqueda()
        elif op == "4":
            menu_estadisticas()
        elif op == "5":
            menu_log()
        elif op == "6":
            separador("═")
            print("  ⚠  Los datos NO se guardan. Al salir se perderá todo.")
            print("  ¿Seguro que deseas salir? [s/n]")
            if input("  > ").strip().lower() == "s":
                print("  ¡Hasta pronto!")
                sys.exit(0)
        else:
            print("  Opción no válida.")


# ──────────────────────────────────────────────
# ENTRADA
# ──────────────────────────────────────────────
if __name__ == "__main__":
    menu_principal()
