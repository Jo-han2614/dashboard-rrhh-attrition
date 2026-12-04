import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

st.set_page_config(page_title="Rotación de empleados", layout="wide")
st.title("Rotación de empleados: análisis del dataset IBM HR Analytics")

# Colores y etiquetas en lenguaje claro (se usan en todos los gráficos)
ETIQUETAS_RETIRO = {"No": "Sigue en la empresa", "Yes": "Se retiró"}
colores = {"Sigue en la empresa": "#A8D5BA", "Se retiró": "salmon"}
orden = ["Sigue en la empresa", "Se retiró"]


@st.cache_data
def cargar_datos():
    datos = pd.read_csv("WA_Fn-UseC_-HR-Employee-Attrition.csv")
    datos["Estado_Retiro"] = datos["Attrition"].map(ETIQUETAS_RETIRO)
    return datos


def mostrar_grafico(fig):
    # Muestra la figura en la página y la cierra para liberar memoria
    st.pyplot(fig)
    plt.close(fig)


try:
    df = cargar_datos()
except FileNotFoundError:
    st.error("No se encontró el archivo WA_Fn-UseC_-HR-Employee-Attrition.csv en la carpeta de la app.")
    st.stop()

# Sidebar: filtros
with st.sidebar:
    st.header("Filtros")
    departamentos = ["Todos"] + sorted(df["Department"].unique())
    depto = st.selectbox("Departamento:", departamentos)

    edad_min = int(df["Age"].min())
    edad_max = int(df["Age"].max())
    rango_edad = st.slider("Rango de edad:", edad_min, edad_max, (edad_min, edad_max))

# Aplicar los filtros
df_filtrado = df[(df["Age"] >= rango_edad[0]) & (df["Age"] <= rango_edad[1])]
if depto != "Todos":
    df_filtrado = df_filtrado[df_filtrado["Department"] == depto]

st.caption(f"Mostrando {len(df_filtrado):,} de {len(df):,} empleados con los filtros actuales.")

# Si los filtros no dejan ningún empleado, avisamos y detenemos la app
if df_filtrado.empty:
    st.warning("Ningún empleado cumple con estos filtros. Cambia el departamento o amplía el rango de edad.")
    st.stop()

# Sección 1: Exploración de datos
st.header("1. Exploración de datos")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Empleados", len(df_filtrado))
col2.metric("Salario mensual promedio", f"${df_filtrado['MonthlyIncome'].mean():,.0f}")
col3.metric("Desviación estándar del salario", f"${df_filtrado['MonthlyIncome'].std():,.0f}")
col4.metric("Porcentaje que se retiró", f"{(df_filtrado['Attrition'] == 'Yes').mean() * 100:.1f}%")

st.dataframe(df_filtrado, hide_index=True)

# Sección 2: Visualizaciones
st.header("2. Visualizaciones")

tab1, tab2, tab3 = st.tabs(["Salario y retiro", "Edad, salario y cargo", "Empleados por departamento"])

with tab1:
    fig1, ax1 = plt.subplots(figsize=(8, 5))
    sns.boxplot(data=df_filtrado, x="Estado_Retiro", y="MonthlyIncome", hue="Estado_Retiro",
                order=orden, palette=colores, medianprops={"color": "navy", "linewidth": 1},
                legend=False, ax=ax1)
    ax1.set_title("¿Ganan menos quienes se retiran?")
    ax1.set_xlabel("Situación del empleado")
    ax1.set_ylabel("Salario mensual (USD)")
    mostrar_grafico(fig1)

with tab2:
    fig2, ax2 = plt.subplots(figsize=(10, 6))
    sns.scatterplot(data=df_filtrado, x="Age", y="MonthlyIncome", size="JobLevel", hue="Estado_Retiro",
                    palette=colores, sizes=(30, 300), alpha=0.6, ax=ax2)
    ax2.set_title("Edad y salario, según nivel del cargo y retiro")
    ax2.set_xlabel("Edad (años)")
    ax2.set_ylabel("Salario mensual (USD)")
    ax2.legend(loc="upper left", bbox_to_anchor=(1, 1))
    fig2.tight_layout()
    mostrar_grafico(fig2)

with tab3:
    fig3, ax3 = plt.subplots(figsize=(8, 5))
    sns.countplot(data=df_filtrado, x="Department", hue="Estado_Retiro", hue_order=orden,
                  palette=colores, ax=ax3)
    ax3.set_title("Cantidad de empleados por departamento")
    ax3.set_xlabel("Departamento")
    ax3.set_ylabel("Cantidad de empleados")
    ax3.legend(title="Situación del empleado")
    mostrar_grafico(fig3)

# Sección 3: Validación estadística
st.header("3. Validación estadística")

se_retiraron = df[df["Attrition"] == "Yes"]["MonthlyIncome"]
se_quedaron = df[df["Attrition"] == "No"]["MonthlyIncome"]
t, p = stats.ttest_ind(se_retiraron, se_quedaron, equal_var=False)

