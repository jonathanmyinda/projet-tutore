import customtkinter as ctk

from config import APP_NAME
from database.db_manager import DatabaseManager
from views.login_view import LoginView
from views.main_view import MainView


ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.geometry("1280x780")
        self.minsize(1080, 680)
        self.db = DatabaseManager()
        self.show_login()

    def clear(self):
        for child in self.winfo_children():
            child.destroy()

    def show_login(self):
        self.clear()
        LoginView(self, self.db, self.show_main)

    def show_main(self, admin):
        self.clear()
        MainView(self, self.db, admin, self.show_login)


if __name__ == "__main__":
    App().mainloop()

