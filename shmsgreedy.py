import tkinter as tk
from tkinter import messagebox, ttk
from tkcalendar import DateEntry
from pymongo import MongoClient
import hashlib
import csv
from datetime import datetime, timedelta
from PIL import Image, ImageTk
import threading
import time
from dateutil import parser
import random

# --- UI Configuration ---
BG_COLOR = "#f0f8ff"  # AliceBlue
PRIMARY_COLOR = "#004080"  # Dark Navy Blue
TEXT_COLOR = "#333333"  # Dark Grey
SUCCESS_COLOR = "#008000"  # Green
ERROR_COLOR = "#dc3545"   # Red
FONT_NORMAL = ("Arial", 10)
FONT_BOLD = ("Arial", 12, "bold")
FONT_TITLE = ("Arial", 18, "bold")

# --- MongoDB Setup ---
client = MongoClient("mongodb://localhost:27017/")
db = client["hospital"]
admins_collection = db["admins"]
doctors_collection = db["doctors"]
nurses_collection = db["nurses"]
patients_collection = db["patients"]
beds_collection = db["beds"]
appointments_collection = db["appointments"]

# --- Database Initialization ---
def init_db():
    if admins_collection.count_documents({}) == 0:
        admins_collection.insert_one({
            "user_id": "admin1",
            "password": hashlib.sha256("admin123".encode()).hexdigest(),
            "name": "Admin User"
        })
    if nurses_collection.count_documents({}) == 0:
        nurses_collection.insert_many([
            {"nurse_id": "N001", "name": "Nurse Alice", "shift": "Day", "is_busy": False, "assigned_patients": [], "password": hashlib.sha256("nurse001".encode()).hexdigest()},
            {"nurse_id": "N002", "name": "Nurse Bob", "shift": "Night", "is_busy": False, "assigned_patients": [], "password": hashlib.sha256("nurse002".encode()).hexdigest()},
            {"nurse_id": "N003", "name": "Nurse Carol", "shift": "Day", "is_busy": False, "assigned_patients": [], "password": hashlib.sha256("nurse003".encode()).hexdigest()}
        ])
    if doctors_collection.count_documents({}) == 0:
        now = datetime.now().replace(microsecond=0).isoformat(timespec='seconds')
        doctors_data = [
            {"doctor_id": "D101", "name": "Dr. Sarah Johnson",      "specialty": "Cardiology",      "password": "doc101"},
            {"doctor_id": "D102", "name": "Dr. Michael Chen",       "specialty": "Cardiology",      "password": "doc102"},
            {"doctor_id": "D103", "name": "Dr. Emily Rodriguez",    "specialty": "Neurology",       "password": "doc103"},
            {"doctor_id": "D104", "name": "Dr. David Patel",        "specialty": "Neurology",       "password": "doc104"},
            {"doctor_id": "D105", "name": "Dr. Amanda Lee",         "specialty": "Pediatrics",      "password": "doc105"},
            {"doctor_id": "D106", "name": "Dr. James Wilson",       "specialty": "Pediatrics",      "password": "doc106"},
            {"doctor_id": "D107", "name": "Dr. Olivia Martinez",    "specialty": "Dermatology",     "password": "doc107"},
            {"doctor_id": "D108", "name": "Dr. William Park",       "specialty": "Orthopedics",     "password": "doc108"},
            {"doctor_id": "D109", "name": "Dr. Sophia Anderson",    "specialty": "Orthopedics",     "password": "doc109"},
            {"doctor_id": "D110", "name": "Dr. Daniel Kim",         "specialty": "General Surgery", "password": "doc110"},
            {"doctor_id": "D111", "name": "Dr. Isabella Thomas",    "specialty": "Endocrinology",   "password": "doc111"},
            {"doctor_id": "D112", "name": "Dr. Noah Garcia",        "specialty": "Gastroenterology","password": "doc112"},
            {"doctor_id": "D113", "name": "Dr. Ava Singh",          "specialty": "Oncology",        "password": "doc113"},
            {"doctor_id": "D114", "name": "Dr. Liam Brown",         "specialty": "Psychiatry",      "password": "doc114"},
            {"doctor_id": "D115", "name": "Dr. Mia Khan",           "specialty": "Psychiatry",      "password": "doc115"},
            {"doctor_id": "D116", "name": "Dr. Ethan Davis",        "specialty": "Urology",         "password": "doc116"},
            {"doctor_id": "D117", "name": "Dr. Chloe Wong",         "specialty": "Ophthalmology",   "password": "doc117"},
            {"doctor_id": "D118", "name": "Dr. Lucas Miller",       "specialty": "ENT",             "password": "doc118"},
            {"doctor_id": "D119", "name": "Dr. Harper Nguyen",      "specialty": "Rheumatology",    "password": "doc119"},
            {"doctor_id": "D120", "name": "Dr. Benjamin Taylor",    "specialty": "Nephrology",      "password": "doc120"},
            {"doctor_id": "D121", "name": "Dr. Rachel Green",       "specialty": "General",           "password": "doc121"},
            {"doctor_id": "D122", "name": "Dr. Alexander Torres",   "specialty": "General",           "password": "doc122"},
            {"doctor_id": "D123", "name": "Dr. Fatima Al-Sayed",    "specialty": "General",           "password": "doc123"},
            {"doctor_id": "D124", "name": "Dr. Rajesh Kumar",       "specialty": "General",           "password": "doc124"},
            {"doctor_id": "D125", "name": "Dr. Elena Petrova",      "specialty": "General",           "password": "doc125"},
            {"doctor_id": "D126", "name": "Dr. Marcus Williams",    "specialty": "General",           "password": "doc126"},
            {"doctor_id": "D127", "name": "Dr. Priya Sharma",       "specialty": "General",           "password": "doc127"},
            {"doctor_id": "D128", "name": "Dr. Carlos Mendoza",     "specialty": "General",           "password": "doc128"},
        ]

        # Process each doctor safely
        for doc in doctors_data:
            doc["password"] = hashlib.sha256(doc["password"].encode()).hexdigest()
            doc["is_busy"] = False
            doc["next_available_time"] = now
            doc["schedule"] = []
            doc["image"] = "default_doctor.png"

            # Use upsert to avoid duplicates
            doctors_collection.update_one(
                {"doctor_id": doc["doctor_id"]},
                {"$setOnInsert": doc},
                upsert=True
            )
    if beds_collection.count_documents({}) == 0:
        beds_collection.insert_many([
            {"bed_id": "B001", "type": "General", "is_occupied": False, "assigned_patient": None},
            {"bed_id": "B002", "type": "ICU", "is_occupied": False, "assigned_patient": None},
            {"bed_id": "B003", "type": "General", "is_occupied": False, "assigned_patient": None},
            {"bed_id": "B004", "type": "ICU", "is_occupied": False, "assigned_patient": None},
            {"bed_id": "B005", "type": "General", "is_occupied": False, "assigned_patient": None},
            {"bed_id": "B006", "type": "ICU", "is_occupied": False, "assigned_patient": None},
            {"bed_id": "B007", "type": "General", "is_occupied": False, "assigned_patient": None},
            {"bed_id": "B009", "type": "ICU", "is_occupied": False, "assigned_patient": None}
        ])

