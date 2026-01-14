import os
import time
import pytz
from datetime import datetime, timedelta
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import TimeoutException



# ======================== CONFIGURACIÓN ========================
URL_PAGINA = ''

campana = 'Ventas_Consultivas_Whatsapp'

# Obtener fecha en formato requerido
mexico_city_tz = pytz.timezone('America/Mexico_City')
ahora = datetime.now(mexico_city_tz)
fecha_inicio = ahora.replace(day=1).strftime('%Y-%m-%d')
hora_actual = ahora.time()
fecha_semana = (ahora - timedelta(days=7)).strftime('%Y-%m-%d')

# ======================== FUNCIONES PRINCIPALES ========================

def main_eliminar(usuario, contrasena, campana, punto_carga):
    """
    Orquestador principal para ELIMINAR agentes de una campaña.
    Todo entra por parámetros (UI / CLI / Scheduler).
    """

    driver = configurar_driver_chrome(punto_carga)

    try:
        # 1️⃣ Obtener Excel más reciente con agentes a eliminar
        archivo_excel = obtener_xlsx_mas_reciente(punto_carga)
        print(f"📄 Archivo detectado: {archivo_excel}")

        agentes_df = pd.read_excel(archivo_excel)
        agentes_df = agentes_df.replace(' ', '', regex=True)

        print("✅ Excel cargado correctamente")
        print(agentes_df.head())

        # 2️⃣ Iniciar sesión
        iniciar_sesion(driver, URL_PAGINA, usuario, contrasena)

        # 3️⃣ Ejecutar flujo real de eliminación
        descargar_reportes(driver, agentes_df, campana)

        print("🎉 Eliminación de agentes finalizada correctamente")

    except Exception as e:
        print(f"❌ Error en main_eliminar(): {e}")
        driver.save_screenshot("error_main_eliminar.png")
        raise

    finally:
        driver.quit()
        print("🧹 Navegador cerrado")



#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::

def obtener_xlsx_mas_reciente(carpeta):
    archivos = [
        os.path.join(carpeta, f)
        for f in os.listdir(carpeta)
        if f.endswith(".xlsx")
    ]

    if not archivos:
        raise FileNotFoundError("❌ No se encontraron archivos XLSX en la carpeta")

    return max(archivos, key=os.path.getctime)
    

#____________________________Configuracion de Driver________________________________
def configurar_driver_chrome(download_path: str, headless: bool = False):
    os.makedirs(download_path, exist_ok=True)

    options = ChromeOptions()
    options.add_experimental_option("prefs", {
        "download.default_directory": download_path,
        "download.prompt_for_download": False,
        "plugins.always_open_pdf_externally": True,
        "profile.default_content_setting_values.notifications": 2
    })

    if headless:
        options.add_argument("--headless=new")

    options.add_argument("--disable-gpu")   
    options.add_argument("--no-sandbox")
    options.add_argument("--start-maximized")

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)

    return driver

################################ Funcion para Iniciar Navegador ########################################## 
def iniciar_sesion(driver, url: str, usuario: str, contrasena: str):
    print("🔐 Abriendo URL de login...")
    driver.get(url)

    WebDriverWait(driver, 15).until(
        EC.element_to_be_clickable((By.ID, 'username'))
    ).send_keys(usuario)

    driver.find_element(By.ID, 'submitButton').click()

    WebDriverWait(driver, 15).until(
        EC.element_to_be_clickable((By.ID, 'password'))
    ).send_keys(contrasena)

    driver.find_element(By.ID, 'submitButton').click()

    print("✅ Sesión iniciada")
    time.sleep(15)


#=====================================Funcion esperar Overlay=============================================
def esperar_overlay(driver, timeout_aparicion=10, timeout_desaparicion=120):
    try:
        # ⏳ Esperar aparición del overlay
        WebDriverWait(driver, timeout_aparicion).until(
            EC.visibility_of_element_located((By.ID, "conf_view_waiting"))
        )
        print("⏳ Overlay detectado, esperando procesamiento...")

        # ⏳ Esperar desaparición del overlay
        WebDriverWait(driver, timeout_desaparicion).until(
            EC.invisibility_of_element_located((By.ID, "conf_view_waiting"))
        )
        print("✅ Overlay cerrado, proceso backend finalizado")

    except TimeoutException:
        print("⚠️ Overlay no detectado o tiempo excedido")

