import streamlit as st
import plotly.graph_objects as go
from maquina_cnc import leer_gcode, puntos_linea, puntos_arco

st.set_page_config(layout="wide")
st.title("Simulador CNC Web Pro")

if 'comandos' not in st.session_state:
    st.session_state.comandos = []
    st.session_state.index = 0
    st.session_state.trayectoria_dibujada = []

col_editor, col_viz = st.columns([1, 2])

with col_editor:
    st.subheader("Editor de Código G")
    archivo_subido = st.file_uploader("Cargar archivo .nc o .gcode", type=['nc', 'gcode'])
    
    with st.container(height=450):
        valor_defecto = archivo_subido.read().decode("utf-8") if archivo_subido else ""
        codigo_g = st.text_area("Editor", value=valor_defecto, height=430, label_visibility="collapsed")
    
    if st.button("Cargar Código", use_container_width=True):
        st.session_state.comandos = leer_gcode(codigo_g)
        st.session_state.index = 0
        st.session_state.trayectoria_dibujada = []

    sub_col1, sub_col2 = st.columns(2)
    if sub_col1.button("Step (Siguiente)", use_container_width=True):
        if st.session_state.index < len(st.session_state.comandos):
            cmd = st.session_state.comandos[st.session_state.index]
            pts = []
            if cmd[0] == "rapido": pts = puntos_linea(cmd[1], cmd[2], "rapido")
            elif cmd[0] == "linea": pts = puntos_linea(cmd[1], cmd[2], "corte")
            elif cmd[0] == "arco": pts = puntos_arco(cmd[1], cmd[2], cmd[3], cmd[4])
            
            pts.append({'x': None, 'y': None, 'z': None, 'tipo': 'corte'})
            st.session_state.trayectoria_dibujada.extend(pts)
            st.session_state.index += 1
            
    if sub_col2.button("Reset", use_container_width=True):
        st.session_state.trayectoria_dibujada = []
        st.session_state.index = 0

with col_viz:
    st.subheader("Visualización 3D")
    if st.session_state.trayectoria_dibujada:
        fig = go.Figure()
        cortes = [p for p in st.session_state.trayectoria_dibujada if p['tipo'] == 'corte']
        rapidos = [p for p in st.session_state.trayectoria_dibujada if p['tipo'] == 'rapido']
        
        if cortes:
            fig.add_trace(go.Scatter3d(x=[p['x'] for p in cortes], y=[p['y'] for p in cortes], z=[p['z'] for p in cortes],
                                       mode='lines', line=dict(color='blue', width=5), name='Corte'))
        if rapidos:
            fig.add_trace(go.Scatter3d(x=[p['x'] for p in rapidos], y=[p['y'] for p in rapidos], z=[p['z'] for p in rapidos],
                                       mode='lines', line=dict(color='orange', width=3, dash='dash'), name='Rápido'))

        fig.update_layout(margin=dict(l=0,r=0,t=0,b=0), scene=dict(bgcolor='#111'))
        st.plotly_chart(fig, use_container_width=True, key="grafico_cnc")
    else:
        st.info("Carga un código para visualizar la trayectoria.")