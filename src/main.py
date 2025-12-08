import customtkinter as ctk
from database.db_handler import Database
from gui.main_window import MainApp

def main():
    ctk.set_appearance_mode("Dark")
    ctk.set_default_color_theme("green")
    
    # Подключение к БД
    db_config = {
        'host': 'localhost',
        'database': 'warehouse_db',
        'user': 'admin',
        'password': 'admin123',
        'port': '5432'
    }
    
    try:
        db = Database(**db_config)
        app = MainApp(db)
        app.mainloop()
    except Exception as e:
        print(f"Ошибка подключения к БД: {e}")
        # Окно с ошибкой
        error_window = ctk.CTk()
        error_window.title("Ошибка подключения")
        error_window.geometry("500x250")
        
        error_text = f"""Не удалось подключиться к БД:

{str(e)}

Убедитесь что, Docker и контейнеры запущены, БД готова к работе
Подробности в терминале."""
        
        label = ctk.CTkLabel(error_window, text=error_text, justify="left")
        label.pack(pady=20, padx=20)
        
        def close_app():
            error_window.destroy()
            exit()
            
        button = ctk.CTkButton(error_window, text="Выход", command=close_app)
        button.pack(pady=10)
        error_window.mainloop()

if __name__ == "__main__": main()