# ==============================Funcion para detectar y obtener mensaje de error=================================
def obtener_error_backend(driver, timeout=5):
    try:
        mensaje = WebDriverWait(driver, timeout).until(
            EC.visibility_of_element_located(
                (By.XPATH, '//*[@id="conf_form_message"]//label[@class="messageText"]')
            )
        )
        return mensaje.text
    except TimeoutException:
        return None

#=================================funcion de errores (Log)=============================================
def log_error(mensaje):
    with open("errores_guardado.log", "a", encoding="utf-8") as f:
        f.write(f"{datetime.now()} - {mensaje}\n")

#=============================== Función guardar cambios con validación y reintentos ========================
def guardar_cambios(driver, intento=1, max_intentos=3):
    print(f"💾 Intento {intento} de guardar cambios")

    # Click en Guardar
    WebDriverWait(driver, 30).until(
        EC.element_to_be_clickable((By.XPATH, '//*[@id="adm_form_campaign_members_save"]'))
    ).click()

    time.sleep(1)

    # Esperar backend (overlay)
    esperar_overlay(driver)

    # Evaluar estado final
    error = obtener_error_backend(driver)

    if not error:
        print("✅ Cambios guardados correctamente")
        return True

    # ❌ Error detectado
    print(f"🚨 Error backend: {error}")
    log_error(error)

    # Cerrar mensaje de error
    try:
        WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, "conf_form_message_close"))
        ).click()
        print("❎ Mensaje de error cerrado")
    except:
        pass

    if intento < max_intentos:
        print("🔁 Reintentando guardado...")

        return guardar_cambios(driver, intento + 1, max_intentos)

    print("❌ Guardado fallido después de múltiples intentos")
    return False

#________________________________Funcion para Eliminar Agentes________________________________________________

def EliminarAgentes(driver, agentes_df):

    agentes_no_encontrados = []  # 👈 aquí guardamos los que fallen

    for i in range(len(agentes_df)):
        valor_agente = str(agentes_df.iloc[i, 0])
        print(f"🔁 Procesando agente {i + 1}/{len(agentes_df)} ➜ {valor_agente}")

        # 🟢 Paso 1: activar el campo de búsqueda de agentes
        WebDriverWait(driver, 30).until(
            EC.visibility_of_element_located((By.XPATH, '//*[@id="adm_form_campaign_members_search_text"]'))
        ).click()
        print("🔍 Campo de búsqueda activado")

        # 🟢 Paso 2: obtener el input donde se escribe el agente
        campo_filtro = WebDriverWait(driver, 30).until(
            EC.visibility_of_element_located((
                By.XPATH,
                '//*[@id="adm_form_campaign_members_search_text"]'
            ))
        )
        print(f"👤 Agente a eliminar: {valor_agente}")

        # 🟢 Paso 4: limpiar el campo y escribir el agente
        campo_filtro.clear()
        campo_filtro.send_keys(valor_agente)
        print("⌨️ Agente escrito en buscador")

        time.sleep(.5)

        # 🟢 Paso 5: ejecutar la búsqueda
        WebDriverWait(driver, 30).until(
            EC.visibility_of_element_located((By.XPATH, '//*[@id="adm_form_campaign_members_search_start"]/i'))
        ).click()
        print("🔎 Buscando agente para eliminación...")

        time.sleep(.3)
        valor_agente_lower = valor_agente.lower()
        try:
            WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable(
                    (By.XPATH, f"//input[@id='opt_user_{valor_agente_lower}']")
                )
            ).click()
            print(f"✅ Agente agregado: {valor_agente}")

            time.sleep(.6)

        except TimeoutException:
            print(f"⚠️ Agente NO encontrado, se omite: {valor_agente}")
            continue

    # 🔁 convertir lista a DataFrame
    df_no_encontrados = pd.DataFrame(
        agentes_no_encontrados,
        columns=["agente_no_encontrado"]
    )

    return df_no_encontrados

#================================Dividir DataFrame=====================================================

def dividir_dataframe(df, tamano=200):
    """
    Divide un DataFrame en partes de 'tamano' filas.
    
    :param df: DataFrame de pandas
    :param tamano: número máximo de filas por bloque (default 200)
    :return: lista de DataFrames
    """
    if len(df) <= tamano:
        return [df]

    return [
        df.iloc[i:i + tamano]
        for i in range(0, len(df), tamano)
    ]


