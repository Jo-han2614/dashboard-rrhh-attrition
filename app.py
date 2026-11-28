import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

st.set_page_config(page_title="Rotación de empleados", layout="wide")
st.title("Rotación de empleados: análisis del dataset IBM HR Analytics")

@st.cache_data
def cargar_datos():
    return pd.read_csv("WA_Fn-UseC_-HR-Employee-Attrition.csv")

df = cargar_datos()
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

# Sección 1: Exploración de datos
st.header("1. Exploración de datos")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Empleados", len(df_filtrado))
col2.metric("Salario mensual promedio", f"${df_filtrado['MonthlyIncome'].mean():,.0f}")
col3.metric("Desviación estándar del salario", f"${df_filtrado['MonthlyIncome'].std():,.0f}")
col4.metric("Porcentaje que se retiró", f"{(df_filtrado['Attrition'] == 'Yes').mean() * 100:.1f}%")

st.dataframe(df_filtrado)
# Sección 2: Visualizaciones
st.header("2. Visualizaciones")

colores = {"No": "#A8D5BA", "Yes": "salmon"}

tab1, tab2, tab3 = st.tabs(["Salario y retiro", "Edad, salario y cargo", "Empleados por departamento"])

with tab1:
    fig1, ax1 = plt.subplots(figsize=(8, 5))
    sns.boxplot(data=df_filtrado, x="Attrition", y="MonthlyIncome", hue="Attrition",
                palette=colores, medianprops={"color": "navy", "linewidth": 1}, legend=False, ax=ax1)
    ax1.set_title("¿Ganan menos quienes se retiran?")
    ax1.set_xlabel("¿El empleado se retiró? (No = sigue, Yes = se retiró)")
    ax1.set_ylabel("Salario mensual (USD)")
    st.pyplot(fig1)

with tab2:
    fig2, ax2 = plt.subplots(figsize=(10, 6))
    sns.scatterplot(data=df_filtrado, x="Age", y="MonthlyIncome", size="JobLevel", hue="Attrition",
                    palette=colores, sizes=(30, 300), alpha=0.6, ax=ax2)
    ax2.set_title("Edad y salario, según nivel del cargo y retiro")
    ax2.set_xlabel("Edad (años)")
    ax2.set_ylabel("Salario mensual (USD)")
    ax2.legend(loc="upper left", bbox_to_anchor=(1, 1))
    st.pyplot(fig2)

with tab3:
    fig3, ax3 = plt.subplots(figsize=(8, 5))
    sns.countplot(data=df_filtrado, x="Department", hue="Attrition", palette=colores, ax=ax3)
    ax3.set_title("Cantidad de empleados por departamento")
    ax3.set_xlabel("Departamento")
    ax3.set_ylabel("Cantidad de empleados")
    st.pyplot(fig3)

    # Sección 3: Validación estadística
st.header("3. Validación estadística")

se_retiraron = df[df["Attrition"] == "Yes"]["MonthlyIncome"]
se_quedaron = df[df["Attrition"] == "No"]["MonthlyIncome"]
t, p = stats.ttest_ind(se_retiraron, se_quedaron, equal_var=False)

c1, c2 = st.columns(2)
c1.metric("Salario promedio de quienes se retiraron", f"${se_retiraron.mean():,.0f}")
c2.metric("Salario promedio de quienes se quedaron", f"${se_quedaron.mean():,.0f}")

if p < 0.05:
    st.success("La diferencia de salario es real: es prácticamente imposible que se deba a la casualidad. "
               "En esta empresa, quienes se retiraron ganaban en promedio bastante menos que quienes se quedaron.")
else:
    st.info("La diferencia de salario entre ambos grupos es pequeña y podría deberse a la casualidad.")

st.caption("Esta comparación usa a los 1470 empleados, sin tener en cuenta los filtros. "
           "Que el salario y el retiro vayan juntos no prueba que el salario sea la causa del retiro.")

# Sección 4: Hallazgos (narrativa para audiencia no técnica)
st.header("4. Hallazgos: ¿qué nos dicen los datos?")

st.subheader("¿Qué analicé?")
st.write("De una base de datos revisé y analicé la información de 1,470 empleados de una empresa de ejemplo creada por IBM. "
         "Para cada una de las personas hay datos como su edad, su salario, su cargo, su departamento y, "
         "sobre todo, si la persona se retiró de la empresa o si sigue trabajando en ella.")

st.subheader("¿Qué encontré?")
st.write("De todos los 1,470 empleados, 237 dejaron de trabajar en la empresa. "
         "Quienes se retiraron ganaban en promedio más o menos 4,800 dólares al mes, mientras que quienes se quedaron "
         "ganaban unos 6,800. Además, los retiros eran principalmente de personas menores de 35 años, "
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

g1, g2 = st.columns(2)

with g1:
    promedio = df.groupby("Attrition")["MonthlyIncome"].mean()
    etiquetas = ["Sigue en la empresa", "Se retiró"]
    valores = [promedio["No"], promedio["Yes"]]

    fig4, ax4 = plt.subplots(figsize=(6, 5))
    barras = ax4.bar(etiquetas, valores, color=["#A8D5BA", "salmon"])
    ax4.bar_label(barras, labels=[f"{v:,.0f} USD" for v in valores])
    ax4.set_title("Quienes se retiran ganan menos en promedio")
    ax4.set_xlabel("Situación del empleado")
    ax4.set_ylabel("Salario mensual promedio (USD)")
    st.pyplot(fig4)

with g2:
    fig5, ax5 = plt.subplots(figsize=(6, 5))
    sns.scatterplot(data=df, x="Age", y="MonthlyIncome", hue="Attrition",
                    palette=colores, alpha=0.6, ax=ax5)
    ax5.set_title("Los retiros se concentran en edades jóvenes y salarios bajos")
    ax5.set_xlabel("Edad (años)")
    ax5.set_ylabel("Salario mensual (USD)")
    st.pyplot(fig5)