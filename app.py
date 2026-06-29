import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from maquina_cnc import leer_gcode

st.set_page_config(layout="wide", page_title="Simulador CNC Pro")
st.title("Simulador CNC Web Pro")

if 'trayectoria' not in st.session_state: st.session_state.trayectoria = None
if 'step' not in st.session_state: st.session_state.step = 0

col1, col2 = st.columns([1, 3])

with col1:
    st.subheader("Editor de Código G")
    archivo = st.file_uploader("Cargar archivo .nc o .gcode", type=['nc', 'gcode'])
    codigo = st.text_area("O pega tu G-code manualmente:", height=300)
    
    if st.button("Cargar Código"):
        contenido_final = archivo.getvalue().decode("utf-8") if archivo else codigo
        if contenido_final:
            st.session_state.trayectoria = leer_gcode(contenido_final)
            st.session_state.step = 0
            st.success("Código cargado")
            
    col_btn1, col_btn2 = st.columns(2)
    if col_btn1.button("Siguiente paso"):
        if st.session_state.trayectoria and st.session_state.step < len(st.session_state.trayectoria):
            st.session_state.step += 1
            
    if col_btn2.button("Reset"): st.session_state.step = 0
    
    if st.session_state.trayectoria and st.session_state.step > 0:
        actual = st.session_state.trayectoria[st.session_state.step - 1]
        
        # --- PANEL DE CONTROL ---
        st.write("---")
        st.subheader("🖥️ Estado del sistema")
        
        # Lógica de colores para los semáforos (LEDs)
        ref = actual.get('refrigerante', 'OFF')
        color_ref = "green" if ref == "ON" else "red"
        
        with st.container(border=True):
            # Usamos columnas para un layout compacto
            st.markdown(f"**Refrigerante:** <span style='color:{color_ref}'>●</span> {ref}", unsafe_allow_html=True)
            st.markdown(f"**Herramienta:** 🛠️ `{actual.get('herramienta', 'Ninguna')}`")
            st.markdown(f"**Modo:** ⚙️ `{actual.get('tipo', 'N/A').upper()}`")
            
            # Barra de progreso integrada
            progreso = st.session_state.step / len(st.session_state.trayectoria)
            st.progress(progreso, text=f"Progreso: {int(progreso * 100)}%")

        # Aviso elegante (toast)
        herra = actual.get('herramienta', 'Ninguna')
        if st.session_state.step > 1:
            previo = st.session_state.trayectoria[st.session_state.step - 2]
            if previo['herramienta'] != herra and herra != "Ninguna":
                st.toast(f"¡Cambio a {herra}!", icon="🛠️")

        st.write("### Posición actual:")
        df = pd.DataFrame({"Eje": ["X", "Y", "Z"], "Pos": [round(actual['x_fin'], 3), round(actual['y_fin'], 3), round(actual['z_fin'], 3)]})
        st.table(df)

with col2:
    st.subheader("Visualización 3D")
    if st.session_state.trayectoria:
        fig = go.Figure()
        for i in range(min(st.session_state.step, len(st.session_state.trayectoria))):
            seg = st.session_state.trayectoria[i]
            fig.add_trace(go.Scatter3d(
                x=seg['x'], y=seg['y'], z=seg['z'],
                mode='lines',
                line=dict(color='blue' if seg['tipo'] == 'corte' else 'yellow', width=5,
                          dash='solid' if seg['tipo'] == 'corte' else 'dash'),
                showlegend=False
            ))
        fig.update_layout(margin=dict(l=0, r=0, b=0, t=0), height=600,
                          scene=dict(xaxis=dict(range=[0, 80]), yaxis=dict(range=[0, 80]), zaxis=dict(range=[-20, 20]),
                          camera=dict(eye=dict(x=1.1, y=-1.1, z=0.8), up=dict(x=0, y=0, z=1)), aspectmode='manual'))
        st.plotly_chart(fig, use_container_width=True)