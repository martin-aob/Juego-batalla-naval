"""
==============================================================================================================================
------------------------------------juego... final de materia------------------------------------
1. batalla nabal: con matriz (din 10x10), posición random para barcos (horizontal),
            4 barcos de 1 posición, 3 barcos de 2 posición y 2 barcos de 3 posiciones,
            con interfas grafica usando TKinter,
            termina cuando ya estan todos los barcos undidos, se piderde de la misma manera (juego de a dos)... 
            agreagdo por mi: Dar opciones como por ej: poner botones con opciones de como se va a ganar si se unde un barco, dos, todos, etc.
==============================================================================================================================
"""
# batalla_naval_final.py
# Proyecto final - Batalla Naval (archivo único, modular por secciones)
# Autor: Martín (ordenado y preparado para cambios rápidos en examen)

# ===============================================================
# ------------------ INTERFAZ GRÁFICA (TKINTER) -----------------
# ===============================================================

import tkinter as tk
from tkinter import messagebox
import time
import pygame
import os



# ---------------------- ESTILO, CONFIG, ETC ----------------------
BG = "#0a0f1a"
TEXTO = "white"
BOTON = "#1f2c3d"
AGUA = "#3d8be3"
IMPACTO = "#e33d3d"
FALLO = "#49627a"
TAM = 10

root = tk.Tk()
root.resizable(False, False)
root.title("Condición de Victoria")
root.configure(bg=BG)
root.iconbitmap(r"C:\Users\User\Desktop\batalla naval final programación\iconos\naval.ico")

LBL_FONT = ("Century Gothic", 11, "bold")

# Reglas/consigna: barcos horizontales (4x1, 3x2, 2x3)
TAMANOS_PREDETERMINADOS = [1,1,1,1,1, 2,2,2, 3,3]
ULTIMA_CONFIG = {"condicion": "todos", "tamanos": list(TAMANOS_PREDETERMINADOS)}

# ===============================================================
# -------------------------- MÚSICA -----------------------------
# ===============================================================
# Ruta de la música: cambiála por la tuya si hace falta
MUSICA_PATH = r"C:\Users\User\Desktop\batalla naval final programación\musica de fondo\invincible-armada-musique-pour-film-304169.mp3"

# Inicializar pygame mixer sin romper si no está disponible
MUSICA_ACTIVA = False
try:
    pygame.mixer.init()
    if os.path.isfile(MUSICA_PATH):
        try:
            pygame.mixer.music.load(MUSICA_PATH)
            pygame.mixer.music.set_volume(0.5)
            pygame.mixer.music.play(-1)
            MUSICA_ACTIVA = True
        except Exception as e:
            print("No se pudo reproducir la música:", e)
            MUSICA_ACTIVA = False
    else:
        print("Ruta de música no encontrada:", MUSICA_PATH)
        MUSICA_ACTIVA = False
except Exception as e:
    print("pygame mixer no pudo inicializar:", e)
    MUSICA_ACTIVA = False

def toggle_musica(button=None):
    """Alterna ON/OFF la música y actualiza texto del botón si se pasa."""
    global MUSICA_ACTIVA
    if not pygame.mixer.get_init():
        # si no está inicializado, no hacemos nada
        MUSICA_ACTIVA = False
        if button:
            button.config(text="🔇 Música OFF")
        return

    try:
        if MUSICA_ACTIVA:
            pygame.mixer.music.pause()
            MUSICA_ACTIVA = False
            if button:
                button.config(text="🔇 Música OFF")
        else:
            # intentar reanudar; si no se cargó, intentar cargar
            try:
                pygame.mixer.music.unpause()
            except Exception:
                try:
                    pygame.mixer.music.load(MUSICA_PATH)
                    pygame.mixer.music.play(-1)
                except Exception as e:
                    print("Error al (re)iniciar la música:", e)
                    MUSICA_ACTIVA = False
                    if button:
                        button.config(text="🔇 Música OFF")
                    return
            MUSICA_ACTIVA = True
            if button:
                button.config(text="🔊 Música ON")
    except Exception as e:
        print("Error controlando la música:", e)
        MUSICA_ACTIVA = False
        if button:
            button.config(text="🔇 Música OFF")

