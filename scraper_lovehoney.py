import pandas as pd

import time

import re

import random

import json

from selenium import webdriver

from selenium.webdriver.chrome.service import Service

from selenium.webdriver.chrome.options import Options

from selenium.webdriver.common.by import By

from selenium.webdriver.support.ui import WebDriverWait

from selenium.webdriver.support import expected_conditions as EC

from webdriver_manager.chrome import ChromeDriverManager



chrome_options = Options()

chrome_options.add_argument("--disable-blink-features=AutomationControlled")

chrome_options.add_argument("--start-maximized")



def limpiar_precio(texto):

    if not texto: return "0.00"

    # Extrae solo números y decimales

    numeros = re.findall(r'\d+[.,]\d+', texto)

    if numeros:

        return numeros[0].replace(',', '.')

    return "0.00"



def extractor_onlylove_precios_reales():

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)

    links_totales = set()

    

    try:

        driver.get("https://www.lovehoney.eu/sex-toys/dildos/")

        print("\n🚀 PASO 1: RECOLECCIÓN")

        

        while True:

            accion = input(f"👉 [{len(links_totales)} links] ENTER para capturar / 'listo': ").lower()

            if accion == 'listo': break

            links = driver.execute_script("return Array.from(document.querySelectorAll('a.pdp-link, .product-tile a')).map(a => a.href);")

            for url in links:

                if url and "/p/" in url: links_totales.add(url)

        

        biblioteca = []

        print(f"\n✅ Extrayendo datos de {len(links_totales)} productos...")



        for i, url in enumerate(list(links_totales)):

            try:

                print(f"🔎 [{i+1}/{len(links_totales)}] Procesando: {url}")

                driver.get(url)

                

                # ESPERA CRÍTICA: Esperar a que el cuerpo de la página cargue

                wait = WebDriverWait(driver, 15)

                wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))

                time.sleep(4) # Pausa de seguridad



                # --- LÓGICA DE PRECIO BLINDADA ---

                precio_final = "0.00"

                

                # INTENTO 1: Buscar precio original (tachado) si hay oferta

                for selector in [".price .list .value", ".price .non-sale-price", "span.strike-through"]:

                    try:

                        p_elem = driver.find_element(By.CSS_SELECTOR, selector)

                        if p_elem.is_displayed():

                            precio_final = limpiar_precio(p_elem.text)

                            break

                    except: continue



                # INTENTO 2: Si sigue en 0, buscar el precio estándar

                if precio_final == "0.00":

                    for selector in [".price .value", ".sales .value", "span[itemprop='price']"]:

                        try:

                            p_elem = driver.find_element(By.CSS_SELECTOR, selector)

                            if p_elem.is_displayed():

                                precio_final = limpiar_precio(p_elem.text)

                                break

                        except: continue



                # INTENTO 3: Respaldo total mediante el código fuente (Metadata JSON)

                if precio_final == "0.00":

                    try:

                        script_tag = driver.find_element(By.XPATH, "//script[@type='application/ld+json' and contains(text(), 'price')]")

                        data = json.loads(script_tag.get_attribute("innerHTML"))

                        # Algunos productos tienen una lista de ofertas, otros una sola

                        if isinstance(data, list):

                            precio_final = str(data[0]['offers']['price'])

                        else:

                            precio_final = str(data['offers']['price'])

                    except: pass



                # --- RESTO DE DATOS ---

                nombre = driver.title.split('|')[0].strip()

                

                try:

                    desc = driver.find_element(By.ID, "details-content").get_attribute("innerHTML").strip()

                except:

                    desc = f"<p>Producto {nombre} premium.</p>"



                try:

                    cats_elems = driver.find_elements(By.CSS_SELECTOR, ".breadcrumb-item a")

                    categorias = ", ".join([c.text.strip() for c in cats_elems if c.text.strip() not in ["Home", "Sex Toys"]])

                except:

                    categorias = "Vibradores"



                try:

                    img = driver.find_element(By.CSS_SELECTOR, ".primary-image, .product-main-image img").get_attribute("src")

                except: img = ""



                biblioteca.append({

                    'Name': nombre,

                    'Published': 1,

                    'Description': desc,

                    'Regular price': precio_final,

                    'Categories': categorias,

                    'Images': img,

                    'External URL': url,

                    'Status': 'publish'

                })

                print(f"   💰 Precio capturado: {precio_final}")



            except Exception as e:

                print(f"   ⚠️ Error: {e}")

                continue



        if biblioteca:

            pd.DataFrame(biblioteca).to_excel("CATALOGO_PRECIOS_REALES_FINAL.xlsx", index=False)

            print("\n✨ ¡PROCESO COMPLETADO!")



    finally:

        driver.quit()



if __name__ == "__main__":

    extractor_onlylove_precios_reales()