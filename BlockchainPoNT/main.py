# --- main.py ---
from gui_app import ProNetTraGUI

if __name__ == "__main__":
    # Ensure all required libraries are installed: pip install psutil customtkinter websocket-client
    app = ProNetTraGUI()
    app.mainloop()