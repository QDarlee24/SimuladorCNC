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
    # Cargador de archivos
    archivo = st.file_uploader("Cargar archivo .nc o .gcode", type=['nc', 'gcode'])
    # Editor de texto alargado
    codigo = st.text_area("O pega tu G-code manualmente:", height=400)
    
    # Lógica de carga
    if st.button("Cargar Código"):
        contenido_final = None
        if archivo is not None:
            contenido_final = archivo.getvalue().decode("utf-8")
        elif codigo:
            contenido_final = codigo
            
        if contenido_final:
            st.session_state.trayectoria = leer_gcode(contenido_final)
            st.session_state.step = 0
            st.success("Código cargado")
        else:
            st.error("Sube un archivo o pega el código primero.")
            
    if st.button("Siguiente paso"): 
        if st.session_state.trayectoria and st.session_state.step < len(st.session_state.trayectoria):
            st.session_state.step += 1
    if st.button("Reset"): st.session_state.step = 0
    
    if st.session_state.trayectoria and st.session_state.step > 0:
        actual = st.session_state.trayectoria[st.session_state.step - 1]
        df = pd.DataFrame({
            "Eje": ["X", "Y", "Z"],
            "Posición": [round(actual['x_fin'], 3), round(actual['y_fin'], 3), round(actual['z_fin'], 3)]
        })
        st.write("### Posición Actual:")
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
        
        fig.update_layout(
            margin=dict(l=0, r=0, b=0, t=0),
            height=600, 
            scene=dict(
                xaxis=dict(range=[0, 80]), 
                yaxis=dict(range=[0, 80]), 
                zaxis=dict(range=[-20, 20]),
                camera=dict(eye=dict(x=1.1, y=-1.1, z=0.8), up=dict(x=0, y=0, z=1)),
                aspectmode='manual' 
            )
        )
        st.plotly_chart(fig, use_container_width=True)