# main.py
import sys
import random
import datetime
import urllib.request
import json
import html
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from PyQt6.QtCore import Qt, QTimer, QThread, pyqtSignal
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QStackedWidget, QLabel, QPushButton, QRadioButton, QButtonGroup,
    QLineEdit, QProgressBar, QScrollArea, QFrame, QFileDialog, QMessageBox,
    QSpacerItem, QSizePolicy, QGraphicsDropShadowEffect, QGridLayout
)
from PyQt6.QtGui import QColor, QFont, QPainter, QLinearGradient, QPen

import quiz_data
import styles

class DroneApiServer(threading.Thread):
    def __init__(self, questions_list):
        super().__init__()
        self.questions_list = questions_list
        self.server = None
        self.port = 8080
        self.daemon = True  # Clean exit when main thread dies

    def run(self):
        # Store context references inside class
        questions_ref = self.questions_list

        class DroneApiHandler(BaseHTTPRequestHandler):
            def log_message(self, format, *args):
                # Suppress server console clutter
                pass
                
            def do_GET(self):
                if self.path == '/api/questions':
                    self.send_response(200)
                    self.send_header('Content-Type', 'application/json')
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.end_headers()
                    
                    # Randomly select 11 questions from the database of 45
                    selected = random.sample(questions_ref, 11)
                    
                    # Re-index ids to be serial 1 to 11
                    response_list = []
                    for i, q in enumerate(selected):
                        q_copy = q.copy()
                        q_copy["id"] = i + 1
                        response_list.append(q_copy)
                        
                    self.wfile.write(json.dumps({"results": response_list}).encode('utf-8'))
                else:
                    self.send_response(404)
                    self.end_headers()
                    
        # Scanning ports to avoid busy bindings
        for p in range(8080, 8095):
            try:
                self.server = HTTPServer(('127.0.0.1', p), DroneApiHandler)
                self.port = p
                break
            except Exception:
                continue
        
        if self.server:
            self.server.serve_forever()

    def shutdown_server(self):
        if self.server:
            self.server.shutdown()
            self.server.server_close()


class QuestionFetcherThread(QThread):
    success = pyqtSignal(list)
    failure = pyqtSignal(str)

    def __init__(self, port):
        super().__init__()
        self.port = port

    def run(self):
        try:
            # Query the local Drone API Server
            url = f"http://127.0.0.1:{self.port}/api/questions"
            
            req = urllib.request.Request(
                url, 
                headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
            )
            with urllib.request.urlopen(req, timeout=5) as response:
                data = json.loads(response.read().decode('utf-8'))
                
            if "results" in data:
                # Local server already sends questions structured correctly
                self.success.emit(data["results"])
            else:
                self.failure.emit("Invalid JSON payload structure received from local server.")
        except Exception as e:
            self.failure.emit(str(e))


class CircularScoreRing(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.score_percent = 0.0
        self.setMinimumSize(180, 180)
        self.setMaximumSize(180, 180)

    def set_score(self, percent):
        self.score_percent = percent
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        rect = self.rect()
        size = min(rect.width(), rect.height())
        margin = 15
        ring_width = 12
        
        # 1. Background Ring track
        track_pen = QPen(QColor("#1F2937"))
        track_pen.setWidth(ring_width)
        track_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(track_pen)
        painter.drawEllipse(margin, margin, size - 2 * margin, size - 2 * margin)
        
        # 2. Dynamic Progress Arc
        start_angle = 90 * 16 # Starts at top (90 degrees)
        span_angle = -int((self.score_percent / 100.0) * 360 * 16)
        
        if self.score_percent >= 90:
            color = QColor("#10B981")  # Neon Green
        elif self.score_percent >= 70:
            color = QColor("#00F2FE")  # Neon Cyan
        elif self.score_percent >= 50:
            color = QColor("#F97316")  # Orange Warning
        else:
            color = QColor("#FF5E62")  # Neon Red Error
            
        progress_pen = QPen(color)
        progress_pen.setWidth(ring_width)
        progress_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(progress_pen)
        
        painter.drawArc(margin, margin, size - 2 * margin, size - 2 * margin, start_angle, span_angle)
        
        # 3. Inner Center Text
        font = QFont("Consolas", 24, QFont.Weight.Bold)
        painter.setFont(font)
        painter.setPen(color)
        
        text = f"{self.score_percent:.1f}%"
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, text)


