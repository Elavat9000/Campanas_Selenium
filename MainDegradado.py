from Asignacion_de_agentes import main_asignar
from Eliminacion_Agentes import main_eliminar
import tkinter as tk
from tkinter import messagebox, filedialog
import sys
import threading

stdout_original = sys.stdout
stderr_original = sys.stderr


class ConsolaTk:
    def __init__(self, text_widget):
        self.text_widget = text_widget

    def write(self, mensaje):
        self.text_widget.insert(tk.END, mensaje)
        self.text_widget.see(tk.END)
        self.text_widget.update_idletasks()

    def flush(self):
        pass
def abrir_consola_y_ejecutar(funcion, *args):
    consola = tk.Toplevel(ventana)
    consola.title("📟 Ejecución en proceso")
    consola.geometry("700x400")
    consola.resizable(False, False)

    text_area = tk.Text(consola, bg="black", fg="lime", font=("Consolas", 10))
    text_area.pack(fill="both", expand=True)

    scroll = tk.Scrollbar(text_area)
    scroll.pack(side=tk.RIGHT, fill=tk.Y)
    text_area.config(yscrollcommand=scroll.set)
    scroll.config(command=text_area.yview)

    consola_stdout = ConsolaTk(text_area)

    def ejecutar():
        sys.stdout = consola_stdout
        sys.stderr = consola_stdout
        try:
            funcion(*args)
            print("\n✅ PROCESO FINALIZADO")
        except Exception as e:
            print(f"\n❌ ERROR: {e}")
        finally:
            sys.stdout = stdout_original
            sys.stderr = stderr_original

    threading.Thread(target=ejecutar, daemon=True).start()



punto_carga_seleccionado = ""

def crear_fondo_degradado(canvas, width, height, color_inicio, color_fin):
    r1, g1, b1 = canvas.winfo_rgb(color_inicio)
    r2, g2, b2 = canvas.winfo_rgb(color_fin)

    r_ratio = (r2 - r1) / height
    g_ratio = (g2 - g1) / height
    b_ratio = (b2 - b1) / height

    for i in range(height):
        nr = int(r1 + (r_ratio * i))
        ng = int(g1 + (g_ratio * i))
        nb = int(b1 + (b_ratio * i))
        color = f"#{nr>>8:02x}{ng>>8:02x}{nb>>8:02x}"
        canvas.create_line(0, i, width, i, fill=color)

def seleccionar_carpeta():
    global punto_carga_seleccionado
    punto_carga_seleccionado = filedialog.askdirectory()

    if punto_carga_seleccionado:
        label_ruta.config(
            text=f"📂 Punto de carga:\n{punto_carga_seleccionado}"
        )

def ejecutar_asignacion():
    usuario = entry_usuario.get()
    contrasena = entry_password.get()
    campana = entry_campana.get()

    if not usuario or not contrasena or not campana or not punto_carga_seleccionado:
        messagebox.showerror("Error", "Todos los campos y el punto de carga son obligatorios")
        return

    abrir_consola_y_ejecutar(
        main_asignar,
        usuario,
        contrasena,
        campana,
        punto_carga_seleccionado
    )


def ejecutar_eliminacion():
    usuario = entry_usuario.get()
    contrasena = entry_password.get()
    campana = entry_campana.get()

    if not usuario or not contrasena or not campana or not punto_carga_seleccionado:
        messagebox.showerror("Error", "Todos los campos y el punto de carga son obligatorios")
        return

    confirmacion = messagebox.askyesno(
        "Confirmar eliminación",
        f"¿Seguro que deseas ELIMINAR agentes de la campaña:\n\n{campana}?"
    )

    if not confirmacion:
        return
    
    abrir_consola_y_ejecutar(
        main_eliminar,
        usuario,
        contrasena,
        campana,
        punto_carga_seleccionado
    )



# ======================== UI ========================
ventana = tk.Tk()
ventana.title("Gestión de Campañas Masiva")
ventana.geometry("520x420")
ventana.resizable(False, False)

canvas = tk.Canvas(ventana, width=520, height=420, highlightthickness=0)
canvas.place(x=0, y=0)

crear_fondo_degradado(
    canvas,
    520,
    420,
    "#27ae60",   # verde oscuro
    "#ffffff"    # blanco
)

# ======================== HEADER ========================
canvas.create_text(
    260, 30,
    text="Software desarrollado por\nFrancisco Javier Cervantes Mendieta\nEsta hecho para Inconcert Selenium",
    fill="white",
    font=("Arial", 10, "bold"),
    justify="center"
)

# ======================== FORM ========================
CENTRO_X = 260

# ===== Usuario =====
canvas.create_text(
    CENTRO_X, 70,
    text="Usuario",
    fill="white",
    font=("Arial", 10, "bold"),
    anchor="center"
)

entry_usuario = tk.Entry(ventana, width=45)
canvas.create_window(
    CENTRO_X, 95,
    window=entry_usuario,
    anchor="center"
)

# ===== Contraseña =====
canvas.create_text(
    CENTRO_X, 135,
    text="Contraseña",
    fill="white",
    font=("Arial", 10, "bold"),
    anchor="center"
)

entry_password = tk.Entry(ventana, width=45, show="*")
canvas.create_window(
    CENTRO_X, 160,
    window=entry_password,
    anchor="center"
)
canvas.create_text(
    260, 405,  # centro horizontal, casi al fondo
    text="© 2026 Francisco Javier Cervantes Mendieta · Todos los derechos reservados · Versión 1.0 · UTEL",
    fill="#2c3e50",
    font=("Arial", 8),
    anchor="center"
)

# ===== Campaña =====
canvas.create_text(
    CENTRO_X, 200,
    text="Nombre de Campaña",
    fill="white",
    font=("Arial", 10, "bold"),
    anchor="center"
)

entry_campana = tk.Entry(ventana, width=45)
canvas.create_window(
    CENTRO_X, 225,
    window=entry_campana,
    anchor="center"
)

# ======================== PUNTO DE CARGA ========================
boton_carga = tk.Button(
    ventana,
    text="📂 Seleccionar Punto de Carga",
    width=35,
    command=seleccionar_carpeta
)
canvas.create_window(260, 265, window=boton_carga)

label_ruta = tk.Label(
    ventana,
    text="📂 Punto de carga: No seleccionado",
    bg="#27ae60",
    fg="white",
    wraplength=420,
    justify="center"
)
canvas.create_window(260, 300, window=label_ruta)

# ======================== ACTION ========================
boton_asignar = tk.Button(
    ventana,
    text="➕ Asignar Campaña",
    width=35,
    bg="#1e8449",
    fg="white",
    command=ejecutar_asignacion
)
canvas.create_window(260, 340, window=boton_asignar)

boton_eliminar = tk.Button(
    ventana,
    text="🗑️ Eliminar Agentes de Campaña",
    width=35,
    bg="#c0392b",
    fg="white",
    command=ejecutar_eliminacion
)
canvas.create_window(260, 375, window=boton_eliminar)



ventana.mainloop()