# ===============================================================
# ------------------------- FUNCIONES ---------------------------
# ===============================================================

def menu_condiciones(callback):
    """Ventana para elegir condición de victoria (guarda la config)."""


    tk.Label(root, text="Selecciona condición de victoria:",
            bg=BG, fg=TEXTO, font=("Century Gothic", 13, "bold")).pack(pady=8)

    opciones = [
        ("Hundir 1 barco", "1barco"),
        ("Hundir 2 barcos", "2barcos"),
        ("Hundir todos los barcos", "todos"),
        ("75% de aciertos", "porcentaje"),
        ("Tiempo límite (120s)", "tiempo"),
        ("Fallos máximos (10)", "fallos"),
        ("Mayor barcos hundidos en 30 turnos", "ventaja"),
    ]

    def seleccionar(cond):
        ULTIMA_CONFIG["condicion"] = cond
        root.destroy()
        callback(cond)

    for texto, val in opciones:
        tk.Button(root, text=texto, bg=BOTON, fg=TEXTO, width=30,
                command=lambda v=val: seleccionar(v)).pack(pady=4)

    tk.Button(root, text="Salir", bg=BOTON, fg=TEXTO, width=30,
                command=root.destroy).pack(pady=8)
    root.mainloop()

# ===============================================================
# -------------------------- CLASES -----------------------------
# ===============================================================

class ColocadorBarcos:
    """Ventana para colocar barcos horizontalmente.
    Devuelve tablero (matriz) y lista_barcos (lista de listas de coords).
    """
    def __init__(self, root, callback_fin, tamanos, jugador, volver_menu_cb=None):
        self.root = root
        self.callback_fin = callback_fin
        self.tamanos = list(tamanos)
        self.jugador = jugador
        self.volver_menu_cb = volver_menu_cb

        self.tablero = [[0]*TAM for _ in range(TAM)]
        self.lista_barcos = []
        self.index = 0

        self.root.configure(bg=BG)
        self.root.title(f"Colocación Jugador {jugador}")

        tk.Label(root, text=f"Jugador {jugador}: coloca tus barcos (solo HORIZONTAL)",
                bg=BG, fg=TEXTO, font=("Century Gothic", 14, "bold")).pack(pady=6)

        if volver_menu_cb:
            tk.Button(root, text="Volver al menú", bg=BOTON, fg=TEXTO,
                    command=self._volver_menu).pack(pady=4)

        self.frame = tk.Frame(root, bg=BG)
        self.frame.pack(pady=6)

        self.botones = []
        for f in range(TAM):
            fila = []
            for c in range(TAM):
                b = tk.Button(self.frame, width=3, height=1, bg=AGUA,
                            command=lambda x=f, y=c: self._colocar(x, y))
                b.grid(row=f, column=c, padx=2, pady=2)
                fila.append(b)
            self.botones.append(fila)

        self.lbl = tk.Label(root, text=f"Barco actual: {self.tamanos[self.index]} casillas",
                            bg=BG, fg=TEXTO, font=LBL_FONT)
        self.lbl.pack(pady=4)

    def _volver_menu(self):
        self.root.destroy()
        if self.volver_menu_cb:
            self.volver_menu_cb()

    def _colocar(self, f, c):
        tam = self.tamanos[self.index]
        if c + tam > TAM:
            messagebox.showwarning("Fuera de rango", "Ese barco no entra en esa posición.")
            return

        for i in range(tam):
            if self.tablero[f][c+i] == 1:
                messagebox.showwarning("Solapamiento", "Ya hay un barco ahí.")
                return

        coords = []
        for i in range(tam):
            self.tablero[f][c+i] = 1
            coords.append((f, c+i))
            self.botones[f][c+i].config(bg=IMPACTO)

        self.lista_barcos.append(coords)
        self.index += 1

        if self.index >= len(self.tamanos):
            # cerrar la ventana de colocación para evitar trampas
            self.root.destroy()
            self.callback_fin(self.tablero, self.lista_barcos)
        else:
            self.lbl.config(text=f"Barco actual: {self.tamanos[self.index]} casillas")


