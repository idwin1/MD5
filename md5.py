import sys
import subprocess
import importlib

# =====================================================================
# SISTEMA DE VALIDACIÓN E INSTALACIÓN DE LIBRERÍAS
# =====================================================================
LIBRERIAS = [
    "hashlib", "os", "threading", "zipfile",
    "tempfile", "shutil", "ctypes"
    # Si en el futuro usas algo como "requests", ponlo aquí.
]

for lib in LIBRERIAS:
    try:
        importlib.import_module(lib)
    except ImportError:
        print(f"[*] Librería '{lib}' no encontrada. Instalando automáticamente...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", lib])
            print(f"[+] '{lib}' instalada correctamente.")
        except Exception as e:
            print(f"[!] Error crítico: '{lib}' no se pudo instalar con pip.")
            sys.exit(1)

# =====================================================================
# IMPORTACIONES ESTÁNDAR
# =====================================================================
import hashlib
import os
import threading
import zipfile
import tempfile
import shutil
import ctypes
import re

# =====================================================================
# VALIDACIÓN ESPECIAL PARA TKINTER (La interfaz gráfica)
# =====================================================================
try:
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox
except ImportError:
    print("\n[!] ERROR CRÍTICO: No se encontró la librería 'tkinter'.")
    print("    Tkinter no se puede instalar con 'pip'.")
    print("    - En Windows: Ejecuta el instalador de Python de nuevo y marca 'tcl/tk and IDLE'.")
    print("    - En Linux: Ejecuta en la terminal 'sudo apt-get install python3-tk'.")
    print("    - En macOS: Instala Python desde la página oficial (python.org).\n")
    sys.exit(1)


def activar_dpi_awareness():
    """Evita el texto borroso en pantallas con escalado (125%, 150%...) en Windows."""
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def calcular_md5(ruta_archivo):
    """Calcula el hash MD5 de un archivo por bloques."""
    md5 = hashlib.md5()
    try:
        with open(ruta_archivo, "rb") as archivo:
            for bloque in iter(lambda: archivo.read(65536), b""):
                md5.update(bloque)
        return md5.hexdigest()
    except Exception as e:
        return f"Error: {e}"


PROFUNDIDAD_MAX_ZIP = 6  # ZIP dentro de ZIP dentro de ZIP... hasta este nivel


def analizar_rutas_recursivo(rutas, registrar, avisar, sumar_total, avanzar):
    """Analiza archivos, carpetas y ZIP (incluyendo ZIP anidados).

    - Carpeta: recorre todos sus archivos.
    - ZIP: calcula su MD5, lo extrae a una carpeta temporal y analiza su contenido;
      si dentro hay más ZIP, también los abre.
    Callbacks: registrar(nombre, md5, ruta_mostrar, contenedor, etiqueta),
               avisar(texto), sumar_total(n), avanzar().
    """
    items = []
    for ruta in rutas:
        if os.path.isdir(ruta):
            for root_dir, dirs, files in os.walk(ruta):
                dirs.sort()
                for f in sorted(files):
                    p = os.path.join(root_dir, f)
                    items.append((p, f, p))
        elif os.path.isfile(ruta):
            items.append((ruta, os.path.basename(ruta), ruta))

    sumar_total(len(items))
    if not items:
        avisar("⚠️ No se encontraron archivos para analizar.\n")
        return

    def procesar(ruta_real, nombre, ruta_mostrar, contenedor, nivel):
        md5 = calcular_md5(ruta_real)
        es_zip = nombre.lower().endswith(".zip")
        valido = es_zip and zipfile.is_zipfile(ruta_real)
        etiqueta = ""
        if valido:
            etiqueta = "[ZIP PRINCIPAL] " if nivel == 0 else "[ZIP] "
        registrar(nombre, md5, ruta_mostrar, contenedor, etiqueta)

        if es_zip and not valido:
            avisar(f"⚠️ '{nombre}' no es un ZIP válido o está dañado.\n")
            return
        if not valido:
            return
        if nivel >= PROFUNDIDAD_MAX_ZIP:
            avisar(f"⚠️ '{nombre}': se alcanzó el máximo de ZIP anidados, no se abrió.\n")
            return

        avisar(f"📂 Extrayendo y analizando contenido de {nombre}...\n")
        temp_dir = tempfile.mkdtemp()
        try:
            with zipfile.ZipFile(ruta_real, "r") as z:
                z.extractall(temp_dir)

            internos = []
            for rd, dirs, files in os.walk(temp_dir):
                dirs.sort()
                for f in sorted(files):
                    internos.append(os.path.join(rd, f))

            if not internos:
                avisar(f"⚠️ El ZIP '{nombre}' está vacío.\n")
                return

            sumar_total(len(internos))
            base_mostrar = ruta_mostrar if nivel > 0 else nombre
            for p in internos:
                rel = os.path.relpath(p, temp_dir)
                procesar(p, os.path.basename(p), f"{base_mostrar} \\ {rel}", nombre, nivel + 1)
                avanzar()
        except zipfile.BadZipFile:
            avisar(f"⚠️ El ZIP '{nombre}' está dañado y no se pudo extraer.\n")
        except RuntimeError:
            avisar(f"🔒 El ZIP '{nombre}' tiene contraseña; solo se calculó su MD5.\n")
        except Exception as e:
            avisar(f"❌ Error al procesar '{nombre}': {e}\n")
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)

    for ruta_real, nombre, ruta_mostrar in items:
        procesar(ruta_real, nombre, ruta_mostrar, None, 0)
        avanzar()


