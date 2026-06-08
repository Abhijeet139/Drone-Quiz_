# styles.py

THEME_DARK = """
QMainWindow {
    background-color: #0F172A;
}

/* Base Panel / Container Styling */
QWidget#welcomeScreen, QWidget#quizScreen, QWidget#resultsScreen {
    background-color: #0F172A;
}

QFrame#cardPanel {
    background-color: rgba(30, 41, 59, 0.7);
    border: 1px solid #334155;
    border-radius: 16px;
}

QFrame#resultsCard {
    background-color: rgba(30, 41, 59, 0.75);
    border: 2px solid #0EA5E9;
    border-radius: 16px;
}

QFrame#questionCard {
    background-color: rgba(30, 41, 59, 0.5);
    border: 1px solid #334155;
    border-radius: 12px;
}

QScrollArea {
    background-color: transparent;
    border: none;
}

QScrollArea > QWidget > QWidget {
    background-color: transparent;
}

/* Headings and Text */
QLabel#titleLabel {
    font-size: 26px;
    font-weight: bold;
    color: #F8FAFC;
    font-family: 'Outfit', 'Inter', 'Segoe UI', sans-serif;
}

QLabel#subtitleLabel {
    font-size: 14px;
    color: #94A3B8;
    font-family: 'Inter', 'Segoe UI', sans-serif;
}

QLabel#welcomeHeading {
    font-size: 32px;
    font-weight: bold;
    color: #F8FAFC;
    font-family: 'Outfit', 'Segoe UI', sans-serif;
}

QLabel#questionText {
    font-size: 18px;
    font-weight: 600;
    color: #F8FAFC;
    line-height: 140%;
    font-family: 'Inter', 'Segoe UI', sans-serif;
}

QLabel#statsLabel {
    font-size: 14px;
    color: #38BDF8;
    font-weight: bold;
    font-family: 'Inter', 'Segoe UI', sans-serif;
}

QLabel#timerLabel {
    font-size: 20px;
    font-weight: bold;
    color: #38BDF8;
    font-family: 'Consolas', 'Courier New', monospace;
}

QLabel#timerLabelWarning {
    font-size: 20px;
    font-weight: bold;
    color: #F97316;
    font-family: 'Consolas', 'Courier New', monospace;
}

QLabel#scoreLabel {
    font-size: 48px;
    font-weight: bold;
    color: #10B981;
    font-family: 'Outfit', 'Segoe UI', sans-serif;
}

QLabel#rankLabel {
    font-size: 22px;
    font-weight: bold;
    color: #38BDF8;
    font-family: 'Outfit', 'Segoe UI', sans-serif;
}

/* User Inputs */
QLineEdit {
    background-color: #1E293B;
    border: 1.5px solid #334155;
    border-radius: 8px;
    padding: 12px 16px;
    color: #F8FAFC;
    font-size: 14px;
    font-family: 'Inter', sans-serif;
}

QLineEdit:focus {
    border: 1.5px solid #0EA5E9;
    background-color: #0F172A;
}

QLineEdit::placeholder {
    color: #64748B;
}

/* Primary Action Buttons */
QPushButton#primaryButton {
    background-color: #0EA5E9;
    color: #FFFFFF;
    border: none;
    border-radius: 8px;
    padding: 12px 24px;
    font-size: 14px;
    font-weight: bold;
    font-family: 'Inter', sans-serif;
}

QPushButton#primaryButton:hover {
    background-color: #38BDF8;
}

QPushButton#primaryButton:pressed {
    background-color: #0284C7;
}

QPushButton#primaryButton:disabled {
    background-color: #334155;
    color: #64748B;
}

/* Secondary Actions Buttons */
QPushButton#secondaryButton {
    background-color: transparent;
    color: #E2E8F0;
    border: 1.5px solid #475569;
    border-radius: 8px;
    padding: 12px 24px;
    font-size: 14px;
    font-weight: bold;
    font-family: 'Inter', sans-serif;
}

QPushButton#secondaryButton:hover {
    background-color: rgba(71, 85, 105, 0.2);
    border-color: #0EA5E9;
    color: #38BDF8;
}

QPushButton#secondaryButton:pressed {
    background-color: rgba(71, 85, 105, 0.4);
}

QPushButton#secondaryButton:disabled {
    border-color: #1E293B;
    color: #475569;
}

/* Danger / Orange / Bonus Buttons */
QPushButton#bonusButton {
    background-color: #F97316;
    color: #FFFFFF;
    border: none;
    border-radius: 8px;
    padding: 12px 24px;
    font-size: 14px;
    font-weight: bold;
    font-family: 'Inter', sans-serif;
}

QPushButton#bonusButton:hover {
    background-color: #FB923C;
}

QPushButton#bonusButton:pressed {
    background-color: #EA580C;
}

/* Interactive Option Radio Cards */
QRadioButton {
    padding: 14px 18px;
    background-color: #1E293B;
    border: 1.5px solid #334155;
    border-radius: 10px;
    color: #E2E8F0;
    font-size: 14px;
    font-family: 'Inter', sans-serif;
    spacing: 12px;
}

QRadioButton::hover {
    border: 1.5px solid #0EA5E9;
    background-color: rgba(14, 165, 233, 0.03);
}

QRadioButton::checked {
    border: 2px solid #0EA5E9;
    background-color: rgba(14, 165, 233, 0.1);
    color: #38BDF8;
    font-weight: 600;
}

QRadioButton::indicator {
    width: 18px;
    height: 18px;
    border-radius: 9px;
    border: 2px solid #475569;
    background-color: #0F172A;
}

QRadioButton::indicator::hover {
    border-color: #0EA5E9;
}

QRadioButton::indicator::checked {
    border-color: #0EA5E9;
    background-color: #0EA5E9;
    image: url(no_image_needed_drawing_vector); /* Prevents default check mark */
}

/* Custom styled indicator checked dot */
QRadioButton::indicator:checked {
    border: 2px solid #0EA5E9;
    background-color: #0EA5E9;
    width: 10px;
    height: 10px;
    border-radius: 5px;
    margin: 4px;
}

/* Horizontal Progress Bar */
QProgressBar {
    background-color: #1E293B;
    border: 1px solid #334155;
    border-radius: 6px;
    text-align: center;
    color: transparent; /* Hide percentage text to keep clean look */
    height: 10px;
}

QProgressBar::chunk {
    background-color: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, stop:0 #0EA5E9, stop:1 #10B981);
    border-radius: 5px;
}

/* ScrollBar Styling */
QScrollBar:vertical {
    border: none;
    background: #0F172A;
    width: 8px;
    margin: 0px 0px 0px 0px;
}

QScrollBar::handle:vertical {
    background: #334155;
    min-height: 20px;
    border-radius: 4px;
}

QScrollBar::handle:vertical:hover {
    background: #475569;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
    background: none;
}

/* Details Review Panel Styling */
QFrame#reviewItemFrame {
    background-color: #1E293B;
    border: 1px solid #334155;
    border-radius: 8px;
    margin-bottom: 8px;
}

QFrame#reviewItemFrame[correct="true"] {
    border-left: 5px solid #10B981;
}

QFrame#reviewItemFrame[correct="false"] {
    border-left: 5px solid #EF4444;
}

QFrame#reviewItemFrame[correct="skipped"] {
    border-left: 5px solid #F59E0B;
}

QLabel#reviewQuestionText {
    font-size: 14px;
    font-weight: 600;
    color: #F8FAFC;
}

QLabel#reviewSelectionLabel {
    font-size: 13px;
    color: #E2E8F0;
}

QLabel#reviewExplanationLabel {
    font-size: 13px;
    color: #94A3B8;
    font-style: italic;
}
"""

def get_theme():
    return THEME_DARK
