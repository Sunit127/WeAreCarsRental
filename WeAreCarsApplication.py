import tkinter as tk
from tkinter import messagebox, ttk
from PIL import Image, ImageTk 
import datetime
import csv
from fpdf import FPDF
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
import re
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Staff:
    def __init__(self, username="sta001", password="givemethekeys123"):
        self.username = username
        self.password = password

    def login(self, username, password):
        return self.username == username and self.password == password

class Customer:
    def __init__(self, first_name, surname, address, age, license_valid, email=""):
        self.first_name = first_name
        self.surname = surname
        self.address = address
        self.age = age
        self.license_valid = license_valid
        self.email = email

class Booking:
    def __init__(self, customer, days, car_type, fuel_type, extras):
        self.customer = customer
        self.days = days
        self.car_type = car_type
        self.fuel_type = fuel_type
        self.extras = extras
        self.date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.total_cost = self.calculate_total()
        self.confirmation = self.generate_confirmation()

    def calculate_total(self):
        base_rate = 25 * self.days
        car_extra = {"City": 0, "Family": 50, "Sports": 75, "SUV": 65}
        fuel_extra = {"Petrol": 0, "Diesel": 0, "Hybrid": 30, "Full Electric": 50}
        extra_charges = 0
        if self.extras["Unlimited Mileage"]:
            extra_charges += 10 * self.days
        if self.extras["Breakdown Cover"]:
            extra_charges += 2 * self.days
        return base_rate + car_extra[self.car_type] + fuel_extra[self.fuel_type] + extra_charges

    def generate_confirmation(self):
        return f"""
==== WeAreCars Booking Confirmation & Receipt ====
    Date/Time: {self.date}
    Name: {self.customer.first_name} {self.customer.surname}
    Address: {self.customer.address}
    Email: {self.customer.email}
    Age: {self.customer.age}
    License Valid: {"Yes" if self.customer.license_valid else "No"}
    -------------------------------
    Car Type: {self.car_type}
    Fuel Type: {self.fuel_type}
    Rental Days: {self.days}
    Unlimited Mileage: {"Yes" if self.extras["Unlimited Mileage"] else "No"}
    Breakdown Cover: {"Yes" if self.extras["Breakdown Cover"] else "No"}
    -------------------------------
    Total Cost: £{self.total_cost}
    ===================================
    """

class WeAreCarsApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("WeAreCars Rental System")
        self.geometry("800x600")
        self.staff_account = Staff()
        self.bookings = []
        
        self.email_config = {
            "SMTP_SERVER": "smtp.gmail.com",
            "SMTP_PORT": 587,
            "EMAIL_ADDRESS": os.getenv("SMTP_USER", ""),
            "EMAIL_PASSWORD": os.getenv("SMTP_PASS", "")
        }
        
        try:
            logo_img = Image.open("logo.webp")
            logo_img = logo_img.resize((50, 50))
            self.logo_photo = ImageTk.PhotoImage(logo_img)
        except Exception as e:
            print("Logo load error:", e)
            self.logo_photo = None
            
        self.show_splash_screen()

    def clear_window(self):
        for widget in self.winfo_children():
            widget.destroy()

    def add_logo(self, size=None):
        if self.logo_photo:
            try:
                if size:
                    logo_img = Image.open("logo.webp")
                    logo_img = logo_img.resize(size)
                    logo_photo = ImageTk.PhotoImage(logo_img)
                else:
                    logo_photo = self.logo_photo
                    
                logo_label = tk.Label(self, image=logo_photo, bg="white")
                if size:
                    logo_label.image = logo_photo
                logo_label.place(x=8, y=8)
            except Exception as e:
                print("Logo load error:", e)

    def validate_alpha(self, P):
        if P == "":
            return True
        return P.replace(" ", "").isalpha()

    def validate_address(self, P):
        if P == "":
            return True
        return any(c.isalpha() for c in P)

    def validate_email(self, P):
        if P == "":
            return True
        return True

    def generate_pdf(self, booking, filename="booking_confirmation.pdf"):
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)
        
        try:
            pdf.image("logo.webp", x=8, y=8, w=20)
        except:
            pass
        
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(0, 10, "WeAreCars Booking Confirmation & Receipt", ln=1, align='C')
        pdf.ln(10)
        
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(0, 10, "Customer Details", ln=1)
        pdf.set_font("Arial", size=12)
        pdf.cell(0, 10, f"Name: {booking.customer.first_name} {booking.customer.surname}", ln=1)
        pdf.cell(0, 10, f"Address: {booking.customer.address}", ln=1)
        pdf.cell(0, 10, f"Email: {booking.customer.email}", ln=1)
        pdf.cell(0, 10, f"Age: {booking.customer.age}", ln=1)
        pdf.cell(0, 10, f"License Valid: {'Yes' if booking.customer.license_valid else 'No'}", ln=1)
        pdf.ln(5)
        
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(0, 10, "Booking Details", ln=1)
        pdf.set_font("Arial", size=12)
        pdf.cell(0, 10, f"Car Type: {booking.car_type}", ln=1)
        pdf.cell(0, 10, f"Fuel Type: {booking.fuel_type}", ln=1)
        pdf.cell(0, 10, f"Rental Days: {booking.days}", ln=1)
        pdf.cell(0, 10, f"Unlimited Mileage: {'Yes' if booking.extras['Unlimited Mileage'] else 'No'}", ln=1)
        pdf.cell(0, 10, f"Breakdown Cover: {'Yes' if booking.extras['Breakdown Cover'] else 'No'}", ln=1)
        pdf.ln(5)
        
        pdf.set_font("Arial", 'B', 14)
        pdf.cell(0, 10, f"Total Cost: £{booking.total_cost}", ln=1)
        
        pdf.set_font("Arial", 'I', 8)
        pdf.cell(0, 10, f"Generated on {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=1)
        
        pdf.output(filename)
        return filename

    def send_confirmation_email(self, booking, recipient_email):
        if not self.email_config["EMAIL_ADDRESS"] or not self.email_config["EMAIL_PASSWORD"]:
            messagebox.showwarning("Email Not Configured", 
                                "Email functionality is not properly configured.\n"
                                "Please set up SMTP_USER and SMTP_PASS in your .env file.")
            return False

        msg = MIMEMultipart()
        msg['From'] = self.email_config["EMAIL_ADDRESS"]
        msg['To'] = recipient_email
        msg['Subject'] = "WeAreCars Booking Confirmation"
        
        text = MIMEText(booking.confirmation)
        msg.attach(text)
        
        pdf_filename = self.generate_pdf(booking)
        with open(pdf_filename, "rb") as f:
            attach = MIMEApplication(f.read(), _subtype="pdf")
            attach.add_header('Content-Disposition', 'attachment', filename=pdf_filename)
            msg.attach(attach)
        
        try:
            server = smtplib.SMTP(self.email_config["SMTP_SERVER"], self.email_config["SMTP_PORT"])
            server.starttls()
            
            try:
                server.login(self.email_config["EMAIL_ADDRESS"], self.email_config["EMAIL_PASSWORD"])
            except smtplib.SMTPAuthenticationError:
                messagebox.showerror("Email Failed", 
                    "Failed to authenticate with email server.\n\n"
                    "Possible solutions:\n"
                    "1. Check your email and password\n"
                    "2. Enable 'Less secure app access' at:\n"
                    "   https://myaccount.google.com/lesssecureapps\n"
                    "3. If using 2FA, generate an app password at:\n"
                    "   https://myaccount.google.com/apppasswords")
                return False
            
            server.send_message(msg)
            server.quit()
            return True
        except Exception as e:
            messagebox.showerror("Email Failed", 
                f"Failed to send email: Confirmation and Receipt"
                  "Please check your internet connection")
            return False

    def show_dashboard(self):
        self.clear_window()
        self.add_logo()
        
        tk.Label(self, text="Staff Dashboard", font=("Arial", 18, "bold")).pack(pady=(50,20))
        
        tk.Button(self, text="New Booking", command=self.show_booking_form, 
                 bg="green", fg="white", font=("Arial", 14), width=25).pack(pady=14)
        tk.Button(self, text="View Rented Cars", command=self.show_rented_cars,
                 bg="blue", fg="white", font=("Arial", 14), width=25).pack(pady=14)
        tk.Button(self, text="View Booking Confirmations", command=self.show_confirmations,
                 bg="purple", fg="white", font=("Arial", 14), width=25).pack(pady=14)
        tk.Button(self, text="Logout", command=self.show_login_screen,
                 bg="red", fg="white", font=("Arial", 14), width=25).pack(pady=14)

    def show_confirmations(self):
        self.clear_window()
        self.add_logo()
        
        tk.Label(self, text="Booking Confirmations", font=("Arial", 18, "bold")).pack(pady=(50,10))

        if not self.bookings:
            tk.Label(self, text="No bookings yet!", font=("Arial", 14)).pack(pady=10)
            tk.Button(self, text="Back to Dashboard", command=self.show_dashboard, 
                     bg="gray", fg="white", font=("Arial", 12)).pack(pady=30)
            return

        main_frame = tk.Frame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=10)

        list_frame = tk.Frame(main_frame)
        list_frame.pack(side="left", fill="y", padx=(0,10))

        preview_frame = tk.Frame(main_frame)
        preview_frame.pack(side="right", fill="both", expand=True)

        tk.Label(list_frame, text="Select Booking:", font=("Arial", 12)).pack()
        listbox = tk.Listbox(list_frame, width=30, height=15, font=("Arial", 11))
        listbox.pack(fill="y", expand=True)

        for i, booking in enumerate(self.bookings, 1):
            listbox.insert("end", f"Booking {i}: {booking.customer.first_name} {booking.customer.surname}")

        tk.Label(preview_frame, text="Confirmation Details:", font=("Arial", 12)).pack()
        text_widget = tk.Text(preview_frame, wrap="word", font=("Courier", 10), 
                             height=20, width=60, state="disabled")
        text_widget.pack(fill="both", expand=True)

        scrollbar = tk.Scrollbar(preview_frame, command=text_widget.yview)
        scrollbar.pack(side="right", fill="y")
        text_widget.config(yscrollcommand=scrollbar.set)

        def show_selected_confirmation(event):
            selection = listbox.curselection()
            if selection:
                index = selection[0]
                text_widget.config(state="normal")
                text_widget.delete(1.0, "end")
                text_widget.insert("end", self.bookings[index].confirmation)
                text_widget.config(state="disabled")

        listbox.bind("<<ListboxSelect>>", show_selected_confirmation)

        button_frame = tk.Frame(self)
        button_frame.pack(pady=10)

        tk.Button(button_frame, text="Back to Dashboard", command=self.show_dashboard, 
                 bg="gray", fg="white", font=("Arial", 12)).pack(side="left", padx=5)
        tk.Button(button_frame, text="Print Selected", command=lambda: self.print_confirmation(listbox), 
                 bg="blue", fg="white", font=("Arial", 12)).pack(side="left", padx=5)
        tk.Button(button_frame, text="Export as PDF", command=lambda: (
            self.generate_pdf(self.bookings[listbox.curselection()[0]]),
            messagebox.showinfo("PDF Generated", "PDF confirmation has been generated")
        ), bg="green", fg="white", font=("Arial", 12)).pack(side="left", padx=5)

    def print_confirmation(self, listbox):
        selection = listbox.curselection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a booking first")
            return
        
        index = selection[0]
        confirmation = self.bookings[index].confirmation
        
        try:
            with open("temp_confirmation.txt", "w") as f:
                f.write(confirmation)
            messagebox.showinfo("Print", "Confirmation saved to temp_confirmation.txt for printing")
        except Exception as e:
            messagebox.showerror("Error", f"Could not save confirmation: {str(e)}")

    def show_summary_screen(self, booking):
        self.clear_window()
        self.add_logo()
        
        tk.Label(self, text="Confirm Booking Summary", font=("Arial", 18, "bold")).pack(pady=(50,20))
        
        summary_text = tk.Text(self, wrap="word", font=("Courier", 11), height=18, width=80)
        summary_text.insert("1.0", booking.confirmation)
        summary_text.config(state="disabled")
        summary_text.pack(padx=10, pady=10)

        button_frame = tk.Frame(self)
        button_frame.pack(pady=10)
        
        def confirm_and_save():
            self.bookings.append(booking)
            with open("bookings.txt", "a") as file:
                file.write(booking.confirmation)
                file.write("\n\n")
            messagebox.showinfo("Booking Confirmed", "Booking saved successfully!")
            self.show_dashboard()

        tk.Button(button_frame, text="Confirm & Save", command=confirm_and_save, 
                 bg="green", fg="white", font=("Arial", 12)).pack(side="left", padx=5)
        
        tk.Button(button_frame, text="Generate PDF", command=lambda: (
            self.generate_pdf(booking),
            messagebox.showinfo("PDF Generated", "PDF confirmation has been generated")
        ), bg="blue", fg="white", font=("Arial", 12)).pack(side="left", padx=5)
        
        if booking.customer.email:
            tk.Button(button_frame, text="Email Confirmation", command=lambda: (
                self.send_confirmation_email(booking, booking.customer.email) and
                messagebox.showinfo("Email Sent", "Confirmation has been sent to your email")
            ), bg="purple", fg="white", font=("Arial", 12)).pack(side="left", padx=5)
        
        tk.Button(button_frame, text="Go Back", command=self.show_booking_form, 
                 bg="gray", fg="white", font=("Arial", 12)).pack(side="left", padx=5)

    def animate_car(self, car_label, start_pos, end_pos, duration=3000):
        steps = 30
        step_time = duration // steps
        step_size = (end_pos - start_pos) / steps
        
        def move_car(step=0):
            if step < steps:
                new_pos = start_pos + step_size * step
                car_label.place(x=new_pos)
                self.after(step_time, move_car, step + 1)
        
        move_car()

    def show_splash_screen(self):
        self.clear_window()
        try:
            bg_image = Image.open("BackgroundImage.webp")
            bg_image = bg_image.resize((800, 600))
            self.bg_photo = ImageTk.PhotoImage(bg_image)
            bg_label = tk.Label(self, image=self.bg_photo)
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
            
            if self.logo_photo:
                logo_img = Image.open("logo.webp")
                logo_img = logo_img.resize((100, 100))
                splash_logo = ImageTk.PhotoImage(logo_img)
                logo_label = tk.Label(self, image=splash_logo, bg="#ffffff")
                logo_label.image = splash_logo
                logo_label.place(relx=0.05, rely=0.05)
            
            car_img = Image.open("car.jpg")
            car_img = car_img.resize((150, 75))
            self.car_photo = ImageTk.PhotoImage(car_img)
            car_label = tk.Label(self, image=self.car_photo, bg=self["bg"])
            car_label.place(x=-100, y=400)
            
            self.animate_car(car_label, -100, 800, 3000)
            
        except Exception as e:
            print("Image load error:", e)
            self.configure(bg="white")

        tk.Label(self, text="Welcome to WeAreCars!", font=("Arial", 26, "bold"), 
                fg="red", bg=self["bg"]).place(relx=0.5, rely=0.25, anchor="center")
        tk.Label(self, text="Starting your journey...", font=("Arial", 14), 
                fg="red", bg=self["bg"]).place(relx=0.5, rely=0.35, anchor="center")
        tk.Label(self, text="(Tip: Login as staff, click 'New Booking', fill details & confirm!)", 
                font=("Arial", 10), fg="red", bg=self["bg"]).place(relx=0.5, rely=0.42, anchor="center")
        
        self.after(3000, self.show_login_screen)

    def show_help(self, message):
        messagebox.showinfo("Help", message)

    def show_login_screen(self):
        self.clear_window()
        if self.logo_photo:
            logo_label = tk.Label(self, image=self.logo_photo, bg="white")
            logo_label.place(x=10, y=10)
            
        tk.Label(self, text="Staff Login", font=("Arial", 18, "bold")).pack(pady=(50,20))
        tk.Label(self, text="Username:", font=("Arial", 12)).pack()
        username_entry = tk.Entry(self, font=("Arial", 12))
        username_entry.pack(pady=5)
        tk.Label(self, text="Password:", font=("Arial", 12)).pack()
        password_entry = tk.Entry(self, show="*", font=("Arial", 12))
        password_entry.pack(pady=5)

        def attempt_login():
            username = username_entry.get()
            password = password_entry.get()
            if self.staff_account.login(username, password):
                self.show_dashboard()
            else:
                messagebox.showerror("Login Failed", "Invalid credentials!")

        tk.Button(self, text="Login", command=attempt_login, bg="red", fg="white", font=("Arial", 12)).pack(pady=10)
        tk.Button(self, text="Help", command=lambda: self.show_help("Enter your username and password to log in.\n\nDefault credentials:\nUsername: sta001\nPassword: givemethekeys123"), 
                  bg="blue", fg="white", font=("Arial", 12)).pack(pady=5)

    def show_booking_form(self):
        self.clear_window()
        self.add_logo(size=(25, 25))  # Smaller logo for booking form
        
        form_frame = tk.Frame(self)
        form_frame.pack(pady=(50,20), padx=20, fill="both", expand=True)

        vcmd_alpha = (self.register(self.validate_alpha), '%P')
        vcmd_address = (self.register(self.validate_address), '%P')

        tk.Label(form_frame, text="New Booking", font=("Arial", 18, "bold")).grid(row=0, column=0, columnspan=2, pady=20)
        
        labels = ["First Name*", "Surname*", "Address*", "Email", "Age*", "Valid License (Yes/No)*", "Rental Days (1-28)*"]
        entries = {}

        for i, label in enumerate(labels):
            tk.Label(form_frame, text=label, font=("Arial", 12)).grid(row=i+1, column=0, padx=10, pady=5, sticky="w")

            if label == "First Name*":
                entry = tk.Entry(form_frame, font=("Arial", 12), validate="key", validatecommand=vcmd_alpha)
            elif label == "Surname*":
                entry = tk.Entry(form_frame, font=("Arial", 12), validate="key", validatecommand=vcmd_alpha)
            elif label == "Address*":
                entry = tk.Entry(form_frame, font=("Arial", 12), validate="key", validatecommand=vcmd_address)
            elif label == "Email":
                entry = tk.Entry(form_frame, font=("Arial", 12))
            elif label == "Valid License (Yes/No)*":
                license_var = tk.StringVar(value="Yes")
                tk.Radiobutton(form_frame, text="Yes", variable=license_var, value="Yes", font=("Arial", 12)).grid(row=i+1, column=1, sticky="w")
                tk.Radiobutton(form_frame, text="No", variable=license_var, value="No", font=("Arial", 12)).grid(row=i+1, column=1, padx=60, sticky="w")
                entries[label] = license_var
                continue
            elif label == "Age*":
                entry = ttk.Combobox(form_frame, values=list(range(18, 100)), font=("Arial", 12), state="readonly")
            else:
                entry = tk.Entry(form_frame, font=("Arial", 12))
            
            entry.grid(row=i+1, column=1, pady=5, sticky="ew")
            entries[label] = entry

        tk.Label(form_frame, text="Car Type*", font=("Arial", 12)).grid(row=8, column=0, padx=10, pady=5, sticky="w")
        car_type_cb = ttk.Combobox(form_frame, values=["City", "Family", "Sports", "SUV"], font=("Arial", 12))
        car_type_cb.grid(row=8, column=1, pady=5, sticky="ew")

        tk.Label(form_frame, text="Fuel Type*", font=("Arial", 12)).grid(row=9, column=0, padx=10, pady=5, sticky="w")
        fuel_type_cb = ttk.Combobox(form_frame, values=["Petrol", "Diesel", "Hybrid", "Full Electric"], font=("Arial", 12))
        fuel_type_cb.grid(row=9, column=1, pady=5, sticky="ew")

        mileage_var = tk.BooleanVar()
        breakdown_var = tk.BooleanVar()
        tk.Checkbutton(form_frame, text="Unlimited Mileage (+£10/day)", variable=mileage_var, font=("Arial", 12)).grid(row=10, column=1, sticky="w")
        tk.Checkbutton(form_frame, text="Breakdown Cover (+£2/day)", variable=breakdown_var, font=("Arial", 12)).grid(row=11, column=1, sticky="w")

        def submit_booking():
            first_name = entries["First Name*"].get().strip()
            surname = entries["Surname*"].get().strip()
            address = entries["Address*"].get().strip()
            email = entries["Email"].get().strip()
            age = entries["Age*"].get().strip()
            license_valid = entries["Valid License (Yes/No)*"].get()
            car_type = car_type_cb.get().strip()
            fuel_type = fuel_type_cb.get().strip()
            rental_days = entries["Rental Days (1-28)*"].get().strip()

            if not first_name or not self.validate_alpha(first_name):
                messagebox.showwarning("Invalid Input", "Please Enter Your Firstname")
                entries["First Name*"].focus_set()
                return
                
            if not surname or not self.validate_alpha(surname):
                messagebox.showwarning("Invalid Input", "Please Enter Your Surname")
                entries["Surname*"].focus_set()
                return
                
            if not address or not self.validate_address(address):
                messagebox.showwarning("Invalid Input", "Address must contain alphabetic characters")
                entries["Address*"].focus_set()
                return
                
            if email and not re.fullmatch(r"[^@]+@[^@]+\.[^@]+", email):
                messagebox.showwarning("Invalid Email", "Please enter a valid email address (e.g., user@example.com)")
                entries["Email"].focus_set()
                return
                
            if not age:
                messagebox.showwarning("Missing Information", "Please select your Age")
                entries["Age*"].focus_set()
                return
                
            if not car_type:
                messagebox.showwarning("Missing Information", "Please select your Car Type")
                car_type_cb.focus_set()
                return
                
            if not fuel_type:
                messagebox.showwarning("Missing Information", "Please select your Fuel Type")
                fuel_type_cb.focus_set()
                return
                
            if not rental_days:
                messagebox.showwarning("Missing Information", "Please enter Rental Days")
                entries["Rental Days (1-28)*"].focus_set()
                return

            if license_valid == "No":
                messagebox.showwarning("Invalid License", "You must have a valid driving license to book a car.")
                return
            
            if not rental_days.isdigit() or not (1 <= int(rental_days) <= 28):
                messagebox.showwarning("Invalid Rental Days", "Please enter rental days between 1 and 28.")
                entries["Rental Days (1-28)*"].focus_set()
                return

            if not mileage_var.get() and not breakdown_var.get():
                response = messagebox.askyesno("Extras Selection", 
                                            "You haven't selected any extras.\n\n" +
                                            "Would you like to continue without any extras?")
                if not response:
                    return
            elif not mileage_var.get():
                response = messagebox.askyesno("Unlimited Mileage", 
                                            "You haven't selected Unlimited Mileage.\n\n" +
                                            "Would you like to continue without it?")
                if not response:
                    return
            elif not breakdown_var.get():
                response = messagebox.askyesno("Breakdown Cover", 
                                            "You haven't selected Breakdown Cover.\n\n" +
                                            "Would you like to continue without it?")
                if not response:
                    return

            try:
                customer = Customer(first_name, surname, address, int(age), license_valid == "Yes", email)
                days = int(rental_days)
                extras = {"Unlimited Mileage": mileage_var.get(), "Breakdown Cover": breakdown_var.get()}
                booking = Booking(customer, days, car_type, fuel_type, extras)
                self.show_summary_screen(booking)
            except Exception as e:
                messagebox.showerror("Error", f"An error occurred: {str(e)}")

        button_frame = tk.Frame(form_frame)
        button_frame.grid(row=12, column=0, columnspan=2, pady=20)
        
        tk.Button(button_frame, text="Submit Booking", command=submit_booking, bg="red", fg="white", font=("Arial", 12)).pack(side="left", padx=10)
        tk.Button(button_frame, text="Cancel", command=self.show_dashboard, bg="gray", fg="white", font=("Arial", 12)).pack(side="left", padx=10)

    def show_rented_cars(self):
        self.clear_window()
        self.add_logo()
        
        tk.Label(self, text="Rented Cars", font=("Arial", 18, "bold")).pack(pady=(50,10))

        if not self.bookings:
            tk.Label(self, text="No bookings yet!", font=("Arial", 14)).pack(pady=10)
            tk.Button(self, text="Back to Dashboard", command=self.show_dashboard, 
                     bg="gray", fg="white", font=("Arial", 12)).pack(pady=30)
            return

        table_frame = tk.Frame(self)
        table_frame.pack(expand=True, fill="both", padx=20, pady=10)

        columns = [
            ("ID", 50),
            ("Customer Name", 150),
            ("Age", 50),
            ("License Valid", 100),
            ("Car Type", 100),
            ("Fuel Type", 100),
            ("Days", 60),
            ("Total Cost", 100),
            ("Booking Date", 120)
        ]

        tree = ttk.Treeview(table_frame, columns=[col[0] for col in columns], show="headings")
        
        for col, (text, width) in enumerate(columns, 1):
            tree.heading(f"#{col}", text=text)
            tree.column(f"#{col}", width=width, anchor="center", minwidth=width)

        for idx, booking in enumerate(self.bookings, 1):
            tree.insert("", "end", values=(
                idx,
                f"{booking.customer.first_name} {booking.customer.surname}",
                booking.customer.age,
                "Yes" if booking.customer.license_valid else "No",
                booking.car_type,
                booking.fuel_type,
                booking.days,
                f"£{booking.total_cost}",
                booking.date.split()[0]
            ))

        y_scroll = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        x_scroll = ttk.Scrollbar(table_frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)

        tree.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")

        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        def export_to_csv():
            try:
                with open('rentals_export.csv', 'w', newline='') as file:
                    writer = csv.writer(file)
                    writer.writerow([col[0] for col in columns])
                    for idx, booking in enumerate(self.bookings, 1):
                        writer.writerow([
                            idx,
                            f"{booking.customer.first_name} {booking.customer.surname}",
                            booking.customer.age,
                            "Yes" if booking.customer.license_valid else "No",
                            booking.car_type,
                            booking.fuel_type,
                            booking.days,
                            f"£{booking.total_cost}",
                            booking.date.split()[0]
                        ])
                messagebox.showinfo("Export Successful", "Data exported to rentals_export.csv")
            except Exception as e:
                messagebox.showerror("Export Error", f"Failed to export data: {str(e)}")

        button_frame = tk.Frame(self)
        button_frame.pack(pady=10)
        
        tk.Button(button_frame, text="Back to Dashboard", command=self.show_dashboard, 
                 bg="gray", fg="white", font=("Arial", 12)).pack(side="left", padx=5)
        tk.Button(button_frame, text="Export to CSV", command=export_to_csv, 
                 bg="blue", fg="white", font=("Arial", 12)).pack(side="left", padx=5)

        style = ttk.Style()
        style.configure("Treeview", font=("Arial", 10), rowheight=25)
        style.configure("Treeview.Heading", font=("Arial", 10, "bold"))
        style.configure("Treeview", background="#ffffff", fieldbackground="#ffffff")

if __name__ == "__main__":
    app = WeAreCarsApp()
    app.mainloop()