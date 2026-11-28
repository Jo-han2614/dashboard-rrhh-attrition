# Rotación de empleados: dashboard del EDA de IBM HR Analytics

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://dashboard-rrhh-attrition-ya28g4brynhdfsktmaoaau.streamlit.app/)

## Descripción del proyecto

Este proyecto convierte el análisis exploratorio de datos (EDA) que desarrollé en la Tarea 3 del curso en un dashboard interactivo, pensado para personas que no son especialistas en estadística. El dashboard no es un análisis nuevo toda vez que presenta los mismos datos y conclusiones del EDA de forma visual y fácil de explorar.

La base de datos utilizada es **IBM HR Analytics Employee Attrition & Performance**, el cual contiene información de 1,470 empleados de una empresa ficticia creada por científicos de datos de IBM, con variables como edad, salario mensual, cargo, departamento en el que labora la persona y si el empleado se retiró (Attrition).

Como economista, hice la elección de esta base de datos porque la rotación de personal tiene un componente económico importante: cada retiro implica costos de reemplazo, capacitación y pérdida de productividad entre otros.

## Dashboard publicado

Enlace directo: https://dashboard-rrhh-attrition-ya28g4brynhdfsktmaoaau.streamlit.app/

![Captura del dashboard](captura.png)

![Captura de gráficos y hallazgos](captura_2.png)

## Principales Hallazgos del EDA

- De 1,470 empleados, 237 (16.1%) se retiraron.
- Quienes se retiraron ganaban en promedio unos 4,787 USD al mes, frente a unos 6,833 USD de quienes continuaron en la empresa. La diferencia es estadísticamente significativa (prueba t de Welch).
- Los retiros se concentran en personas menores de 35 años, con salarios bajos y en cargos de menor nivel.
- El nivel del cargo (JobLevel) y el salario mensual están casi perfectamente relacionados (correlación de 0.95).
- Estas relaciones son asociaciones y no prueban causalidad.

## Instalación y ejecución local

1. Clona o descarga este repositorio.
2. Abre una terminal en la carpeta del proyecto.
3. Instala las librerías:

   ```
   pip install -r requirements.txt
   ```

4. Ejecuta la aplicación:

   ```
   streamlit run app.py
   ```

5. Abre en el navegador `http://localhost:8501`.

## Autor

- **Estudiante:** Johan Sored Acosta García
- **Curso:** Programación para el análisis de datos (203008069), Grupo 203008069_40
- **Universidad:** Universidad Nacional Abierta y a Distancia (UNAD)
- **Fecha:** 28 de noviembre de 2026
