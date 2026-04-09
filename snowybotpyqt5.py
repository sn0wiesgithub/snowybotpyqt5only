import sys
import subprocess
import pkg_resources

# -------------------------------
# AUTO INSTALL REQUIREMENTS
# -------------------------------
required = {"PyQt5", "PyQtWebEngine"}
installed = {pkg.key for pkg in pkg_resources.working_set}

missing = required - installed

if missing:
    print(f"📦 Installing missing packages: {missing}")
    try:
        subprocess.check_call([
            sys.executable,
            "-m",
            "pip",
            "install",
            *missing,
            "--break-system-packages"
        ])
    except Exception as e:
        print(f"❌ Failed to install packages: {e}")
        sys.exit(1)

# -------------------------------
# IMPORTS AFTER INSTALL
# -------------------------------
import math
import getpass
import os
import json
import time

from PyQt5.QtWidgets import QApplication, QVBoxLayout, QWidget
from PyQt5.QtWebEngineWidgets import QWebEngineView
from PyQt5.QtCore import QUrl, QTimer


os.environ["QTWEBENGINE_CHROMIUM_FLAGS"] = "--log-level=3 --disable-gpu"

USERNAME = "smoker"
PASSWORD = "supersnowzy"
URL = "https://just-dice.com"

STATE_FILE = "bot_state.json"


def save_state(data):
    try:
        with open(STATE_FILE, "w") as f:
            json.dump(data, f)
    except Exception as e:
        print(f"⚠️ Failed to save state: {e}")


def load_state():
    try:
        with open(STATE_FILE, "r") as f:
            return json.load(f)
    except:
        return None