#=======================================Funcion para Eliminar Agentes ==========================================
def descargar_reportes(driver, agentes_df, campana):
    try:
        print("🚀 Iniciando descarga de reportes...")
        driver.switch_to.default_content()

        print("⏳ Esperando a que desaparezca el loading...")
        WebDriverWait(driver, 30).until(
            EC.invisibility_of_element_located((By.CLASS_NAME, 'loadingWaitingOverlay'))
        )

        dashboard_btn = WebDriverWait(driver, 30).until(
            EC.element_to_be_clickable((By.ID, 'dashboard_apps_selector_title'))
        )
        driver.execute_script("arguments[0].click();", dashboard_btn)
        print("📊 Dashboard seleccionado ✅")

        WebDriverWait(driver, 30).until(
            EC.visibility_of_element_located((By.XPATH, '//*[@id="dashboard_apps_menu"]/div[1]/li[3]/a'))
        ).click()
        print("📁 Administración abierta ✅")
        
        esperar_overlay(driver)

        #===================ESCRIBIR CAMPAÑA===================

        # 🟢 Paso 1: escribir campaña 
        campo_filtro = WebDriverWait(driver, 30).until(
            EC.visibility_of_element_located((By.ID, "conf_filter_text"))
        )
        campo_filtro.clear()
        campo_filtro.send_keys(campana)
        print("⌨️ Filtro de campaña escrito")

        # 🟢 Paso 2: ejecutar búsqueda
        WebDriverWait(driver, 30).until(
            EC.element_to_be_clickable((By.XPATH, '//*[@id="conf_filter_button"]/i'))
        ).click()
        print("🔍 Buscando campaña...")

        esperar_overlay(driver)

        campana_lower = campana.lower()
        fila = WebDriverWait(driver, 30).until(
            EC.element_to_be_clickable((
                By.XPATH,
                f"//*[@id='conf_view_grid']//tr[@row_id='{campana_lower}@utel']"
            ))
        )
        ActionChains(driver).double_click(fila).perform()        
        print(f"✅ Campaña '{campana}' abierta")

        esperar_overlay(driver)

        WebDriverWait(driver, 30).until(
            EC.visibility_of_element_located((By.XPATH, '//*[@id="conf_application_actions"]/li[1]/ul/li[4]'))
        ).click()
        print("👥 Sección de Miembros abierta")
        esperar_overlay(driver)

        # ======================quitar miembros=========================

        df_partes = dividir_dataframe(agentes_df)
        for idx, df_parte in enumerate(df_partes, start=1):
            print(f"\n📦 Procesando parte {idx}/{len(df_partes)} - Filas: {len(df_parte)}")

            df_Rechazados = EliminarAgentes(driver, agentes_df)

            if len(df_Rechazados) == len(agentes_df):
                print(
                    f"❌ Parte {idx}: Ninguno de los {len(df_parte)} agentes fue encontrado "
                    f"y agregado a la campaña."
                )
                print("🛑 No hay cambios que guardar. Se cierra el navegador.")
                driver.quit()
                return
            
            # ℹ️ Caso parcial
            if len(df_Rechazados) > 0:
                print(
                    f"⚠️ Parte {idx}: "
                    f"{len(df_Rechazados)} agentes no fueron encontrados y no se agregaron."
                )

            # 🟢 Paso 7: click en la acción de eliminar
            WebDriverWait(driver, 30).until(
                EC.visibility_of_element_located((By.XPATH, '//*[@id="adm_form_campaign_membersBatchesActions_actions_delete_batch"]/i'))
            ).click()
            print("🗑️ Click en botón Borrar")

            # 🟢 Paso 8: confirmar eliminación en el popup
            WebDriverWait(driver, 30).until(
                EC.visibility_of_element_located((By.XPATH, '//*[@id="popupYes"]'))
            ).click()
            print("⚠️ Confirmación aceptada: Sí")
            

            # 🟢 Paso 9: guardar cambios de forma robusta
            resultado = guardar_cambios(driver)

            esperar_overlay(driver)
            print(f"✅ Parte {idx} guardada correctamente 🎉")

            if resultado:
                print("🎉 Proceso finalizado correctamente")
            else:
                print("🚨 Proceso finalizado con errores, revisar log")

        print("🧠 Script finalizado de forma controlada")

    except Exception as e:
        print(f"❌ Error durante la descarga: {e}")
        print("📸 Capturando screenshot del error...")
        driver.save_screenshot("error_dashboard.png")
        raise


# ======================== EJECUCIÓN ========================
