import sys
import os

# Set Python Path to include current directory
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from PySide6.QtWidgets import QApplication
from src.ui.main_window import MainWindow
from src.ui.styles import DARK_THEME_STYLE

def main():
    # Setup QApplication
    app = QApplication(sys.argv)
    
    # Apply our custom Honkai: Star Rail themed dark style sheet
    app.setStyleSheet(DARK_THEME_STYLE)
    
    # Initialize and show main dashboard window
    window = MainWindow()
    window.show()
    
    # Run event loop
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
