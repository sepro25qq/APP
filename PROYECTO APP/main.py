import sys
import random
import os
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QLineEdit, QPushButton, 
                             QStackedWidget, QComboBox, QListWidget, QMessageBox, QFrame, QTabWidget)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QPixmap

# ==========================================
# ESTILOS QSS PREMIUM (Con Fix de Alertas)
# ==========================================
PREMIUM_STYLE = """
    QMainWindow { background-color: #050814; }
    QWidget { color: #F8FAFC; font-family: 'Segoe UI', Arial, sans-serif; }
    
    QFrame#Card { background-color: #111827; border-radius: 15px; border: 1px solid #1E293B; }
    QLabel#Titulo { color: #10B981; font-weight: bold; letter-spacing: 2px; }
    
    QLineEdit { background-color: #0F172A; border: 1px solid #334155; border-radius: 8px; padding: 10px; color: #F1F5F9; }
    QLineEdit:focus { border: 1px solid #10B981; }
    
    QPushButton { background-color: #10B981; color: #050814; border-radius: 8px; padding: 10px; font-weight: bold; }
    QPushButton:hover { background-color: #34D399; }
    QPushButton:disabled { background-color: #334155; color: #94A3B8; }
    
    QPushButton#secundarioBtn { background-color: transparent; color: #94A3B8; border: 1px solid #334155; }
    QPushButton#secundarioBtn:hover { background-color: #1E293B; color: #F8FAFC; }
    
    QPushButton#simularBtn { background-color: #2563EB; color: white; }
    QPushButton#simularBtn:hover { background-color: #3B82F6; }
    
    QComboBox { background-color: #0F172A; border: 1px solid #334155; border-radius: 8px; padding: 8px; }
    QComboBox QAbstractItemView { background-color: #0F172A; color: #F8FAFC; selection-background-color: #10B981; selection-color: #050814; }
    
    QListWidget { background-color: #0F172A; border: 1px solid #1E293B; border-radius: 10px; padding: 10px; }
    
    QTabWidget::pane { border: none; }
    QTabBar::tab { background: #0F172A; color: #94A3B8; padding: 10px 20px; border-radius: 6px; margin-right: 5px; }
    QTabBar::tab:selected { background: #10B981; color: #050814; font-weight: bold; }

    /* FIX PARA LAS ALERTAS (QMessageBox) */
    QMessageBox { background-color: #111827; border: 1px solid #334155; }
    QMessageBox QLabel { color: #F8FAFC; font-size: 14px; }
    QMessageBox QPushButton { min-width: 80px; }
"""

