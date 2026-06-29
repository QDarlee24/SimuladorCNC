import numpy as np
import re

def calcular_arco(inicio, fin, radio, sentido, refrigerante, herramienta):
    x1, y1, z1 = inicio
    x2, y2, z2 = fin
    dx, dy = x2 - x1, y2 - y1
    d = np.sqrt(dx**2 + dy**2)
    if d > 2 * radio: radio = d / 2
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    h = np.sqrt(max(0, radio**2 - (d/2)**2))
    ux, uy = -dy / d, dx / d
    if sentido == "CCW": xc, yc = mx + h * ux, my + h * uy
    else: xc, yc = mx - h * ux, my - h * uy
    ang1 = np.arctan2(y1 - yc, x1 - xc)
    ang2 = np.arctan2(y2 - yc, x2 - xc)
    if sentido == "CCW":
        if ang2 < ang1: ang2 += 2 * np.pi
    else:
        if ang1 < ang2: ang1 += 2 * np.pi
        ang1, ang2 = ang2, ang1
    theta = np.linspace(ang1, ang2, 30)
    return {
        'tipo': 'corte',
        'x': xc + radio * np.cos(theta),
        'y': yc + radio * np.sin(theta),
        'z': np.linspace(z1, z2, 30),
        'x_fin': x2, 'y_fin': y2, 'z_fin': z2,
        'refrigerante': refrigerante,
        'herramienta': herramienta
    }

def leer_gcode(programa):
    trayectoria = []
    x_act, y_act, z_act = 0.0, 0.0, 0.0
    modo = "G00"
    refrigerante = "OFF"
    herramienta = "Ninguna"
    
    for linea in programa.splitlines():
        linea = linea.strip().upper()
        if not linea or linea.startswith('('): continue
        
        if "M08" in linea: refrigerante = "ON"
        elif "M09" in linea: refrigerante = "OFF"
        
        if "M06" in linea:
            match_t = re.search(r'T(\d+)', linea)
            if match_t: herramienta = f"T{match_t.group(1)}"
            
        if "G00" in linea: modo = "G00"
        elif "G01" in linea: modo = "G01"
        elif "G02" in linea: modo = "G02"
        elif "G03" in linea: modo = "G03"
        
        x = float(re.search(r'X([-+]?\d*\.?\d+)', linea).group(1)) if 'X' in linea else x_act
        y = float(re.search(r'Y([-+]?\d*\.?\d+)', linea).group(1)) if 'Y' in linea else y_act
        z = float(re.search(r'Z([-+]?\d*\.?\d+)', linea).group(1)) if 'Z' in linea else z_act
        r = float(re.search(r'R([-+]?\d*\.?\d+)', linea).group(1)) if 'R' in linea else None
        
        if modo in ["G02", "G03"] and r:
            trayectoria.append(calcular_arco((x_act, y_act, z_act), (x, y, z), r, "CCW" if modo=="G03" else "CW", refrigerante, herramienta))
        else:
            trayectoria.append({
                'tipo': "rapido" if modo == "G00" else "corte",
                'x': [x_act, x], 'y': [y_act, y], 'z': [z_act, z],
                'x_fin': x, 'y_fin': y, 'z_fin': z,
                'refrigerante': refrigerante,
                'herramienta': herramienta
            })
        x_act, y_act, z_act = x, y, z
    return trayectoria