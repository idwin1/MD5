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
        # 1. VALIDA SI EXISTE: Intenta importar la librería
        importlib.import_module(lib)
    except ImportError:
        # 2. SI NO EXISTE: Llama a pip para instalarla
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

# =====================================================================
# VALIDACIÓN ESPECIAL PARA TKINTER (La interfaz gráfica)
# =====================================================================
try:
    # Intenta validar si existe tkinter
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox
except ImportError:
    # Si no existe, avisa cómo solucionarlo (pip NO puede instalar tkinter)
    print("\n[!] ERROR CRÍTICO: No se encontró la librería 'tkinter'.")
    print("    Tkinter no se puede instalar con 'pip'.")
    print("    - En Windows: Ejecuta el instalador de Python de nuevo y marca 'tcl/tk and IDLE'.")
    print("    - En Linux: Ejecuta en la terminal 'sudo apt-get install python3-tk'.")
    print("    - En macOS: Instala Python desde la página oficial (python.org).\n")
    sys.exit(1)

def calcular_md5(ruta_archivo):
    """Calcula el hash MD5 de un archivo por bloques."""
    md5 = hashlib.md5()
    try:
        with open(ruta_archivo, "rb") as archivo:
            for bloque in iter(lambda: archivo.read(4096), b""):
                md5.update(bloque)
        return md5.hexdigest()
    except Exception as e:
        return f"Error: {e}"