class BettingEngine:
    def __init__(self):
        self.users = {"admin": "1234"}
        self.saldos = {"admin": 100.0}
        self.historiales = {"admin": ["Bono inicial: +$100.00"]}
        self.current_user = None
        
        # Datos del Mundial
        self.partidos = [
            {"id": 1, "equipo1": "Argentina", "equipo2": "Francia", "cuota1": 2.75, "cuota2": 2.80},
            {"id": 2, "equipo1": "Brasil", "equipo2": "Croacia", "cuota1": 1.40, "cuota2": 7.50},
            {"id": 3, "equipo1": "España", "equipo2": "Alemania", "cuota1": 2.50, "cuota2": 2.60}
        ]
        self.apuestas_activas = {}

        # Estado del juego del Pingüino
        self.ping_activo = False
        self.ping_monto = 0
        self.ping_paso = 0
        self.ping_mults = [1.2, 1.5, 2.0, 3.0, 5.0, 10.0]

    def login(self, user, pwd):
        if self.users.get(user) == pwd:
            self.current_user = user
            if user not in self.apuestas_activas: self.apuestas_activas[user] = None
            return True, "Ingreso exitoso."
        return False, "Credenciales incorrectas."

    def registrar(self, user, pwd):
        if not user or not pwd: return False, "Campos vacíos."
        if user in self.users: return False, "El usuario ya existe."
        self.users[user] = pwd; self.saldos[user] = 0.0; self.historiales[user] = ["Cuenta creada."]
        self.apuestas_activas[user] = None
        return True, "Registro exitoso."

    def recargar_saldo(self, monto, metodo):
        self.saldos[self.current_user] += monto
        self.historiales[self.current_user].append(f"Recarga: +${monto} vía {metodo}")
        return True, "Pago procesado."

    # ----- LÓGICA DEPORTIVA -----
    def colocar_apuesta(self, equipo_seleccionado, monto):
        if monto <= 0: return False, "Monto inválido."
        if monto > self.saldos[self.current_user]: return False, "Saldo insuficiente."
        if self.apuestas_activas.get(self.current_user): return False, "Ya tienes un ticket activo. Simula la jornada primero."

        cuota, id_partido = 0.0, 0
        for p in self.partidos:
            if p["equipo1"] == equipo_seleccionado: cuota, id_partido = p["cuota1"], p["id"]
            elif p["equipo2"] == equipo_seleccionado: cuota, id_partido = p["cuota2"], p["id"]

        self.saldos[self.current_user] -= monto
        self.apuestas_activas[self.current_user] = {"partido_id": id_partido, "equipo": equipo_seleccionado, "monto": monto, "cuota": cuota}
        self.historiales[self.current_user].append(f"Ticket: ${monto} a {equipo_seleccionado}")
        return True, "¡Apuesta registrada!"

    def simular_jornada(self):
        apuesta = self.apuestas_activas.get(self.current_user)
        if not apuesta: return "No tienes tickets deportivos activos."

        resultados = {p["id"]: random.choice([p["equipo1"], p["equipo2"]]) for p in self.partidos}
        ganador_real = resultados[apuesta["partido_id"]]
        
        res_text = "--- RESULTADOS DE LA JORNADA ---\n"
        for p in self.partidos: res_text += f"⚽ {p['equipo1']} vs {p['equipo2']} -> Avanza: {resultados[p['id']]}\n"

        if apuesta["equipo"] == ganador_real:
            ganancia = apuesta["monto"] * apuesta["cuota"]
            self.saldos[self.current_user] += ganancia
            self.historiales[self.current_user].append(f"¡VERDE! +${ganancia:.2f} con {ganador_real}")
            res_text += f"\n¡Felicidades! Acertaste y ganaste ${ganancia:.2f}"
        else:
            self.historiales[self.current_user].append(f"Rojo: Perdiste ${apuesta['monto']} con {apuesta['equipo']}")
            res_text += f"\nLo siento, tu equipo perdió."

        self.apuestas_activas[self.current_user] = None
        return res_text

    # ----- LÓGICA CASINO -----
    def jugar_poker(self, monto):
        if monto > self.saldos[self.current_user]: return False, "Saldo insuficiente."
        if monto <= 0: return False, "Monto inválido."
        self.saldos[self.current_user] -= monto
        
        cartas = [random.randint(1, 13) for _ in range(5)]
        frecuencias = [cartas.count(c) for c in set(cartas)]
        
        ganancia = 0
        if 4 in frecuencias: ganancia = monto * 15; msg = "¡PÓKER! x15"
        elif 3 in frecuencias and 2 in frecuencias: ganancia = monto * 8; msg = "¡FULL HOUSE! x8"
        elif 3 in frecuencias: ganancia = monto * 3; msg = "¡TRÍO! x3"
        elif frecuencias.count(2) == 2: ganancia = monto * 2; msg = "¡DOBLE PAR! x2"
        elif 2 in frecuencias: ganancia = monto * 1.5; msg = "¡UN PAR! x1.5"
        else: msg = "Carta Alta. Perdiste."
        
        if ganancia > 0:
            self.saldos[self.current_user] += ganancia
            self.historiales[self.current_user].append(f"Poker: Ganaste ${ganancia:.2f}")
        else:
            self.historiales[self.current_user].append(f"Poker: Perdiste ${monto:.2f}")
            
        return True, f"Cartas: {cartas}\nResultado: {msg}"

    def iniciar_pinguino(self, monto):
        if monto > self.saldos[self.current_user]: return False, "Saldo insuficiente."
        if monto <= 0: return False, "Monto inválido."
        self.saldos[self.current_user] -= monto
        self.ping_activo = True
        self.ping_monto = monto
        self.ping_paso = 0
        return True, "Pingüino en el hielo. ¡Avanza con cuidado!"

    def avanzar_pinguino(self):
        if random.random() < 0.25:
            self.ping_activo = False
            self.historiales[self.current_user].append(f"Pingüino: Hielo roto. Perdiste ${self.ping_monto}")
            return False, "¡CRACK! El hielo se rompió y caíste al agua. Perdiste la apuesta."
        
        self.ping_paso += 1
        mult = self.ping_mults[self.ping_paso - 1]
        
        if self.ping_paso == len(self.ping_mults):
            ganancia = self.ping_monto * mult
            self.saldos[self.current_user] += ganancia
            self.ping_activo = False
            self.historiales[self.current_user].append(f"Pingüino: Llegaste al final. Ganaste ${ganancia}")
            return True, f"¡LLEGASTE AL FINAL! Ganaste ${ganancia:.2f}"
            
        return True, f"¡Paso Seguro! Multiplicador actual: x{mult}"

    def retirar_pinguino(self):
        if self.ping_paso == 0: return False, "Debes avanzar al menos un paso."
        mult = self.ping_mults[self.ping_paso - 1]
        ganancia = self.ping_monto * mult
        self.saldos[self.current_user] += ganancia
        self.ping_activo = False
        self.historiales[self.current_user].append(f"Pingüino: Retirada a tiempo. Ganaste ${ganancia}")
        return True, f"Te retiraste a tiempo. Ganaste ${ganancia:.2f}"

class VortexBetApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.engine = BettingEngine()
        self.setWindowTitle("VortexBet - Casino & Sports")
        self.resize(1000, 680)
        self.setStyleSheet(PREMIUM_STYLE)
        
        self.central = QWidget()
        self.setCentralWidget(self.central)
        layout = QVBoxLayout(self.central)
        
        self.stacked = QStackedWidget()
        layout.addWidget(self.stacked)
        
        self.init_auth_screen()
        self.init_dashboard()
        self.init_payment_screen()
        
    def init_auth_screen(self):
        screen = QWidget()
        ly = QVBoxLayout()
        ly.setAlignment(Qt.AlignCenter)
        
        card = QFrame(); card.setObjectName("Card"); card.setFixedSize(400, 500)
        card_ly = QVBoxLayout(card)
        
        self.img_label = QLabel("[Imagen portada.png]")
        self.img_label.setAlignment(Qt.AlignCenter)
        ruta = os.path.join(os.path.dirname(__file__), "portada.png")
        if os.path.exists(ruta):
            pix = QPixmap(ruta).scaled(300, 150, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.img_label.setPixmap(pix)
            self.img_label.setText("")
            
        title = QLabel("VORTEX BET"); title.setObjectName("Titulo"); title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Segoe UI", 24))
        
        self.u_in = QLineEdit(); self.u_in.setPlaceholderText("Usuario")
        self.p_in = QLineEdit(); self.p_in.setPlaceholderText("Contraseña"); self.p_in.setEchoMode(QLineEdit.Password)
        
        b_log = QPushButton("Iniciar Sesión"); b_log.clicked.connect(self.do_log)
        b_reg = QPushButton("Registrarse"); b_reg.setObjectName("secundarioBtn"); b_reg.clicked.connect(self.do_reg)
        
        for w in [self.img_label, title, self.u_in, self.p_in, b_log, b_reg]: card_ly.addWidget(w)
        ly.addWidget(card)
        screen.setLayout(ly)
        self.stacked.addWidget(screen)

    def init_dashboard(self):
        self.dash_screen = QWidget()
        main_ly = QVBoxLayout(self.dash_screen)
        
        # --- HEADER ---
        header = QHBoxLayout()
        self.lbl_user = QLabel()
        self.lbl_saldo = QLabel()
        self.lbl_saldo.setFont(QFont("Segoe UI", 20, QFont.Bold)); self.lbl_saldo.setStyleSheet("color: #10B981;")
        b_recargar = QPushButton("💳 Cajero"); b_recargar.setFixedWidth(120); b_recargar.clicked.connect(lambda: self.stacked.setCurrentIndex(2))
        b_salir = QPushButton("Salir"); b_salir.setObjectName("secundarioBtn"); b_salir.setFixedWidth(80); b_salir.clicked.connect(self.do_logout)
        
        header.addWidget(self.lbl_user); header.addWidget(self.lbl_saldo); header.addStretch(); header.addWidget(b_recargar); header.addWidget(b_salir)
        main_ly.addLayout(header)
        
        self.tabs = QTabWidget()
        
        # --- TAB DEPORTES ---
        tab_deportes = QWidget()
        dep_ly = QHBoxLayout(tab_deportes)
        
        # Panel Izquierdo Deportes (Controles)
        card_dep_ctrl = QFrame(); card_dep_ctrl.setObjectName("Card")
        dep_ctrl_ly = QVBoxLayout(card_dep_ctrl)
        dep_ctrl_ly.addWidget(QLabel("🏆 Crear Ticket de Apuesta", font=QFont("Segoe UI", 16, QFont.Bold)))
        
        self.equipo_box = QComboBox()
        for p in self.engine.partidos:
            self.equipo_box.addItem(p["equipo1"])
            self.equipo_box.addItem(p["equipo2"])
            
        self.inp_apuesta = QLineEdit(); self.inp_apuesta.setPlaceholderText("Monto a apostar ($)")
        btn_apostar = QPushButton("Generar Ticket"); btn_apostar.clicked.connect(self.handle_apostar)
        btn_simular = QPushButton("▶ Simular Jornada Mundialista"); btn_simular.setObjectName("simularBtn"); btn_simular.clicked.connect(self.handle_simular)
        
        for w in [self.equipo_box, self.inp_apuesta, btn_apostar]: dep_ctrl_ly.addWidget(w)
        dep_ctrl_ly.addStretch()
        dep_ctrl_ly.addWidget(btn_simular)
        
        # Panel Derecho Deportes (Cartelera e Historial)
        card_dep_info = QFrame(); card_dep_info.setObjectName("Card")
        dep_info_ly = QVBoxLayout(card_dep_info)
        
        dep_info_ly.addWidget(QLabel("📅 Cartelera de Hoy", font=QFont("Segoe UI", 14, QFont.Bold)))
        self.cartelera_list = QListWidget()
        for p in self.engine.partidos:
            self.cartelera_list.addItem(f"⚽ {p['equipo1']} ({p['cuota1']})  vs  {p['equipo2']} ({p['cuota2']})")
        dep_info_ly.addWidget(self.cartelera_list)
        
        dep_info_ly.addWidget(QLabel("📜 Actividad General (Deportes y Casino)", font=QFont("Segoe UI", 14, QFont.Bold)))
        self.historial_list = QListWidget()
        dep_info_ly.addWidget(self.historial_list)
        
        dep_ly.addWidget(card_dep_ctrl, stretch=4)
        dep_ly.addWidget(card_dep_info, stretch=6)
        
        # --- TAB CASINO ---
        tab_casino = QWidget()
        cas_ly = QHBoxLayout(tab_casino)
        
        card_ping = QFrame(); card_ping.setObjectName("Card")
        ping_ly = QVBoxLayout(card_ping)
        ping_ly.addWidget(QLabel("🧊 Icefield (El Pingüino) 🐧", font=QFont("Segoe UI", 16, QFont.Bold)))
        ping_ly.addWidget(QLabel("Avanza por el hielo. ¡Si se rompe, pierdes!"))
        
        self.inp_ping = QLineEdit(); self.inp_ping.setPlaceholderText("Monto a apostar ($)")
        self.btn_ping_init = QPushButton("Iniciar Viaje"); self.btn_ping_init.clicked.connect(self.start_pinguino)
        self.lbl_ping_status = QLabel("Esperando apuesta...")
        self.btn_ping_avanzar = QPushButton("Avanzar Paso ❄️"); self.btn_ping_avanzar.setEnabled(False); self.btn_ping_avanzar.clicked.connect(self.step_pinguino)
        self.btn_ping_retirar = QPushButton("Retirarse con Ganancia 💰"); self.btn_ping_retirar.setEnabled(False); self.btn_ping_retirar.clicked.connect(self.cashout_pinguino)
        
        for w in [self.inp_ping, self.btn_ping_init, self.lbl_ping_status, self.btn_ping_avanzar, self.btn_ping_retirar]: ping_ly.addWidget(w)
        ping_ly.addStretch()
        
        card_poker = QFrame(); card_poker.setObjectName("Card")
        pok_ly = QVBoxLayout(card_poker)
        pok_ly.addWidget(QLabel("🃏 Poker Relámpago", font=QFont("Segoe UI", 16, QFont.Bold)))
        pok_ly.addWidget(QLabel("Mano de 5 cartas. Par x1.5, Doble x2, Trío x3, Poker x15"))
        self.inp_pok = QLineEdit(); self.inp_pok.setPlaceholderText("Monto a apostar ($)")
        btn_pok = QPushButton("Jugar Mano"); btn_pok.clicked.connect(self.play_poker)
        
        for w in [self.inp_pok, btn_pok]: pok_ly.addWidget(w)
        pok_ly.addStretch()
        
        cas_ly.addWidget(card_ping, stretch=1); cas_ly.addWidget(card_poker, stretch=1)
        
        # --- AÑADIR TABS ---
        self.tabs.addTab(tab_deportes, "⚽ Apuestas Deportivas")
        self.tabs.addTab(tab_casino, "🎰 Zona Casino")
        
        main_ly.addWidget(self.tabs)
        self.stacked.addWidget(self.dash_screen)

    def init_payment_screen(self):
        screen = QWidget()
        ly = QVBoxLayout()
        ly.setAlignment(Qt.AlignCenter)
        card = QFrame(); card.setObjectName("Card"); card.setFixedSize(400, 300)
        c_ly = QVBoxLayout(card)
        
        self.inp_monto_rec = QLineEdit(); self.inp_monto_rec.setPlaceholderText("Monto (USD)")
        btn_pagar = QPushButton("Procesar Pago Seguro"); btn_pagar.clicked.connect(self.do_pay)
        btn_vol = QPushButton("Volver"); btn_vol.setObjectName("secundarioBtn"); btn_vol.clicked.connect(lambda: self.stacked.setCurrentIndex(1))
        
        c_ly.addWidget(QLabel("CAJERO VORTEX", font=QFont("Segoe UI", 16, QFont.Bold), alignment=Qt.AlignCenter))
        c_ly.addWidget(self.inp_monto_rec); c_ly.addWidget(btn_pagar); c_ly.addWidget(btn_vol)
        ly.addWidget(card)
        screen.setLayout(ly)
        self.stacked.addWidget(screen)

    # --- EVENTOS GENERALES ---
    def do_log(self):
        u, p = self.u_in.text(), self.p_in.text()
        ok, msg = self.engine.login(u, p)
        if ok: self.update_ui(); self.stacked.setCurrentIndex(1)
        else: QMessageBox.warning(self, "Error", msg)

    def do_reg(self):
        ok, msg = self.engine.registrar(self.u_in.text(), self.p_in.text())
        QMessageBox.information(self, "Registro", msg) if ok else QMessageBox.warning(self, "Error", msg)

    def do_logout(self): self.stacked.setCurrentIndex(0)

    def do_pay(self):
        try:
            m = float(self.inp_monto_rec.text())
            self.engine.recargar_saldo(m, "Tarjeta")
            self.inp_monto_rec.clear(); self.update_ui(); self.stacked.setCurrentIndex(1)
        except: QMessageBox.warning(self, "Error", "Monto inválido.")

    # --- EVENTOS DEPORTES ---
    def handle_apostar(self):
        try:
            m = float(self.inp_apuesta.text())
            ok, msg = self.engine.colocar_apuesta(self.equipo_box.currentText(), m)
            if ok:
                QMessageBox.information(self, "Ticket Creado", msg)
                self.inp_apuesta.clear()
                self.update_ui()
            else:
                QMessageBox.warning(self, "Error", msg)
        except ValueError:
            QMessageBox.warning(self, "Error", "Monto inválido.")

    def handle_simular(self):
        res = self.engine.simular_jornada()
        QMessageBox.information(self, "Resultados Oficiales", res)
        self.update_ui()

    # --- EVENTOS CASINO ---
    def play_poker(self):
        try:
            m = float(self.inp_pok.text())
            ok, msg = self.engine.jugar_poker(m)
            if ok: QMessageBox.information(self, "Resultado del Poker", msg); self.update_ui()
            else: QMessageBox.warning(self, "Error", msg)
        except: QMessageBox.warning(self, "Error", "Monto inválido")

    def start_pinguino(self):
        try:
            m = float(self.inp_ping.text())
            ok, msg = self.engine.iniciar_pinguino(m)
            if ok:
                self.btn_ping_init.setEnabled(False); self.inp_ping.setEnabled(False)
                self.btn_ping_avanzar.setEnabled(True); self.btn_ping_retirar.setEnabled(True)
                self.lbl_ping_status.setText("¡Hielo intacto! Multiplicador inicial: x1.0")
                self.update_ui()
            else: QMessageBox.warning(self, "Error", msg)
        except: QMessageBox.warning(self, "Error", "Monto inválido")

    def step_pinguino(self):
        sigue_vivo, msg = self.engine.avanzar_pinguino()
        self.lbl_ping_status.setText(msg)
        if not sigue_vivo or self.engine.ping_paso == 6:
            self.reset_pinguino_ui()
            QMessageBox.information(self, "Icefield", msg)
        self.update_ui()

    def cashout_pinguino(self):
        ok, msg = self.engine.retirar_pinguino()
        if ok:
            self.lbl_ping_status.setText("Retirada exitosa.")
            self.reset_pinguino_ui()
            QMessageBox.information(self, "Retirada", msg)
            self.update_ui()
        else: QMessageBox.warning(self, "Aviso", msg)

    def reset_pinguino_ui(self):
        self.btn_ping_init.setEnabled(True); self.inp_ping.setEnabled(True)
        self.btn_ping_avanzar.setEnabled(False); self.btn_ping_retirar.setEnabled(False)

    # --- ACTUALIZACIÓN INTERFAZ ---
    def update_ui(self):
        u = self.engine.current_user
        if not u: return
        self.lbl_user.setText(f"👤 {u.upper()}")
        self.lbl_saldo.setText(f"${self.engine.saldos[u]:.2f}")
        
        self.historial_list.clear()
        for h in reversed(self.engine.historiales[u]):
            self.historial_list.addItem(h)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = VortexBetApp()
    window.show()
    sys.exit(app.exec_())