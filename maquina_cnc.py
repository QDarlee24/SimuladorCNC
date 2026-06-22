import numpy as np
from math import sqrt, atan2, pi
import re

def puntos_linea(inicio, fin, tipo, pasos=50):
    x = np.linspace(inicio[0], fin[0], pasos)
    y = np.linspace(inicio[1], fin[1], pasos)
    z = np.linspace(inicio[2], fin[2], pasos)
    return [{'x': p[0], 'y': p[1], 'z': p[2], 'tipo': tipo} for p in zip(x, y, z)]

def puntos_arco(inicio, fin, radio, sentido, pasos=100):
    x1, y1, z1 = inicio
    x2, y2, z2 = fin
    dx, dy = x2 - x1, y2 - y1
    d = sqrt(dx**2 + dy**2)
    
    # Ajuste de seguridad para evitar errores de redondeo
    if d > 2 * radio: radio = d / 2
    
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    h = sqrt(max(0, radio**2 - (d/2)**2))
    ux, uy = -dy / d, dx / d
    
    if sentido == "CCW":
        xc, yc = mx + h * ux, my + h * uy
    else:
        xc, yc = mx - h * ux, my - h * uy
        
    ang1 = atan2(y1 - yc, x1 - xc)
    ang2 = atan2(y2 - yc, x2 - xc)
    
    if sentido == "CCW":
        if ang2 < ang1: ang2 += 2*pi
    else:
        if ang1 < ang2: ang1 += 2*pi
        ang1, ang2 = ang2, ang1
        
    theta = np.linspace(ang1, ang2, pasos)
    x = xc + radio*np.cos(theta)
    y = yc + radio*np.sin(theta)
    z = np.linspace(z1, z2, pasos)
    return [{'x': p[0], 'y': p[1], 'z': p[2], 'tipo': 'corte'} for p in zip(x, y, z)]

def leer_gcode(programa):
    trayectoria = []
    x_actual, y_actual, z_actual = 0.0, 0.0, 0.0
    modo = None
    ignorados = ['G21', 'G40', 'G17', 'G49', 'G80', 'G90', 'M06', 'M08', 'M03', 'G54', 'T01', 'H01', 'S2000', 'G43']
    
    for linea in programa.splitlines():
        linea = linea.strip().upper()
        if not linea or linea.startswith('(') or any(x in linea for x in ignorados): continue
        
        # Prioridad de comandos
        if "G03" in linea: modo = "G03"
        elif "G02" in linea: modo = "G02"
        elif "G01" in linea: modo = "G01"
        elif "G00" in linea: modo = "G00"
        
        x, y, z, r = None, None, None, None
        m = re.search(r'X([-+]?\d*\.?\d+)', linea)
        if m: x = float(m.group(1))
        m = re.search(r'Y([-+]?\d*\.?\d+)', linea)
        if m: y = float(m.group(1))
        m = re.search(r'Z([-+]?\d*\.?\d+)', linea)
        if m: z = float(m.group(1))
        m = re.search(r'R([-+]?\d*\.?\d+)', linea)
        if m: r = float(m.group(1))
        
        x = x if x is not None else x_actual
        y = y if y is not None else y_actual
        z = z if z is not None else z_actual
        
        if modo == "G00":
            trayectoria.append(("rapido", (x_actual, y_actual, z_actual), (x, y, z)))
        elif modo == "G01":
            trayectoria.append(("linea", (x_actual, y_actual, z_actual), (x, y, z)))
        elif modo == "G02" and r is not None:
            trayectoria.append(("arco", (x_actual, y_actual, z_actual), (x, y, z), r, "CW"))
        elif modo == "G03" and r is not None:
            trayectoria.append(("arco", (x_actual, y_actual, z_actual), (x, y, z), r, "CCW"))
            
        x_actual, y_actual, z_actual = x, y, z
    return trayectoria