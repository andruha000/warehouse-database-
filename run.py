#!/usr/bin/env python3
import os
import sys

def main():
    print("Запуск приложения складского учета...")
    
    # Проверка виртуального окружения
    if not os.path.exists('venv'):
        print("Виртуальное окружение не найдено.")
        input("Нажмите Enter для выхода...")
        return
    
    # Проверка папки src
    if not os.path.exists('src'):
        print("Папка src не найдена!")
        input("Нажмите Enter для выхода...")
        return
        
    # Запус приложения
    try:
        src_path = os.path.join(os.path.dirname(__file__), 'src')
        sys.path.insert(0, src_path)
        from main import main as app_main
        app_main()
        
    except Exception as e:
        print(f"Ошибка запуска приложения: {e}")
        import traceback
        traceback.print_exc()
        input("Нажмите Enter для выхода...")

if __name__ == "__main__":
    main()