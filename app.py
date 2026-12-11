import json
import time
from pathlib import Path

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

# ------------------------------------------------------------
# CONFIGURACIÓN Y CARGA DE DATOS
# ------------------------------------------------------------
st.set_page_config(
    page_title="Explorador interactivo de arquitectura I/O",
    page_icon="⚙️",
    layout="wide",
)

RUTA_DATOS = Path(__file__).parent / "dispositivos.json"


@st.cache_data
def cargar_dispositivos():
    with open(RUTA_DATOS, "r", encoding="utf-8") as archivo:
        return json.load(archivo)


dispositivos = cargar_dispositivos()
por_tag = {d["tag"]: d for d in dispositivos}

if "tag_seleccionado" not in st.session_state:
    st.session_state.tag_seleccionado = dispositivos[0]["tag"]

if "resultado_simulacion" not in st.session_state:
    st.session_state.resultado_simulacion = None


def seleccionar(tag):
    st.session_state.tag_seleccionado = tag

    # ------------------------------------------------------------
# IMÁGENES DE LOS COMPONENTES
# ------------------------------------------------------------
CARPETA_IMAGENES = Path(__file__).parent / "imagenes_explorador_io"

IMAGENES_POR_TAG = {
    "S01": "sensor_fotoelectrico.png",
    "S02": "sensor_inductivo.png",
    "S03": "sensor_laser.png",
    "S04-A/B": "encoder.png",
    "S05A": "cilindro_neumatico.png",
    "S05B": "cilindro_neumatico.png",
    "Y01": "cilindro_neumatico.png",
    "Y02": "cilindro_neumatico.png",
    "VFD01-RUN": "motor_variador.png",
    "VFD01-REF": "motor_variador.png",
}

def ruta_imagen(tag):
    nombre = IMAGENES_POR_TAG.get(tag)
    if nombre:
        ruta = CARPETA_IMAGENES / nombre
        if ruta.exists():
            return str(ruta)
    return None