class ModernButton(tk.Canvas):
    """Botón moderno con bordes redondeados, hover y que se adapta al ancho que le den."""
    def __init__(self, parent, text, command, color_bg, color_hover, color_text="white",
                 width=180, height=42, corner_radius=12, icon="", font_size=10, **kwargs):
        # Escalado por DPI para que el tamaño sea coherente con el texto
        escala = parent.winfo_fpixels("1i") / 96
        width = int(width * escala)
        height = int(height * escala)

        super().__init__(parent, width=width, height=height, bg=parent["bg"],
                         highlightthickness=0, cursor="hand2", **kwargs)
        self.text = text
        self.command = command
        self.color_bg = color_bg
        self.color_hover = color_hover
        self.color_text = color_text
        self.corner_radius = int(corner_radius * escala)
        self.icon = icon
        self.font_size = font_size
        self.width = width
        self.height = height
        self.is_hovered = False
        self._color_actual = color_bg
        self.ancho_base = width      # ancho "ideal"; el layout lo reduce si falta espacio
        self.solo_icono = False

        self.draw_button(color_bg)
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
        self.bind("<Button-1>", self.on_click)
        # Se redibuja cuando el layout le cambia el ancho
        self.bind("<Configure>", self.on_resize)

    def on_resize(self, event):
        if event.width > 1 and (event.width != self.width or event.height != self.height):
            self.width = event.width
            self.height = event.height
            self.draw_button(self._color_actual)

    def set_solo_icono(self, valor):
        """En espacios muy reducidos el botón muestra solo su icono."""
        valor = bool(valor and self.icon)
        if valor != self.solo_icono:
            self.solo_icono = valor
            self.draw_button(self._color_actual)

    def draw_button(self, color):
        self._color_actual = color
        self.delete("all")
        self.create_rounded_rect(0, 0, self.width - 2, self.height - 2, self.corner_radius,
                                 fill=color, outline="")
        if self.solo_icono:
            display_text = self.icon
        else:
            display_text = f"{self.icon}  {self.text}" if self.icon else self.text
        self.create_text((self.width - 2) / 2, (self.height - 2) / 2,
                         text=display_text, fill=self.color_text,
                         font=("Segoe UI", self.font_size, "bold"), anchor="center")

    def create_rounded_rect(self, x1, y1, x2, y2, r, **kwargs):
        kwargs.pop('alpha', None)
        r = max(1, min(r, (x2 - x1) // 2, (y2 - y1) // 2))
        points = [
            x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
            x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
            x1, y2, x1, y2 - r, x1, y1 + r, x1, y1
        ]
        return self.create_polygon(points, smooth=True, **kwargs)

    def on_enter(self, event):
        self.is_hovered = True
        self.draw_button(self.color_hover)

    def on_leave(self, event):
        self.is_hovered = False
        self.draw_button(self.color_bg)

    def on_click(self, event):
        if self.command:
            self.command()

    def actualizar_bg(self, nuevo_bg):
        """Actualiza el fondo del canvas (se usa al cambiar de tema)."""
        self.configure(bg=nuevo_bg)


class AplicadorHashApp:
    # Ancho (px a 96 dpi) por debajo del cual se usan los diseños compactos
    ANCHO_COMPACTO = 700

    def __init__(self, root):
        self.root = root
        self.root.title("MD5 Pro")

        self.escala = self.root.winfo_fpixels("1i") / 96
        self.centrar_ventana(self.root, 900, 600)
        self.root.minsize(int(560 * self.escala), int(440 * self.escala))

        self.establecer_icono_candado()

        # Temas disponibles (Paleta Ultra-Moderna estilo VS Code)
        self.themes = {
            "dark": {
                "BG_MAIN": "#121212",
                "BG_CARD": "#1E1E1E",
                "BG_HEADER": "#09090B",
                "BG_INPUT": "#121212",
                "BORDER_SUBTLE": "#27272A",
                "TEXT_PRIMARY": "#E4E4E7",
                "TEXT_SECONDARY": "#A1A1AA",
                "TEXT_MUTED": "#71717A",
                "ACCENT_INDIGO": "#6366F1",
                "ACCENT_EMERALD": "#10B981",
                "ACCENT_AMBER": "#F59E0B",
                "ACCENT_ROSE": "#F43F5E",
                "ACCENT_CYAN": "#06B6D4",
                "TAG_FILE_NAME": "#10B981",
                "TAG_HASH_VALUE": "#F59E0B",
                "TAG_PATH_VALUE": "#71717A",
                "SCROLL_BG": "#1E1E1E",
                "SCROLL_FG": "#E4E4E7",
                "INSERT_BG": "#E4E4E7",
                "SELECT_BG": "#3F3F46",
                "SELECT_FG": "#F4F4F5",
                "MENU_BG": "#1E1E1E",
                "MENU_FG": "#F4F4F5",
                "THEME_ICON": "☀️",
                "THEME_TOOLTIP": "Cambiar a modo claro",
                "SCROLLBAR_BG": "#3F3F46",
                "SCROLLBAR_TROUGH": "#1E1E1E",
                "SCROLLBAR_ARROW": "#A1A1AA"
            },
            "light": {
                "BG_MAIN": "#F4F4F5",
                "BG_CARD": "#FFFFFF",
                "BG_HEADER": "#3B82F6",
                "BG_INPUT": "#FFFFFF",
                "BORDER_SUBTLE": "#E4E4E7",
                "TEXT_PRIMARY": "#18181B",
                "TEXT_SECONDARY": "#3F3F46",
                "TEXT_MUTED": "#71717A",
                "ACCENT_INDIGO": "#4F46E5",
                "ACCENT_EMERALD": "#059669",
                "ACCENT_AMBER": "#D97706",
                "ACCENT_ROSE": "#E11D48",
                "ACCENT_CYAN": "#0891B2",
                "TAG_FILE_NAME": "#059669",
                "TAG_HASH_VALUE": "#D97706",
                "TAG_PATH_VALUE": "#71717A",
                "SCROLL_BG": "#FFFFFF",
                "SCROLL_FG": "#18181B",
                "INSERT_BG": "#18181B",
                "SELECT_BG": "#BFDBFE",
                "SELECT_FG": "#1E3A8A",
                "MENU_BG": "#FFFFFF",
                "MENU_FG": "#09090B",
                "THEME_ICON": "🌙",
                "THEME_TOOLTIP": "Cambiar a modo oscuro",
                "SCROLLBAR_BG": "#D4D4D8",
                "SCROLLBAR_TROUGH": "#FFFFFF",
                "SCROLLBAR_ARROW": "#71717A"
            }
        }

        self.tema_actual = "dark"
        self.colors = self.themes[self.tema_actual].copy()

        self.root.configure(bg=self.colors["BG_MAIN"])
        self.archivos_procesados = 0
        self.registros = []        # [{nombre, md5, ruta, contenedor}]
        self._analizando = False
        self.botones_personalizados = []
        self.botones_accion = []
        self._header_compacto = None

        self.style = ttk.Style()
        try:
            self.style.theme_use('clam')
        except Exception:
            pass

        self.construir_interfaz()

        self.root.bind('<Control-o>', lambda e: self.seleccionar_archivos())
        self.root.bind('<Control-Shift-O>', lambda e: self.seleccionar_carpeta())
        self.root.bind('<Control-l>', lambda e: self.limpiar_consola())
        self.root.bind('<Control-s>', lambda e: self.exportar_resultados())
        self.root.bind('<Control-t>', lambda e: self.alternar_tema())
        self.root.bind('<Configure>', self._on_root_configure)

        self.root.after(10, self.actualizar_colores)

    # ------------------------------------------------------------------
    # Utilidades de ventana
    # ------------------------------------------------------------------
    def centrar_ventana(self, ventana, ancho, alto):
        """Centra la ventana y nunca la hace más grande que la pantalla."""
        esc = self.escala
        sw, sh = ventana.winfo_screenwidth(), ventana.winfo_screenheight()
        w = min(int(ancho * esc), int(sw * 0.92))
        h = min(int(alto * esc), int(sh * 0.88))
        x = (sw - w) // 2
        y = max(0, (sh - h) // 3)
        ventana.geometry(f"{w}x{h}+{x}+{y}")

    # ------------------------------------------------------------------
    # Construcción de la interfaz principal
    # ------------------------------------------------------------------
    def construir_interfaz(self):
        # ==================== HEADER ====================
        self.header_frame = tk.Frame(self.root, bg=self.colors["BG_HEADER"])
        self.header_frame.pack(fill=tk.X)

        tk.Frame(self.header_frame, bg=self.colors["ACCENT_INDIGO"], height=2).pack(fill=tk.X)

        content_header = tk.Frame(self.header_frame, bg=self.colors["BG_HEADER"])
        content_header.pack(fill=tk.BOTH, expand=True, padx=25, pady=14)

        # Los elementos de la derecha se empaquetan primero para que NUNCA se corten
        stats_frame = tk.Frame(content_header, bg=self.colors["BG_HEADER"])
        stats_frame.pack(side=tk.RIGHT)

        self.lbl_contador = tk.Label(stats_frame, text="0 archivos",
                                     font=("Segoe UI", 11, "bold"),
                                     bg=self.colors["BG_HEADER"], fg="white")
        self.lbl_contador.pack()

        tk.Label(stats_frame, text="procesados",
                 font=("Segoe UI", 8), bg=self.colors["BG_HEADER"], fg="#e0e0e0").pack()

        theme_frame = tk.Frame(content_header, bg=self.colors["BG_HEADER"])
        theme_frame.pack(side=tk.RIGHT, padx=(0, 15))

        self.btn_tema = tk.Label(theme_frame, text=self.colors["THEME_ICON"],
                                 font=("Segoe UI Emoji", 18),
                                 bg=self.colors["BG_HEADER"], fg="white",
                                 cursor="hand2", anchor="center")
        self.btn_tema.pack(padx=5, pady=5)
        self.btn_tema.bind("<Button-1>", lambda e: self.alternar_tema())

        self.tooltip = None
        self.btn_tema.bind("<Enter>", self.mostrar_tooltip)
        self.btn_tema.bind("<Leave>", self.ocultar_tooltip)

        titulo_frame = tk.Frame(content_header, bg=self.colors["BG_HEADER"])
        titulo_frame.pack(side=tk.LEFT)

        self.lbl_icono = tk.Label(titulo_frame, text="🔐", font=("Segoe UI", 24),
                                  bg=self.colors["BG_HEADER"], fg="white")
        self.lbl_icono.pack(side=tk.LEFT, padx=(0, 10))

        textos_frame = tk.Frame(titulo_frame, bg=self.colors["BG_HEADER"])
        textos_frame.pack(side=tk.LEFT)

        self.lbl_titulo = tk.Label(textos_frame, text="MD5 Hash Extractor",
                                   font=("Segoe UI", 18, "bold"),
                                   bg=self.colors["BG_HEADER"], fg="white", anchor="w")
        self.lbl_titulo.pack(anchor="w")

        self.lbl_subtitulo = tk.Label(textos_frame, text="• Análisis criptográfico •",
                                      font=("Segoe UI", 9),
                                      bg=self.colors["BG_HEADER"], fg="#e0e0e0", anchor="w")
        self.lbl_subtitulo.pack(anchor="w", pady=(2, 0))

        # ==================== CUERPO PRINCIPAL ====================
        self.main_body = tk.Frame(self.root, bg=self.colors["BG_MAIN"])
        self.main_body.pack(fill=tk.BOTH, expand=True, padx=25, pady=(15, 12))

        self.actions_card = tk.Frame(self.main_body, bg=self.colors["BG_CARD"], padx=12, pady=12)
        self.actions_card.pack(fill=tk.X, pady=(0, 12))

        tk.Label(self.actions_card, text="⚡ ACCIONES",
                 font=("Segoe UI", 8, "bold"), bg=self.colors["BG_CARD"],
                 fg=self.colors["TEXT_MUTED"]).pack(anchor="w", pady=(0, 6))

        # Fila única como el diseño original: grupo izquierdo + Exportar a la derecha.
        # Los botones se encogen proporcionalmente si la ventana es angosta.
        self.buttons_container = tk.Frame(self.actions_card, bg=self.colors["BG_CARD"])
        self.buttons_container.pack(fill=tk.X)

        def crear_boton(texto, comando, bg, hover, icono, ancho):
            btn = ModernButton(self.buttons_container, texto, comando,
                               color_bg=bg, color_hover=hover, icon=icono,
                               width=ancho, height=36, corner_radius=8)
            self.botones_personalizados.append(btn)
            self.botones_accion.append(btn)
            return btn

        # Grupo derecho (Limpiar + Exportar): se empaqueta primero para que nunca quede fuera de la vista
        self.btn_export = crear_boton("Exportar", self.exportar_resultados,
                                      "#0891b2", "#0e7490", "📋", 110)
        self.btn_export.pack(side=tk.RIGHT)

        self.btn_clear = crear_boton("Limpiar", self.limpiar_consola,
                                     "#e11d48", "#be123c", "🧹", 110)
        self.btn_clear.pack(side=tk.RIGHT, padx=10)

        self.sep = tk.Frame(self.buttons_container, bg=self.colors["BORDER_SUBTLE"], width=1, height=25)
        self.sep.pack(side=tk.RIGHT, padx=10)

        # Grupo izquierdo: un solo botón de análisis (con menú) + comparador
        self.btn_analizar = crear_boton("Analizar  ▾", self.mostrar_menu_analizar,
                                        "#6366f1", "#4f46e5", "📂", 150)
        self.btn_analizar.pack(side=tk.LEFT, padx=(0, 5))

        self.btn_compare = crear_boton("Comparar MD5", self.abrir_comparador_md5,
                                       "#0f766e", "#115e59", "🔎", 135)
        self.btn_compare.pack(side=tk.LEFT, padx=5)

        self.menu_analizar = tk.Menu(self.root, tearoff=0, font=("Segoe UI", 10),
                                     bg=self.colors["MENU_BG"], fg=self.colors["MENU_FG"],
                                     activebackground=self.colors["ACCENT_INDIGO"],
                                     activeforeground="white", bd=0)
        self.menu_analizar.add_command(label="📄  Archivos y ZIP…", command=self.seleccionar_archivos)
        self.menu_analizar.add_command(label="📁  Carpeta…", command=self.seleccionar_carpeta)

        self.buttons_container.bind("<Configure>", self._reorganizar_botones)
        self._reorganizar_botones()

        self.progress_frame = tk.Frame(self.main_body, bg=self.colors["BG_MAIN"])
        self.progress_frame.pack(fill=tk.X, pady=(0, 10))

        self.progress_bar = tk.Canvas(self.progress_frame, height=4, bg=self.colors["BG_MAIN"],
                                      highlightthickness=0)
        self.progress_bar.pack(fill=tk.X)
        self.progress_rect = self.progress_bar.create_rectangle(0, 0, 0, 4,
                                                                fill=self.colors["ACCENT_INDIGO"],
                                                                outline="")

        # ==================== ÁREA DE RESULTADOS ====================
        self.results_card = tk.Frame(self.main_body, bg=self.colors["BG_CARD"], padx=2, pady=2)
        self.results_card.pack(fill=tk.BOTH, expand=True)

        # wrap=WORD: las rutas largas bajan de línea en vez de cortarse
        self.txt_resultados = tk.Text(
            self.results_card,
            font=("Consolas", 10),
            wrap=tk.WORD,
            bg=self.colors["SCROLL_BG"],
            fg=self.colors["SCROLL_FG"],
            insertbackground=self.colors["INSERT_BG"],
            selectbackground=self.colors["SELECT_BG"],
            selectforeground=self.colors["SELECT_FG"],
            relief="flat",
            borderwidth=0,
            highlightthickness=0,
            padx=15,
            pady=12,
            height=5
        )

        self.scrollbar = ttk.Scrollbar(self.results_card, orient=tk.VERTICAL,
                                       command=self.txt_resultados.yview,
                                       style="Modern.Vertical.TScrollbar")
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.txt_resultados.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.txt_resultados.config(yscrollcommand=self.scrollbar.set)

        self.txt_resultados.config(state=tk.DISABLED)

        self.configurar_tags_texto()
        self.crear_menu_contextual()
        self.configurar_arrastrar_y_soltar()

    # ------------------------------------------------------------------
    # Comportamiento responsivo (ventana principal)
    # ------------------------------------------------------------------
    def _reorganizar_botones(self, event=None):
        """Encoge los botones proporcionalmente para que la fila siempre quepa.
        Si el espacio es muy reducido, muestra solo los iconos."""
        ancho = self.buttons_container.winfo_width()
        if ancho <= 1:
            ancho = self.root.winfo_width() - 100
        EXTRAS = 56 + 4   # suma de padx entre botones + separador + margen
        base_total = sum(b.ancho_base for b in self.botones_accion)
        factor = max(0.3, min(1.0, (ancho - EXTRAS) / base_total))

        solo_icono = factor < 0.8
        minimo = int(40 * self.escala)
        for btn in self.botones_accion:
            btn.set_solo_icono(solo_icono)
            nuevo = max(minimo, int(btn.ancho_base * factor))
            if int(float(btn.cget("width"))) != nuevo:
                btn.configure(width=nuevo)

    def _on_root_configure(self, event):
        """Modo compacto del encabezado cuando la ventana es angosta."""
        if event.widget is not self.root:
            return
        compacto = event.width < int(self.ANCHO_COMPACTO * self.escala)
        if compacto == self._header_compacto:
            return
        self._header_compacto = compacto
        if compacto:
            self.lbl_subtitulo.pack_forget()
            self.lbl_titulo.configure(font=("Segoe UI", 14, "bold"))
            self.lbl_icono.configure(font=("Segoe UI", 18))
        else:
            self.lbl_titulo.configure(font=("Segoe UI", 18, "bold"))
            self.lbl_icono.configure(font=("Segoe UI", 24))
            self.lbl_subtitulo.pack(anchor="w", pady=(2, 0))

    # ------------------------------------------------------------------
    def mostrar_tooltip(self, event):
        x = event.x_root + 10
        y = event.y_root + 10
        self.tooltip = tk.Toplevel(self.root)
        self.tooltip.wm_overrideredirect(True)
        self.tooltip.wm_geometry(f"+{x}+{y}")
        label = tk.Label(self.tooltip, text=self.colors["THEME_TOOLTIP"],
                         bg="#333333", fg="white", padx=8, pady=4,
                         font=("Segoe UI", 9))
        label.pack()

    def ocultar_tooltip(self, event):
        if self.tooltip:
            self.tooltip.destroy()
            self.tooltip = None

    def configurar_tags_texto(self):
        self.txt_resultados.tag_config("file_name", foreground=self.colors["TAG_FILE_NAME"],
                                       font=("Consolas", 10, "bold"), spacing1=4)
        # Sangría francesa: si la línea baja, queda alineada y legible
        self.txt_resultados.tag_config("hash_value", foreground=self.colors["TAG_HASH_VALUE"],
                                       lmargin1=24, lmargin2=24)
        self.txt_resultados.tag_config("path_value", foreground=self.colors["TAG_PATH_VALUE"],
                                       lmargin1=24, lmargin2=24, spacing3=6)
        self.txt_resultados.tag_config("info", foreground=self.colors["ACCENT_CYAN"])

    def crear_menu_contextual(self):
        self.context_menu = tk.Menu(self.root, tearoff=0,
                                    bg=self.colors["MENU_BG"],
                                    fg=self.colors["MENU_FG"])
        self.context_menu.add_command(label="Copiar selección", command=self.copiar_seleccion)
        self.context_menu.add_command(label="Seleccionar todo", command=self.seleccionar_todo)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="Exportar resultados", command=self.exportar_resultados)
        self.txt_resultados.bind("<Button-3>", self.mostrar_menu_contextual)
        self.txt_resultados.bind("<Button-2>", self.mostrar_menu_contextual)

    def mostrar_menu_contextual(self, event):
        try:
            self.context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.context_menu.grab_release()

    def copiar_seleccion(self):
        try:
            seleccion = self.txt_resultados.get(tk.SEL_FIRST, tk.SEL_LAST)
            self.root.clipboard_clear()
            self.root.clipboard_append(seleccion)
            self.root.update()
        except tk.TclError:
            messagebox.showinfo("Información", "No hay texto seleccionado para copiar.")

    def seleccionar_todo(self):
        self.txt_resultados.tag_add(tk.SEL, "1.0", tk.END)
        self.txt_resultados.mark_set(tk.INSERT, "1.0")
        self.txt_resultados.see(tk.INSERT)

    def establecer_icono_candado(self):
        """Dibuja un icono de candado pixel por pixel para reemplazar la pluma por defecto."""
        try:
            self.icono = tk.PhotoImage(width=16, height=16)
            diseño = [
                "                ",
                "      PPPP      ",
                "    PP    PP    ",
                "   PP      PP   ",
                "   PP      PP   ",
                "   PP      PP   ",
                "  OOOOOOOOOOOO  ",
                "  OOOOOOOOOOOO  ",
                "  OOOOOCCOOOOO  ",
                "  OOOOOCCOOOOO  ",
                "  OOOOOCCOOOOO  ",
                "  OOOOOOOOOOOO  ",
                "  OOOOOOOOOOOO  ",
                "  OOOOOOOOOOOO  ",
                "                ",
                "                "
            ]
            for y, fila in enumerate(diseño):
                for x, pixel in enumerate(fila):
                    if pixel == "P":
                        self.icono.put("#9CA3AF", to=(x, y))
                    elif pixel == "O":
                        self.icono.put("#F59E0B", to=(x, y))
                    elif pixel == "C":
                        self.icono.put("#78350F", to=(x, y))
            self.root.iconphoto(True, self.icono)
        except Exception:
            pass

    def alternar_tema(self):
        self.tema_actual = "light" if self.tema_actual == "dark" else "dark"
        self.colors = self.themes[self.tema_actual].copy()
        self.actualizar_colores()

    def aplicar_color_barra_titulo(self, ventana=None):
        """Cambia la barra de título nativa (Windows 10/11) de cualquier ventana."""
        ventana = ventana or self.root
        try:
            ventana.update_idletasks()
            hwnd = ctypes.windll.user32.GetParent(ventana.winfo_id())
            is_dark = 1 if self.tema_actual == "dark" else 0
            value = ctypes.c_int(is_dark)
            try:
                ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(value), ctypes.sizeof(value))
            except Exception:
                ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 19, ctypes.byref(value), ctypes.sizeof(value))
        except Exception:
            pass

    def actualizar_colores(self):
        """Aplica los colores del tema actual a todos los widgets."""
        self.root.configure(bg=self.colors["BG_MAIN"])

        self.aplicar_color_barra_titulo()

        self.style.configure("Modern.Vertical.TScrollbar",
                             background=self.colors["SCROLLBAR_BG"],
                             troughcolor=self.colors["SCROLLBAR_TROUGH"],
                             bordercolor=self.colors["SCROLLBAR_TROUGH"],
                             arrowcolor=self.colors["SCROLLBAR_ARROW"],
                             lightcolor=self.colors["SCROLLBAR_BG"],
                             darkcolor=self.colors["SCROLLBAR_BG"],
                             relief="flat",
                             borderwidth=0,
                             arrowsize=13)
        self.style.map("Modern.Vertical.TScrollbar",
                       background=[("active", self.colors["TEXT_MUTED"])])

        self.header_frame.configure(bg=self.colors["BG_HEADER"])
        self._aplicar_tema_recursivo(self.header_frame, self.colors["BG_HEADER"])
        # La línea de acento del header conserva su color
        for hijo in self.header_frame.winfo_children():
            if isinstance(hijo, tk.Frame) and int(hijo.cget("height")) == 2:
                hijo.configure(bg=self.colors["ACCENT_INDIGO"])

        for lbl in [self.lbl_icono, self.lbl_titulo, self.lbl_contador, self.btn_tema]:
            lbl.configure(bg=self.colors["BG_HEADER"], fg="white")
        self.lbl_subtitulo.configure(bg=self.colors["BG_HEADER"], fg="#e0e0e0")
        self.btn_tema.configure(text=self.colors["THEME_ICON"])

        self.main_body.configure(bg=self.colors["BG_MAIN"])

        self.actions_card.configure(bg=self.colors["BG_CARD"])
        self._aplicar_tema_recursivo(self.actions_card, self.colors["BG_CARD"])
        self.sep.configure(bg=self.colors["BORDER_SUBTLE"])

        for btn in self.botones_personalizados:
            btn.actualizar_bg(self.colors["BG_CARD"])

        self.progress_frame.configure(bg=self.colors["BG_MAIN"])
        self.progress_bar.configure(bg=self.colors["BG_MAIN"])
        self.progress_bar.itemconfig(self.progress_rect, fill=self.colors["ACCENT_INDIGO"])

        self.results_card.configure(bg=self.colors["BG_CARD"])
        self.txt_resultados.configure(
            bg=self.colors["SCROLL_BG"],
            fg=self.colors["SCROLL_FG"],
            insertbackground=self.colors["INSERT_BG"],
            selectbackground=self.colors["SELECT_BG"],
            selectforeground=self.colors["SELECT_FG"]
        )
        self.configurar_tags_texto()
        self.context_menu.configure(bg=self.colors["MENU_BG"], fg=self.colors["MENU_FG"])
        self.menu_analizar.configure(bg=self.colors["MENU_BG"], fg=self.colors["MENU_FG"],
                                     activebackground=self.colors["ACCENT_INDIGO"])

    def _aplicar_tema_recursivo(self, widget, bg_color):
        try:
            widget.configure(bg=bg_color)
        except Exception:
            pass
        for child in widget.winfo_children():
            self._aplicar_tema_recursivo(child, bg_color)

    def actualizar_progreso(self, actual, total):
        if total > 0:
            self.progress_bar.update_idletasks()
            ancho_canvas = self.progress_bar.winfo_width()
            if ancho_canvas > 1:
                ancho_progreso = (actual / total) * ancho_canvas
                self.progress_bar.coords(self.progress_rect, 0, 0, ancho_progreso, 4)
            self.root.update_idletasks()
        else:
            self.progress_bar.coords(self.progress_rect, 0, 0, 0, 4)

    def agregar_resultado(self, nombre, hash_md5, ruta, contenedor=None, etiqueta=""):
        self.registros.append({
            "nombre": nombre,
            "md5": hash_md5.casefold(),
            "ruta": ruta,
            "contenedor": contenedor,
        })
        self.txt_resultados.config(state=tk.NORMAL)
        self.txt_resultados.insert(tk.END, f"📄 {etiqueta}{nombre}\n", "file_name")
        self.txt_resultados.insert(tk.END, f"MD5:  {hash_md5}\n", "hash_value")
        self.txt_resultados.insert(tk.END, f"Ruta: {ruta}\n\n", "path_value")
        self.txt_resultados.see(tk.END)
        self.txt_resultados.config(state=tk.DISABLED)

        self.archivos_procesados += 1
        self.lbl_contador.config(text=f"{self.archivos_procesados} archivos")

    def _update_ui_for_processing(self, mensaje, total=None):
        self.txt_resultados.config(state=tk.NORMAL)
        self.txt_resultados.insert(tk.END, mensaje, "info")
        if total:
            self.txt_resultados.insert(tk.END, f"📊 Total de archivos a procesar: {total}\n\n", "info")
        self.txt_resultados.config(state=tk.DISABLED)

    # ------------------------------------------------------------------
    # Análisis unificado: archivos, carpetas y ZIP (con ZIP anidados)
    # ------------------------------------------------------------------
    def mostrar_menu_analizar(self):
        b = self.btn_analizar
        try:
            self.menu_analizar.tk_popup(b.winfo_rootx(), b.winfo_rooty() + b.winfo_height())
        finally:
            self.menu_analizar.grab_release()

    def seleccionar_archivos(self):
        rutas = filedialog.askopenfilenames(
            title="Seleccionar archivos y/o ZIP",
            filetypes=[("Todos los archivos", "*.*"), ("Archivos ZIP", "*.zip")]
        )
        self.analizar_rutas(list(rutas))

    def seleccionar_carpeta(self):
        carpeta = filedialog.askdirectory(title="Seleccionar carpeta para analizar")
        if carpeta:
            self.analizar_rutas([carpeta])

    def analizar_rutas(self, rutas):
        """Analiza cualquier mezcla de archivos, carpetas y ZIP en un hilo aparte."""
        if not rutas:
            return
        if self._analizando:
            messagebox.showinfo("Información", "Ya hay un análisis en curso. Espera a que termine.")
            return
        self._analizando = True

        estado = {"hechos": 0, "total": 0}

        def post(fn, *args):
            self.root.after(0, fn, *args)

        def registrar(nombre, md5, ruta, contenedor, etiqueta):
            post(self.agregar_resultado, nombre, md5, ruta, contenedor, etiqueta)

        def avisar(texto):
            post(self._update_ui_for_processing, texto)

        def sumar_total(n):
            primera = estado["total"] == 0
            estado["total"] += n
            if primera and n:
                avisar(f"📊 Total de archivos a procesar: {n}\n\n")

        def avanzar():
            estado["hechos"] += 1
            post(self.actualizar_progreso, estado["hechos"], max(estado["total"], 1))

        def trabajo():
            try:
                avisar(f"🚀 Iniciando análisis de {len(rutas)} elemento(s)...\n")
                analizar_rutas_recursivo(rutas, registrar, avisar, sumar_total, avanzar)
            except Exception as e:
                avisar(f"❌ Error inesperado: {e}\n")
            finally:
                post(self._finalizar_analisis)

        threading.Thread(target=trabajo, daemon=True).start()

    def _finalizar_analisis(self):
        self._analizando = False
        self.actualizar_progreso(0, 1)
        self._update_ui_for_processing("✅ Análisis completado.\n\n")

    # Arrastrar y soltar (opcional: requiere `pip install tkinterdnd2`)
    def configurar_arrastrar_y_soltar(self):
        try:
            from tkinterdnd2 import DND_FILES
            self.txt_resultados.drop_target_register(DND_FILES)
            self.txt_resultados.dnd_bind("<<Drop>>", self._on_drop)
        except Exception:
            pass

    def _on_drop(self, event):
        self.analizar_rutas(list(self.root.tk.splitlist(event.data)))

    def limpiar_consola(self):
        self.txt_resultados.config(state=tk.NORMAL)
        self.txt_resultados.delete(1.0, tk.END)
        self.txt_resultados.config(state=tk.DISABLED)
        self.archivos_procesados = 0
        self.lbl_contador.config(text="0 archivos")
        self.registros.clear()
        self.actualizar_progreso(0, 1)

    # ------------------------------------------------------------------
    # Ventana comparadora (responsiva)
    # ------------------------------------------------------------------
    def abrir_comparador_md5(self):
        c = self.colors
        esc = self.escala
        ventana = tk.Toplevel(self.root)
        ventana.title("Comparar MD5 recibido")
        ventana.configure(bg=c["BG_MAIN"])
        ventana.transient(self.root)
        self.centrar_ventana(ventana, 900, 580)
        ventana.minsize(int(520 * esc), int(500 * esc))

        self.aplicar_color_barra_titulo(ventana)
        ventana.after(60, lambda: self.aplicar_color_barra_titulo(ventana))

        # ---------- Encabezado ----------
        encabezado = tk.Frame(ventana, bg=c["BG_HEADER"])
        encabezado.pack(side=tk.TOP, fill=tk.X)
        tk.Frame(encabezado, bg=c["ACCENT_CYAN"], height=3).pack(fill=tk.X)
        bloque = tk.Frame(encabezado, bg=c["BG_HEADER"])
        bloque.pack(fill=tk.X, padx=26, pady=12)
        tk.Label(bloque, text="🔎  VALIDADOR DE MD5", bg=c["BG_HEADER"],
                 fg=c["ACCENT_CYAN"], font=("Segoe UI", 9, "bold")).pack(anchor="w")
        lbl_titulo = tk.Label(bloque, text="Compara la info recibida por el dev contra los archivos analizados",
                              bg=c["BG_HEADER"], fg="white", font=("Segoe UI", 15, "bold"),
                              justify="left", anchor="w")
        lbl_titulo.pack(anchor="w", pady=(3, 0), fill=tk.X)

        # ---------- Botones (se empaquetan ANTES del contenido para que nunca se corten) ----------
        acciones = tk.Frame(ventana, bg=c["BG_MAIN"])
        acciones.pack(side=tk.BOTTOM, fill=tk.X, padx=24, pady=(6, 18))

        # ---------- Contenido ----------
        contenido = tk.Frame(ventana, bg=c["BG_MAIN"])
        contenido.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=24, pady=(14, 0))

        instrucciones = tk.Frame(contenido, bg=c["BG_CARD"],
                                 highlightbackground=c["BORDER_SUBTLE"], highlightthickness=1)
        instrucciones.pack(fill=tk.X, pady=(0, 12))
        tk.Frame(instrucciones, bg=c["ACCENT_AMBER"], width=4).pack(side=tk.LEFT, fill=tk.Y)
        textos = tk.Frame(instrucciones, bg=c["BG_CARD"])
        textos.pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Label(textos, text="INSTRUCCIONES", bg=c["BG_CARD"], fg=c["ACCENT_AMBER"],
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=14, pady=(10, 2))
        lbl_instr = tk.Label(textos,
                             text="1. Pega la información recibida de Dev.   2. Verifica que ya analizaste tus archivos.   3. Presiona Comparar.",
                             bg=c["BG_CARD"], fg=c["TEXT_SECONDARY"], font=("Segoe UI", 10),
                             anchor="w", justify="left", wraplength=500)
        lbl_instr.pack(fill=tk.X, padx=14, pady=(0, 10))

        def crear_caja(parent, color_foco):
            marco = tk.Frame(parent, bg=c["BG_INPUT"],
                             highlightbackground=c["BORDER_SUBTLE"],
                             highlightcolor=color_foco, highlightthickness=1)
            txt = tk.Text(marco, height=3, width=10, wrap=tk.WORD, font=("Consolas", 11),
                          bg=c["BG_INPUT"], fg=c["SCROLL_FG"],
                          insertbackground=c["INSERT_BG"],
                          selectbackground=c["SELECT_BG"], selectforeground=c["SELECT_FG"],
                          relief="flat", borderwidth=0, highlightthickness=0,
                          padx=12, pady=10, spacing1=2, spacing3=2)
            sb = ttk.Scrollbar(marco, orient=tk.VERTICAL, command=txt.yview,
                               style="Modern.Vertical.TScrollbar")
            txt.config(yscrollcommand=sb.set)
            sb.pack(side=tk.RIGHT, fill=tk.Y)
            txt.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            return marco, txt

        # Contenedor de los dos paneles: lado a lado si hay espacio, apilados si no
        columnas = tk.Frame(contenido, bg=c["BG_MAIN"])
        columnas.pack(fill=tk.BOTH, expand=True)

        panel_entrada = tk.Frame(columnas, bg=c["BG_MAIN"])
        separador = tk.Frame(columnas, bg=c["BORDER_SUBTLE"], width=1)
        panel_resultado = tk.Frame(columnas, bg=c["BG_MAIN"])

        # Entrada
        tk.Label(panel_entrada, text="INFORMACIÓN RECIBIDA DE DEV", bg=c["BG_MAIN"],
                 fg=c["TEXT_PRIMARY"], font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 6))
        marco_entrada, texto_entrada = crear_caja(panel_entrada, c["ACCENT_CYAN"])
        marco_entrada.pack(fill=tk.BOTH, expand=True)

        # Resultado
        fila = tk.Frame(panel_resultado, bg=c["BG_MAIN"])
        fila.pack(fill=tk.X, pady=(0, 6))
        estado = tk.Label(fila, text="Listo para comparar", bg=c["BG_MAIN"],
                          fg=c["TEXT_MUTED"], font=("Segoe UI", 9))
        estado.pack(side=tk.RIGHT)
        tk.Label(fila, text="RESULTADO", bg=c["BG_MAIN"],
                 fg=c["TEXT_PRIMARY"], font=("Segoe UI", 10, "bold")).pack(side=tk.LEFT)

        marco_res, resultado = crear_caja(panel_resultado, c["ACCENT_EMERALD"])
        marco_res.pack(fill=tk.BOTH, expand=True)
        resultado.config(state=tk.DISABLED)

        # Estilos de texto del resultado
        resultado.tag_config("titulo", foreground=c["ACCENT_CYAN"], font=("Segoe UI", 12, "bold"),
                             spacing1=4, spacing3=6)
        resultado.tag_config("resumen", foreground=c["TEXT_SECONDARY"], font=("Segoe UI", 10),
                             spacing3=10)
        resultado.tag_config("ok", foreground=c["ACCENT_EMERALD"], font=("Segoe UI", 10, "bold"))
        resultado.tag_config("bad", foreground=c["ACCENT_ROSE"], font=("Segoe UI", 10, "bold"))
        resultado.tag_config("warn", foreground=c["ACCENT_AMBER"], font=("Segoe UI", 10, "bold"))
        resultado.tag_config("nombre", foreground=c["TEXT_PRIMARY"], font=("Consolas", 11))
        resultado.tag_config("extra", foreground=c["TEXT_MUTED"], font=("Consolas", 9),
                             lmargin1=28, lmargin2=28)
        resultado.tag_config("linea", spacing1=3, spacing3=3)

        # ---------- Responsividad ----------
        modo = {"horizontal": None}

        def reorganizar(event=None):
            ancho = columnas.winfo_width()
            if ancho <= 1:
                return
            horizontal = ancho >= int(720 * esc)
            if modo["horizontal"] == horizontal:
                return
            modo["horizontal"] = horizontal

            for w in (panel_entrada, separador, panel_resultado):
                w.grid_forget()
            for i in range(3):
                columnas.columnconfigure(i, weight=0, uniform="")
                columnas.rowconfigure(i, weight=0, uniform="")

            if horizontal:
                panel_entrada.grid(row=0, column=0, sticky="nsew", padx=(0, 9))
                separador.grid(row=0, column=1, sticky="ns")
                panel_resultado.grid(row=0, column=2, sticky="nsew", padx=(9, 0))
                columnas.columnconfigure(0, weight=1, uniform="col")
                columnas.columnconfigure(2, weight=1, uniform="col")
                columnas.rowconfigure(0, weight=1)
            else:
                panel_entrada.grid(row=0, column=0, sticky="nsew", pady=(0, 8))
                panel_resultado.grid(row=1, column=0, sticky="nsew", pady=(8, 0))
                columnas.columnconfigure(0, weight=1)
                columnas.rowconfigure(0, weight=1, uniform="fila")
                columnas.rowconfigure(1, weight=1, uniform="fila")

        def ajustar_textos(event=None):
            ancho = ventana.winfo_width()
            lbl_instr.configure(wraplength=max(200, ancho - int(110 * esc)))
            lbl_titulo.configure(wraplength=max(200, ancho - int(80 * esc)))

        columnas.bind("<Configure>", reorganizar)
        ventana.bind("<Configure>", lambda e: ajustar_textos() if e.widget is ventana else None)
        ventana.after(30, ajustar_textos)

        # ---------- Lógica ----------
        def comparar():
            items = self.comparar_texto_md5(texto_entrada.get("1.0", tk.END))
            resultado.config(state=tk.NORMAL)
            resultado.delete("1.0", tk.END)

            n_ok = sum(1 for i in items if i[0] == "ok")
            n_bad = sum(1 for i in items if i[0] == "bad")
            n_warn = sum(1 for i in items if i[0] == "warn")

            resultado.insert(tk.END, "RESULTADO DE COMPARACIÓN\n", "titulo")
            if n_ok == 0 and n_bad == 0:
                veredicto, tag = "⚠ No se pudo comparar", "warn"
            elif n_bad:
                veredicto, tag = "✗ HAY DIFERENCIAS: revisa lo marcado en rojo", "bad"
            elif n_warn:
                veredicto, tag = "⚠ Todo coincide, pero hay archivos que no vienen en la info recibida", "warn"
            else:
                veredicto, tag = "✓ TODO CORRECTO", "ok"
            resultado.insert(tk.END, veredicto + "\n", (tag, "linea"))
            resultado.insert(tk.END, f"✓ {n_ok} correctos     ✗ {n_bad} con problema     ⚠ {n_warn} advertencias\n", "resumen")

            iconos = {"ok": "✓", "bad": "✗", "warn": "⚠"}
            for est, etiqueta, nombre, extra in items:
                resultado.insert(tk.END, f"{iconos[est]} {etiqueta}", (est, "linea"))
                if nombre:
                    resultado.insert(tk.END, f"  {nombre}", ("nombre", "linea"))
                resultado.insert(tk.END, "\n")
                if extra:
                    resultado.insert(tk.END, f"{extra}\n", "extra")

            resultado.config(state=tk.DISABLED)
            color = c["ACCENT_ROSE"] if n_bad else c["ACCENT_EMERALD"]
            estado.config(text=f"{n_ok} ok · {n_bad} con problema", fg=color)

        def limpiar():
            texto_entrada.delete("1.0", tk.END)
            resultado.config(state=tk.NORMAL)
            resultado.delete("1.0", tk.END)
            resultado.config(state=tk.DISABLED)
            estado.config(text="Listo para comparar", fg=c["TEXT_MUTED"])
            texto_entrada.focus_set()

        ModernButton(acciones, "Limpiar", limpiar,
                     color_bg=c["BORDER_SUBTLE"], color_hover=c["SELECT_BG"],
                     color_text=c["TEXT_PRIMARY"], icon="⌫",
                     width=112, height=38, corner_radius=8).pack(side=tk.RIGHT, padx=(8, 0))
        ModernButton(acciones, "Comparar", comparar,
                     color_bg=c["ACCENT_EMERALD"], color_hover="#047857", icon="✓",
                     width=135, height=38, corner_radius=8).pack(side=tk.RIGHT)

        texto_entrada.focus_set()

    def parsear_aviso(self, texto):
        """Lee la info recibida por el Dev.
        Devuelve (esperados, problemas):
          esperados: [(seccion, md5, nombre)]   (seccion = último encabezado terminado en ':')
          problemas: [(linea, motivo)]          líneas con un MD5 mal escrito o incompleto
        """
        patron_hash = re.compile(r"(?<![0-9A-Za-z])[0-9A-Fa-f]{32}(?![0-9A-Za-z])")
        patron_token = re.compile(r"(?<![0-9A-Za-z_])[0-9A-Za-z]{24,64}(?![0-9A-Za-z_])")
        patron_seccion = re.compile(r"^\s*([^\s:/][^:/]*?)\s*:\s*$")
        hexa = set("0123456789abcdefABCDEF")

        esperados, problemas = [], []
        seccion = ""
        for linea in texto.splitlines():
            linea = linea.strip()
            if not linea or "://" in linea:      # vacías y links no se analizan
                continue

            m = patron_hash.search(linea)
            if m:
                # El nombre es el resto de la línea (funciona con "HASH nombre", "nombre: HASH", "MD5: HASH nombre"...)
                resto = (linea[:m.start()] + " " + linea[m.end():]).strip()
                resto = re.sub(r"^md5\s*[:=\-]?\s*", "", resto, flags=re.IGNORECASE)
                nombre = resto.strip(" \t-:*=|•·()[]\"'")
                if nombre:
                    esperados.append((seccion, m.group(0).casefold(), nombre))
                else:
                    problemas.append((linea, "tiene un MD5 pero no el nombre del archivo"))
                continue

            h = patron_seccion.match(linea)
            if h:
                seccion = h.group(1).strip()
                continue

            # ¿Parece un MD5 pero está mal escrito? (faltan/sobran caracteres o hay letras no hex)
            for t in patron_token.findall(linea):
                digitos = sum(ch.isdigit() for ch in t)
                parecido = sum(ch in hexa for ch in t) / len(t) >= 0.85
                if digitos >= 6 and parecido:
                    if len(t) != 32:
                        motivo = f"'{t}' tiene {len(t)} caracteres; un MD5 tiene 32"
                    else:
                        malos = ", ".join(sorted({ch for ch in t if ch not in hexa}))
                        motivo = f"'{t}' contiene caracteres no válidos para un MD5: {malos}"
                    problemas.append((linea, motivo))
                    break
        return esperados, problemas

    def comparar_texto_md5(self, texto):
        """Compara la info recibida por el Dev contra lo analizado.
        Devuelve [(estado, etiqueta, nombre, extra)]; estado: ok | bad | warn."""
        esperados, problemas = self.parsear_aviso(texto)
        if not esperados and not problemas:
            return [("warn", "No se encontraron líneas con formato MD5 + nombre de archivo.", "", "")]
        if not self.registros:
            return [("warn", "No hay archivos analizados. Analiza primero tus archivos.", "", "")]

        items = []

        # Líneas con MD5 mal escrito: antes se ignoraban en silencio, ahora se marcan como error
        for linea, motivo in problemas:
            items.append(("bad", "MD5 CON FORMATO INVÁLIDO", linea, motivo))

        # Si un mismo archivo se analizó dos veces (misma ruta), solo cuenta el análisis más reciente
        ultimo = {}
        for r in self.registros:
            ultimo[(r["ruta"], r["nombre"].casefold())] = r
        registros = list(ultimo.values())

        por_nombre, por_hash = {}, {}
        for r in registros:
            por_nombre.setdefault(r["nombre"].casefold(), []).append(r)
            por_hash.setdefault(r["md5"], []).append(r)

        original = {n.casefold(): n for _, _, n in esperados}
        nombres_esperados = set(original)
        odt_cubiertos = set()

        for seccion, h, nombre in esperados:
            clave = nombre.casefold()
            sufijo = f" · {seccion}" if seccion else ""
            candidatos = por_nombre.get(clave, [])

            if clave.endswith(".odt"):
                odt_cubiertos.add(clave)
                if not candidatos:
                    items.append(("bad", "FALTA EL ARCHIVO .odt" + sufijo, nombre, ""))
                elif any(r["md5"] == h for r in candidatos):
                    items.append(("ok", "PRESENTE Y COINCIDE" + sufijo, nombre, ""))
                else:
                    # El MD5 del .odt no se considera error, pero la diferencia se muestra
                    detalle = f"esperado: {h.upper()}\n" + "\n".join(
                        f"obtenido: {r['md5'].upper()}  ({r['ruta']})" for r in candidatos)
                    items.append(("warn", "PRESENTE, MD5 DISTINTO (.odt no se considera error)" + sufijo,
                                  nombre, detalle))
                continue

            if not candidatos:
                if h in por_hash:
                    otros = "\n".join(f"encontrado como: {r['nombre']}  ({r['ruta']})" for r in por_hash[h])
                    items.append(("bad", "NOMBRE DIFERENTE" + sufijo, nombre, otros))
                else:
                    items.append(("bad", "FALTA" + sufijo, nombre,
                                  "No se analizó ningún archivo con ese nombre."))
                continue

            # Puede haber varios archivos con el mismo nombre (ej. el .sql suelto y el del ZIP):
            # se busca el que tenga EXACTAMENTE el MD5 esperado.
            exactos = [r for r in candidatos if r["md5"] == h]
            if exactos:
                donde = "\n".join(f"en: {r['ruta']}" for r in exactos)
                items.append(("ok", "COINCIDE" + sufijo, nombre, donde))
            else:
                detalle = f"esperado: {h.upper()}\n" + "\n".join(
                    f"obtenido: {r['md5'].upper()}  ({r['ruta']})" for r in candidatos)
                items.append(("bad", "NO COINCIDE" + sufijo, nombre, detalle))

        # Cada ZIP de la info recibida debe traer su .odt con el mismo nombre base
        for clave in sorted(n for n in nombres_esperados if n.endswith(".zip")):
            odt = clave[:-4] + ".odt"
            nombre_odt = original[clave][:-4] + ".odt"
            if odt in odt_cubiertos:
                continue
            if odt in por_nombre:
                items.append(("ok", "ODT DEL PAQUETE PRESENTE (sin MD5 en la info recibida)",
                              por_nombre[odt][0]["nombre"], ""))
            else:
                items.append(("bad", "FALTA EL ARCHIVO .odt", nombre_odt, "Se esperaba junto al ZIP."))

        # Archivos analizados que el Dev no mencionó
        for r in registros:
            k = r["nombre"].casefold()
            if k in nombres_esperados or k.endswith(".odt"):
                continue
            items.append(("warn", "NO VIENE EN LA INFO RECIBIDA", r["nombre"], f"en: {r['ruta']}"))

        return items

    def exportar_resultados(self):
        contenido = self.txt_resultados.get(1.0, tk.END).strip()
        if not contenido:
            messagebox.showwarning("Advertencia", "No hay resultados para exportar.")
            return

        ruta_guardado = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Archivos de texto", "*.txt"), ("Todos los archivos", "*.*")],
            title="Guardar resultados como"
        )

        if ruta_guardado:
            try:
                with open(ruta_guardado, "w", encoding="utf-8") as f:
                    f.write(contenido)
                messagebox.showinfo("Éxito", "Resultados exportados correctamente.")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo guardar el archivo:\n{e}")


if __name__ == "__main__":
    try:
        activar_dpi_awareness()  # Debe ir ANTES de crear la ventana
        try:
            from tkinterdnd2 import TkinterDnD   # opcional: habilita arrastrar y soltar
            root = TkinterDnD.Tk()
        except Exception:
            root = tk.Tk()
        app = AplicadorHashApp(root)
        root.mainloop()
    except KeyboardInterrupt:
        print("\n[!] Aplicación detenida por el usuario en la terminal.")
    except Exception as e:
        print(f"\n[!] Ocurrió un error inesperado: {e}")