# --- Core Logic Functions ---
def calculate_severity(symptoms, age):
    emergency_symptoms = ["chest pain", "difficulty breathing", "severe bleeding", "loss of consciousness"]
    urgent_symptoms = ["high fever", "severe pain", "persistent vomiting"]
    severity_score = 5
    for symptom in symptoms:
        if symptom.lower() in emergency_symptoms:
            severity_score = min(severity_score, 1)
        elif symptom.lower() in urgent_symptoms:
            severity_score = min(severity_score, 3)
    if age >= 60 and severity_score <= 3:
        severity_score -= 1
    return max(1, severity_score)

# PERFECT FIXED LOGIC: Prefer free doctors first (no time check for free ones), then earliest available
def assign_patient_to_doctor(patient, appt_datetime):
    specialty = patient.get("required_specialty", "General")
    doctors = list(doctors_collection.find({"specialty": specialty}))
    
    if not doctors:
        return None, "No doctors found for this specialty."
    
    chosen_doctor = None
    
    # PRIORITY 1: Pick any FREE doctor (ignore time - they are available now and can take future slots)
    for doc in doctors:
        if not doc.get("is_busy", False):
            chosen_doctor = doc
            break
    
    # PRIORITY 2: If no free, pick the earliest one who will be available BY the requested time
    if not chosen_doctor:
        candidates = []
        for doc in doctors:
            try:
                avail_time = parser.parse(doc["next_available_time"]).replace(tzinfo=None)
                if avail_time <= appt_datetime:
                    candidates.append((avail_time, doc))
            except Exception as e:
                # If parsing fails, skip this doctor
                continue
        if candidates:
            candidates.sort(key=lambda x: x[0])
            chosen_doctor = candidates[0][1]
    
    if not chosen_doctor:
        return None, "No doctor available at or before selected time."
    
    # Calculate new availability after this appointment
    duration = 3600 if patient.get("severity_score", 5) <= 2 else 1800  # 1hr for emergency, 30min standard
    new_available = (appt_datetime + timedelta(seconds=duration)).replace(microsecond=0)
    
    # Update doctor
    doctors_collection.update_one(
        {"doctor_id": chosen_doctor["doctor_id"]},
        {
            "$set": {
                "is_busy": True,
                "next_available_time": new_available.isoformat(timespec='seconds')
            },
            "$push": {"schedule": patient["patient_id"]}
        }
    )
    
    return chosen_doctor, None

def assign_patient_to_bed(patient):
    bed_type = "ICU" if patient.get("severity_score", 5) <= 2 else "General"
    available_bed = beds_collection.find_one_and_update(
        {"type": bed_type, "is_occupied": False},
        {"$set": {"is_occupied": True, "assigned_patient": patient["patient_id"]}},
        sort=[("bed_id", 1)]  # Pick the lowest ID bed
    )
    if not available_bed:
        return None, "No suitable bed available."
    return available_bed, None

def assign_nurse_to_patient(patient):
    available_nurses = list(nurses_collection.find({"is_busy": False}).limit(1))
    if not available_nurses:
        return None, "No nurse available"
    assigned_nurse = available_nurses[0]
    nurses_collection.update_one(
        {"nurse_id": assigned_nurse["nurse_id"]},
        {"$set": {"is_busy": True}, "$push": {"assigned_patients": patient["patient_id"]}}
    )
    return assigned_nurse, None

# PERFECT FIXED TIMER: Clean time handling, frees exactly at appointment end time
def doctor_timer():
    while True:
        current_time = datetime.now().replace(microsecond=0)
        busy_doctors = list(doctors_collection.find({"is_busy": True}))
        
        for doctor in busy_doctors:
            try:
                next_available_str = doctor["next_available_time"]
                next_available = parser.parse(next_available_str).replace(tzinfo=None, microsecond=0)
                
                if current_time >= next_available:
                    # Free the doctor with clean time
                    new_avail = current_time.isoformat(timespec='seconds')
                    doctors_collection.update_one(
                        {"doctor_id": doctor["doctor_id"]},
                        {
                            "$set": {
                                "is_busy": False,
                                "next_available_time": new_avail
                            },
                            "$pop": {"schedule": -1}  # Remove oldest patient
                        }
                    )
                    
                    # Discharge patient if scheduled
                    schedule = doctor.get("schedule", [])
                    if schedule:
                        patient_id = schedule[0]  # The one just completed
                        appointment = appointments_collection.find_one_and_update(
                            {"patient_id": patient_id, "status": "Booked"},
                            {"$set": {"status": "Completed", "end_date": current_time.isoformat(timespec='seconds')}},
                            sort=[("_id", -1)]  # Latest appointment
                        )
                        if appointment:
                            # Free bed
                            beds_collection.update_one(
                                {"bed_id": appointment["bed_id"]},
                                {"$set": {"is_occupied": False, "assigned_patient": None}}
                            )
                            # Update patient status
                            patients_collection.update_one(
                                {"patient_id": patient_id},
                                {"$set": {"status": "Treated", "assigned_doctor": None, "assigned_nurse": None}}
                            )
                            # Free nurse
                            if "nurse_id" in appointment:
                                nurses_collection.update_one(
                                    {"nurse_id": appointment["nurse_id"]},
                                    {"$pull": {"assigned_patients": patient_id}, "$set": {"is_busy": False}}
                                )
            except Exception as e:
                print(f"Timer error for doctor {doctor.get('doctor_id', 'unknown')}: {e}")
        
        time.sleep(30)  # Check every 30 seconds for smoother freeing

# Start the timer thread
threading.Thread(target=doctor_timer, daemon=True).start()

# --- Base Application Class & Window Management ---
def open_login_window():
    root = tk.Tk()
    LoginApp(root)
    root.mainloop()

class BaseApp:
    def __init__(self, root, title, user_id):
        self.root = root
        self.root.title(title)
        self.root.geometry("900x700")
        self.root.configure(bg=BG_COLOR)

        # Header Frame
        header_frame = tk.Frame(root, bg=PRIMARY_COLOR)
        header_frame.pack(fill="x")
        
        tk.Label(header_frame, text=f"Welcome, {user_id}", font=FONT_BOLD, bg=PRIMARY_COLOR, fg="white").pack(side="left", padx=10, pady=10)
        tk.Button(header_frame, text="Logout", command=self.logout, bg=ERROR_COLOR, fg="white", font=FONT_NORMAL, relief="raised").pack(side="right", padx=10, pady=10)

        self.notebook = ttk.Notebook(root)
        self.notebook.pack(pady=10, padx=10, fill="both", expand=True)

    def logout(self):
        self.root.destroy()
        open_login_window()

