"""
interactive_instagram_login.py - Asistente interactivo de inicio de sesión para Instagram.
Abre una ventana visible del navegador para resolver 2FA, SMS, verificación por correo o checkpoints de Instagram,
y guarda el estado de sesión resultante en instagram_storage_state.json para el motor Obscura Stealth.
"""

import os
import sys
import json
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding='utf-8')

CURRENT_DIR = Path(__file__).parent.resolve()
CREDS_FILE = Path(os.environ.get("INSTAGRAM_CREDS_FILE", str(CURRENT_DIR / "credentials.json")))
STORAGE_FILE = Path(os.environ.get("INSTAGRAM_STORAGE_STATE_FILE", str(CURRENT_DIR / "instagram_storage_state.json")))
SUCCESS_FILE = CURRENT_DIR / "instagram_login_success.txt"

if SUCCESS_FILE.exists():
    try:
        SUCCESS_FILE.unlink()
    except Exception:
        pass

print("=" * 65)
print("🔑 ASISTENTE INTERACTIVO DE INICIO DE SESIÓN - INSTAGRAM")
print("=" * 65)

creds = {}
if CREDS_FILE.exists():
    with open(CREDS_FILE, "r", encoding="utf-8") as f:
        creds = json.load(f)

username = creds.get("username") or os.environ.get("INSTAGRAM_USER", "")
password = creds.get("password") or os.environ.get("INSTAGRAM_PASS", "")

print(f"Cuenta objetivo: @{username}")
print("Abriendo navegador visible para autenticación o resolución de 2FA...")

with sync_playwright() as p:
    browser = p.chromium.launch(
        headless=False,
        args=[
            "--disable-blink-features=AutomationControlled",
            "--start-maximized"
        ]
    )
    context = browser.new_context(
        no_viewport=True,
        locale="es-ES"
    )
    page = context.new_page()
    page.goto("https://www.instagram.com/accounts/login/", wait_until="domcontentloaded", timeout=45000)
    page.wait_for_timeout(2000)

    # Aceptar cookies automáticamente
    try:
        page.evaluate("""() => {
            const btns = Array.from(document.querySelectorAll('button'));
            const b = btns.find(el => el.textContent.toLowerCase().includes('permitir') || el.textContent.toLowerCase().includes('allow all') || el.textContent.toLowerCase().includes('aceptar'));
            if (b) b.click();
        }""")
    except Exception:
        pass

    page.wait_for_timeout(1000)

    # Autocompletar credenciales si están disponibles
    if username and password:
        try:
            u_input = page.locator('input[name="username"]').first
            p_input = page.locator('input[name="password"]').first
            if u_input.count() > 0 and p_input.count() > 0:
                u_input.fill(username)
                p_input.fill(password)
                print("Credenciales autocompletadas. Haz clic en 'Iniciar sesión' o completa el 2FA si aparece.")
        except Exception as e:
            print(f"Nota: Rellena las credenciales manualmente si no se cargaron: {e}")

    print("\n⏳ Esperando a que se complete el inicio de sesión...")
    print("Completa cualquier código 2FA, verificación por SMS o desafío en la ventana.")

    # Polling hasta que la URL no sea login ni challenge y se detecte navegación autenticada
    max_wait = 180  # 3 minutos
    start_t = time.time()
    logged_in = False

    while time.time() - start_t < max_wait:
        try:
            cookies = context.cookies("https://www.instagram.com")
            has_session = any(c.get("name") == "sessionid" and c.get("value") for c in cookies)
        except Exception:
            has_session = False

        url = page.url
        in_auth_flow = (
            "/accounts/login" in url
            or "two_factor" in url
            or "challenge" in url
        )
        if has_session and not in_auth_flow:
            logged_in = True
            break

        if "instagram.com" in url and not in_auth_flow and "/accounts/onetap" not in url:
            try:
                has_nav = page.evaluate("""() => {
                    return !!document.querySelector('svg[aria-label="Direct"], svg[aria-label="Mensajes"], svg[aria-label="Messages"], svg[aria-label="Inicio"], svg[aria-label="Home"]');
                }""")
                if has_nav:
                    logged_in = True
                    break
            except Exception:
                pass
        time.sleep(1.5)

    if logged_in:
        print("\n✅ ¡Inicio de sesión detectado con éxito!")
        storage_state = context.storage_state()
        with open(STORAGE_FILE, "w", encoding="utf-8") as f:
            json.dump(storage_state, f, indent=2)
        print(f"Estado de sesión guardado en: {STORAGE_FILE}")
        with open(SUCCESS_FILE, "w", encoding="utf-8") as f:
            f.write("SUCCESS\n")
    else:
        print("\n⚠️ Tiempo de espera agotado o ventana cerrada sin completar el inicio de sesión.")

    browser.close()

print("Proceso finalizado.")