class ModernButton(tk.Canvas):
    """Botón moderno con bordes redondeados y efectos hover."""
    def __init__(self, parent, text, command, color_bg, color_hover, color_text="white",
                 width=180, height=42, corner_radius=12, icon="", font_size=10, **kwargs):
        super().__init__(parent, width=width, height=height, bg=parent["bg"],
                         highlightthickness=0, cursor="hand2", **kwargs)
        self.text = text
        self.command = command
        self.color_bg = color_bg
        self.color_hover = color_hover
        self.color_text = color_text
        self.corner_radius = corner_radius
        self.icon = icon
        self.font_size = font_size
        self.width = width
        self.height = height
        self.is_hovered = False

        self.draw_button(color_bg)
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
        self.bind("<Button-1>", self.on_click)

    def draw_button(self, color):
        self.delete("all")
        # Quitamos el uso de sombras o `alpha` ya que Tkinter nativo no lo soporta
        self.create_rounded_rect(0, 0, self.width - 2, self.height - 2, self.corner_radius,
                                 fill=color, outline="")
        display_text = f"{self.icon}  {self.text}" if self.icon else self.text
        self.create_text((self.width - 2) / 2, (self.height - 2) / 2,
                         text=display_text, fill=self.color_text,
                         font=("Segoe UI", self.font_size, "bold"), anchor="center")

    def create_rounded_rect(self, x1, y1, x2, y2, r, **kwargs):
        # Por seguridad, eliminamos 'alpha' si alguna vez se envía por accidente en los kwargs
        kwargs.pop('alpha', None)
        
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
    def __init__(self, root):
        self.root = root
        self.root.title("MD5 Pro")
        self.root.geometry("820x550")
        self.root.minsize(750, 500)

        # Configuramos el candado de la ventana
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
                "THEME_ICON": "☀️", # Emoji de sol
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
                "THEME_ICON": "🌙", # Emoji de luna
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
        self.botones_personalizados = []
        
        # Configurar estilos base de ttk para la barra de scroll
        self.style = ttk.Style()
        try:
            self.style.theme_use('clam')
        except:
            pass

        self.construir_interfaz()
        
        self.root.bind('<Control-o>', lambda e: self.procesar_archivos())
        self.root.bind('<Control-Shift-O>', lambda e: self.procesar_carpeta())
        self.root.bind('<Control-l>', lambda e: self.limpiar_consola())
        self.root.bind('<Control-s>', lambda e: self.exportar_resultados())
        self.root.bind('<Control-t>', lambda e: self.alternar_tema())

        # Aplicar colores iniciales
        self.root.after(10, self.actualizar_colores)

    def construir_interfaz(self):
        # ==================== HEADER ====================
        self.header_frame = tk.Frame(self.root, bg=self.colors["BG_HEADER"], height=90)
        self.header_frame.pack(fill=tk.X)
        self.header_frame.pack_propagate(False)

        gradient_line = tk.Frame(self.header_frame, bg=self.colors["ACCENT_INDIGO"], height=2)
        gradient_line.pack(fill=tk.X)

        content_header = tk.Frame(self.header_frame, bg=self.colors["BG_HEADER"])
        content_header.pack(fill=tk.BOTH, expand=True, padx=25, pady=12)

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
        self.lbl_titulo.pack()

        self.lbl_subtitulo = tk.Label(textos_frame, text="• Análisis criptográfico •",
                                      font=("Segoe UI", 9),
                                      bg=self.colors["BG_HEADER"], fg="#e0e0e0", anchor="w")
        self.lbl_subtitulo.pack(pady=(2, 0))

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

        # ==================== CUERPO PRINCIPAL ====================
        self.main_body = tk.Frame(self.root, bg=self.colors["BG_MAIN"])
        self.main_body.pack(fill=tk.BOTH, expand=True, padx=25, pady=(15, 10))

        self.actions_card = tk.Frame(self.main_body, bg=self.colors["BG_CARD"], padx=15, pady=15)
        self.actions_card.pack(fill=tk.X, pady=(0, 15))

        buttons_row = tk.Frame(self.actions_card, bg=self.colors["BG_CARD"])
        buttons_row.pack(fill=tk.X)

        tk.Label(buttons_row, text="⚡ ACCIONES",
                 font=("Segoe UI", 8, "bold"), bg=self.colors["BG_CARD"],
                 fg=self.colors["TEXT_MUTED"]).pack(anchor="w", pady=(0, 10))

        buttons_container = tk.Frame(buttons_row, bg=self.colors["BG_CARD"])
        buttons_container.pack(fill=tk.X)

        self.btn_folder = ModernButton(
            buttons_container, "Carpeta", self.procesar_carpeta,
            color_bg="#6366f1", color_hover="#4f46e5", icon="📁",
            width=115, height=36, corner_radius=8
        )
        self.btn_folder.pack(side=tk.LEFT, padx=(0, 5))
        self.botones_personalizados.append(self.btn_folder)

        self.btn_files = ModernButton(
            buttons_container, "Archivos", self.procesar_archivos,
            color_bg="#6366f1", color_hover="#4f46e5", icon="📄",
            width=115, height=36, corner_radius=8
        )
        self.btn_files.pack(side=tk.LEFT, padx=5)
        self.botones_personalizados.append(self.btn_files)

        self.btn_zip = ModernButton(
            buttons_container, "ZIP", self.procesar_zip,
            color_bg="#8b5cf6", color_hover="#7c3aed", icon="📦",
            width=100, height=36, corner_radius=8
        )
        self.btn_zip.pack(side=tk.LEFT, padx=5)
        self.botones_personalizados.append(self.btn_zip)

        self.sep = tk.Frame(buttons_container, bg=self.colors["BORDER_SUBTLE"], width=1, height=25)
        self.sep.pack(side=tk.LEFT, padx=10)

        self.btn_clear = ModernButton(
            buttons_container, "Limpiar", self.limpiar_consola,
            color_bg="#e11d48", color_hover="#be123c", icon="🧹",
            width=110, height=36, corner_radius=8
        )
        self.btn_clear.pack(side=tk.LEFT, padx=10)
        self.botones_personalizados.append(self.btn_clear)

        self.btn_export = ModernButton(
            buttons_container, "Exportar", self.exportar_resultados,
            color_bg="#0891b2", color_hover="#0e7490", icon="📋",
            width=110, height=36, corner_radius=8
        )
        self.btn_export.pack(side=tk.RIGHT)
        self.botones_personalizados.append(self.btn_export)

        self.progress_frame = tk.Frame(self.main_body, bg=self.colors["BG_MAIN"])
        self.progress_frame.pack(fill=tk.X, pady=(0, 10))

        self.progress_bar = tk.Canvas(self.progress_frame, height=4, bg=self.colors["BG_MAIN"], highlightthickness=0)
        self.progress_bar.pack(fill=tk.X)
        self.progress_rect = self.progress_bar.create_rectangle(0, 0, 0, 4,
                                                                fill=self.colors["ACCENT_INDIGO"],
                                                                outline="")

        # ==================== ÁREA DE RESULTADOS ====================
        self.results_card = tk.Frame(self.main_body, bg=self.colors["BG_CARD"], padx=2, pady=2)
        self.results_card.pack(fill=tk.BOTH, expand=True)

        # Usamos Text nativo + ttk.Scrollbar para poder modificar colores de la barra
        self.txt_resultados = tk.Text(
            self.results_card,
            font=("Consolas", 10),
            bg=self.colors["SCROLL_BG"],
            fg=self.colors["SCROLL_FG"],
            insertbackground=self.colors["INSERT_BG"],
            selectbackground=self.colors["SELECT_BG"],
            selectforeground=self.colors["SELECT_FG"],
            relief="flat",
            borderwidth=0,
            highlightthickness=0,
            padx=15,
            pady=15
        )
        self.txt_resultados.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.scrollbar = ttk.Scrollbar(self.results_card, orient=tk.VERTICAL, command=self.txt_resultados.yview, style="Modern.Vertical.TScrollbar")
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.txt_resultados.config(yscrollcommand=self.scrollbar.set)
        
        self.txt_resultados.config(state=tk.DISABLED)

        self.configurar_tags_texto()
        self.crear_menu_contextual()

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
        self.txt_resultados.tag_config("file_name", foreground=self.colors["TAG_FILE_NAME"], font=("Consolas", 10, "bold"))
        self.txt_resultados.tag_config("hash_value", foreground=self.colors["TAG_HASH_VALUE"])
        self.txt_resultados.tag_config("path_value", foreground=self.colors["TAG_PATH_VALUE"])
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
                        self.icono.put("#9CA3AF", to=(x, y)) # Gris plata (Arco)
                    elif pixel == "O":
                        self.icono.put("#F59E0B", to=(x, y)) # Dorado (Cuerpo)
                    elif pixel == "C":
                        self.icono.put("#78350F", to=(x, y)) # Café oscuro (Cerradura)
            
            # Aplicamos el icono a la barra de título (True = a toda la app)
            self.root.iconphoto(True, self.icono)
        except Exception:
            pass # Si el sistema operativo no lo soporta, se queda la pluma original silenciosamente

    def alternar_tema(self):
        self.tema_actual = "light" if self.tema_actual == "dark" else "dark"
        self.colors = self.themes[self.tema_actual].copy()
        self.actualizar_colores()

    def aplicar_color_barra_titulo(self):
        """Cambia el color de la barra de título nativa en Windows (10 y 11) usando ctypes."""
        try:
            hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id())
            DWMWA_USE_IMMERSIVE_DARK_MODE = 20 # Windows 11
            DWMWA_USE_IMMERSIVE_DARK_MODE_V2 = 19 # Windows 10
            
            is_dark = 1 if self.tema_actual == "dark" else 0
            value = ctypes.c_int(is_dark)
            
            try:
                ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE, ctypes.byref(value), ctypes.sizeof(value))
            except:
                ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE_V2, ctypes.byref(value), ctypes.sizeof(value))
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

    def _aplicar_tema_recursivo(self, widget, bg_color):
        try:
            widget.configure(bg=bg_color)
        except:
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

    def agregar_resultado(self, archivo, hash_md5, ruta):
        self.txt_resultados.config(state=tk.NORMAL)
        self.txt_resultados.insert(tk.END, f"📄 {archivo}\n", "file_name")
        self.txt_resultados.insert(tk.END, f"   MD5:  {hash_md5}\n", "hash_value")
        self.txt_resultados.insert(tk.END, f"   Ruta: {ruta}\n\n", "path_value")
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

    def procesar_carpeta(self):
        carpeta = filedialog.askdirectory(title="Seleccionar carpeta para analizar")
        if not carpeta:
            return

        def process_in_thread():
            archivos_encontrados = []
            for root_dir, _, files in os.walk(carpeta):
                for file in files:
                    archivos_encontrados.append(os.path.join(root_dir, file))
            
            total = len(archivos_encontrados)
            if total == 0:
                self.root.after(0, lambda: messagebox.showinfo("Información", 
                    "No se encontraron archivos en la carpeta seleccionada."))
                return

            self.root.after(0, self._update_ui_for_processing, 
                          f"🚀 Iniciando análisis de carpeta: {carpeta}\n", total)

            for i, ruta_completa in enumerate(archivos_encontrados):
                nombre_archivo = os.path.basename(ruta_completa)
                hash_md5 = calcular_md5(ruta_completa)
                self.root.after(0, self.agregar_resultado, nombre_archivo, hash_md5, ruta_completa)
                self.root.after(0, self.actualizar_progreso, i + 1, total)

            self.root.after(0, self.actualizar_progreso, 0, 1)
            self.root.after(0, lambda: self.txt_resultados.config(state=tk.NORMAL))
            self.root.after(0, lambda: self.txt_resultados.insert(tk.END, "✅ Análisis completado.\n\n", "info"))
            self.root.after(0, lambda: self.txt_resultados.config(state=tk.DISABLED))

        threading.Thread(target=process_in_thread, daemon=True).start()

    def procesar_archivos(self):
        archivos = filedialog.askopenfilenames(title="Seleccionar archivos")
        if not archivos:
            return

        def process_in_thread():
            total = len(archivos)
            self.root.after(0, self._update_ui_for_processing, 
                          f"🚀 Iniciando análisis de {total} archivo(s) seleccionado(s)...\n\n", total)

            for i, ruta_completa in enumerate(archivos):
                nombre_archivo = os.path.basename(ruta_completa)
                hash_md5 = calcular_md5(ruta_completa)
                self.root.after(0, self.agregar_resultado, nombre_archivo, hash_md5, ruta_completa)
                self.root.after(0, self.actualizar_progreso, i + 1, total)
            
            self.root.after(0, self.actualizar_progreso, 0, 1)
            self.root.after(0, lambda: self.txt_resultados.config(state=tk.NORMAL))
            self.root.after(0, lambda: self.txt_resultados.insert(tk.END, "✅ Análisis completado.\n\n", "info"))
            self.root.after(0, lambda: self.txt_resultados.config(state=tk.DISABLED))

        threading.Thread(target=process_in_thread, daemon=True).start()

    def procesar_zip(self):
        # 1. Cambiamos askopenfilename a askopenfilenames para permitir selección múltiple
        rutas_zip = filedialog.askopenfilenames(
            title="Seleccionar archivos ZIP",
            filetypes=[("Archivos ZIP", "*.zip")]
        )
        if not rutas_zip:
            return

        def process_in_thread():
            total_zips = len(rutas_zip)
            self.root.after(0, self._update_ui_for_processing, 
                          f"📦 Iniciando análisis de {total_zips} archivo(s) ZIP...\n")
            
            # 2. Iteramos sobre cada archivo ZIP seleccionado
            for ruta_zip in rutas_zip:
                temp_dir = tempfile.mkdtemp()
                nombre_zip = os.path.basename(ruta_zip)
                
                try:
                    # PRIMERO: Calcular el hash del archivo .zip original
                    self.root.after(0, self._update_ui_for_processing, 
                                  f"📦 Analizando archivo ZIP principal: {nombre_zip}...\n")
                    
                    hash_zip_principal = calcular_md5(ruta_zip)
                    # Le agregamos una etiqueta visual para diferenciarlo del contenido
                    self.root.after(0, self.agregar_resultado, f"[ZIP PRINCIPAL] {nombre_zip}", hash_zip_principal, ruta_zip)

                    # DESPUÉS: Extraer y analizar el contenido
                    self.root.after(0, self._update_ui_for_processing, 
                                  f"📂 Extrayendo y analizando contenido de {nombre_zip}...\n")
                                  
                    with zipfile.ZipFile(ruta_zip, 'r') as zip_ref:
                        zip_ref.extractall(temp_dir)
                        
                    archivos_encontrados = []
                    for root_dir, _, files in os.walk(temp_dir):
                        for file in files:
                            archivos_encontrados.append(os.path.join(root_dir, file))
                    
                    total = len(archivos_encontrados)
                    if total == 0:
                        self.root.after(0, lambda nz=nombre_zip: self.txt_resultados.insert(
                            tk.END, f"⚠️ El ZIP '{nz}' está vacío.\n", "info"))
                        continue
                    
                    self.root.after(0, self._update_ui_for_processing, "", total)
                    
                    for i, ruta_completa in enumerate(archivos_encontrados):
                        nombre_archivo = os.path.basename(ruta_completa)
                        
                        # Generamos una ruta "limpia" para mostrar en la interfaz
                        ruta_relativa = os.path.relpath(ruta_completa, temp_dir)
                        ruta_mostrar = f"{nombre_zip} \\ {ruta_relativa}"
                        
                        hash_md5 = calcular_md5(ruta_completa)
                        self.root.after(0, self.agregar_resultado, nombre_archivo, hash_md5, ruta_mostrar)
                        self.root.after(0, self.actualizar_progreso, i + 1, total)

                except zipfile.BadZipFile:
                    self.root.after(0, lambda nz=nombre_zip: messagebox.showerror(
                        "Error", f"El archivo '{nz}' no es un ZIP válido o está dañado."))
                except Exception as e:
                    self.root.after(0, lambda e=e, nz=nombre_zip: messagebox.showerror(
                        "Error", f"Ocurrió un error al procesar el ZIP '{nz}':\n{e}"))
                finally:
                    # Limpieza obligatoria: eliminamos la carpeta temporal para no dejar basura
                    shutil.rmtree(temp_dir, ignore_errors=True)

            # Finalización global después de procesar TODOS los ZIPs
            self.root.after(0, self.actualizar_progreso, 0, 1)
            self.root.after(0, lambda: self.txt_resultados.config(state=tk.NORMAL))
            self.root.after(0, lambda: self.txt_resultados.insert(tk.END, "✅ Análisis de todos los ZIP completado.\n\n", "info"))
            self.root.after(0, lambda: self.txt_resultados.config(state=tk.DISABLED))

        threading.Thread(target=process_in_thread, daemon=True).start()
        
    def limpiar_consola(self):
        self.txt_resultados.config(state=tk.NORMAL)
        self.txt_resultados.delete(1.0, tk.END)
        self.txt_resultados.config(state=tk.DISABLED)
        self.archivos_procesados = 0
        self.lbl_contador.config(text="0 archivos")
        self.actualizar_progreso(0, 1)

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
        root = tk.Tk()
        app = AplicadorHashApp(root)
        root.mainloop()
    except KeyboardInterrupt:
        print("\n[!] Aplicación detenida por el usuario en la terminal.")
    except Exception as e:
        print(f"\n[!] Ocurrió un error inesperado: {e}")