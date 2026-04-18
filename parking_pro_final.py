import customtkinter as ctk
import mysql.connector
from tkinter import messagebox
from datetime import datetime
import os

# ================= BACKEND CLASS =================
class DBManager:
    def __init__(self):
        try:
            self.db = mysql.connector.connect(
                host="localhost",
                user="root",
                password="ketan", # <--- CHANGE THIS
                database="ParkingDB"
            )
            self.cursor = self.db.cursor()
        except Exception as e:
            messagebox.showerror("Connection Error", f"Check MySQL: {e}")

    def add_entry(self, v_no, v_tp, fee):
        sql = "INSERT INTO ParkingLogs (vehicle_no, vehicle_type, fee) VALUES (%s, %s, %s)"
        self.cursor.execute(sql, (v_no, v_tp, fee))
        self.db.commit()

    def find_entry(self, v_no):
        self.cursor.execute("SELECT vehicle_no, vehicle_type, fee, entry_time FROM ParkingLogs WHERE vehicle_no=%s", (v_no,))
        return self.cursor.fetchone()

    def delete_entry(self, v_no):
        # We fetch the data before deleting so we can log the earnings
        record = self.find_entry(v_no)
        if record:
            self.cursor.execute("DELETE FROM ParkingLogs WHERE vehicle_no=%s", (v_no,))
            self.db.commit()
            return record # Return the record data for logging
        return None

    def get_total_parked(self):
        self.cursor.execute("SELECT COUNT(*) FROM ParkingLogs")
        return self.cursor.fetchone()[0]

# ================= FRONTEND GUI =================
class ParkingApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.db_manager = DBManager()
        
        self.title("Smart Parking Pro + Earnings Log")
        self.geometry("500x750")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        # Title
        ctk.CTkLabel(self, text="PARKING SYSTEM", font=("Roboto", 28, "bold"), text_color="#3b8ed0").pack(pady=30)

        # Inputs
        self.v_no = ctk.CTkEntry(self, placeholder_text="Enter Vehicle Number...", width=350, height=45)
        self.v_no.pack(pady=10)

        self.v_tp = ctk.CTkOptionMenu(self, values=["Car", "Motorcycle", "Heavy Vehicle"], width=350, height=40)
        self.v_tp.pack(pady=10)

        self.fee = ctk.CTkEntry(self, placeholder_text="Prepaid Fee Amount ($)", width=350, height=45)
        self.fee.pack(pady=10)

        # Control Buttons
        ctk.CTkButton(self, text="🔍 SEARCH RECORD", fg_color="#34495e", hover_color="#2c3e50", width=350, height=40, command=self.search_ui).pack(pady=15)
        ctk.CTkButton(self, text="✅ CHECK-IN", fg_color="#27ae60", hover_color="#219150", width=350, height=45, font=("Arial", 14, "bold"), command=self.check_in_ui).pack(pady=5)
        ctk.CTkButton(self, text="🗑️ CHECK-OUT & LOG EARNINGS", fg_color="#e74c3c", hover_color="#c0392b", width=350, height=45, font=("Arial", 14, "bold"), command=self.check_out_ui).pack(pady=5)

        # Display Box
        self.display_box = ctk.CTkTextbox(self, width=380, height=130, border_width=2, border_color="#3b8ed0", font=("Consolas", 13))
        self.display_box.pack(pady=25)
        self.display_box.insert("0.0", "--- SYSTEM READY ---\nSearch or perform Check-In.")

        # Live Counter
        self.counter_label = ctk.CTkLabel(self, text=f"Vehicles Currently Parked: {self.db_manager.get_total_parked()}", font=("Arial", 15, "bold"))
        self.counter_label.pack(side="bottom", pady=25)

    def search_ui(self):
        no = self.v_no.get().upper()
        if not no: return
        res = self.db_manager.find_entry(no)
        self.display_box.delete("0.0", "end")
        if res:
            self.display_box.insert("0.0", f"FOUND\n----\nNo: {res[0]}\nType: {res[1]}\nFee: ${res[2]}\nIn: {res[3]}")
        else:
            self.display_box.insert("0.0", "No record found.")

    def check_in_ui(self):
        no = self.v_no.get().upper()
        fee = self.fee.get()
        if no and fee:
            try:
                self.db_manager.add_entry(no, self.v_tp.get(), float(fee))
                messagebox.showinfo("Success", "Vehicle Checked In.")
                self.refresh_system()
            except: messagebox.showerror("Error", "Check data.")

    def check_out_ui(self):
        no = self.v_no.get().upper()
        record_data = self.db_manager.delete_entry(no)
        if record_data:
            self.save_to_earnings(record_data)
            messagebox.showinfo("Success", f"Vehicle {no} Removed.\nEarnings Logged to Text File.")
            self.refresh_system()
        else:
            messagebox.showerror("Error", "Vehicle not found.")

    # --- NEW FEATURE: SAVE TO TEXT FILE ---
    def save_to_earnings(self, data):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] EXIT: {data[0]} | Type: {data[1]} | Fee Collected: ${data[2]}\n"
        
        with open("earnings_report.txt", "a") as f:
            f.write(log_entry)

    def refresh_system(self):
        self.v_no.delete(0, 'end')
        self.fee.delete(0, 'end')
        self.display_box.delete("0.0", "end")
        self.display_box.insert("0.0", "System Updated.\nCheck earnings_report.txt for logs.")
        self.counter_label.configure(text=f"Vehicles Currently Parked: {self.db_manager.get_total_parked()}")

if __name__ == "__main__":
    app = ParkingApp()
    app.mainloop()