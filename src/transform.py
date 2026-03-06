import pandas as pd


def cleaning(df):

    # Normalizar nombres de columnas
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
        .str.normalize("NFKD")
        .str.encode("ascii", errors="ignore")
        .str.decode("utf-8")
    )

    expected_columns = {
        "directorio",
        "secuencia_encuesta",
        "secuencia_p",
        "orden",
        "nivel_parentesco_jefe_hogar",
        "sexo",
        "edad",
        "factor_de_expansion",
        "afiliado_seguridad_social_de_salud",
        "problema_de_salud_ultimos_30d",
        "que_hizo_problema_salud",
        "personas_permanece_entre_semana",
        "consume_desayuno",
        "paga_por_alimentacion",
        "alfabetizado",
        "actualmente_estudia",
        "nivel_educativo_alcanzado",
        "nivel_educativo_aprobado",
        "nivel_educativo_matriculado",
        "nivel_educativo_en_curso",
        "recibe_plantel_edu_alimentos",
        "actividad_de_mayor_tiempo_sp",
        "actividad_pagada_sp",
        "trabajo_externo_por_ingresos_sp",
        "trabajo_sin_pago_sp",
        "disponibilidad_posible_trabajo_sp",
        "actividad_dedicada_del_negocio",
        "cuantas_semanas_busco_trabajo",
        "cotiza_fondo_de_pensiones",
        "pensiones_modalidad_presencial",
        "pensiones_modalidad_virtual",
        "pensiones_modalidad_mixta",
        "comunicacion_maestros_sp",
        "celular_inteligente"
    }

    actual_columns = set(df.columns)

    missing = expected_columns - actual_columns

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    # Limpieza de texto
    df["actividad_dedicada_del_negocio"] = (
        df["actividad_dedicada_del_negocio"]
        .astype(str)
        .str.strip()
    )

    # Validaciones
    df.loc[(df["edad"] < 0) | (df["edad"] > 110), "edad"] = pd.NA
    df.loc[df["cuantas_semanas_busco_trabajo"] < 0,
           "cuantas_semanas_busco_trabajo"] = pd.NA

    return df


# -----------------------------
# DIMENSION DEMOGRAFIA
# -----------------------------
def transform_demografia(df):

    dim_demografia = (
        df[[
            "sexo",
            "edad",
            "rango_edad",
            "nivel_parentesco_jefe_hogar"
        ]]
        .drop_duplicates()
        .reset_index(drop=True)
    )

    dim_demografia["demografia_sk"] = dim_demografia.index + 1

    return dim_demografia


# -----------------------------
# DIMENSION EDUCACION
# -----------------------------
def transform_educacion(df):

    dim_educacion = (
        df[[
            "alfabetizado",
            "actualmente_estudia",
            "nivel_educativo_alcanzado",
            "nivel_educativo_aprobado",
            "nivel_educativo_matriculado",
            "nivel_educativo_en_curso",
            "recibe_plantel_edu_alimentos",
            "pensiones_modalidad_presencial",
            "pensiones_modalidad_virtual",
            "pensiones_modalidad_mixta",
            "comunicacion_maestros_sp"
        ]]
        .drop_duplicates()
        .reset_index(drop=True)
    )

    dim_educacion["educacion_sk"] = dim_educacion.index + 1

    return dim_educacion


# -----------------------------
# DIMENSION TECNOLOGIA
# -----------------------------
def transform_tecnologia(df):

    dim_tecnologia = (
        df[["celular_inteligente"]]
        .drop_duplicates()
        .reset_index(drop=True)
    )

    dim_tecnologia["tecnologia_sk"] = dim_tecnologia.index + 1

    return dim_tecnologia


# -----------------------------
# DIMENSION SALUD
# -----------------------------
def transform_salud(df):

    dim_salud = (
        df[[
            "afiliado_seguridad_social_de_salud",
            "problema_de_salud_ultimos_30d",
            "que_hizo_problema_salud"
        ]]
        .drop_duplicates()
        .reset_index(drop=True)
    )

    dim_salud["salud_sk"] = dim_salud.index + 1

    return dim_salud