class WelcomeScreen(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("welcomeScreen")
        self.quiz_mode = "local" # Default mode
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(50, 40, 50, 40)
        layout.setSpacing(25)

        # Header Title
        header_layout = QVBoxLayout()
        header_layout.setSpacing(6)
        
        title = QLabel("Drone Quiz Hub")
        title.setObjectName("welcomeHeading")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.subtitle = QLabel("Test your knowledge on drone technology!")
        self.subtitle.setObjectName("subtitleLabel")
        self.subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        header_layout.addWidget(title)
        header_layout.addWidget(self.subtitle)
        layout.addLayout(header_layout)

        # Main Card Panel
        self.card = QFrame()
        self.card.setObjectName("cardPanel")
        card_layout = QVBoxLayout(self.card)
        card_layout.setContentsMargins(35, 30, 35, 30)
        card_layout.setSpacing(18)

        # Drop Shadow
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(25)
        shadow.setXOffset(0)
        shadow.setYOffset(6)
        shadow.setColor(QColor(0, 0, 0, 180))
        self.card.setGraphicsEffect(shadow)

        # Mode Selector HUD
        mode_label = QLabel("Select Mode:")
        mode_label.setObjectName("statsLabel")
        mode_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        mode_btn_layout = QHBoxLayout()
        self.mode_local_btn = QPushButton("🚁 Practice Mode (Offline)")
        self.mode_local_btn.setObjectName("primaryButton") # Highlighted by default
        
        self.mode_online_btn = QPushButton("📡 Challenge Mode (Online)")
        self.mode_online_btn.setObjectName("secondaryButton") # Outline by default
        
        self.mode_local_btn.clicked.connect(lambda: self.toggle_mode("local"))
        self.mode_online_btn.clicked.connect(lambda: self.toggle_mode("online"))
        
        mode_btn_layout.addWidget(self.mode_local_btn)
        mode_btn_layout.addWidget(self.mode_online_btn)
        
        card_layout.addWidget(mode_label)
        card_layout.addLayout(mode_btn_layout)

        # Input Field Layout
        input_label = QLabel("Your Name:")
        input_label.setObjectName("statsLabel")
        
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter your name...")
        self.name_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.name_input.textChanged.connect(self.validate_input)
        
        card_layout.addWidget(input_label)
        card_layout.addWidget(self.name_input)

        # Launch Mission Button
        self.launch_btn = QPushButton("Start Quiz")
        self.launch_btn.setObjectName("primaryButton")
        self.launch_btn.setEnabled(False)
        card_layout.addWidget(self.launch_btn)

        layout.addWidget(self.card, 0, Qt.AlignmentFlag.AlignCenter)
        
        # Center in window
        layout.insertStretch(0, 1)
        layout.addStretch(1)

    def toggle_mode(self, mode):
        self.quiz_mode = mode
        if mode == "local":
            self.mode_local_btn.setObjectName("primaryButton")
            self.mode_online_btn.setObjectName("secondaryButton")
        else:
            self.mode_local_btn.setObjectName("secondaryButton")
            self.mode_online_btn.setObjectName("primaryButton")
        
        # Force stylesheet update
        self.mode_local_btn.style().unpolish(self.mode_local_btn)
        self.mode_local_btn.style().polish(self.mode_local_btn)
        self.mode_online_btn.style().unpolish(self.mode_online_btn)
        self.mode_online_btn.style().polish(self.mode_online_btn)

        self.update_telemetry()

    def validate_input(self, text):
        has_text = len(text.strip()) > 0
        self.launch_btn.setEnabled(has_text)
        self.update_telemetry()

    def update_telemetry(self):
        pilot = self.name_input.text().strip()
        if pilot:
            self.subtitle.setText("Name registered! Press Start below when ready.")
            self.subtitle.setStyleSheet("color: #10B981; font-weight: 600;")
        else:
            self.subtitle.setText("Test your knowledge on drone technology!")
            self.subtitle.setStyleSheet("")

    def get_username(self):
        return self.name_input.text().strip()

    def reset_input(self):
        self.name_input.clear()
        self.launch_btn.setEnabled(False)
        self.toggle_mode("local")


class QuizScreen(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("quizScreen")
        self.selected_option = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 30, 40, 30)
        layout.setSpacing(20)

        # HUD Top panel (Header bar)
        self.hud_header = QFrame()
        self.hud_header.setObjectName("hudPanel")
        
        hud_layout = QHBoxLayout(self.hud_header)
        hud_layout.setContentsMargins(20, 10, 20, 10)
        
        self.pilot_label = QLabel("Name: -")
        self.pilot_label.setObjectName("statsLabel")
        
        self.progress_label = QLabel("Question: 1 of 11")
        self.progress_label.setObjectName("statsLabel")
        self.progress_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.timer_label = QLabel("Time Remaining: 10:00")
        self.timer_label.setObjectName("timerLabel")
        self.timer_label.setAlignment(Qt.AlignmentFlag.AlignRight)

        hud_layout.addWidget(self.pilot_label, 1)
        hud_layout.addWidget(self.progress_label, 1)
        hud_layout.addWidget(self.timer_label, 1)
        layout.addWidget(self.hud_header)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        layout.addWidget(self.progress_bar)

        # Review queue header label
        self.review_alert_label = QLabel("🔄 Reviewing Skipped Questions")
        self.review_alert_label.setStyleSheet(
            "color: #F97316; font-weight: bold; font-size: 12px; background-color: rgba(249, 115, 22, 0.1); "
            "border: 1px solid #F97316; border-radius: 4px; padding: 8px; qproperty-alignment: AlignCenter;"
        )
        self.review_alert_label.setVisible(False)
        layout.addWidget(self.review_alert_label)

        # Card container
        self.question_card = QFrame()
        self.question_card.setObjectName("cardPanel")
        q_card_layout = QVBoxLayout(self.question_card)
        q_card_layout.setContentsMargins(30, 30, 30, 30)
        q_card_layout.setSpacing(25)

        # Shadow
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 140))
        self.question_card.setGraphicsEffect(shadow)

        # Question Title
        self.question_label = QLabel("Question text loading...")
        self.question_label.setObjectName("questionText")
        self.question_label.setWordWrap(True)
        q_card_layout.addWidget(self.question_label)

        # Options Vertical Stack layout
        self.options_container = QVBoxLayout()
        self.options_container.setSpacing(12)
        self.btn_group = QButtonGroup(self)
        self.btn_group.setExclusive(True)
        self.btn_group.buttonClicked.connect(self.option_selected)
        
        q_card_layout.addLayout(self.options_container)
        layout.addWidget(self.question_card)

        # Action Bar buttons
        btn_layout = QHBoxLayout()
        self.skip_btn = QPushButton("Skip Question")
        self.skip_btn.setObjectName("secondaryButton")
        
        self.submit_btn = QPushButton("Submit & Next")
        self.submit_btn.setObjectName("primaryButton")
        self.submit_btn.setEnabled(False)

        btn_layout.addWidget(self.skip_btn)
        btn_layout.addStretch()
        btn_layout.addWidget(self.submit_btn)
        layout.addLayout(btn_layout)

    def load_question(self, question_data, index, total_in_pass, answered_total, total_questions, is_review_pass=False):
        self.selected_option = None
        self.submit_btn.setEnabled(False)
        
        # Stylize standard vs bonus questions
        if question_data["id"] == 11 and not is_review_pass:
            self.question_card.setStyleSheet("border: 1.5px solid #FF5E62; background-color: rgba(17, 24, 39, 0.9);")
            self.question_label.setText(f"🔥 Bonus Question: {question_data['question']}")
        else:
            self.question_card.setStyleSheet("")
            self.question_label.setText(f"Question {question_data['id']}: {question_data['question']}")

        # Clear layouts
        for i in reversed(range(self.options_container.count())):
            self.options_container.itemAt(i).widget().setParent(None)

        for button in self.btn_group.buttons():
            self.btn_group.removeButton(button)

        # Load option cards
        for idx, option_text in enumerate(question_data["options"]):
            letter = chr(65 + idx)
            radio_btn = QRadioButton(f"{letter}) {option_text}")
            radio_btn.setProperty("option_idx", idx)
            self.options_container.addWidget(radio_btn)
            self.btn_group.addButton(radio_btn)

        # Labels
        pass_txt = f" (Reviewing)" if is_review_pass else ""
        self.progress_label.setText(f"Question: {index + 1} of {total_in_pass}{pass_txt}")
        
        prog_val = int((answered_total / total_questions) * 100)
        self.progress_bar.setValue(prog_val)
        
        self.review_alert_label.setVisible(is_review_pass)

    def option_selected(self, button):
        self.selected_option = button.property("option_idx")
        self.submit_btn.setEnabled(True)

    def get_selected_option(self):
        return self.selected_option


