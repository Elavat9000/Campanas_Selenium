# 📋 Gestión de Campañas Masiva – Python + Tkinter

Aplicación de escritorio desarrollada en **Python** que permite **asignar** y **eliminar agentes de campañas** de forma masiva mediante una interfaz gráfica sencilla, intuitiva y segura.

Este software fue desarrollado por **Francisco Javier Cervantes Mendieta** y está orientado a su uso en la plataforma **I6**:  
👉 inconcertcc.com

---

## 🚀 Funcionalidades principales

- ✅ **Asignación masiva de agentes** a una campaña  
- 🗑️ **Eliminación masiva de agentes** de una campaña (con confirmación)
- 📂 Selección de **punto de carga** desde el sistema de archivos
- 📟 **Consola integrada** para visualizar el proceso en tiempo real
- 🔒 Campos protegidos para credenciales (contraseña oculta)
- 🧵 Ejecución en **hilos (threads)** para evitar bloqueos en la interfaz
- 🎨 Interfaz gráfica con **fondo degradado** y diseño limpio

---

## 🖥️ Interfaz gráfica

La aplicación cuenta con:

- Campos de entrada:
  - Usuario
  - Contraseña
  - Nombre de campaña
- Botones:
  - Seleccionar punto de carga
  - Asignar campaña
  - Eliminar agentes de campaña
- Ventana secundaria tipo consola que muestra la ejecución del proceso

---

## 🧩 Estructura del proyecto

```bash
📁 proyecto/
│
├── main.py                      # Archivo principal (interfaz gráfica)
├── Asignacion_de_agentes.py     # Lógica para asignar agentes
├── Eliminacion_Agentes.py       # Lógica para eliminar agentes
└── README.md
```

## ⚙️ Requisitos

- Python **3.8 o superior**
- Librerías estándar de Python:
  - `tkinter`
  - `threading`
  - `sys`
  - `Selenium`

> No se requieren librerías externas adicionales.

---

## ▶️ Ejecución

Desde la terminal, ubícate en la carpeta del proyecto y ejecuta:

```bash
python main.py
```
## 📝 Uso de la aplicación

1. Ingresa tu **usuario** y **contraseña**
2. Escribe el **nombre de la campaña**
3. Selecciona el **punto de carga** (carpeta con los archivos necesarios)
4. Elige una acción:
   - ➕ **Asignar Campaña**
   - 🗑️ **Eliminar Agentes de Campaña**
5. Observa el progreso en la **consola integrada**

---

## ⚠️ Validaciones y seguridad

- Todos los campos son **obligatorios**
- La eliminación de agentes requiere **confirmación**
- La ejecución se muestra en una consola separada
- Los errores se capturan y se muestran sin cerrar la aplicación

---

## 🧑‍💻 Autor

**Francisco Javier Cervantes Mendieta**  
📅 Versión: **1.0**  
🏫 UTEL  
© 2026 – Todos los derechos reservados

---

## 📌 Notas finales

Este software fue diseñado para facilitar la gestión operativa de campañas, reducir errores humanos y mejorar la eficiencia en procesos masivos.

El código está preparado para escalar fácilmente (logs, empaquetado como `.exe`, mejoras visuales o validaciones adicionales).