class RunBot:
    def __init__(self):
        self.app = QApplication(sys.argv)

        self.view = QWebEngineView()

        layout = QVBoxLayout()
        layout.addWidget(self.view)

        container = QWidget()
        container.setLayout(layout)
        container.resize(1920, 1080)
        container.hide()

        self.view.load(QUrl(URL))
        self.view.hide()

        print("✅ Page loading...")
        print("⏳ Waiting 35 seconds (initial load)...")

        QTimer.singleShot(35000, self.after_load)

        self.app.exec()

    def after_load(self):
        print("⏳ Initial load complete → starting bot")
        self.handle_popup()

    def handle_popup(self):
        print("🔧 Checking for popup...")

        script = """
        (function() {
            var popup = document.querySelector(".fancybox-close");
            if (popup) {
                popup.click();
                return true;
            }
            return false;
        })();
        """

        self.view.page().runJavaScript(script, self.after_popup_check)

    def after_popup_check(self, popup_found):
        if popup_found:
            print("✅ Popup found and closed")
        else:
            print("ℹ️ No popup found")

        print("🔓 Opening login panel...")
        self.open_login_panel()

    def open_login_panel(self):
        script = """
        (function() {
            let links = document.querySelectorAll("a");
            for (let i = 0; i < links.length; i++) {
                if (links[i].innerText.trim() === "Account") {
                    let evt = new MouseEvent('click', {bubbles: true});
                    links[i].dispatchEvent(evt);
                    return true;
                }
            }
            return false;
        })();
        """

        self.view.page().runJavaScript(script, self.after_open_attempt)

    def after_open_attempt(self, clicked):
        print("🔎 Waiting for login panel...")
        QTimer.singleShot(1500, self.wait_for_login_panel)

    def wait_for_login_panel(self):
        script = """
        (function() {
            return !!document.querySelector("#myuser");
        })();
        """
        self.view.page().runJavaScript(script, self.handle_panel_result)

    def handle_panel_result(self, ready):
        if ready:
            print("✅ Login panel detected")
            print("⏳ Waiting 10 seconds before login...")
            QTimer.singleShot(10000, self.fill_username)
        else:
            QTimer.singleShot(1500, self.wait_for_login_panel)

    def fill_username(self):
        safe_user = json.dumps(USERNAME)
        self.view.page().runJavaScript(
            f'document.querySelector("#myuser").value={safe_user};'
        )
        QTimer.singleShot(1000, self.fill_password)

    def fill_password(self):
        safe_pass = json.dumps(PASSWORD)
        self.view.page().runJavaScript(
            f'document.querySelector("#mypass").value={safe_pass};'
        )
        QTimer.singleShot(1000, self.click_login)

    def click_login(self):
        print("🚀 Clicking login...")
        self.run_js_click("#myok")

        print("🔎 Waiting for login success...")
        QTimer.singleShot(2000, self.wait_for_login_success)

    def wait_for_login_success(self):
        script = """
        (function() {
            return !!document.querySelector("#a_lo");
        })();
        """
        self.view.page().runJavaScript(script, self.check_login_success)

    def check_login_success(self, ready):
        if ready:
            print("✅ Login successful → waiting 35s for balance sync...")
            QTimer.singleShot(35000, self.wait_for_balance)
        else:
            QTimer.singleShot(2000, self.wait_for_login_success)

    def wait_for_balance(self):
        self.get_value("#pct_balance", self.check_balance_ready)

    def check_balance_ready(self, value):
        if value is not None and value > 0:
            print(f"✅ Balance detected ({value}) → starting betting")
            self.state = load_state()
            self.init_betting(str(value))
        else:
            print("⏳ Waiting for valid balance...")
            QTimer.singleShot(2000, self.wait_for_balance)

    def init_betting(self, raw_bal):
        whiskers = float(raw_bal)

        if self.state and "last_balance" in self.state:
            diff = whiskers - self.state["last_balance"]
            print(f"🔄 Last bet result after reload: {diff:.8f}")

        self.whiskers = whiskers
        self.tabby = round(whiskers / 144000, 8)

        if self.tabby == 0:
            QTimer.singleShot(2000, self.wait_for_balance)
            return

        self.purr = 49.5
        self.tens = self.tabby * 10
        self.sevens = self.tabby * 6.9
        self.eights = self.tabby * 7.9
        self.mighty = math.floor(whiskers / self.tens) * self.tens

        self.last_balance = whiskers
        self.last_change_time = time.time()

        if self.state:
            self.cat = self.state["cat"]
            self.felix = self.state["felix"]
            self.orgy = self.state["orgy"]
            self.shadow = self.state["shadow"]
            self.smokey = self.state["smokey"]
            self.fart = self.state["fart"]
        else:
            self.cat = self.tabby
            self.fart = 1
            self.shadow = whiskers
            self.smokey = whiskers
            self.felix = float(self.mighty)
            self.orgy = float(self.mighty)

        print(f"🐾 Balance: {whiskers:.8f} | Bet: {self.cat:.8f}")

        self.run_js_click("#b_min")

        self.timer = QTimer()
        self.timer.timeout.connect(self.bet_step)
        self.timer.start(200)

    def bet_step(self):
        self.get_value("#pct_balance", self.process_bet)

    def process_bet(self, actual_bal):
        if actual_bal is None:
            return

        if actual_bal != self.last_balance:
            self.last_balance = actual_bal
            self.last_change_time = time.time()

        if time.time() - self.last_change_time > 120:
            save_state({
                "cat": self.cat,
                "felix": self.felix,
                "orgy": self.orgy,
                "shadow": self.shadow,
                "smokey": self.smokey,
                "fart": self.fart,
                "last_balance": self.last_balance
            })
            self.reload_page()
            return

        if ((self.shadow == actual_bal) or (self.smokey == actual_bal)):
            current_jasper = actual_bal
            self.mighty = math.floor(current_jasper / self.tens) * self.tens

            if current_jasper >= (self.orgy + (self.tens * self.fart)):
                self.cat = float(self.tabby)
                self.fart = 1
                self.felix = float(self.mighty)
                self.orgy = float(self.mighty)

            if (current_jasper > (self.mighty + self.sevens)) and (current_jasper < (self.mighty + self.eights)) and current_jasper > self.felix:
                self.cat *= 2
                self.felix = float(current_jasper)

            if (current_jasper > (self.mighty + self.sevens)) and (current_jasper < (self.mighty + self.eights)) and current_jasper < self.felix:
                self.cat *= 2
                self.fart = 0
                self.felix = float(current_jasper)

            print(f"📈 Bal: {actual_bal:.8f} | Profit: {actual_bal - self.whiskers:.8f} | Bet: {self.cat:.8f}")

            self.set_value("#pct_chance", self.purr)
            self.set_value("#pct_bet", f"{self.cat:.8f}")

            self.shadow = round(current_jasper + self.cat, 8)
            self.smokey = round(current_jasper - self.cat, 8)

            save_state({
                "cat": self.cat,
                "felix": self.felix,
                "orgy": self.orgy,
                "shadow": self.shadow,
                "smokey": self.smokey,
                "fart": self.fart,
                "last_balance": self.last_balance
            })

            self.run_js_click("#a_lo")

    def reload_page(self):
        self.timer.stop()
        self.view.load(QUrl(URL))
        QTimer.singleShot(35000, self.after_load)

    def get_value(self, selector, callback):
        script = f'''
        (function() {{
            let el = document.querySelector("{selector}");
            if (!el) return null;
            let val = Number(el.value);
            return isNaN(val) ? null : val;
        }})();
        '''
        self.view.page().runJavaScript(script, callback)

    def set_value(self, selector, value):
        script = f'''
        var el = document.querySelector("{selector}");
        if(el) el.value = "{value}";
        '''
        self.view.page().runJavaScript(script)

    def run_js_click(self, selector):
        script = f'''
        var el = document.querySelector("{selector}");
        if(el) el.click();
        '''
        self.view.page().runJavaScript(script)


if __name__ == "__main__":
     RunBot()