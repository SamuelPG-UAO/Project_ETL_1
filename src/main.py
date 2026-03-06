from extract import extract_data
from transform import transform_data
from load import load_data
import pandas as pd

def main():

    df = extract_data()

    tables = transform_data(df)

    # False = solo CSV
    # True = CSV + PostgreSQL
    load_data(tables, use_postgres=True)
    


def menu(df):

    while True:

        print("\n===== Menu de consultas =====")
        print("1. Ver primeras filas")
        print("2. Cantidad de personas por sexo")
        print("3. Promedio de edad")
        print("4. Personas afiliadas a salud")
        print("5. Nivel educativo")
        print("6. Salir")

        opcion = input("Seleccione una opción: ")

        if opcion == "1":
            print(df.head())

        elif opcion == "2":
            print(df["sexo"].value_counts())

        elif opcion == "3":
            print("Promedio de edad:", df["edad"].mean())

        elif opcion == "4":
            print(df["afiliado_seguridad_social_de_salud"].value_counts())

        elif opcion == "5":
            print(df["nivel_educativo_alcanzado"].value_counts())

        elif opcion == "6":
            print("Saliendo...")
            break

        else:
            print("Opción inválida")


if __name__ == "__main__":
    main()