# ------------------------------------------------------------
# ESTILOS
# ------------------------------------------------------------
st.markdown(
    """
    <style>
    .main-title {
        font-size: 2.25rem; font-weight: 800; margin-bottom: 0.15rem;
    }
    .subtle { color: #9ca3af; font-size: 0.95rem; }
    .station {
        border: 1px solid rgba(128,128,128,.45);
        border-radius: 14px; padding: 16px; margin: 8px 0;
        background: rgba(128,128,128,.06);
    }
    .belt {
        border: 2px dashed #64748b; border-radius: 12px;
        padding: 18px 8px; text-align: center;
        background: rgba(100,116,139,.10);
    }
    .device-note {
        border-left: 4px solid #3b82f6; padding: 8px 12px;
        background: rgba(59,130,246,.08); border-radius: 4px;
    }
    div.stButton > button { width: 100%; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------
# ENCABEZADO Y RESUMEN
# ------------------------------------------------------------
st.markdown('<div class="main-title">⚙️ Explorador interactivo de arquitectura I/O</div>', unsafe_allow_html=True)
st.subheader("Estación automatizada de clasificación de productos")
st.caption("Proyecto académico | Mecatrónica Industrial | Python + Streamlit | Simulación educativa")
st.info(
    "Esta aplicación es una representación educativa. No establece comunicación "
    "con un PLC físico ni controla maquinaria real."
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Dispositivos registrados", len(dispositivos))
c2.metric("Entradas digitales", sum(d["tipo"] == "DI" for d in dispositivos))
c3.metric("Salidas digitales", sum(d["tipo"] == "DO" for d in dispositivos))
c4.metric("Señales especiales", sum(d["tipo"] in ["AI", "AO", "HSC"] for d in dispositivos))

st.divider()

# ------------------------------------------------------------
# 1. DIAGRAMA GRÁFICO CON COMPONENTES SELECCIONABLES
# ------------------------------------------------------------
st.header("1. Diagrama interactivo de la estación")
st.write("Selecciona un componente del diagrama para consultar su ficha técnica.")

st.markdown('<div class="station">', unsafe_allow_html=True)
entrada, inspeccion, plc = st.columns([1, 2, 1])
with entrada:
    st.markdown("#### 📦 Entrada")
    st.caption("Ingreso de productos")
    if st.button("S01 · Fotoeléctrico", key="btn_s01"):
        seleccionar("S01")
    if st.button("S05A · Final de carrera 1", key="btn_s05a"):
        seleccionar("S05A")
with inspeccion:
    st.markdown("#### 🔎 Zona de inspección")
    a, b, c = st.columns(3)
    with a:
        if st.button("S02 · Inductivo", key="btn_s02"):
            seleccionar("S02")
    with b:
        if st.button("S03 · Láser", key="btn_s03"):
            seleccionar("S03")
    with c:
        if st.button("S04 · Encoder", key="btn_s04"):
            seleccionar("S04-A/B")
    st.markdown(
        '<div class="belt">📦　➡️　📦　➡️　📦<br><b>BANDA TRANSPORTADORA M01</b></div>',
        unsafe_allow_html=True,
    )
    st.caption("El motor es accionado mediante un variador de frecuencia.")
with plc:
    st.markdown("#### ⚙️ Control")
    st.markdown("**Siemens S7-1200**")
    st.caption("CPU 1214C · Simulación")
    if st.button("VFD01 · Marcha motor", key="btn_vfd"):
        seleccionar("VFD01-RUN")
    if st.button("H01 · Lámpara piloto", key="btn_h01"):
        seleccionar("H01")

st.markdown("##### Clasificación y destinos")
out1, out2, out3 = st.columns(3)
with out1:
    st.markdown("**🟦 Salida A**")
    st.caption("Producto metálico")
    if st.button("Y01 · Desvío metálico", key="btn_y01"):
        seleccionar("Y01")
with out2:
    st.markdown("**🟩 Salida B**")
    st.caption("No metálico de altura baja")
    st.caption("Continúa por la banda")
with out3:
    st.markdown("**🟧 Salida C**")
    st.caption("No metálico de altura alta")
    if st.button("Y02 · Desvío por altura", key="btn_y02"):
        seleccionar("Y02")
st.markdown("</div>", unsafe_allow_html=True)

# Segundo final de carrera y referencia analógica, accesibles desde el listado
with st.expander("Otros puntos de la arquitectura"):
    x1, x2 = st.columns(2)
    with x1:
        if st.button("S05B · Final de carrera 2", key="btn_s05b"):
            seleccionar("S05B")
    with x2:
        if st.button("VFD01-REF · Referencia de velocidad", key="btn_aoref"):
            seleccionar("VFD01-REF")

# ------------------------------------------------------------
# 2 y 3. EXPLORADOR Y FICHA TÉCNICA INDIVIDUAL
# ------------------------------------------------------------
st.divider()
st.header("2. Explorador y fichas técnicas")

filtro = st.selectbox(
    "Filtrar dispositivos por tipo de señal",
    ["Todos"] + sorted({d["tipo"] for d in dispositivos}),
)
filtrados = [d for d in dispositivos if filtro == "Todos" or d["tipo"] == filtro]

tags_filtrados = [d["tag"] for d in filtrados]
if st.session_state.tag_seleccionado not in tags_filtrados:
    st.session_state.tag_seleccionado = tags_filtrados[0]

seleccion_lista = st.selectbox(
    "Seleccionar dispositivo",
    tags_filtrados,
    index=tags_filtrados.index(st.session_state.tag_seleccionado),
    format_func=lambda tag: f'{tag} — {por_tag[tag]["nombre"]}',
)
st.session_state.tag_seleccionado = seleccion_lista
dispositivo = por_tag[st.session_state.tag_seleccionado]

izq, der = st.columns([1, 2])
with izq:
    imagen = ruta_imagen(dispositivo["tag"])

    if imagen:
        st.image(imagen, use_container_width=True)
    else:
        st.info("Imagen no disponible para este dispositivo.")

    st.markdown(f"### {dispositivo['tag']}")
    st.markdown(f"**{dispositivo['nombre']}**")
    st.metric("Tipo de señal", dispositivo["tipo"])
    st.code(dispositivo["direccion"], language="text")
    st.caption(
        "Dirección PLC propuesta; pendiente de validar "
        "en la configuración real."
    )
with der:
    st.write("**Función:**", dispositivo["funcion"])
    st.write("**Variable simbólica:**", dispositivo["variable"])
    st.write("**Fabricante / modelo candidato:**", dispositivo["modelo"])
    st.write("**Interfaz / acondicionamiento:**", dispositivo["interfaz"])
    st.write("**Precauciones:**", dispositivo["precauciones"])
    st.warning(dispositivo["estado_datos"])

with st.expander("Ver ficha técnica en formato resumido"):
    ficha = {
        "Identificación (TAG)": dispositivo["tag"],
        "Nombre": dispositivo["nombre"],
        "Tipo de señal": dispositivo["tipo"],
        "Fabricante / modelo": dispositivo["modelo"],
        "Variable PLC": dispositivo["variable"],
        "Dirección propuesta": dispositivo["direccion"],
        "Función": dispositivo["funcion"],
        "Interfaz": dispositivo["interfaz"],
        "Precauciones": dispositivo["precauciones"],
        "Estado de verificación": dispositivo["estado_datos"],
    }
    st.table(pd.DataFrame(ficha.items(), columns=["Campo", "Información"]))
# ------------------------------------------------------------
# GALERÍA DE COMPONENTES INDUSTRIALES
# ------------------------------------------------------------
st.divider()
st.header("3. Galería de componentes industriales")
st.write("Selecciona un componente para consultar su ficha técnica.")

galeria = [
    ("PLC Siemens S7-1200", "plc_s7_1200.png", None),
    ("Sensor fotoeléctrico", "sensor_fotoelectrico.png", "S01"),
    ("Sensor inductivo", "sensor_inductivo.png", "S02"),
    ("Sensor láser", "sensor_laser.png", "S03"),
    ("Encoder incremental", "encoder.png", "S04-A/B"),
    ("Cilindro neumático", "cilindro_neumatico.png", "Y01"),
    ("Motor con variador", "motor_variador.png", "VFD01-RUN"),
]

columnas = st.columns(4)

for i, (nombre, archivo, tag) in enumerate(galeria):
    with columnas[i % 4]:
        ruta = CARPETA_IMAGENES / archivo

        if ruta.exists():
            st.image(str(ruta), use_container_width=True)
        else:
            st.warning("Imagen no encontrada")

        st.markdown(f"**{nombre}**")

        if tag:
            if st.button("Ver ficha", key=f"galeria_{tag}"):
                seleccionar(tag)
                st.rerun()

st.caption(
    "Imágenes ilustrativas de uso educativo. "
    "No representan necesariamente el modelo comercial exacto."
)

# ------------------------------------------------------------
# 4. ANIMACION INDUSTRIAL 2D
# ------------------------------------------------------------
st.divider()
st.header("4. Simulación animada de la estación de clasificación")

st.write(
    "Observa el funcionamiento de la banda transportadora, "
    "los sensores y los cilindros neumáticos."
)
st.write("PRUEBA: ANIMACIÓN INDUSTRIAL")
components.html("""
<!DOCTYPE html>
<html>
<head>
<style>
body {
    margin: 0;
    font-family: Arial, sans-serif;
    background: #f1f5f9;
}
.panel {
    background: white;
    border: 1px solid #cbd5e1;
    border-radius: 12px;
    padding: 12px;
}
h3 {
    color: #1e3a5f;
    margin: 5px 0 12px;
}
button, select {
    padding: 10px 16px;
    border-radius: 7px;
    border: 1px solid #94a3b8;
    margin: 4px;
    font-size: 14px;
}
button {
    background: #1769aa;
    color: white;
    cursor: pointer;
}
button:hover { background: #0f4777; }
svg {
    width: 100%;
    height: auto;
    background: #eaf2f8;
    border-radius: 10px;
}
.sensor {
    fill: #94a3b8;
    stroke: #334155;
    stroke-width: 2;
}
.sensor.active {
    fill: #22c55e;
    filter: drop-shadow(0 0 7px #22c55e);
}
.belt {
    stroke: #475569;
    stroke-width: 18;
    stroke-linecap: round;
}
.roller {
    fill: #64748b;
    stroke: #1e293b;
    stroke-width: 2;
}
.moving-line {
    stroke: #cbd5e1;
    stroke-width: 3;
    stroke-dasharray: 12 12;
    animation: beltMove .5s linear infinite;
}
@keyframes beltMove {
    to { stroke-dashoffset: -24; }
}
#status {
    font-weight: bold;
    color: #164e63;
    padding: 8px;
}
</style>
</head>
<body>
<div class="panel">
    <h3>ESTACIÓN AUTOMÁTICA DE CLASIFICACIÓN</h3>

    <label>Tipo de producto:</label>
    <select id="tipo">
        <option value="metal">Metálico</option>
        <option value="bajo">No metálico de altura baja</option>
        <option value="alto">No metálico de altura alta</option>
    </select>

    <button onclick="iniciar()">▶ Iniciar proceso</button>
    <button onclick="reiniciar()">↻ Reiniciar</button>

    <svg viewBox="0 0 1000 540">
        <defs>
            <linearGradient id="caja" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="#fbbf24"/>
                <stop offset="100%" stop-color="#b45309"/>
            </linearGradient>
        </defs>

        <!-- Salidas -->
        <text x="870" y="65" font-size="19" fill="#b45309" font-weight="bold">SALIDA C</text>
        <text x="870" y="270" font-size="19" fill="#166534" font-weight="bold">SALIDA B</text>
        <text x="870" y="490" font-size="19" fill="#1d4ed8" font-weight="bold">SALIDA A</text>

        <!-- Caminos de salida -->
        <path d="M750 270 L950 90" fill="none" stroke="#64748b" stroke-width="15"/>
        <path d="M750 270 L950 270" fill="none" stroke="#64748b" stroke-width="15"/>
        <path d="M750 270 L950 455" fill="none" stroke="#64748b" stroke-width="15"/>

        <!-- Banda principal -->
        <line x1="55" y1="310" x2="760" y2="310" class="belt"/>
        <line x1="55" y1="310" x2="760" y2="310" class="moving-line"/>

        <!-- Rodillos -->
        <g>
            <circle class="roller" cx="85" cy="310" r="17"/>
            <circle class="roller" cx="180" cy="310" r="17"/>
            <circle class="roller" cx="275" cy="310" r="17"/>
            <circle class="roller" cx="370" cy="310" r="17"/>
            <circle class="roller" cx="465" cy="310" r="17"/>
            <circle class="roller" cx="560" cy="310" r="17"/>
            <circle class="roller" cx="655" cy="310" r="17"/>
            <circle class="roller" cx="750" cy="310" r="17"/>
        </g>

        <!-- Estructura de sensores -->
        <g>
            <rect x="145" y="155" width="48" height="85" rx="6" fill="#334155"/>
            <circle id="s01" class="sensor" cx="169" cy="250" r="10"/>
            <text x="135" y="140" font-size="17" font-weight="bold">S01</text>
            <text x="125" y="125" font-size="12">Fotoeléctrico</text>

            <rect x="305" y="205" width="45" height="55" rx="5" fill="#475569"/>
            <circle id="s02" class="sensor" cx="327" cy="270" r="10"/>
            <text x="302" y="190" font-size="17" font-weight="bold">S02</text>
            <text x="294" y="178" font-size="12">Inductivo</text>

            <rect x="455" y="155" width="48" height="85" rx="6" fill="#334155"/>
            <circle id="s03" class="sensor" cx="479" cy="250" r="10"/>
            <text x="460" y="140" font-size="17" font-weight="bold">S03</text>
            <text x="444" y="125" font-size="12">Altura láser</text>

            <rect x="600" y="205" width="45" height="55" rx="5" fill="#475569"/>
            <circle id="s04" class="sensor" cx="622" cy="270" r="10"/>
            <text x="610" y="190" font-size="17" font-weight="bold">S04</text>
            <text x="594" y="178" font-size="12">Encoder</text>
        </g>

        <!-- Cilindro Y01 -->
        <g>
            <rect x="695" y="365" width="65" height="28" rx="5" fill="#334155"/>
            <rect id="piston1" x="750" y="373" width="10" height="12" fill="#94a3b8"/>
            <text x="690" y="415" font-size="17" font-weight="bold">Y01</text>
        </g>

        <!-- Cilindro Y02 -->
        <g>
            <rect x="695" y="155" width="65" height="28" rx="5" fill="#334155"/>
            <rect id="piston2" x="750" y="163" width="10" height="12" fill="#94a3b8"/>
            <text x="690" y="145" font-size="17" font-weight="bold">Y02</text>
        </g>

        <!-- PLC -->
        <rect x="35" y="35" width="220" height="65" rx="8" fill="#1e293b"/>
        <text x="55" y="62" fill="white" font-size="19" font-weight="bold">PLC S7-1200</text>
        <text x="55" y="83" fill="#86efac" font-size="13">CPU 1214C - SIMULACIÓN</text>

        <!-- Producto -->
        <g id="producto" transform="translate(65 275)">
            <rect x="0" y="0" width="52" height="35" rx="4"
                  fill="url(#caja)" stroke="#78350f" stroke-width="2"/>
            <path d="M0 10 L52 10 M15 0 L15 35"
                  stroke="#78350f" stroke-width="2"/>
            <text x="26" y="25" text-anchor="middle"
                  font-size="12" font-weight="bold" fill="#422006">P</text>
        </g>

        <!-- Indicador de dirección -->
        <text x="65" y="350" font-size="15" fill="#334155">Entrada</text>
        <text x="500" y="350" font-size="15" fill="#334155">Transporte M01</text>
    </svg>

    <div id="status">Sistema listo. Selecciona un producto.</div>
</div>

<script>
let x = 65;
let y = 275;
let destino = 275;
let timer = null;
let activo = false;
let tipoActual = "metal";
let etapa = 0;

function apagarSensores() {
    ["s01","s02","s03","s04"].forEach(id => {
        document.getElementById(id).classList.remove("active");
    });
}

function activar(id) {
    apagarSensores();
    document.getElementById(id).classList.add("active");
}

function reiniciar() {
    if (timer) clearInterval(timer);
    timer = null;
    activo = false;
    x = 65;
    y = 275;
    destino = 275;
    etapa = 0;

    document.getElementById("producto")
        .setAttribute("transform", "translate(65 275)");
    document.getElementById("piston1").setAttribute("width", "10");
    document.getElementById("piston2").setAttribute("width", "10");
    apagarSensores();

    document.getElementById("status").innerText =
        "Sistema listo. Selecciona un producto.";
}

function iniciar() {
    reiniciar();

    tipoActual = document.getElementById("tipo").value;
    activo = true;

    document.getElementById("status").innerText =
        "M01 encendido: transportando producto...";

    timer = setInterval(mover, 30);
}

function mover() {
    if (!activo) return;

    x += 3;

    if (x >= 145 && x < 205) {
        activar("s01");
        document.getElementById("status").innerText =
            "S01: producto detectado.";
    }

    if (x >= 305 && x < 365) {
        activar("s02");
        document.getElementById("status").innerText =
            tipoActual === "metal"
            ? "S02: material metálico detectado."
            : "S02: no se detecta metal.";
    }

    if (x >= 455 && x < 515) {
        activar("s03");
        document.getElementById("status").innerText =
            tipoActual === "alto"
            ? "S03: altura alta detectada."
            : "S03: altura baja detectada.";
    }

    if (x >= 600 && x < 660) {
        activar("s04");
        document.getElementById("status").innerText =
            "S04: registrando desplazamiento.";
    }

    if (x >= 700 && etapa === 0) {
        etapa = 1;

        if (tipoActual === "metal") {
            destino = 405;
            document.getElementById("piston1").setAttribute("width", "65");
            document.getElementById("status").innerText =
                "PLC: activa Y01. Desvío hacia salida A.";
        } else if (tipoActual === "alto") {
            destino = 95;
            document.getElementById("piston2").setAttribute("width", "65");
            document.getElementById("status").innerText =
                "PLC: activa Y02. Desvío hacia salida C.";
        } else {
            destino = 275;
            document.getElementById("status").innerText =
                "PLC: producto bajo. Continúa hacia salida B.";
        }
    }

    if (x > 700) {
        y += (destino - y) * 0.12;
    }

    document.getElementById("producto").setAttribute(
        "transform", `translate(${x} ${y})`
    );

    if (x >= 900) {
        clearInterval(timer);
        timer = null;
        activo = false;
        apagarSensores();

        document.getElementById("status").innerText =
            tipoActual === "metal"
            ? "Clasificación terminada: SALIDA A - METÁLICO."
            : tipoActual === "alto"
            ? "Clasificación terminada: SALIDA C - ALTURA ALTA."
            : "Clasificación terminada: SALIDA B - ALTURA BAJA.";
    }
}
</script>
</body>
</html>
""", height=650, scrolling=False)

st.caption(
    "Simulación educativa 2D. Los sensores, cilindros y PLC "
    "son representaciones virtuales; no controlan maquinaria real."
)

# ------------------------------------------------------------
# 5. SIMULADOR DE CLASIFICACIÓN
# ------------------------------------------------------------
st.divider()
st.header("4. Simulador de clasificación de productos")
st.write("Introduce las características de un producto para simular su destino.")

sim1, sim2 = st.columns(2)
with sim1:
    es_metalico = st.checkbox("El producto contiene material metálico", value=False)
with sim2:
    altura = st.selectbox("Altura del producto", ["Baja", "Alta"])

if st.button("🧪 Clasificar producto", type="primary"):
    if es_metalico:
        resultado = {
            "categoria": "Metálico",
            "salida": "A",
            "accion": "Activar el desvío Y01",
            "tag": "Y01",
        }
    elif altura == "Alta":
        resultado = {
            "categoria": "No metálico de altura alta",
            "salida": "C",
            "accion": "Activar el desvío Y02",
            "tag": "Y02",
        }
    else:
        resultado = {
            "categoria": "No metálico de altura baja",
            "salida": "B",
            "accion": "Continúa recto por la banda; no requiere desvío",
            "tag": "Sin desvío",
        }
    st.session_state.resultado_simulacion = resultado

if st.session_state.resultado_simulacion:
    r = st.session_state.resultado_simulacion
    st.success("Clasificación: {r['categoria']}")
    r1, r2, r3 = st.columns(3)
    r1.metric("Destino", f"Salida {r['salida']}")
    r2.metric("Accionamiento", r["tag"])
    r3.write("**Acción simulada**")
    r3.write(r["accion"])

# ------------------------------------------------------------
# TABLA GENERAL I/O Y REFERENCIAS
# ------------------------------------------------------------
st.divider()
st.header("5. Tabla general de arquitectura I/O")
tabla = pd.DataFrame([
    {
        "TAG": d["tag"],
        "Dispositivo": d["nombre"],
        "Tipo": d["tipo"],
        "Variable": d["variable"],
        "Dirección propuesta": d["direccion"],
        "Estado": "Pendiente de verificación",
    }
    for d in dispositivos
])
st.dataframe(tabla, use_container_width=True, hide_index=True)

st.header("Referencias técnicas y observaciones")
st.write(
    "Los fabricantes y modelos incluidos son candidatos preliminares. "
    "Las fichas oficiales, rangos eléctricos y compatibilidad deben completarse "
    "con hojas de datos verificadas."
)
st.caption(
    "Las direcciones mostradas son propuestas didácticas. Deben validarse en "
    "la configuración de hardware del PLC. Esta aplicación no controla equipos reales."
)  