c1, c2 = st.columns(2)
c1.metric("Salario promedio de quienes se retiraron", f"${se_retiraron.mean():,.0f}")
c2.metric("Salario promedio de quienes se quedaron", f"${se_quedaron.mean():,.0f}")

if p < 0.05:
    st.success("La diferencia de salario es significativa: es poco probable que se deba solo a la casualidad. "
               "En esta empresa, quienes se retiraron ganaban en promedio bastante menos que quienes se quedaron.")
else:
    st.info("La diferencia de salario entre ambos grupos es pequeña y podría deberse a la casualidad.")

st.caption("Esta comparación usa a los 1470 empleados, sin tener en cuenta los filtros. "
           "Que el salario y el retiro vayan juntos no prueba que el salario sea la causa del retiro.")

# Sección 4: Hallazgos (narrativa para audiencia no técnica)
st.header("4. Hallazgos: ¿qué nos dicen los datos?")
st.caption("Esta sección resume a toda la empresa (1470 empleados) y no cambia con los filtros.")

st.subheader("¿Qué analicé?")
st.write("De una base de datos revisé y analicé la información de 1,470 empleados de una empresa de ejemplo creada por IBM. "
         "Para cada una de las personas hay datos como su edad, su salario, su cargo, su departamento y, "
         "sobre todo, si la persona se retiró de la empresa o si sigue trabajando en ella.")

st.subheader("¿Qué encontré?")
st.write(f"De todos los {len(df):,} empleados, {len(se_retiraron)} dejaron de trabajar en la empresa. "
         f"Quienes se retiraron ganaban en promedio {se_retiraron.mean():,.0f} USD al mes, mientras que quienes se quedaron "
         f"ganaban {se_quedaron.mean():,.0f} USD. Además, los retiros eran principalmente de personas menores de 35 años, "
         "con salarios bajos y en los cargos de menor nivel.")

st.subheader("¿Qué significa?")
st.write("Esto significa que el retiro de personal está muy relacionado a la etapa de carrera, es decir, quienes hasta ahora están empezando, "
         "con cargos y salarios bajos, son los que más se van de la empresa. Pero es importante aclarar que esto muestra que ambas cosas "
         "aparecen juntas, no que el salario sea la causa del retiro. También pueden influir otros factores "
         "que lo que aparece en la base de datos no permite confirmar.")

st.subheader("¿Qué se recomendaría?")
st.write("1. Revisar los salarios y las oportunidades de crecimiento de los cargos de nivel inicial.\n"
         "2. Poner atención especial y enfocar los esfuerzos en la permanencia de los empleados menores de 35 años.\n"
         "3. Preguntar directamente a quienes se van por qué lo hacen, y analizar su nivel de satisfacción, "
         "algo que este análisis no cubrió.")

st.subheader("Un dato adicional: el cargo y el salario van de la mano")
st.write("En esta empresa, los cargos de mayor nivel en general tienen salarios más altos, y los de menor nivel, "
         "salarios más bajos. La relación es muy fuerte: conocer el nivel del cargo de una persona permite adivinar "
         "bastante bien cuánto gana. Esto ayuda a entender el retiro, porque los cargos de nivel inicial son los de "
         "menor salario y también donde más personas se retiran, así que revisar uno implica revisar el otro. "
         "Ojo: los datos muestran que ambas cosas van juntas, pero no dicen si esos salarios son competitivos frente a "
         "otras empresas ni si la diferencia entre niveles es la adecuada. Una buena siguiente acción es revisar si hay "
         "personas que ganan mucho más o mucho menos que sus compañeros del mismo nivel.")

g1, g2 = st.columns(2)

with g1:
    promedio = df.groupby("Estado_Retiro")["MonthlyIncome"].mean()
    valores = [promedio[e] for e in orden]

    fig4, ax4 = plt.subplots(figsize=(6, 5))
    barras = ax4.bar(orden, valores, color=[colores[e] for e in orden])
    ax4.bar_label(barras, labels=[f"{v:,.0f} USD" for v in valores])
    ax4.set_title("Quienes se retiran ganan menos en promedio")
    ax4.set_xlabel("Situación del empleado")
    ax4.set_ylabel("Salario mensual promedio (USD)")
    mostrar_grafico(fig4)

with g2:
    grupos_edad = pd.cut(df["Age"], bins=[17, 24, 29, 34, 39, 49, 60],
                         labels=["18-24", "25-29", "30-34", "35-39", "40-49", "50-60"])
    tasa_edad = (df["Attrition"] == "Yes").groupby(grupos_edad, observed=True).mean() * 100

    fig5, ax5 = plt.subplots(figsize=(6, 5))
    barras5 = ax5.bar(tasa_edad.index.astype(str), tasa_edad.values, color="salmon")
    ax5.bar_label(barras5, labels=[f"{v:.1f}%" for v in tasa_edad.values])
    ax5.set_title("Los retiros son más frecuentes entre los más jóvenes")
    ax5.set_xlabel("Grupo de edad (años)")
    ax5.set_ylabel("Porcentaje que se retiró (%)")
    mostrar_grafico(fig5)