# --- Login and Registration ---
class LoginApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SHMS Login")
        self.root.geometry("500x450")
        
        try:
            bg_image = Image.open("hospital_background.jpg").resize((500, 450), Image.LANCZOS)
            self.bg_photo = ImageTk.PhotoImage(bg_image)
            tk.Label(root, image=self.bg_photo).place(relwidth=1, relheight=1)
        except FileNotFoundError:
            self.root.configure(bg=BG_COLOR)

        init_db()
        
        login_frame = tk.Frame(root, bg="white", relief="solid", borderwidth=1)
        login_frame.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(login_frame, text="SHMS Login", font=FONT_TITLE, bg="white", fg=PRIMARY_COLOR).grid(row=0, column=0, columnspan=2, pady=20, padx=20)
        
        tk.Label(login_frame, text="User ID", font=FONT_NORMAL, bg="white").grid(row=1, column=0, sticky="w", padx=20, pady=5)
        self.user_id_entry = tk.Entry(login_frame, font=FONT_NORMAL)
        self.user_id_entry.grid(row=1, column=1, padx=20, pady=5)

        tk.Label(login_frame, text="Password", font=FONT_NORMAL, bg="white").grid(row=2, column=0, sticky="w", padx=20, pady=5)
        self.password_entry = tk.Entry(login_frame, show="*", font=FONT_NORMAL)
        self.password_entry.grid(row=2, column=1, padx=20, pady=5)
        
        tk.Label(login_frame, text="Role", font=FONT_NORMAL, bg="white").grid(row=3, column=0, sticky="w", padx=20, pady=5)
        self.role_var = tk.StringVar(value="Patient")
        roles = ["Admin", "Doctor", "Nurse", "Patient"]
        tk.OptionMenu(login_frame, self.role_var, *roles).grid(row=3, column=1, sticky="ew", padx=20, pady=5)

        self.feedback_label = tk.Label(login_frame, text="", bg="white", fg=ERROR_COLOR, font=FONT_NORMAL)
        self.feedback_label.grid(row=4, column=0, columnspan=2, pady=10)

        tk.Button(login_frame, text="Login", command=self.login, bg=PRIMARY_COLOR, fg="white", font=FONT_BOLD).grid(row=5, column=0, columnspan=2, sticky="ew", padx=20, pady=10)
        tk.Button(login_frame, text="Register Patient", command=self.open_register, bg=SUCCESS_COLOR, fg="white", font=FONT_BOLD).grid(row=6, column=0, columnspan=2, sticky="ew", padx=20, pady=10)

    def login(self):
        user_id = self.user_id_entry.get()
        password = self.password_entry.get()
        role = self.role_var.get()
        
        if not user_id or not password:
            self.feedback_label.config(text="User ID and Password are required.")
            return

        hashed_password = hashlib.sha256(password.encode()).hexdigest()
        
        collections = {
            "Admin": (admins_collection, "user_id", AdminApp),
            "Doctor": (doctors_collection, "doctor_id", DoctorApp),
            "Nurse": (nurses_collection, "nurse_id", NurseApp),
            "Patient": (patients_collection, "patient_id", PatientApp)
        }

        collection, id_field, app_class = collections[role]
        user = collection.find_one({id_field: user_id, "password": hashed_password})

        if user:
            self.root.destroy()
            app_class(tk.Tk(), user_id)
        else:
            self.feedback_label.config(text="Invalid credentials. Please try again.")

    def open_register(self):
        register_window = tk.Toplevel(self.root)
        register_window.title("Patient Registration")
        register_window.geometry("400x500")
        register_window.configure(bg=BG_COLOR)
        
        form_frame = tk.Frame(register_window, bg="white", relief="solid", borderwidth=1)
        form_frame.pack(pady=20, padx=20, fill="both", expand=True)
        
        tk.Label(form_frame, text="Patient Registration", font=FONT_TITLE, bg="white", fg=PRIMARY_COLOR).grid(row=0, column=0, columnspan=2, pady=10)
        
        tk.Label(form_frame, text="Patient ID", bg="white").grid(row=1, column=0, sticky="w", pady=5)
        patient_id_entry = tk.Entry(form_frame)
        patient_id_entry.grid(row=1, column=1, pady=5)
        
        tk.Label(form_frame, text="Password", bg="white").grid(row=2, column=0, sticky="w", pady=5)
        password_entry = tk.Entry(form_frame, show="*")
        password_entry.grid(row=2, column=1, pady=5)
        
        tk.Label(form_frame, text="Name", bg="white").grid(row=3, column=0, sticky="w", pady=5)
        name_entry = tk.Entry(form_frame)
        name_entry.grid(row=3, column=1, pady=5)
        
        tk.Label(form_frame, text="Age", bg="white").grid(row=4, column=0, sticky="w", pady=5)
        age_entry = tk.Entry(form_frame)
        age_entry.grid(row=4, column=1, pady=5)
        
        tk.Label(form_frame, text="Contact", bg="white").grid(row=5, column=0, sticky="w", pady=5)
        contact_entry = tk.Entry(form_frame)
        contact_entry.grid(row=5, column=1, pady=5)
        
        def register():
            patient_id = patient_id_entry.get()
            password = hashlib.sha256(password_entry.get().encode()).hexdigest()
            name = name_entry.get()
            try:
                age = int(age_entry.get())
            except ValueError:
                messagebox.showerror("Error", "Age must be a number")
                return
            contact = contact_entry.get()
            
            if not all([patient_id, name, age, contact]):
                messagebox.showerror("Error", "All fields are required")
                return
            
            if patients_collection.find_one({"patient_id": patient_id}):
                messagebox.showerror("Error", "Patient ID already exists")
                return
            
            patients_collection.insert_one({
                "patient_id": patient_id,
                "password": password,
                "name": name,
                "age": age,
                "contact": contact,
                "symptoms": [],
                "severity_score": None,
                "required_specialty": None,
                "status": "New",
                "health_records": [],
                "prescriptions": [],
                "feedback": [],
                "assigned_doctor": None,
                "assigned_nurse": None
            })
            messagebox.showinfo("Success", "Patient registered successfully")
            register_window.destroy()
        
        tk.Button(form_frame, text="Register", command=register, bg=SUCCESS_COLOR, fg="white", font=FONT_BOLD).grid(row=6, column=0, columnspan=2, pady=10)

