# 🚗 WeAreCars – Professional Car Rental Management System

<p align="center">
  <img src="logo.webp" alt="WeAreCars Logo" width="120"/>
</p>

<p align="center">
  <b>Desktop-based car rental management system built with Python + Tkinter</b><br/>
  Booking • PDF Receipt • Email Confirmation • CSV Export • Modern GUI
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-blue" />
  <img src="https://img.shields.io/badge/GUI-Tkinter-green" />
  <img src="https://img.shields.io/badge/PDF-FPDF2-orange" />
  <img src="https://img.shields.io/badge/Email-SMTP-purple" />
  <img src="https://img.shields.io/badge/Status-Ready-success" />
</p>

---

## 📌 Overview

**WeAreCars** is a professional desktop-based car rental management system developed using **Python** and **Tkinter**, designed to automate and streamline the complete vehicle booking workflow.

The system allows staff to securely manage bookings, generate professional **PDF receipts**, send automated **email confirmations**, and maintain rental records through a clean and user-friendly GUI.

✅ Demonstrates real-world software engineering skills:
- Object-Oriented Programming (OOP)
- GUI Development (Tkinter)
- Email Automation (SMTP)
- File Handling & Data Management
- PDF Generation
- Professional UI Design

---

## 🎯 Key Features

### 🔐 Staff Authentication
- Secure login system  
- Role-based access *(staff dashboard features)*

### 📝 Customer Booking System
- Customer registration
- Car type selection
- Fuel type selection
- Extras selection
- Rental duration control + validation

### 📄 PDF Receipt Generation
- Auto receipt generation
- Professional formatted invoice-style output
- Branding support (logo)

### 📧 Email Confirmation System
- Automatic booking confirmation email
- PDF receipt attachment
- Secure SMTP authentication (App Password supported)

### 📊 Booking Management Dashboard
- View all bookings
- Preview booking confirmations
- Export rentals to CSV

### 🖥 Modern GUI Interface
- Splash screen animation
- Clean dashboard UI
- Interactive form validation
- User-friendly layout

---

## 🧠 Technologies Used

| Technology | Purpose |
|----------|---------|
| Python | Core programming |
| Tkinter | GUI Development |
| Pillow (PIL) | Image processing |
| FPDF2 | PDF generation |
| SMTP | Email automation |
| python-dotenv | Secure credential management |
| CSV | Data storage/export |

---

## 🏗 System Architecture

Built using **Object-Oriented Programming** with core classes:
- `Staff`
- `Customer`
- `Booking`
- `WeAreCarsApp`

---

## 📸 Screenshots

> Add your screenshots inside a folder called `screenshots/` and update paths below.

- **Login Screen**  
  ![Login](screenshots/login.png)

- **Dashboard**  
  ![Dashboard](screenshots/dashboard.png)

- **Booking Form**  
  ![Booking Form](screenshots/booking_form.png)

- **Confirmation Screen**  
  ![Confirmation](screenshots/confirmation.png)

- **PDF Receipt**  
  ![PDF Receipt](screenshots/pdf_receipt.png)

---

## 🚀 How to Run

### ✅ Install Requirements
```bash
pip install pillow fpdf2 python-dotenv
