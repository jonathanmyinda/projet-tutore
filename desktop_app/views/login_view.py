import customtkinter as ctk

from services.auth_service import AuthService


class LoginView(ctk.CTkFrame):
    def __init__(self, master, db, on_success):
        super().__init__(master, corner_radius=20)
        self.auth = AuthService(db)
        self.on_success = on_success
        self.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(self, text="Mallarme", font=ctk.CTkFont(size=32, weight="bold")).pack(padx=52, pady=(38, 8))
        ctk.CTkLabel(self, text="Administration interne securisee").pack(pady=(0, 22))
        self.email = ctk.CTkEntry(self, width=330, placeholder_text="Email")
        self.email.insert(0, "admin@mallarme.com")
        self.email.pack(pady=8)
        self.password = ctk.CTkEntry(self, width=330, placeholder_text="Mot de passe", show="*")
        self.password.insert(0, "admin123")
        self.password.pack(pady=8)
        self.message = ctk.CTkLabel(self, text="", text_color="#EF4444")
        self.message.pack(pady=6)
        ctk.CTkButton(self, width=330, text="Se connecter", command=self.submit).pack(pady=(6, 38))
        self.password.bind("<Return>", lambda _: self.submit())

    def submit(self):
        try:
            admin = self.auth.authenticate(self.email.get(), self.password.get())
            self.on_success(admin)
        except Exception as exc:
            self.message.configure(text=str(exc))
