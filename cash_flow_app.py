import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# Configuración inicial
st.set_page_config(page_title="Flujo de Caja Proyectado", layout="wide")
st.title("📊 Dashboard de Flujo de Caja Proyectado")

# Subir archivo Excel
st.sidebar.header("Carga de datos")
file = st.sidebar.file_uploader("Sube un archivo Excel exportado de SAP", type=["xlsx"])

if file:
    # Leer hojas relevantes
    cuentas_cobrar = pd.read_excel(file, sheet_name="CuentasPorCobrar_RAW")
    cuentas_pagar = pd.read_excel(file, sheet_name="CuentasPorPagar_RAW")
    saldos_iniciales = pd.read_excel(file, sheet_name="SaldosIniciales")

    # Procesar datos
    ingresos = cuentas_cobrar[["Fecha vencimiento", "Importe ML"]].copy()
    ingresos.rename(columns={"Fecha vencimiento": "Fecha", "Importe ML": "Importe"}, inplace=True)
    ingresos["Tipo"] = "Ingreso"

    egresos = cuentas_pagar[["Fecha vencimiento", "Importe ML"]].copy()
    egresos.rename(columns={"Fecha vencimiento": "Fecha", "Importe ML": "Importe"}, inplace=True)
    egresos["Importe"] = egresos["Importe"] * -1
    egresos["Tipo"] = "Egreso"

    flujo = pd.concat([ingresos, egresos], ignore_index=True)
    flujo = flujo.dropna(subset=["Fecha"])
    flujo.sort_values("Fecha", inplace=True)

    saldo_inicial = saldos_iniciales["Saldo inicial"].sum()
    flujo_diario = flujo.groupby("Fecha")["Importe"].sum().reset_index()
    flujo_diario["Saldo acumulado"] = saldo_inicial + flujo_diario["Importe"].cumsum()

    # Gráfico diario
    st.subheader("📅 Flujo diario proyectado")
    fig, ax1 = plt.subplots(figsize=(12, 6))
    colors = ["green" if v >= 0 else "red" for v in flujo_diario["Importe"]]
    ax1.bar(flujo_diario["Fecha"], flujo_diario["Importe"], color=colors, label="Flujo neto diario")
    ax1.set_ylabel("Flujo neto diario")
    ax2 = ax1.twinx()
    ax2.plot(flujo_diario["Fecha"], flujo_diario["Saldo acumulado"], color="blue", linewidth=2, label="Saldo acumulado")
    ax2.set_ylabel("Saldo acumulado")
    fig.autofmt_xdate()
    st.pyplot(fig)

    # KPIs
    st.subheader("🔑 Indicadores clave")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Saldo inicial", f"{saldo_inicial:,.0f}")
    col2.metric("Ingresos esperados", f"{ingresos['Importe'].sum():,.0f}")
    col3.metric("Egresos comprometidos", f"{abs(egresos['Importe'].sum()):,.0f}")
    col4.metric("Saldo proyectado final", f"{flujo_diario['Saldo acumulado'].iloc[-1]:,.0f}")

    # Proyección mensual
    st.subheader("📊 Proyección mensual")
    flujo_diario["Mes"] = flujo_diario["Fecha"].dt.to_period("M")
    mensual = flujo_diario.groupby("Mes").agg({
        "Importe": "sum",
        "Saldo acumulado": "last"
    }).reset_index()

    st.dataframe(mensual)
    fig2, ax = plt.subplots(figsize=(10, 5))
    ax.bar(mensual["Mes"].astype(str), mensual["Importe"], color="skyblue")
    ax.set_title("Flujo mensual neto")
    st.pyplot(fig2)

else:
    st.info("Sube un archivo Excel para ver el dashboard de flujo de caja.")