class Juego:
    """Clase principal del juego: dos tableros visibles (uno por jugador para disparar)."""
    def __init__(self, root, t1, b1, t2, b2, cond, volver_menu_cb, volver_jugar_cb):
        self.root = root
        self.t1 = t1  # tablero jugador1 (con sus barcos marcados con 1)
        self.barcos1 = [list(x) for x in b1]
        self.t2 = t2  # tablero jugador2
        self.barcos2 = [list(x) for x in b2]
        self.cond = cond
        self.volver_menu_cb = volver_menu_cb
        self.volver_jugar_cb = volver_jugar_cb

        # estadísticas
        self.aciertos_j1 = 0
        self.aciertos_j2 = 0
        self.fallos_j1 = 0
        self.fallos_j2 = 0
        self.barcos_hundidos_j1 = 0
        self.barcos_hundidos_j2 = 0
        self.turnos_totales = 0
        self.turno = 1
        self.start_time = time.time()
        self.puntos_j1 = 0
        self.puntos_j2 = 0


        root.title("Batalla Naval - Juego")
        root.configure(bg=BG)

        top = tk.Frame(root, bg=BG)
        top.pack(pady=4)
        tk.Button(top, text="Volver al menú", bg=BOTON, fg=TEXTO,
                command=self._volver_menu).pack(side="left", padx=6)
        tk.Button(top, text="Volver a jugar (misma configuración)",
                bg=BOTON, fg=TEXTO,
                command=self._volver_a_jugar).pack(side="left", padx=6)
        tk.Button(top, text="Reglas rápidas", bg=BOTON, fg=TEXTO,
                command=self._mostrar_reglas).pack(side="left", padx=6)

        # Botón único para música (toggle)
        self.btn_musica = tk.Button(top, text="🔊 Música ON" if MUSICA_ACTIVA else "🔇 Música OFF",
                                    bg=BOTON, fg=TEXTO,
                                    command=lambda: self._toggle_musica())
        self.btn_musica.pack(side="left", padx=6)

        self.status = tk.Label(root, text="", bg=BG, fg=TEXTO, font=LBL_FONT)
        self.status.pack(pady=6)

        self.panel = tk.Frame(root, bg=BG)
        self.panel.pack(pady=6)

        # crear tableros y UI
        self._crear_tableros_disparo()
        self._actualizar_bloqueo_tableros()
        self._actualizar_status()

    # Música (método que actualiza el botón también)
    def _toggle_musica(self):
        toggle_musica(button=self.btn_musica)

    # navegación
    def _volver_menu(self):
        self.root.destroy()
        if self.volver_menu_cb:
            self.volver_menu_cb()

    def _volver_a_jugar(self):
        self.root.destroy()
        if self.volver_jugar_cb:
            cond = ULTIMA_CONFIG.get("condicion", "todos")
            tamanos = list(ULTIMA_CONFIG.get("tamanos", TAMANOS_PREDETERMINADOS))
            self.volver_jugar_cb(cond, tamanos)

    def _mostrar_reglas(self):
        reglas = (
            "- Ambos jugadores colocan sus barcos solo horizontal.\n"
            "- Para hundir un barco debes acertar TODAS sus casillas.\n"
            "- Condición de victoria seleccionada al inicio.\n"
            "- Las ventanas de colocación se cierran para evitar trampas."
        )
        messagebox.showinfo("Reglas rápidas", reglas)

    # UI: crear tableros de disparo (dos paneles visibles)
    def _crear_tableros_disparo(self):
        self.tableros_frame = tk.Frame(self.panel, bg=BG)
        self.tableros_frame.pack()

        # J1 dispara a J2
        frame1 = tk.Frame(self.tableros_frame, bg=BG)
        frame1.grid(row=0, column=0, padx=20)
        tk.Label(frame1, text="Jugador 1 → Tablero enemigo", bg=BG, fg=TEXTO, font=LBL_FONT).grid(row=0, column=0, columnspan=TAM)

        self.tablero_j1 = []
        for f in range(TAM):
            fila=[]
            for c in range(TAM):
                b = tk.Button(frame1, width=3, height=1, bg=AGUA,
                            command=lambda x=f, y=c: self.disparar(1, x, y))
                b.grid(row=f+1, column=c, padx=2, pady=2)
                fila.append(b)
            self.tablero_j1.append(fila)

        # J2 dispara a J1
        frame2 = tk.Frame(self.tableros_frame, bg=BG)
        frame2.grid(row=0, column=1, padx=20)
        tk.Label(frame2, text="Jugador 2 → Tablero enemigo", bg=BG, fg=TEXTO, font=LBL_FONT).grid(row=0, column=0, columnspan=TAM)

        self.tablero_j2 = []
        for f in range(TAM):
            fila=[]
            for c in range(TAM):
                b = tk.Button(frame2, width=3, height=1, bg=AGUA,
                            command=lambda x=f, y=c: self.disparar(2, x, y))
                b.grid(row=f+1, column=c, padx=2, pady=2)
                fila.append(b)
            self.tablero_j2.append(fila)

        # pie (tiempo/condición)
        self.pie = tk.Label(self.panel, text="", bg=BG, fg=TEXTO)
        self.pie.pack(pady=6)

    def _actualizar_status(self):
        texto = (f"Turno: Jugador {self.turno} | "
                f"Aciertos J1: {self.aciertos_j1} | Aciertos J2: {self.aciertos_j2} | "
                f"B Hundidos J1: {self.barcos_hundidos_j1} | B Hundidos J2: {self.barcos_hundidos_j2}")
        self.status.config(text=texto)
        elapsed = int(time.time() - self.start_time)
        self.pie.config(text=f"Tiempo: {elapsed}s — Condición: {self.cond}")

    def _actualizar_bloqueo_tableros(self):
        # Activa los botones del tablero del jugador cuyo turno es y desactiva los del otro
        if not hasattr(self, "tablero_j1") or not hasattr(self, "tablero_j2"):
            return

        activo = self.tablero_j1 if self.turno == 1 else self.tablero_j2
        inactivo = self.tablero_j2 if self.turno == 1 else self.tablero_j1

        for fila in activo:
            for b in fila:
                b.config(state="normal")

        for fila in inactivo:
            for b in fila:
                b.config(state="disabled")

    def disparar(self, jugador, f, c):
        # jugador dispara al tablero enemigo
        if jugador == 1:
            enemigo_tab = self.t2
            enemigo_barcos = self.barcos2
            botonera = self.tablero_j1
        else:
            enemigo_tab = self.t1
            enemigo_barcos = self.barcos1
            botonera = self.tablero_j2

        v = enemigo_tab[f][c]
        if v in (2,3):
            messagebox.showinfo("Aviso", "Ya disparaste a esa casilla.")
            return

        if v == 1:
            enemigo_tab[f][c] = 2
            botonera[f][c].config(bg=IMPACTO)
            if jugador == 1:
                self.aciertos_j1 += 1
            else:
                self.aciertos_j2 += 1

            # verificamos si algún barco quedó totalmente hundido
            self._verificar_hundimiento(enemigo_barcos, jugador)
        else:
            enemigo_tab[f][c] = 3
            botonera[f][c].config(bg=FALLO)
            if jugador == 1:
                self.fallos_j1 += 1
            else:
                self.fallos_j2 += 1

        self.turnos_totales += 1
        self._actualizar_status()

        if self.comprobar_victoria():
            return

        # cambiar turno
        self.turno = 2 if jugador == 1 else 1
        self._actualizar_bloqueo_tableros()
        self._actualizar_status()

    def _verificar_hundimiento(self, lista_barcos, jugador):
        for barco in lista_barcos[:]:
            hundido = True
            for (f, c) in barco:
                # Determinar qué tablero mirar según quién dispara
                val = self.t2[f][c] if jugador == 1 else self.t1[f][c]
                if val != 2:   # 2 = impacto
                    hundido = False
                    break

            if hundido:
                lista_barcos.remove(barco)

                tam = len(barco)
                puntos = 10 * tam  # 1 casilla=10, 2 casillas=20, 3 casillas=30

                if jugador == 1:
                    self.barcos_hundidos_j1 += 1
                    self.puntos_j1 += puntos
                else:
                    self.barcos_hundidos_j2 += 1
                    self.puntos_j2 += puntos

                messagebox.showinfo(
                    "Hundido",
                    f"¡Hundiste un barco de {tam} casillas!\nGanaste {puntos} puntos."
                )
                break


    def comprobar_victoria(self):

        # Hundir 1 barco
        if self.cond == "1barco":
            if self.barcos_hundidos_j1 >= 1:
                self._fin(1); 
                return True
            if self.barcos_hundidos_j2 >= 1:
                self._fin(2); 
                return True

        # Hundir 2 barcos
        if self.cond == "2barcos":
            if self.barcos_hundidos_j1 >= 2:
                self._fin(1); 
                return True
            if self.barcos_hundidos_j2 >= 2:
                self._fin(2); 
                return True

        # Hundir todos
        if self.cond == "todos":
            if len(self.barcos2) == 0:
                self._fin(1); 
                return True
            if len(self.barcos1) == 0:
                self._fin(2); 
                return True

        # 75% aciertos
        if self.cond == "porcentaje":
            t1 = max(1, self.aciertos_j1 + self.fallos_j1)
            t2 = max(1, self.aciertos_j2 + self.fallos_j2)
            if self.aciertos_j1 / t1 >= 0.75:
                self._fin(1); 
                return True
            if self.aciertos_j2 / t2 >= 0.75:
                self._fin(2); 
                return True

        # Tiempo límite
        if self.cond == "tiempo":
            if time.time() - self.start_time >= 120:
                if self.aciertos_j1 > self.aciertos_j2:
                    self._fin(1)
                elif self.aciertos_j2 > self.aciertos_j1:
                    self._fin(2)
                else:
                    self._fin(0)
                return True

        # Máximo fallos
        if self.cond == "fallos":
            if self.fallos_j1 >= 5:
                self._fin(2); 
                return True
            if self.fallos_j2 >= 5:
                self._fin(1); 
                return True

        # Más hundidos en 30 turnos
        if self.cond == "ventaja":
            if self.turnos_totales >= 30:
                if self.aciertos_j1 > self.aciertos_j2:
                    self._fin(1)
                elif self.aciertos_j2 > self.aciertos_j1:
                    self._fin(2)
                else:
                    self._fin(0)
                return True

        return False


    def _fin(self, ganador):

        # Desactivar botones
        for fila in (self.tablero_j1 + self.tablero_j2):
            for b in fila:
                b.config(state="disabled")

        mensaje = (
            f"Puntaje final:\n"
            f"Jugador 1: {self.puntos_j1} puntos\n"
            f"Jugador 2: {self.puntos_j2} puntos\n\n"
        )

        if ganador == 0:
            mensaje += "Resultado: EMPATE"
        else:
            mensaje += f"GANADOR: JUGADOR {ganador}"

        messagebox.showinfo("Resultado final", mensaje)



