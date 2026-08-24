BG_PRIMARY = "#1A1B22"
BG_SECONDARY = "#24252E"
TEXT_PRIMARY = "#EAEAF0"
TEXT_SECONDARY = "#9799A6"
ACCENT = "#E5484D"
ACCENT_HOVER = "#F05559"
SUCCESS = "#3DD68C"
ERROR = "#F04438"
WARNING = "#F5A623"
BORDER = "#33343E"

STYLESHEET = f"""
QWidget {{
    background-color: {BG_PRIMARY};
    color: {TEXT_PRIMARY};
    font-family: "Segoe UI";
    font-size: 10pt;
}}

QTabWidget::pane {{
    border: none;
    background-color: {BG_PRIMARY};
}}

QTabBar::tab {{
    background-color: {BG_SECONDARY};
    color: {TEXT_SECONDARY};
    padding: 8px 18px;
    margin-right: 2px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
}}

QTabBar::tab:selected {{
    background-color: {ACCENT};
    color: white;
}}

QPushButton {{
    background-color: {ACCENT};
    color: white;
    border: none;
    border-radius: 6px;
    padding: 8px 16px;
    font-weight: 600;
}}

QPushButton:hover {{
    background-color: {ACCENT_HOVER};
}}

QPushButton:disabled {{
    background-color: #3A3B45;
    color: {TEXT_SECONDARY};
}}

QPushButton#botaoSecundario {{
    background-color: {BG_SECONDARY};
    color: {TEXT_PRIMARY};
}}

QLineEdit, QComboBox, QSpinBox {{
    background-color: {BG_SECONDARY};
    border: 1px solid {BORDER};
    border-radius: 6px;
    padding: 6px 8px;
    color: {TEXT_PRIMARY};
}}

QProgressBar {{
    background-color: {BG_SECONDARY};
    border-radius: 6px;
    text-align: center;
    color: {TEXT_PRIMARY};
    height: 16px;
}}

QProgressBar::chunk {{
    background-color: {ACCENT};
    border-radius: 6px;
}}

QFrame#card {{
    background-color: {BG_SECONDARY};
    border-radius: 8px;
}}

QScrollArea {{
    border: none;
}}

QTableView {{
    background-color: {BG_SECONDARY};
    gridline-color: {BORDER};
    selection-background-color: {ACCENT};
    border-radius: 6px;
}}

QHeaderView::section {{
    background-color: #2C2D38;
    color: {TEXT_SECONDARY};
    padding: 6px;
    border: none;
}}

QLabel#aviso {{
    color: {WARNING};
}}

QLabel#erro {{
    color: {ERROR};
}}

QLabel#sucesso {{
    color: {SUCCESS};
}}
"""
