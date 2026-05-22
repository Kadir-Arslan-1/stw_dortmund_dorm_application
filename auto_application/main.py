from selenium import webdriver
from selenium.common import NoSuchElementException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import time
from datetime import datetime

# ---------- CONFIG ----------
START_URL = "https://www.stwdo.de/wohnen/aktuelle-wohnangebote/"

WAIT_TIME = 4

# prepare the form with given data:
# what are asked at the personal-formular:
person = {
    "anrede": "",
    "vorname": "",
    "nachname": "",
    "email": "",
    "telefon": "",
    "mobil": "",
    "geburtsdatum": "",
    "staatsangehoerigkeit": "",
    "semester": "",
    "jahr": "",
    "anzahl_semester": "",
    "hochschule": "",
}



# start driver:
options = Options()
# run without opening window:
options.add_argument("--headless=new")
# chrome’s security sandbox and Screen options:
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--disable-gpu")
options.add_argument("--window-size=1920,1080")
options.add_argument("--disable-blink-features=AutomationControlled")

# upload the options to the driver
driver = webdriver.Chrome(options=options)
# wait = WebDriverWait(driver, WAIT_TIME)


def run_application_process():
    print(f"Starting run at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    driver = webdriver.Chrome(options=options)

    wait = WebDriverWait(driver, WAIT_TIME)
    driver.get(START_URL)

    # try to find the expose and click on it:
    try:
        # wait until at least one offer appears in the list
        haus_expose = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "#residential-offer-list .teaser.js-link-area"))
        )
        driver.execute_script("arguments[0].scrollIntoView(true);", haus_expose)
        time.sleep(0.5)
        driver.execute_script("arguments[0].click();", haus_expose)
        print("Exposé clicked successfully.")
    except Exception as e:
        print(f"Could not find or click exposé: {e}")
        driver.save_screenshot("/root/auto_application/logs/error_screenshot.png")
        driver.quit()
        return

    # switch to new tab after clicking on the expose:
    time.sleep(2)
    if len(driver.window_handles) > 1:
        driver.switch_to.window(driver.window_handles[-1])

    # wait for the form to appear
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "form.application-form")))

    # Filling the form with the given personal information:

    # Sometimes we have to type directly:
    def safe_type(selector, text):
        try:
            box = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
            box.clear()
            box.send_keys(text)
        except Exception as e:
            print(f"Could not type in {selector}: {e}")

    # Sometimes we have to choose an option from dropdowns (radio buttons):
    def select_by_typing(input_selector, value):
        try:
            box = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, input_selector)))
            box.send_keys(value)
            box.send_keys(Keys.ENTER)
        except Exception as e:
            print(f"Could not select {value} in {input_selector}: {e}")

    # dropdowns:
    select_by_typing("input#salutation", person["anrede"])
    select_by_typing("input#formly_2_select_nationality_2", person["staatsangehoerigkeit"])
    select_by_typing("input#formly_3_select_startOfSemester_0", person["semester"])
    select_by_typing("input#formly_4_select_stwdo_university_0", person["hochschule"])

    # --- Text fields ---
    safe_type("input#firstName", person["vorname"])
    safe_type("input#lastName", person["nachname"])
    safe_type("input#email", person["email"])
    safe_type("input#phone-number", person["telefon"])
    safe_type("input#formly_2_input_$$_mobile_number_$$_0", person["mobil"])
    safe_type("input#formly_2_input_$$_date_of_birth_$$_1", person["geburtsdatum"])
    safe_type("input#formly_3_input_year_1", person["jahr"])
    safe_type("input#formly_3_input_numberOfSemester_2", person["anzahl_semester"])

    # it asks for special rooms: answer nein !
    try:
        nein_radio = driver.find_element(By.ID, "formly_5_radio_stwdo_angewiesen_auf_rollstuhlgerechte_wohnung_0-Nein")
        driver.execute_script("arguments[0].click();", nein_radio)
    except:
        print("Could not click radio 'Nein'")

    # Checkboxes for immatrikulation and datenschutzerklärung, click for approval!.
    checkboxes = [
        "formly_6_checkbox_stwdo_immatrikulation_0",
        "formly_7_checkbox_stwdo_datenschutzhinweis_bestaetigt_0"
    ]
    for checkbox in checkboxes:
        try:
            cb = driver.find_element(By.ID, checkbox)
            driver.execute_script("arguments[0].click();", cb)
        except:
            print(f"Could not click checkbox {checkbox}")

    # submit the form:
    try:
        submit_btn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[data-cy='btn-submit']")))
        driver.execute_script("arguments[0].click();", submit_btn)
        print("Application successfully sent.")
        print(f"Finished run at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        time.sleep(300)
        driver.quit()
    except Exception as e:
        print(f"Could not submit the form: {e}")

    time.sleep(2)
    print(f"Finished run at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    driver.quit()


def main():
    run_application_process()


if __name__ == "__main__":
    main()