# --- Admin Dashboard ---
class AdminApp(BaseApp):
    def __init__(self, root, user_id):
        super().__init__(root, "SHMS Admin Dashboard", user_id)
        
        self.create_treeview_tab("Doctor Status", ["ID", "Name", "Specialty", "Status", "Next Available"], self.refresh_doctors)
        self.create_treeview_tab("Bed Status", ["ID", "Type", "Status", "Patient"], self.refresh_beds)
        self.create_nurse_management_tab()
        
        history_frame = tk.Frame(self.notebook, bg=BG_COLOR)
        self.notebook.add(history_frame, text="Patient History")
        self.history_tree = self.create_treeview(history_frame, ["ID", "Name", "Age", "Status", "Doctor"])
        tk.Button(history_frame, text="Export to CSV", command=self.export_history, bg=PRIMARY_COLOR, fg="white").pack(pady=5)
        
        reg_frame = tk.Frame(self.notebook, bg=BG_COLOR)
        self.notebook.add(reg_frame, text="Register Patient")
        reg_form = tk.LabelFrame(reg_frame, text="Register New Patient", bg=BG_COLOR, font=FONT_BOLD)
        reg_form.pack(padx=10, pady=10, fill="x")
        
        tk.Label(reg_form, text="Patient ID:", bg=BG_COLOR).grid(row=0, column=0, sticky="w", pady=5)
        self.reg_patient_id = tk.Entry(reg_form)
        self.reg_patient_id.grid(row=0, column=1, pady=5)
        
        tk.Label(reg_form, text="Password:", bg=BG_COLOR).grid(row=1, column=0, sticky="w", pady=5)
        self.reg_password = tk.Entry(reg_form, show="*")
        self.reg_password.grid(row=1, column=1, pady=5)
        
        tk.Label(reg_form, text="Name:", bg=BG_COLOR).grid(row=2, column=0, sticky="w", pady=5)
        self.reg_name = tk.Entry(reg_form)
        self.reg_name.grid(row=2, column=1, pady=5)
        
        tk.Label(reg_form, text="Age:", bg=BG_COLOR).grid(row=3, column=0, sticky="w", pady=5)
        self.reg_age = tk.Entry(reg_form)
        self.reg_age.grid(row=3, column=1, pady=5)
        
        tk.Label(reg_form, text="Contact:", bg=BG_COLOR).grid(row=4, column=0, sticky="w", pady=5)
        self.reg_contact = tk.Entry(reg_form)
        self.reg_contact.grid(row=4, column=1, pady=5)
        
        tk.Button(reg_form, text="Register", command=self.register_patient, bg=SUCCESS_COLOR, fg="white").grid(row=5, column=0, columnspan=2, pady=10)
        
        summary_frame = tk.Frame(self.notebook, bg=BG_COLOR)
        self.notebook.add(summary_frame, text="Summary")
        self.summary_text = tk.Text(summary_frame, height=10)
        self.summary_text.pack(fill="both", expand=True, padx=5, pady=5)
        tk.Button(summary_frame, text="Refresh", command=self.refresh_summary, bg=PRIMARY_COLOR, fg="white").pack(pady=5)
        
        self.refresh_all()

    def create_treeview_tab(self, tab_name, columns, refresh_command):
        frame = tk.Frame(self.notebook, bg=BG_COLOR)
        self.notebook.add(frame, text=tab_name)
        tree = self.create_treeview(frame, columns)
        setattr(self, f"{tab_name.lower().replace(' ', '_')}_tree", tree)
        tk.Button(frame, text="Refresh", command=refresh_command, bg=PRIMARY_COLOR, fg="white").pack(pady=5)
        return tree

    def create_treeview(self, parent, columns):
        tree_frame = tk.Frame(parent)
        tree_frame.pack(fill="both", expand=True, padx=5, pady=5)
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings')
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        return tree

    def create_nurse_management_tab(self):
        frame = tk.Frame(self.notebook, bg=BG_COLOR)
        self.notebook.add(frame, text="Manage Nurses")

        view_frame = tk.LabelFrame(frame, text="All Nurses", bg=BG_COLOR, font=FONT_BOLD, padx=10, pady=10)
        view_frame.pack(fill="both", expand=True, padx=10, pady=10)
        self.nurses_tree = self.create_treeview(view_frame, ["ID", "Name", "Shift", "Busy"])
        
        add_frame = tk.LabelFrame(frame, text="Add New Nurse", bg=BG_COLOR, font=FONT_BOLD, padx=10, pady=10)
        add_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(add_frame, text="Nurse ID:", bg=BG_COLOR, font=FONT_NORMAL).grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.nurse_id_entry = tk.Entry(add_frame)
        self.nurse_id_entry.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        tk.Label(add_frame, text="Name:", bg=BG_COLOR, font=FONT_NORMAL).grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.nurse_name_entry = tk.Entry(add_frame)
        self.nurse_name_entry.grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        tk.Label(add_frame, text="Password:", bg=BG_COLOR, font=FONT_NORMAL).grid(row=2, column=0, padx=5, pady=5, sticky="w")
        self.nurse_password_entry = tk.Entry(add_frame, show="*")
        self.nurse_password_entry.grid(row=2, column=1, padx=5, pady=5, sticky="ew")
        
        tk.Label(add_frame, text="Shift:", bg=BG_COLOR, font=FONT_NORMAL).grid(row=3, column=0, padx=5, pady=5, sticky="w")
        self.nurse_shift_var = tk.StringVar(value="Day")
        tk.OptionMenu(add_frame, self.nurse_shift_var, "Day", "Night").grid(row=3, column=1, sticky="ew", padx=5, pady=5)
        
        tk.Button(add_frame, text="Add Nurse", command=self.add_nurse, bg=SUCCESS_COLOR, fg="white", font=FONT_BOLD).grid(row=4, column=0, columnspan=2, pady=10)
        
        tk.Button(frame, text="Delete Selected Nurse", command=self.delete_nurse, bg=ERROR_COLOR, fg="white").pack(pady=5)

    def refresh_all(self):
        self.refresh_doctors()
        self.refresh_beds()
        self.refresh_nurses()
        self.refresh_history()
        self.refresh_summary()

    def refresh_doctors(self):
        self.populate_treeview(self.doctor_status_tree, doctors_collection, 
            lambda doc: (doc['doctor_id'], doc['name'], doc['specialty'], "Busy" if doc.get('is_busy') else "Free", doc.get('next_available_time', 'N/A')))

    def refresh_beds(self):
        self.populate_treeview(self.bed_status_tree, beds_collection, 
            lambda bed: (bed['bed_id'], bed['type'], "Occupied" if bed.get('is_occupied') else "Free", bed.get('assigned_patient') or 'None'))

    def refresh_nurses(self):
        self.populate_treeview(self.nurses_tree, nurses_collection,
            lambda nurse: (nurse['nurse_id'], nurse['name'], nurse['shift'], "Yes" if nurse['is_busy'] else "No"))

    def refresh_history(self):
        self.populate_treeview(self.history_tree, patients_collection,
            lambda p: (p['patient_id'], p.get('name', ''), p.get('age', ''), p.get('status', ''), p.get('assigned_doctor', 'None')))
    
    def refresh_summary(self):
        self.summary_text.delete(1.0, tk.END)
        total_patients = patients_collection.count_documents({})
        busy_doctors = doctors_collection.count_documents({"is_busy": True})
        available_beds = beds_collection.count_documents({"is_occupied": False})
        busy_nurses = nurses_collection.count_documents({"is_busy": True})
        self.summary_text.insert(tk.END, f"Total Patients: {total_patients}\nBusy Doctors: {busy_doctors}\nBusy Nurses: {busy_nurses}\nAvailable Beds: {available_beds}\n")
    
    def populate_treeview(self, tree, collection, data_extractor):
        for item in tree.get_children():
            tree.delete(item)
        for record in collection.find():
            tree.insert('', 'end', values=data_extractor(record))

    def add_nurse(self):
        nurse_id = self.nurse_id_entry.get()
        name = self.nurse_name_entry.get()
        password = self.nurse_password_entry.get()
        shift = self.nurse_shift_var.get()
        
        if not all([nurse_id, name, password, shift]):
            messagebox.showerror("Error", "All fields are required.")
            return
        
        if nurses_collection.find_one({"nurse_id": nurse_id}):
            messagebox.showerror("Error", "Nurse ID already exists.")
            return

        nurses_collection.insert_one({
            "nurse_id": nurse_id,
            "name": name,
            "password": hashlib.sha256(password.encode()).hexdigest(),
            "shift": shift,
            "is_busy": False,
            "assigned_patients": []
        })
        messagebox.showinfo("Success", "Nurse added successfully.")
        self.refresh_nurses()
        self.nurse_id_entry.delete(0, 'end')
        self.nurse_name_entry.delete(0, 'end')
        self.nurse_password_entry.delete(0, 'end')
        
    def delete_nurse(self):
        selected = self.nurses_tree.focus()
        if not selected:
            messagebox.showerror("Error", "Please select a nurse.")
            return
        nurse_id = self.nurses_tree.item(selected)['values'][0]
        nurses_collection.delete_one({"nurse_id": nurse_id})
        messagebox.showinfo("Success", "Nurse deleted.")
        self.refresh_nurses()
        
    def register_patient(self):
        patient_id = self.reg_patient_id.get()
        password = hashlib.sha256(self.reg_password.get().encode()).hexdigest()
        name = self.reg_name.get()
        try:
            age = int(self.reg_age.get())
        except ValueError:
            messagebox.showerror("Error", "Age must be a number")
            return
        contact = self.reg_contact.get()
        
        if not all([patient_id, name, age, contact]):
            messagebox.showerror("Error", "All fields are required")
            return
        
        if patients_collection.find_one({"patient_id": patient_id}):
            messagebox.showerror("Error", "Patient ID already exists")
            return
        
        patients_collection.insert_one({
            "patient_id": patient_id,
            "password": password,
            "name": name,
            "age": age,
            "contact": contact,
            "symptoms": [],
            "severity_score": None,
            "required_specialty": None,
            "status": "New",
            "health_records": [],
            "prescriptions": [],
            "feedback": [],
            "assigned_doctor": None,
            "assigned_nurse": None
        })
        messagebox.showinfo("Success", "Patient registered successfully")
    
    def export_history(self):
        try:
            with open("patient_history.csv", "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["Patient ID", "Name", "Age", "Status", "Assigned Doctor"])
                for patient in patients_collection.find():
                    writer.writerow([
                        patient["patient_id"], patient.get("name", ""), patient.get("age", ""),
                        patient.get("status", ""), patient.get("assigned_doctor", "None")
                    ])
            messagebox.showinfo("Success", "Patient history exported to patient_history.csv")
        except Exception as e:
            messagebox.showerror("Error", f"Could not export file: {e}")

# --- Doctor Dashboard ---
class DoctorApp(BaseApp):
    def __init__(self, root, user_id):
        super().__init__(root, f"SHMS Doctor Dashboard - Dr. {user_id}", user_id)
        self.doctor_id = user_id

        app_frame = tk.Frame(self.notebook, bg=BG_COLOR)
        self.notebook.add(app_frame, text="My Appointments")
        self.app_tree = self.create_treeview(app_frame, ["Patient ID", "Name", "Symptoms"])
        tk.Button(app_frame, text="Mark Selected as Complete", command=self.complete_appointment, bg=SUCCESS_COLOR, fg="white").pack(pady=5)
        
        self.create_add_record_tab("Prescriptions", "Add Prescription")
        self.create_add_record_tab("Medical Summary", "Add Summary", record_type="health_records")
        
        avail_frame = tk.Frame(self.notebook, bg=BG_COLOR)
        self.notebook.add(avail_frame, text="Availability")
        tk.Button(avail_frame, text="Take Leave", command=self.take_leave, bg=ERROR_COLOR, fg="white").pack(pady=10)
        tk.Button(avail_frame, text="Mark as Free", command=self.mark_free, bg=SUCCESS_COLOR, fg="white").pack(pady=10)
        
        self.refresh_appointments()

    def create_treeview(self, parent, columns):
        tree_frame = tk.Frame(parent)
        tree_frame.pack(fill="both", expand=True, padx=5, pady=5)
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings')
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        return tree
        
    def create_add_record_tab(self, tab_name, button_text, record_type="prescriptions"):
        record_frame = tk.Frame(self.notebook, bg=BG_COLOR)
        self.notebook.add(record_frame, text=tab_name)
        
        add_frame = tk.LabelFrame(record_frame, text=button_text, bg=BG_COLOR, font=FONT_BOLD, padx=10, pady=10)
        add_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(add_frame, text="Patient ID:", bg=BG_COLOR, font=FONT_NORMAL).grid(row=0, column=0, padx=5, pady=5, sticky="w")
        patient_id_entry = tk.Entry(add_frame)
        patient_id_entry.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        tk.Label(add_frame, text="Text:", bg=BG_COLOR, font=FONT_NORMAL).grid(row=1, column=0, padx=5, pady=5, sticky="w")
        record_text = tk.Text(add_frame, height=4, width=50)
        record_text.grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        def add():
            patient_id = patient_id_entry.get()
            text = record_text.get("1.0", tk.END).strip()
            if not patient_id or not text:
                messagebox.showerror("Error", "Patient ID and text are required.")
                return
            if not patients_collection.find_one({"patient_id": patient_id}):
                messagebox.showerror("Error", "Patient not found.")
                return
            push_data = {"text": text, "date": datetime.now().isoformat(timespec='seconds'), "doctor_id": self.doctor_id}
            patients_collection.update_one({"patient_id": patient_id}, {"$push": {record_type: push_data}})
            messagebox.showinfo("Success", f"{tab_name} added.")
            patient_id_entry.delete(0, 'end')
            record_text.delete("1.0", tk.END)
        
        tk.Button(add_frame, text=button_text, command=add, bg=PRIMARY_COLOR, fg="white").grid(row=2, column=1, pady=10, sticky="e")

    def refresh_appointments(self):
        for item in self.app_tree.get_children():
            self.app_tree.delete(item)
        doctor = doctors_collection.find_one({"doctor_id": self.doctor_id})
        if doctor and "schedule" in doctor:
            for patient_id in doctor["schedule"]:
                patient = patients_collection.find_one({"patient_id": patient_id})
                if patient:
                    self.app_tree.insert('', 'end', values=(
                        patient_id, patient.get("name", "N/A"), ", ".join(patient.get("symptoms", []))
                    ))

    def get_selected_patient_id(self):
        selected_item = self.app_tree.focus()
        if not selected_item:
            messagebox.showerror("Error", "Please select a patient from the list.")
            return None
        return self.app_tree.item(selected_item)['values'][0]

    def complete_appointment(self):
        patient_id = self.get_selected_patient_id()
        if not patient_id: 
            return

        current_time = datetime.now().replace(microsecond=0)
        doctors_collection.update_one({"doctor_id": self.doctor_id}, {"$pull": {"schedule": patient_id}})
        doctor = doctors_collection.find_one({"doctor_id": self.doctor_id})
        if not doctor.get("schedule"):
            doctors_collection.update_one({"doctor_id": self.doctor_id}, {"$set": {
                "is_busy": False,
                "next_available_time": current_time.isoformat(timespec='seconds')
            }})

        appointment = appointments_collection.find_one_and_update(
            {"patient_id": patient_id, "status": "Booked"},
            {"$set": {"status": "Completed", "end_date": current_time.isoformat(timespec='seconds')}}
        )
        if appointment:
            beds_collection.update_one({"bed_id": appointment["bed_id"]}, {"$set": {"is_occupied": False, "assigned_patient": None}})
            patients_collection.update_one({"patient_id": patient_id}, {"$set": {"status": "Treated", "assigned_doctor": None}})
        
        messagebox.showinfo("Success", f"Appointment with {patient_id} marked as complete.")
        self.refresh_appointments()
        
    def take_leave(self):
        leave_time = (datetime.now() + timedelta(days=1)).replace(microsecond=0).isoformat(timespec='seconds')
        doctors_collection.update_one({"doctor_id": self.doctor_id}, {"$set": {"is_busy": True, "next_available_time": leave_time}})
        messagebox.showinfo("Success", "Leave taken.")
    
    def mark_free(self):
        now = datetime.now().replace(microsecond=0).isoformat(timespec='seconds')
        doctors_collection.update_one(
            {"doctor_id": self.doctor_id},
            {"$set": {"is_busy": False, "next_available_time": now}}
        )
        messagebox.showinfo("Success", "Marked as free.")

# --- Nurse Dashboard ---
class NurseApp(BaseApp):
    def __init__(self, root, user_id):
        super().__init__(root, f"SHMS Nurse Dashboard - {user_id}", user_id)
        self.nurse_id = user_id
        
        patient_frame = tk.Frame(self.notebook, bg=BG_COLOR)
        self.notebook.add(patient_frame, text="Assigned Patients")
        self.patient_tree = self.create_treeview(patient_frame, ["Patient ID", "Name", "Status", "Assigned Doctor"])
        tk.Button(patient_frame, text="Refresh", command=self.refresh_patients, bg=PRIMARY_COLOR, fg="white").pack(pady=5)
        
        self.create_add_record_tab()
        
        self.refresh_patients()
        
    def create_treeview(self, parent, columns):
        tree_frame = tk.Frame(parent)
        tree_frame.pack(fill="both", expand=True, padx=5, pady=5)
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings')
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        return tree

    def create_add_record_tab(self):
        record_frame = tk.Frame(self.notebook, bg=BG_COLOR)
        self.notebook.add(record_frame, text="Add Patient Vitals/Notes")
        
        add_frame = tk.LabelFrame(record_frame, text="Add Patient Record", bg=BG_COLOR, font=FONT_BOLD, padx=10, pady=10)
        add_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(add_frame, text="Patient ID:", bg=BG_COLOR, font=FONT_NORMAL).grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.patient_id_entry = tk.Entry(add_frame)
        self.patient_id_entry.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        tk.Label(add_frame, text="Notes (e.g., Vitals):", bg=BG_COLOR, font=FONT_NORMAL).grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.record_text = tk.Text(add_frame, height=4, width=50)
        self.record_text.grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        tk.Button(add_frame, text="Add Record", command=self.add_record, bg=SUCCESS_COLOR, fg="white").grid(row=2, column=1, pady=10, sticky="e")

    def refresh_patients(self):
        for item in self.patient_tree.get_children():
            self.patient_tree.delete(item)
        nurse = nurses_collection.find_one({"nurse_id": self.nurse_id})
        if nurse:
            for patient_id in nurse.get("assigned_patients", []):
                p = patients_collection.find_one({"patient_id": patient_id})
                if p:
                    self.patient_tree.insert('', 'end', values=(
                        p['patient_id'], p.get('name', 'N/A'), p.get('status', 'N/A'), p.get('assigned_doctor', 'None')
                    ))

    def add_record(self):
        patient_id = self.patient_id_entry.get()
        record = self.record_text.get("1.0", tk.END).strip()
        if not patient_id or not record:
            messagebox.showerror("Error", "Patient ID and Record text are required.")
            return

        if not patients_collection.find_one({"patient_id": patient_id}):
            messagebox.showerror("Error", "Patient not found.")
            return
            
        patients_collection.update_one(
            {"patient_id": patient_id},
            {"$push": {"health_records": {"text": record, "date": datetime.now().isoformat(timespec='seconds'), "by": f"Nurse {self.nurse_id}"}}}
        )
        messagebox.showinfo("Success", "Health record added successfully.")
        self.patient_id_entry.delete(0, 'end')
        self.record_text.delete("1.0", tk.END)

# --- Patient Dashboard ---
class PatientApp(BaseApp):
    def __init__(self, root, user_id):
        super().__init__(root, f"SHMS Patient Dashboard - {user_id}", user_id)
        self.patient_id = user_id
        
        sym_frame = tk.Frame(self.notebook, bg=BG_COLOR)
        self.notebook.add(sym_frame, text="Symptom Checker")
        sym_form = tk.LabelFrame(sym_frame, text="Assess Symptoms", bg=BG_COLOR, font=FONT_BOLD)
        sym_form.pack(padx=10, pady=10, fill="x")
        
        tk.Label(sym_form, text="Age:", bg=BG_COLOR).grid(row=0, column=0, sticky="w", pady=5)
        self.age_entry = tk.Entry(sym_form)
        self.age_entry.grid(row=0, column=1, pady=5)
        
        tk.Label(sym_form, text="Select Symptoms:", bg=BG_COLOR).grid(row=1, column=0, sticky="w", pady=5)
        self.symptom_vars = {}
        symptoms = ['Chest Pain', 'Difficulty Breathing', 'High Fever', 'Mild Headache', 'Severe Bleeding', 'Loss of Consciousness', 'Severe Pain', 'Persistent Vomiting']
        for i, sym in enumerate(symptoms):
            var = tk.BooleanVar()
            tk.Checkbutton(sym_form, text=sym, variable=var, bg=BG_COLOR).grid(row=i+2, column=0, columnspan=2, sticky="w")
            self.symptom_vars[sym] = var
        
        tk.Label(sym_form, text="Other Symptoms:", bg=BG_COLOR).grid(row=len(symptoms)+2, column=0, sticky="w", pady=5)
        self.other_symptoms = tk.Entry(sym_form)
        self.other_symptoms.grid(row=len(symptoms)+2, column=1, pady=5)
        
        tk.Button(sym_form, text="Assess Symptoms", command=self.assess_symptoms, bg=PRIMARY_COLOR, fg="white").grid(row=len(symptoms)+3, column=0, columnspan=2, pady=10)
        
        # Book Appointment with Date/Time
        book_frame = tk.Frame(self.notebook, bg=BG_COLOR)
        self.notebook.add(book_frame, text="Book Appointment")
        tk.Label(book_frame, text="Specialty:", bg=BG_COLOR).grid(row=0, column=0, sticky="w", padx=10, pady=5)
        self.specialty_var = tk.StringVar(value="General")
        specialties = ["General", "Cardiology", "Neurology", "Pediatrics", "Orthopedics"]
        tk.OptionMenu(book_frame, self.specialty_var, *specialties).grid(row=0, column=1, padx=10, pady=5, sticky="w")

        tk.Label(book_frame, text="Select Date:", bg=BG_COLOR).grid(row=1, column=0, sticky="w", padx=10, pady=5)
        self.date_entry = DateEntry(book_frame, width=12, background='darkblue', foreground='white', borderwidth=2)
        self.date_entry.grid(row=1, column=1, padx=10, pady=5, sticky="w")
        self.date_entry.set_date(datetime.now() + timedelta(days=1))

        tk.Label(book_frame, text="Select Time:", bg=BG_COLOR).grid(row=2, column=0, sticky="w", padx=10, pady=5)
        self.time_var = tk.StringVar(value="10:00")
        time_options = [f"{h:02d}:00" for h in range(9, 18)]
        tk.OptionMenu(book_frame, self.time_var, *time_options).grid(row=2, column=1, padx=10, pady=5, sticky="w")

        tk.Button(book_frame, text="Check Availability", command=self.check_availability, bg="#FFA500", fg="white").grid(row=3, column=0, columnspan=2, pady=8)
        self.availability_label = tk.Label(book_frame, text="", bg=BG_COLOR, fg=TEXT_COLOR, font=FONT_NORMAL)
        self.availability_label.grid(row=4, column=0, columnspan=2, pady=5)

        tk.Button(book_frame, text="Book Appointment", command=self.book_appointment, bg=SUCCESS_COLOR, fg="white").grid(row=5, column=0, columnspan=2, pady=10)
        tk.Button(book_frame, text="Cancel Appointment", command=self.cancel_appointment, bg=ERROR_COLOR, fg="white").grid(row=6, column=0, columnspan=2, pady=5)
        tk.Button(book_frame, text="Reschedule", command=self.reschedule_appointment, bg=PRIMARY_COLOR, fg="white").grid(row=7, column=0, columnspan=2, pady=5)
        
        find_frame = tk.Frame(self.notebook, bg=BG_COLOR)
        self.notebook.add(find_frame, text="Find Doctors")
        self.find_canvas = tk.Canvas(find_frame, bg=BG_COLOR)
        scrollbar = ttk.Scrollbar(find_frame, orient="vertical", command=self.find_canvas.yview)
        self.find_scrollable = tk.Frame(self.find_canvas, bg=BG_COLOR)
        self.find_scrollable.bind("<Configure>", lambda e: self.find_canvas.configure(scrollregion=self.find_canvas.bbox("all")))
        self.find_canvas.create_window((0, 0), window=self.find_scrollable, anchor="nw")
        self.find_canvas.configure(yscrollcommand=scrollbar.set)
        self.find_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        tk.Button(find_frame, text="Refresh Doctors", command=self.refresh_doctors, bg=PRIMARY_COLOR, fg="white").pack(pady=5)
        
        feedback_frame = tk.Frame(self.notebook, bg=BG_COLOR)
        self.notebook.add(feedback_frame, text="Feedback")
        tk.Label(feedback_frame, text="Doctor ID:", bg=BG_COLOR).grid(row=0, column=0, sticky="w", pady=5)
        self.feedback_doctor_id = tk.Entry(feedback_frame)
        self.feedback_doctor_id.grid(row=0, column=1, pady=5)
        tk.Label(feedback_frame, text="Feedback:", bg=BG_COLOR).grid(row=1, column=0, sticky="w", pady=5)
        self.feedback_text = tk.Text(feedback_frame, height=4)
        self.feedback_text.grid(row=1, column=1, pady=5)
        tk.Button(feedback_frame, text="Submit", command=self.submit_feedback, bg=SUCCESS_COLOR, fg="white").grid(row=2, column=0, columnspan=2, pady=5)
        
        history_frame = tk.Frame(self.notebook, bg=BG_COLOR)
        self.notebook.add(history_frame, text="History")
        self.history_text = tk.Text(history_frame, height=20)
        self.history_text.pack(fill="both", expand=True, padx=5, pady=5)
        tk.Button(history_frame, text="Refresh", command=self.refresh_history, bg=PRIMARY_COLOR, fg="white").pack(pady=5)
        
        contact_frame = tk.Frame(self.notebook, bg=BG_COLOR)
        self.notebook.add(contact_frame, text="Update Contact")
        tk.Label(contact_frame, text="New Contact:", bg=BG_COLOR).grid(row=0, column=0, sticky="w", pady=5)
        self.new_contact = tk.Entry(contact_frame)
        self.new_contact.grid(row=0, column=1, pady=5)
        tk.Button(contact_frame, text="Update", command=self.update_contact, bg=PRIMARY_COLOR, fg="white").grid(row=1, column=0, columnspan=2, pady=5)
        
        self.refresh_doctors()
        self.refresh_history()
        
        self.clock_label = tk.Label(self.root, text="", font=FONT_NORMAL, bg=BG_COLOR, fg=TEXT_COLOR)
        self.clock_label.pack()
        self.update_clock()
    
    def update_clock(self):
        self.clock_label.config(text=datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        self.root.after(1000, self.update_clock)
    
    def assess_symptoms(self):
        age_str = self.age_entry.get()
        symptoms = [s for s, v in self.symptom_vars.items() if v.get()]
        other = self.other_symptoms.get().strip()
        if other:
            symptoms.append(other)
        
        if not age_str or not symptoms:
            messagebox.showerror("Error", "Age and at least one symptom required.")
            return
        
        try:
            age = int(age_str)
        except ValueError:
            messagebox.showerror("Error", "Age must be a number.")
            return
        
        severity = calculate_severity(symptoms, age)
        specialty = "Cardiology" if "chest pain" in [s.lower() for s in symptoms] else "General"
        patients_collection.update_one(
            {"patient_id": self.patient_id},
            {"$set": {"age": age, "symptoms": symptoms, "severity_score": severity, "required_specialty": specialty, "status": "Awaiting Assignment"}}
        )
        message = "Emergency appointment recommended." if severity <= 2 else "Standard appointment."
        messagebox.showinfo("Assessment", f"Severity: {severity}\n{message}")
    
    def check_availability(self):
        specialty = self.specialty_var.get()
        date_str = self.date_entry.get()
        time_str = self.time_var.get()
        try:
            appt_datetime = datetime.strptime(f"{date_str} {time_str}", "%m/%d/%y %H:%M")
        except ValueError:
            try:
                appt_datetime = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")
            except ValueError:
                self.availability_label.config(text="Invalid date/time format.", fg=ERROR_COLOR)
                return

        doctors = list(doctors_collection.find({"specialty": specialty}))
        if not doctors:
            self.availability_label.config(text="No doctors for this specialty.", fg=ERROR_COLOR)
            return
        
        # FIXED CHECK: Prefer free or available by time
        available = False
        for doc in doctors:
            if not doc.get("is_busy", False):
                available = True
                break
        if not available:
            for doc in doctors:
                try:
                    avail_time = parser.parse(doc["next_available_time"]).replace(tzinfo=None)
                    if avail_time <= appt_datetime:
                        available = True
                        break
                except:
                    continue
        
        if available:
            self.availability_label.config(text=f"Available on {date_str} at {time_str}", fg=SUCCESS_COLOR)
        else:
            self.availability_label.config(text="No slots available. Try another time.", fg=ERROR_COLOR)

    def book_appointment(self):
        patient = patients_collection.find_one({"patient_id": self.patient_id})
        if not patient or patient["status"] != "Awaiting Assignment":
            messagebox.showerror("Error", "Complete symptom assessment first or already assigned.")
            return
        
        # Override specialty with selected
        patient["required_specialty"] = self.specialty_var.get()
        
        date_str = self.date_entry.get()
        time_str = self.time_var.get()
        try:
            appt_datetime = datetime.strptime(f"{date_str} {time_str}", "%m/%d/%y %H:%M")
        except ValueError:
            try:
                appt_datetime = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")
            except ValueError:
                messagebox.showerror("Error", "Invalid date/time format.")
                return
        
        if appt_datetime <= datetime.now():
            messagebox.showerror("Error", "Appointment must be in the future.")
            return

        assigned_doctor, error = assign_patient_to_doctor(patient, appt_datetime)
        if error:
            messagebox.showerror("Error", error)
            return
        
        assigned_bed, bed_error = assign_patient_to_bed(patient)
        if bed_error:
            # Rollback doctor if bed fails
            doctors_collection.update_one(
                {"doctor_id": assigned_doctor["doctor_id"]},
                {"$pull": {"schedule": self.patient_id}, "$set": {"is_busy": False, "next_available_time": datetime.now().replace(microsecond=0).isoformat(timespec='seconds')}}
            )
            messagebox.showerror("Error", bed_error)
            return
        
        assigned_nurse, nurse_error = assign_nurse_to_patient(patient)
        if nurse_error:
            # Rollback bed and doctor
            beds_collection.update_one({"bed_id": assigned_bed["bed_id"]}, {"$set": {"is_occupied": False, "assigned_patient": None}})
            doctors_collection.update_one(
                {"doctor_id": assigned_doctor["doctor_id"]},
                {"$pull": {"schedule": self.patient_id}, "$set": {"is_busy": False, "next_available_time": datetime.now().replace(microsecond=0).isoformat(timespec='seconds')}}
            )
            messagebox.showerror("Error", nurse_error)
            return
        
        # All good - insert appointment
        appointments_collection.insert_one({
            "patient_id": self.patient_id,
            "doctor_id": assigned_doctor["doctor_id"],
            "nurse_id": assigned_nurse["nurse_id"],
            "bed_id": assigned_bed["bed_id"],
            "appointment_datetime": appt_datetime.replace(microsecond=0).isoformat(timespec='seconds'),
            "status": "Booked",
            "booked_on": datetime.now().replace(microsecond=0).isoformat(timespec='seconds')
        })
        patients_collection.update_one(
            {"patient_id": self.patient_id},
            {"$set": {"assigned_doctor": assigned_doctor["doctor_id"], "assigned_nurse": assigned_nurse["nurse_id"], "status": "Assigned"}}
        )
        messagebox.showinfo("Success", f"Booked with {assigned_doctor['name']} on {appt_datetime.strftime('%Y-%m-%d %I:%M %p')} (Bed: {assigned_bed['bed_id']})")
        self.refresh_history()
    
    def cancel_appointment(self):
        appointment = appointments_collection.find_one({"patient_id": self.patient_id, "status": "Booked"})
        if not appointment:
            messagebox.showerror("Error", "No booked appointment.")
            return

        doctor_id = appointment["doctor_id"]

        # 1. Cancel the appointment
        appointments_collection.update_one(
            {"_id": appointment["_id"]},
            {"$set": {"status": "Canceled", "cancel_date": datetime.now().replace(microsecond=0).isoformat(timespec='seconds')}}
        )

        # 2. Update patient status
        patients_collection.update_one(
            {"patient_id": self.patient_id},
            {"$set": {"status": "Awaiting Assignment", "assigned_doctor": None, "assigned_nurse": None}}
        )

        # 3. Free the bed
        beds_collection.update_one(
            {"bed_id": appointment["bed_id"]},
            {"$set": {"is_occupied": False, "assigned_patient": None}}
        )

        # 4. Free the nurse
        if "nurse_id" in appointment:
            nurses_collection.update_one(
                {"nurse_id": appointment["nurse_id"]},
                {"$set": {"is_busy": False}, "$pull": {"assigned_patients": self.patient_id}}
            )

        # 5. CRITICAL FIX: Free the doctor properly
        doctors_collection.update_one(
            {"doctor_id": doctor_id},
            {
                "$pull": {"schedule": self.patient_id},
                "$set": {
                    "is_busy": False,
                    "next_available_time": datetime.now().replace(microsecond=0).isoformat(timespec='seconds')
                }
            }
        )

        # Optional: If doctor has no more patients in schedule, ensure they're free
        doctor = doctors_collection.find_one({"doctor_id": doctor_id})
        if not doctor.get("schedule"):
            doctors_collection.update_one(
                {"doctor_id": doctor_id},
                {"$set": {"is_busy": False}}
            )

        messagebox.showinfo("Success", "Appointment canceled successfully. Doctor is now free.")
        self.refresh_history()
    
    def reschedule_appointment(self):
        self.cancel_appointment()
        # Re-prompt for new time if needed, but for simplicity, just cancel and let user book new
        messagebox.showinfo("Info", "Appointment canceled. Please book a new one.")
    
    def refresh_doctors(self):
        for widget in self.find_scrollable.winfo_children():
            widget.destroy()
        doctors = list(doctors_collection.find())
        self.doctor_images = {}
        for doc in doctors:
            status = "Busy" if doc.get("is_busy", False) else "Free"
            doc_frame = tk.Frame(self.find_scrollable, bg=BG_COLOR, relief="ridge", bd=1)
            doc_frame.pack(fill="x", pady=5, padx=10)
            try:
                img = Image.open(doc.get("image", "default_doctor.png")).resize((50, 50), Image.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                self.doctor_images[doc["doctor_id"]] = photo
                tk.Label(doc_frame, image=photo, bg=BG_COLOR).pack(side="left", padx=10)
            except:
                tk.Label(doc_frame, text="[Photo]", bg=BG_COLOR, fg="gray").pack(side="left", padx=10)
            info_label = tk.Label(doc_frame, text=f"ID: {doc['doctor_id']} | {doc['name']} | {doc['specialty']} | {status}", bg=BG_COLOR, font=FONT_NORMAL)
            info_label.pack(side="left", padx=10)
            # Color code status
            status_color = SUCCESS_COLOR if status == "Free" else ERROR_COLOR
            status_label = tk.Label(doc_frame, text=status, bg=status_color, fg="white", font=FONT_BOLD, padx=10, pady=2)
            status_label.pack(side="right", padx=10)
    
    def submit_feedback(self):
        doctor_id = self.feedback_doctor_id.get().strip()
        feedback = self.feedback_text.get("1.0", tk.END).strip()
        if not doctor_id or not feedback:
            messagebox.showerror("Error", "Doctor ID and feedback required.")
            return
        if not doctors_collection.find_one({"doctor_id": doctor_id}):
            messagebox.showerror("Error", "Doctor not found.")
            return
        patients_collection.update_one(
            {"patient_id": self.patient_id},
            {"$push": {"feedback": {"doctor_id": doctor_id, "text": feedback, "date": datetime.now().replace(microsecond=0).isoformat(timespec='seconds')}}}
        )
        self.feedback_text.delete("1.0", tk.END)
        messagebox.showinfo("Success", "Feedback submitted.")
    
    def refresh_history(self):
        self.history_text.delete(1.0, tk.END)
        patient = patients_collection.find_one({"patient_id": self.patient_id})
        if patient:
            self.history_text.insert(tk.END, f"Name: {patient.get('name', 'N/A')}\nAge: {patient.get('age', 'N/A')}\nContact: {patient.get('contact', 'N/A')}\n")
            self.history_text.insert(tk.END, f"Symptoms: {', '.join(patient.get('symptoms', []))}\n")
            self.history_text.insert(tk.END, f"Severity Score: {patient.get('severity_score', 'N/A')}\n")
            self.history_text.insert(tk.END, f"Status: {patient.get('status', 'N/A')}\n")
            self.history_text.insert(tk.END, f"Assigned Doctor: {patient.get('assigned_doctor', 'None')}\n")
            self.history_text.insert(tk.END, f"Assigned Nurse: {patient.get('assigned_nurse', 'None')}\n\n")
            self.history_text.insert(tk.END, "=== Prescriptions ===\n")
            for pres in patient.get("prescriptions", []):
                self.history_text.insert(tk.END, f"- {pres['text']} (by Dr. {pres['doctor_id']}, {pres['date'][:16]})\n")
            self.history_text.insert(tk.END, "\n=== Health Records ===\n")
            for rec in patient.get("health_records", []):
                by = rec.get('doctor_id', rec.get('by', 'Unknown'))
                self.history_text.insert(tk.END, f"- {rec['text']} (by {by}, {rec['date'][:16]})\n")
            self.history_text.insert(tk.END, "\n=== Feedback ===\n")
            for fb in patient.get("feedback", []):
                self.history_text.insert(tk.END, f"- {fb['text']} (for Dr. {fb['doctor_id']}, {fb['date'][:16]})\n")
    
    def update_contact(self):
        contact = self.new_contact.get().strip()
        if not contact:
            messagebox.showerror("Error", "Enter new contact.")
            return
        patients_collection.update_one({"patient_id": self.patient_id}, {"$set": {"contact": contact}})
        self.new_contact.delete(0, tk.END)
        messagebox.showinfo("Success", "Contact updated.")

# --- Main Execution ---
if __name__ == "__main__":
    open_login_window()