class ResultsScreen(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("resultsScreen")
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 30, 40, 30)
        layout.setSpacing(20)

        # Header Title
        title = QLabel("Quiz Results")
        title.setObjectName("welcomeHeading")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # Overview Flexbox Layout
        self.results_card = QFrame()
        self.results_card.setObjectName("resultsCard")
        res_layout = QHBoxLayout(self.results_card)
        res_layout.setContentsMargins(30, 25, 30, 25)
        res_layout.setSpacing(30)

        # Shadow
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 160))
        self.results_card.setGraphicsEffect(shadow)

        # Custom Circular Gauge
        self.score_gauge = CircularScoreRing()
        res_layout.addWidget(self.score_gauge)

        # Text Details Group
        text_layout = QVBoxLayout()
        text_layout.setSpacing(8)
        text_layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)

        self.pilot_summary = QLabel("Name: -")
        self.pilot_summary.setObjectName("statsLabel")
        
        self.metrics_lbl = QLabel("0 out of 11 questions correct")
        self.metrics_lbl.setStyleSheet("color: #FFFFFF; font-size: 15px; font-weight: bold;")

        self.rank_lbl = QLabel("Score: -")
        self.rank_lbl.setObjectName("rankLabel")

        self.eval_details = QLabel("Here is a summary of your performance.")
        self.eval_details.setStyleSheet("color: #9CA3AF; font-size: 13px;")
        self.eval_details.setWordWrap(True)

        text_layout.addWidget(self.pilot_summary)
        text_layout.addWidget(self.metrics_lbl)
        text_layout.addWidget(self.rank_lbl)
        text_layout.addWidget(self.eval_details)

        res_layout.addLayout(text_layout, 1)
        layout.addWidget(self.results_card)

        # Review Header
        review_title = QLabel("Question Review")
        review_title.setStyleSheet("color: #00F2FE; font-weight: bold; font-size: 13px; font-family: 'Consolas'; letter-spacing: 1px;")
        layout.addWidget(review_title)

        # Scroll Review Panel
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_widget = QWidget()
        self.scroll_layout = QVBoxLayout(self.scroll_widget)
        self.scroll_layout.setSpacing(12)
        self.scroll_layout.setContentsMargins(0, 0, 10, 0)
        self.scroll_area.setWidget(self.scroll_widget)
        layout.addWidget(self.scroll_area)

        # Actions buttons bottom
        btn_layout = QHBoxLayout()
        self.retake_btn = QPushButton("Try Again")
        self.retake_btn.setObjectName("secondaryButton")
        
        btn_layout.addWidget(self.retake_btn)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)

    def display_results(self, pilot_name, answers, question_pool):
        self.pilot_summary.setText(f"Name: {pilot_name}")

        correct_count = 0
        total_questions = len(question_pool)
        
        for q in question_pool:
            user_ans = answers.get(q["id"])
            if user_ans == q["correct_option"]:
                correct_count += 1
        
        percent = (correct_count / total_questions) * 100
        
        # Set progress score
        self.score_gauge.set_score(percent)
        self.metrics_lbl.setText(f"Questions Correct: {correct_count} / {total_questions}")

        # Ranks and evaluations text
        rank_color = "#00F2FE"
        if percent >= 90:
            rank = "Excellent!"
            rank_color = "#10B981"
            desc = "Amazing job! You got almost all the questions right."
        elif percent >= 70:
            rank = "Very Good!"
            rank_color = "#38BDF8"
            desc = "Great job! You have a very good understanding of drone systems."
        elif percent >= 50:
            rank = "Good Effort!"
            rank_color = "#F97316"
            desc = "You passed! Try again to see if you can get a higher score."
        else:
            rank = "Keep Learning!"
            rank_color = "#FF5E62"
            desc = "Keep practicing to improve your score!"

        self.rank_lbl.setText(f"Score: {correct_count} out of {total_questions} points ({rank})")
        self.rank_lbl.setStyleSheet(f"font-size: 18px; font-weight: 800; color: {rank_color};")
        self.eval_details.setText(desc)

        # Clear review
        for i in reversed(range(self.scroll_layout.count())):
            item = self.scroll_layout.itemAt(i)
            if item.widget():
                item.widget().setParent(None)

        # Build list cards
        for q in question_pool:
            user_ans = answers.get(q["id"])
            is_correct = (user_ans == q["correct_option"])
            
            item_frame = QFrame()
            item_frame.setObjectName("reviewItemFrame")
            
            if user_ans is None:
                item_frame.setProperty("correct", "skipped")
                ans_text = "⚠️ Skipped / Out of Time"
                ans_color = "#F59E0B"
            elif is_correct:
                item_frame.setProperty("correct", "true")
                ans_text = f"✅ Your Answer: {chr(65 + user_ans)}) {q['options'][user_ans]}"
                ans_color = "#10B981"
            else:
                item_frame.setProperty("correct", "false")
                ans_text = f"❌ Your Answer: {chr(65 + user_ans)}) {q['options'][user_ans]}"
                ans_color = "#FF5E62"

            item_frame.style().unpolish(item_frame)
            item_frame.style().polish(item_frame)

            item_layout = QVBoxLayout(item_frame)
            item_layout.setContentsMargins(18, 15, 18, 15)
            item_layout.setSpacing(8)

            q_lbl = QLabel(f"Question {q['id']}: {q['question']}")
            q_lbl.setObjectName("reviewQuestionText")
            q_lbl.setWordWrap(True)
            item_layout.addWidget(q_lbl)

            sel_lbl = QLabel(ans_text)
            sel_lbl.setStyleSheet(f"font-size: 13px; font-weight: bold; color: {ans_color};")
            sel_lbl.setWordWrap(True)
            item_layout.addWidget(sel_lbl)

            if not is_correct or user_ans is None:
                corr_idx = q["correct_option"]
                corr_lbl = QLabel(f"🎯 Correct Answer: {chr(65 + corr_idx)}) {q['options'][corr_idx]}")
                corr_lbl.setStyleSheet("font-size: 13px; font-weight: bold; color: #10B981;")
                corr_lbl.setWordWrap(True)
                item_layout.addWidget(corr_lbl)

            exp_lbl = QLabel(f"Explanation: {q['explanation']}")
            exp_lbl.setObjectName("reviewExplanationLabel")
            exp_lbl.setWordWrap(True)
            item_layout.addWidget(exp_lbl)

            self.scroll_layout.addWidget(item_frame)


