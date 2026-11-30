import pdfplumber
import pandas as pd
import re
from collections import Counter
from pathlib import Path

PDF_PATH = r"..\doc\detalle_municipios_zonas_meteorologicas_AEMET_removed.pdf"


print(f"Directorio del PDF: {PDF_PATH}")
# ==========================================
# PATRONES
# ==========================================

CODIGO_ZONA = re.compile(r"\b\d{6}\b")
CODIGO_MUNICIPIO = re.compile(r"\b\d{5}\b")

# ==========================================
# VARIABLES
# ==========================================

registros = []
errores = []

zona_actual = None
nombre_zona_actual = None

# ==========================================
# FUNCIONES AUXILIARES
# ==========================================

def limpiar_texto(texto):

    texto = re.sub(r"\s+", " ", texto)

    return texto.strip()


# ==========================================
# EXTRACCION PDF
# ==========================================

with pdfplumber.open(PDF_PATH) as pdf:

    for pagina_num, pagina in enumerate(pdf.pages, start=1):
        print(f"Procesando página: {pagina_num}")
        texto = pagina.extract_text()

        if not texto:

            errores.append({
                "tipo": "pagina_vacia",
                "pagina": pagina_num,
                "detalle": ""
            })

            continue

        # eliminar ruido habitual

        texto = texto.replace("© Agencia Estatal de Meteorología", "")

        # localizar todos los códigos de 5 y 6 dígitos

        patron = re.finditer(r"\b\d{5,6}\b", texto)

        tokens = list(patron)

        for i, token in enumerate(tokens):

            codigo = token.group()

            inicio = token.end()

            if i < len(tokens) - 1:
                fin = tokens[i + 1].start()
            else:
                fin = len(texto)

            contenido = limpiar_texto(
                texto[inicio:fin]
            )

            # ==================================
            # ZONA METEOROLOGICA
            # ==================================

            if len(codigo) == 6:

                if len(contenido) == 0:

                    errores.append({
                        "tipo": "zona_sin_nombre",
                        "pagina": pagina_num,
                        "detalle": codigo
                    })

                    continue

                zona_actual = codigo
                nombre_zona_actual = contenido

            # ==================================
            # MUNICIPIO
            # ==================================

            elif len(codigo) == 5:

                if zona_actual is None:

                    errores.append({
                        "tipo": "municipio_sin_zona",
                        "pagina": pagina_num,
                        "detalle": codigo
                    })

                    continue

                if len(contenido) == 0:

                    errores.append({
                        "tipo": "municipio_sin_nombre",
                        "pagina": pagina_num,
                        "detalle": codigo
                    })

                    continue

                registros.append({
                    "id_municipio": codigo,
                    "municipio": contenido,
                    "id_zona_meteorologica": zona_actual,
                    "zona_meteorologica": nombre_zona_actual,
                    "pagina": pagina_num
                })

# ==========================================
# DATAFRAME
# ==========================================

df = pd.DataFrame(registros)

# ==========================================
# VALIDACIONES
# ==========================================

# --- código municipio válido

invalidos_municipio = df[
    ~df["id_municipio"].str.match(r"^\d{5}$")
]

for _, r in invalidos_municipio.iterrows():

    errores.append({
        "tipo": "codigo_municipio_invalido",
        "pagina": r["pagina"],
        "detalle": r["id_municipio"]
    })

# --- código zona válido

invalidos_zona = df[
    ~df["id_zona_meteorologica"].str.match(r"^\d{6}$")
]

for _, r in invalidos_zona.iterrows():

    errores.append({
        "tipo": "codigo_zona_invalido",
        "pagina": r["pagina"],
        "detalle": r["id_zona_meteorologica"]
    })

# --- municipio asignado a varias zonas

zonas_por_municipio = (
    df.groupby("id_municipio")
      ["id_zona_meteorologica"]
      .nunique()
)

conflictos = zonas_por_municipio[
    zonas_por_municipio > 1
]

for municipio in conflictos.index:

    detalles = df[
        df["id_municipio"] == municipio
    ]["id_zona_meteorologica"].unique()

    errores.append({
        "tipo": "municipio_multiple_zona",
        "pagina": "",
        "detalle": f"{municipio} -> {list(detalles)}"
    })

# --- registros exactos duplicados

duplicados = df[
    df.duplicated(
        subset=[
            "id_municipio",
            "id_zona_meteorologica"
        ],
        keep=False
    )
]

for _, r in duplicados.iterrows():

    errores.append({
        "tipo": "duplicado",
        "pagina": r["pagina"],
        "detalle": r["id_municipio"]
    })

# ==========================================
# RESUMEN
# ==========================================

errores_df = pd.DataFrame(errores)

total_registros = len(df)
total_municipios = df["id_municipio"].nunique()
total_zonas = df["id_zona_meteorologica"].nunique()

if len(errores_df) > 0:
    resumen_errores = Counter(
        errores_df["tipo"]
    )
else:
    resumen_errores = {}

print("\n===== RESUMEN =====\n")

print("Registros:", total_registros)
print("Municipios únicos:", total_municipios)
print("Zonas meteorológicas:", total_zonas)

print("\nErrores")

for tipo, cantidad in resumen_errores.items():
    print(f"{tipo}: {cantidad}")

# ==========================================
# EXPORTACION
# ==========================================

df.drop(columns=["pagina"]).to_csv(
    r"../data/external/municipios_zonas.csv",
    index=False,
    encoding="utf-8-sig"
)

errores_df.to_csv(
    r"../data/external/errores.csv",
    index=False,
    encoding="utf-8-sig"
)

# ==========================================
# COMPROBACIÓN DE CORDURA
# ==========================================

if total_municipios < 7500:

    print(
        "\nAVISO: Se han extraído menos municipios "
        "de los esperados. Revisar errores."
    )

print("\nProceso terminado.")