# ===============================================================
# ---------------------- FLUJO PRINCIPAL / BOTONES -------------
# ===============================================================

def iniciar():
    menu_condiciones(lambda cond: colocar_jugador1(cond))

def iniciar_con_config(cond, tamanos):
    ULTIMA_CONFIG["condicion"] = cond
    ULTIMA_CONFIG["tamanos"] = list(tamanos)
    colocar_jugador1(cond, tamanos)

def colocar_jugador1(cond, tamanos=None):
    if tamanos is None:
        tamanos = ULTIMA_CONFIG.get("tamanos", TAMANOS_PREDETERMINADOS)
    root = tk.Tk()
    ColocadorBarcos(
        root,
        lambda t1, b1: colocar_jugador2(cond, t1, b1, tamanos),
        tamanos, 1,
        volver_menu_cb=iniciar
    )
    root.mainloop()

def colocar_jugador2(cond, t1, b1, tamanos):
    root = tk.Tk()
    ColocadorBarcos(
        root,
        lambda t2, b2: empezar_juego(t1, b1, t2, b2, cond),
        tamanos, 2,
        volver_menu_cb=iniciar
    )
    root.mainloop()

def empezar_juego(t1, b1, t2, b2, cond):
    root = tk.Tk()
    # La ventana de juego contiene el botón toggle de música ya incorporado
    Juego(
        root, t1, b1, t2, b2, cond,
        volver_menu_cb=iniciar,
        volver_jugar_cb=lambda c, ts: iniciar_con_config(c, ts)
    )
    root.mainloop()



# ===============================================================
# ---------------------------- MAIN -----------------------------
# ===============================================================
if __name__ == "__main__":
    iniciar()