class LoadingOverlay(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("loadingFrame")
        self.setFixedSize(320, 180)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 20, 25, 20)
        layout.setSpacing(15)

        title = QLabel("Loading...")
        title.setObjectName("loadingTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # Simulated progress
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0) # Infinite animation
        self.progress_bar.setFixedHeight(6)
        layout.addWidget(self.progress_bar)

        self.log_lbl = QLabel("Fetching questions from the server...")
        self.log_lbl.setObjectName("loadingLogText")
        self.log_lbl.setWordWrap(True)
        self.log_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.log_lbl)

    def update_log(self, text):
        self.log_lbl.setText(text)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Drone Quiz Hub")
        self.setMinimumSize(880, 740)
        
        # State Variables
        self.username = ""
        self.time_left = 600  
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick_timer)

        self.answers = {}  
        self.questions_pool = [] 
        self.active_queue = []  
        self.skipped_queue = []  
        self.current_idx = 0  
        self.pass_number = 1  

        # Background Network Thread & Server Thread
        self.fetcher = None
        self.api_server_thread = DroneApiServer(quiz_data.QUESTIONS)
        self.api_server_thread.start()
        self.api_port = self.api_server_thread.port

        # Loading animation
        self.boot_timer = QTimer(self)
        self.boot_messages = [
            "Connecting to server...",
            "Downloading questions...",
            "Preparing quiz...",
            "Almost ready..."
        ]
        self.boot_idx = 0

        self.init_ui()

    def init_ui(self):
        self.setStyleSheet(styles.get_theme())

        # central container widget with layout
        self.central_widget = QWidget()
        self.central_layout = QVBoxLayout(self.central_widget)
        self.central_layout.setContentsMargins(0, 0, 0, 0)

        # Screen Stack
        self.stacked_widget = QStackedWidget()
        self.welcome_screen = WelcomeScreen(self)
        self.quiz_screen = QuizScreen(self)
        self.results_screen = ResultsScreen(self)

        self.stacked_widget.addWidget(self.welcome_screen)
        self.stacked_widget.addWidget(self.quiz_screen)
        self.stacked_widget.addWidget(self.results_screen)
        
        self.central_layout.addWidget(self.stacked_widget)
        self.setCentralWidget(self.central_widget)

        # Loading Overlay widget (initially hidden)
        self.loading_overlay = LoadingOverlay(self)
        self.loading_overlay.setVisible(False)

        # Wire Buttons
        self.welcome_screen.launch_btn.clicked.connect(self.launch_quiz_trigger)
        
        self.quiz_screen.submit_btn.clicked.connect(self.submit_answer)
        self.quiz_screen.skip_btn.clicked.connect(self.skip_question)
        
        self.results_screen.retake_btn.clicked.connect(self.restart_quiz)

    def paintEvent(self, event):
        # Premium HUD Background Painter (Gradient + Flight Grids)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # 1. Linear Background Gradient
        gradient = QLinearGradient(0, 0, 0, self.height())
        gradient.setColorAt(0.0, QColor("#070B16"))
        gradient.setColorAt(0.5, QColor("#0A1124"))
        gradient.setColorAt(1.0, QColor("#04070F"))
        painter.fillRect(self.rect(), gradient)
        
        # 2. Faint Cyberpunk Grid
        grid_pen = QPen(QColor(0, 242, 254, 12))  # Very transparent cyan
        grid_pen.setWidth(1)
        painter.setPen(grid_pen)
        
        grid_size = 50
        for x in range(0, self.width(), grid_size):
            painter.drawLine(x, 0, x, self.height())
        for y in range(0, self.height(), grid_size):
            painter.drawLine(0, y, self.width(), y)
            
        # 3. Radar Circle Details
        radar_pen = QPen(QColor(0, 242, 254, 8))
        radar_pen.setWidth(2)
        painter.setPen(radar_pen)
        center_x = self.width() // 2
        center_y = self.height() // 2
        
        painter.drawEllipse(center_x - 300, center_y - 300, 600, 600)
        painter.drawEllipse(center_x - 150, center_y - 150, 300, 300)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        # Position loading overlay in absolute center
        if self.loading_overlay.isVisible():
            x = (self.width() - self.loading_overlay.width()) // 2
            y = (self.height() - self.loading_overlay.height()) // 2
            self.loading_overlay.move(x, y)

    def launch_quiz_trigger(self):
        self.username = self.welcome_screen.get_username()
        self.quiz_screen.pilot_label.setText(f"Name: {self.username}")

        # Check Selected Mode
        if self.welcome_screen.quiz_mode == "online":
            self.start_loading_overlay()
            
            # Start Fetching Thread (asynchronously querying the local API server)
            self.fetcher = QuestionFetcherThread(self.api_port)
            self.fetcher.success.connect(self.api_fetch_success)
            self.fetcher.failure.connect(self.api_fetch_failed)
            self.fetcher.start()
        else:
            # Local Mode: Pick 11 random questions from the pool of 45
            shuffled_pool = random.sample(quiz_data.QUESTIONS, 11)
            # Re-index ids to be 1 to 11
            self.questions_pool = []
            for i, q in enumerate(shuffled_pool):
                q_copy = q.copy()
                q_copy["id"] = i + 1
                self.questions_pool.append(q_copy)
            
            self.initiate_quiz_screens()

    def start_loading_overlay(self):
        # Disable main welcome screen interaction
        self.welcome_screen.setEnabled(False)
        self.loading_overlay.setVisible(True)
        
        # Center overlay
        x = (self.width() - self.loading_overlay.width()) // 2
        y = (self.height() - self.loading_overlay.height()) // 2
        self.loading_overlay.move(x, y)
        self.loading_overlay.raise_()

        # Loading logs sequence timer
        self.boot_idx = 0
        self.loading_overlay.update_log(self.boot_messages[self.boot_idx])
        self.boot_timer.timeout.connect(self.cycle_boot_logs)
        self.boot_timer.start(800)

    def cycle_boot_logs(self):
        self.boot_idx = (self.boot_idx + 1) % len(self.boot_messages)
        self.loading_overlay.update_log(self.boot_messages[self.boot_idx])

    def stop_loading_overlay(self):
        self.boot_timer.stop()
        try:
            self.boot_timer.timeout.disconnect(self.cycle_boot_logs)
        except Exception:
            pass
        self.loading_overlay.setVisible(False)
        self.welcome_screen.setEnabled(True)

    def api_fetch_success(self, questions):
        self.stop_loading_overlay()
        self.questions_pool = questions
        self.initiate_quiz_screens()

    def api_fetch_failed(self, error_message):
        self.stop_loading_overlay()
        
        # Display warning dialog and fallback
        QMessageBox.warning(
            self,
            "Connection Problem",
            "Could not connect to the online server.\nSwitching to offline mode..."
        )
        
        # Fallback to local 11 random questions
        shuffled_pool = random.sample(quiz_data.QUESTIONS, 11)
        self.questions_pool = []
        for i, q in enumerate(shuffled_pool):
            q_copy = q.copy()
            q_copy["id"] = i + 1
            self.questions_pool.append(q_copy)
            
        self.initiate_quiz_screens()

    def initiate_quiz_screens(self):
        # Reset navigation states
        self.time_left = 600
        self.answers = {q["id"]: None for q in self.questions_pool}
        self.active_queue = self.questions_pool.copy()
        self.skipped_queue = []
        self.current_idx = 0
        self.pass_number = 1

        self.show_question()
        self.stacked_widget.setCurrentIndex(1)

        self.timer.start(1000)
        self.update_timer_display()

    def show_question(self):
        q = self.active_queue[self.current_idx]
        answered_total = sum(1 for v in self.answers.values() if v is not None)
        
        self.quiz_screen.load_question(
            question_data=q,
            index=self.current_idx,
            total_in_pass=len(self.active_queue),
            answered_total=answered_total,
            total_questions=len(self.questions_pool),
            is_review_pass=(self.pass_number > 1)
        )

    def submit_answer(self):
        q = self.active_queue[self.current_idx]
        selected = self.quiz_screen.get_selected_option()
        self.answers[q["id"]] = selected
        
        if q["id"] in [sq["id"] for sq in self.skipped_queue]:
            self.skipped_queue = [sq for sq in self.skipped_queue if sq["id"] != q["id"]]

        self.advance_queue()

    def skip_question(self):
        q = self.active_queue[self.current_idx]
        if q not in self.skipped_queue:
            self.skipped_queue.append(q)

        self.advance_queue()

    def advance_queue(self):
        self.current_idx += 1
        
        if self.current_idx < len(self.active_queue):
            self.show_question()
        else:
            if self.skipped_queue:
                QMessageBox.information(
                    self, 
                    "Review Skipped Questions", 
                    f"You skipped {len(self.skipped_queue)} questions. Let's review them now."
                )
                self.active_queue = self.skipped_queue.copy()
                self.skipped_queue = []
                self.current_idx = 0
                self.pass_number += 1
                self.show_question()
            else:
                self.finish_quiz()

    def tick_timer(self):
        self.time_left -= 1
        self.update_timer_display()
        
        if self.time_left <= 0:
            self.timer.stop()
            QMessageBox.warning(
                self, 
                "Time's Up!", 
                "The quiz timer has run out."
            )
            self.finish_quiz()

    def update_timer_display(self):
        mins = self.time_left // 60
        secs = self.time_left % 60
        self.quiz_screen.timer_label.setText(f"Time Remaining: {mins:02d}:{secs:02d}")
        
        if self.time_left <= 60:
            self.quiz_screen.timer_label.setObjectName("timerLabelWarning")
        else:
            self.quiz_screen.timer_label.setObjectName("timerLabel")
            
        self.quiz_screen.timer_label.style().unpolish(self.quiz_screen.timer_label)
        self.quiz_screen.timer_label.style().polish(self.quiz_screen.timer_label)

    def finish_quiz(self):
        self.timer.stop()
        self.results_screen.display_results(self.username, self.answers, self.questions_pool)
        self.stacked_widget.setCurrentIndex(2)

    def restart_quiz(self):
        self.welcome_screen.reset_input()
        self.stacked_widget.setCurrentIndex(0)

    def closeEvent(self, event):
        # Cleanly shut down local API server
        self.api_server_thread.shutdown_server()
        event.accept()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