# -----------------------------
# DIMENSION TRABAJO
# -----------------------------
def transform_trabajo(df):

    dim_trabajo = (
        df[[
            "actividad_de_mayor_tiempo_sp",
            "actividad_pagada_sp",
            "trabajo_externo_por_ingresos_sp",
            "trabajo_sin_pago_sp",
            "disponibilidad_posible_trabajo_sp",
            "cotiza_fondo_de_pensiones",
            "actividad_dedicada_del_negocio"
        ]]
        .drop_duplicates()
        .reset_index(drop=True)
    )

    dim_trabajo["trabajo_sk"] = dim_trabajo.index + 1

    return dim_trabajo


# -----------------------------
# FACT TABLE
# -----------------------------
def fact_persona(
        df,
        dim_demografia,
        dim_educacion,
        dim_tecnologia,
        dim_salud,
        dim_trabajo):

    df = df.merge(
        dim_demografia,
        on=["sexo", "edad", "rango_edad", "nivel_parentesco_jefe_hogar"],
        how="left"
    )

    df = df.merge(
        dim_educacion,
        on=[
            "alfabetizado",
            "actualmente_estudia",
            "nivel_educativo_alcanzado",
            "nivel_educativo_aprobado",
            "nivel_educativo_matriculado",
            "nivel_educativo_en_curso",
            "recibe_plantel_edu_alimentos",
            "pensiones_modalidad_presencial",
            "pensiones_modalidad_virtual",
            "pensiones_modalidad_mixta",
            "comunicacion_maestros_sp"
        ],
        how="left"
    )

    df = df.merge(
        dim_tecnologia,
        on=["celular_inteligente"],
        how="left"
    )

    df = df.merge(
        dim_salud,
        on=[
            "afiliado_seguridad_social_de_salud",
            "problema_de_salud_ultimos_30d",
            "que_hizo_problema_salud"
        ],
        how="left"
    )

    df = df.merge(
        dim_trabajo,
        on=[
            "actividad_de_mayor_tiempo_sp",
            "actividad_pagada_sp",
            "trabajo_externo_por_ingresos_sp",
            "trabajo_sin_pago_sp",
            "disponibilidad_posible_trabajo_sp",
            "cotiza_fondo_de_pensiones",
            "actividad_dedicada_del_negocio"
        ],
        how="left"
    )

    fact_persona = df[[
        "demografia_sk",
        "educacion_sk",
        "tecnologia_sk",
        "salud_sk",
        "trabajo_sk",
        "factor_de_expansion"
    ]].copy()

    fact_persona["persona_fact_id"] = fact_persona.index + 1

    return fact_persona


# -----------------------------
# ORQUESTADOR
# -----------------------------
def transform_data(df):

    #La funcion para limpiar los datos
    df = cleaning(df)

    #La funciona para "traducir" los numeros de las respuesta a su significado usando los diccionarios
    df = translate_columns(df)

    print(df.columns)

    def rango_edad(x):

        if pd.isna(x):
            return pd.NA
        elif x <= 18:
            return "0-18"
        elif x <= 30:
            return "19-30"
        elif x <= 60:
            return "31-60"
        else:
            return "61+"

    df["rango_edad"] = df["edad"].apply(rango_edad)

    df["tiene_trabajo"] = df["actividad_pagada_sp"].apply(
        lambda x: 1 if x == 1 else 0
    )

    dim_demografia = transform_demografia(df)
    dim_educacion = transform_educacion(df)
    dim_tecnologia = transform_tecnologia(df)
    dim_salud = transform_salud(df)
    dim_trabajo = transform_trabajo(df)

    fact_table = fact_persona(
        df,
        dim_demografia,
        dim_educacion,
        dim_tecnologia,
        dim_salud,
        dim_trabajo
    )

    return {
        "dim_demografia": dim_demografia,
        "dim_educacion": dim_educacion,
        "dim_tecnologia": dim_tecnologia,
        "dim_salud": dim_salud,
        "dim_trabajo": dim_trabajo,
        "fact_persona": fact_table
    }

from dictionaries import Column_translations

def translate_columns(df):

    for column, mapping in Column_translations.items():
        if column in df.columns:
            df[column] = df[column].map(mapping)
    return df
