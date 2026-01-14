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

campana = 'college_importaciones'

# Obtener fecha en formato requerido
mexico_city_tz = pytz.timezone('America/Mexico_City')
ahora = datetime.now(mexico_city_tz)
fecha_inicio = ahora.replace(day=1).strftime('%Y-%m-%d')
hora_actual = ahora.time()
fecha_semana = (ahora - timedelta(days=7)).strftime('%Y-%m-%d')

# ======================== FUNCIONES PRINCIPALES ========================

def main_asignar(usuario, contrasena, campana, punto_carga):
    driver = configurar_driver_chrome(punto_carga)

    try:
        archivo_excel = obtener_xlsx_mas_reciente(punto_carga)
        print(f"📄 Archivo detectado: {archivo_excel}")

        agentes = pd.read_excel(archivo_excel)
        agentes = agentes.replace(' ', '', regex=True)

        iniciar_sesion(driver, URL_PAGINA, usuario, contrasena)
        descargar_reportes(driver, agentes, campana)

    except Exception as e:
        print(f"❌ Error en asignación: {e}")

    finally:
        driver.quit()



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
    


#________________________________Funcion para Agregar Agentes________________________________________________

def agregarAgentes(driver, agentes_df):

    agentes_no_encontrados = []  # 👈 aquí guardamos los que fallen

    for i in range(len(agentes_df)):
        valor_agente = str(agentes_df.iloc[i, 0])
        print(f"🔁 Procesando agente {i + 1}/{len(agentes_df)} ➜ {valor_agente}")

        campo_filtro = WebDriverWait(driver, 30).until(
            EC.visibility_of_element_located((
                By.XPATH,
                '//*[@id="adm_form_campaign_members_panel_selector_popup_search_text"]'
            ))
        )

        campo_filtro.clear()
        campo_filtro.send_keys(valor_agente)
        print("⌨️ Agente escrito en buscador")

        time.sleep(.5)

        WebDriverWait(driver, 30).until(
            EC.visibility_of_element_located((
                By.XPATH,
                '//*[@id="adm_form_campaign_members_panel_selector_popup_search_start"]'
            ))
        ).click()
        print("🔍 Buscando agente...")

        time.sleep(.3)

        try:
            elemento = WebDriverWait(driver, .8).until(
                EC.element_to_be_clickable((
                    By.ID,
                    f"adm_form_campaign_members_panel_selector_popup_grid_list_opt_member_{valor_agente}"
                ))
            )

            driver.execute_script("arguments[0].click();", elemento)
            print(f"✅ Agente agregado: {valor_agente}")

            time.sleep(.6)

        except TimeoutException:
            print(f"⚠️ Agente NO encontrado, se omite: {valor_agente}")
            agentes_no_encontrados.append(valor_agente)  # 👈 guardar
            continue

    # 🔁 convertir lista a DataFrame
    df_no_encontrados = pd.DataFrame(
        agentes_no_encontrados,
        columns=["agente_no_encontrado"]
    )

    return df_no_encontrados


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
def esperar_overlay(driver, timeout_aparicion=10, timeout_desaparicion=60):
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


#=======================================Funcion para Agregar Agentes ==========================================
def descargar_reportes(driver, agentes_df,campana):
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

        #🟢 Paso 1: escribir campaña 
        campo_filtro = WebDriverWait(driver, 30).until(
            EC.visibility_of_element_located((By.XPATH, '//*[@id="conf_filter_text"]'))
        )
        campo_filtro.send_keys(campana) 
        print("⌨️ Filtro de campaña escrito")
        time.sleep(.4)
        # 🟢 Paso 2: ejecutar búsqueda
        WebDriverWait(driver, 30).until(
            EC.visibility_of_element_located((By.XPATH, '//*[@id="conf_filter_button"]/i'))
        ).click()
        print("🔍 Buscando campaña...")
        esperar_overlay(driver)

        # 🟢 Paso 3: abrir campaña Exacta
        
        campana_lower = campana.lower()
        elemento = WebDriverWait(driver, 30).until(
            EC.element_to_be_clickable((
                By.XPATH,
                f"//*[@id='conf_view_grid']//tr[@row_id='{campana_lower}@utel']"
            ))
        )
        ActionChains(driver).double_click(elemento).perform()
        print(f"✅ Campaña '{campana}' abierta")

        esperar_overlay(driver)

        WebDriverWait(driver, 30).until(
            EC.visibility_of_element_located((By.XPATH, '//*[@id="conf_application_actions"]/li[1]/ul/li[4]'))
        ).click()
        print("👥 Sección de Miembros abierta")

        esperar_overlay(driver)

        WebDriverWait(driver, 30).until(
            EC.visibility_of_element_located((By.XPATH, '//*[@id="adm_form_campaign_members_add_member"]'))
        ).click()
        print("➕ Agregar miembros")

        esperar_overlay(driver)

        #======================Agregar miembros=========================
    
        df_partes = dividir_dataframe(agentes_df)

        for idx, df_parte in enumerate(df_partes, start=1):
            print(f"\n📦 Procesando parte {idx}/{len(df_partes)} - Filas: {len(df_parte)}")

            df_Rechazados = agregarAgentes(driver, df_parte)

            # 🚫 Ningún agente de esta parte fue agregado
            if len(df_Rechazados) == len(df_parte):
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

            # 💾 Guardar solo si hubo al menos uno agregado
            WebDriverWait(driver, 30).until(
                EC.element_to_be_clickable((
                    By.XPATH,
                    '//*[@id="adm_form_campaign_members_panel_selector_popup_confirm"]'
                ))
            ).click()
            print("💾 Guardando selección de agentes...")

            time.sleep(4)

            WebDriverWait(driver, 30).until(
                EC.element_to_be_clickable((
                    By.XPATH,
                    '//*[@id="adm_form_campaign_members_save"]'
                ))
            ).click()

            print(f"✅ Parte {idx} guardada correctamente 🎉")

        # ⏳ Final del proceso
        esperar_overlay(driver)
        print("🕒 Proceso finalizado, esperando...")
        time.sleep(30)
        
    except Exception as e:
        print(f"❌ Error durante la descarga: {e}")
        print("📸 Capturando screenshot del error...")
        driver.save_screenshot("error_dashboard.png")
        raise


# ======================== EJECUCIÓN ========================
