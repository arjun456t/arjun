# hospital_management_gui_app.py

import uuid
from datetime import date
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import time # For attendance timestamps
import math # For sine wave animation
import csv # For CSV file operations
import os # For checking file existence

# Define CSV filenames
DOCTORS_FILE = "doctors.csv"
PATIENTS_FILE = "patients.csv"
BEDS_FILE = "beds.csv"
TREATMENTS_FILE = "treatments.csv"
ATTENDANCE_FILE = "attendance.csv"
NEXT_REG_NUM_FILE = "next_reg_num.txt" # To store the next patient registration number
DISEASES_FILE = "diseases.csv" # New: CSV for diseases

class CareHospital:
    """
    Represents the Care Hospital management system.
    Manages doctors, patients, beds, and treatment records, attendance, and diseases.
    """
    def __init__(self, name="Care Hospital"):
        self.name = name
        self.doctors = {}  # {doctor_uid: doctor_object}
        self.patients = {} # {patient_uid: patient_object}
        self.beds = {}     # {bed_id: bed_object}
        self.diseases = {} # New: {disease_name: disease_object}
        self.next_patient_reg_num = 1001
        self.attendance_records = [] # List of dictionaries: [{date, name, type, in_time, out_time}]
        
        self._load_data_from_csv() # Load data at startup

    def _save_data_to_csv(self):
        """Saves all hospital data to separate CSV files."""
        try:
            # Save Doctors
            with open(DOCTORS_FILE, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['UID', 'Name', 'Specialization'])
                for doctor in self.doctors.values():
                    writer.writerow([doctor.uid, doctor.name, doctor.specialization])

            # Save Patients
            with open(PATIENTS_FILE, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['UID', 'RegNum', 'Name', 'Age', 'Gender', 'RegDate', 'PatientType']) # Updated: Added PatientType
                for patient in self.patients.values():
                    writer.writerow([patient.uid, patient.reg_num, patient.name, patient.age, patient.gender, patient.reg_date, patient.patient_type])

            # Save Beds
            with open(BEDS_FILE, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['BedID', 'Status', 'OccupiedByPatientUID', 'OccupiedByPatientName'])
                for bed in self.beds.values():
                    writer.writerow([bed.bed_id, bed.status, bed.occupied_by_patient_uid, bed.occupied_by_patient_name])

            # Save Treatments (each treatment as a separate row, linked by PatientUID)
            with open(TREATMENTS_FILE, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['PatientUID', 'DoctorName', 'Description'])
                for patient in self.patients.values():
                    for treatment in patient.treatments:
                        writer.writerow([patient.uid, treatment['doctor_name'], treatment['description']])

            # Save Attendance Records
            with open(ATTENDANCE_FILE, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['Date', 'Name', 'Type', 'InTime', 'OutTime'])
                for record in self.attendance_records:
                    writer.writerow([record['date'], record['name'], record['type'], record['in_time'], record['out_time']])
            
            # Save Diseases (New)
            with open(DISEASES_FILE, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['Name', 'Symptoms', 'CommonTreatments'])
                for disease in self.diseases.values():
                    # Convert list of treatments to a string for CSV
                    treatments_str = "|".join(disease.common_treatments)
                    writer.writerow([disease.name, disease.symptoms, treatments_str])

            # Save next patient registration number
            with open(NEXT_REG_NUM_FILE, 'w', encoding='utf-8') as f:
                f.write(str(self.next_patient_reg_num))

            print("Data saved successfully to CSV files.")
        except IOError as e:
            messagebox.showerror("Save Error", f"Error saving data to CSV: {e}")

    def _load_data_from_csv(self):
        """Loads all hospital data from separate CSV files."""
        try:
            # Load Doctors
            if os.path.exists(DOCTORS_FILE):
                with open(DOCTORS_FILE, 'r', encoding='utf-8') as f:
                    reader = csv.reader(f)
                    header = next(reader) # Skip header
                    for row in reader:
                        if len(row) == 3:
                            uid, name, specialization = row
                            self.doctors[uid] = Doctor(uid, name, specialization)

            # Load Patients
            if os.path.exists(PATIENTS_FILE):
                with open(PATIENTS_FILE, 'r', encoding='utf-8') as f:
                    reader = csv.reader(f)
                    header = next(reader) # Skip header
                    for row in reader:
                        # Updated: Expect 7 columns now for PatientType
                        if len(row) == 7:
                            uid, reg_num, name, age, gender, reg_date, patient_type = row
                            self.patients[uid] = Patient(uid, int(reg_num), name, int(age), gender, reg_date, patient_type)
                        elif len(row) == 6: # Handle older CSVs without PatientType
                            uid, reg_num, name, age, gender, reg_date = row
                            self.patients[uid] = Patient(uid, int(reg_num), name, int(age), gender, reg_date, "In-patient") # Default type
            
            # Load Treatments and attach to Patients
            if os.path.exists(TREATMENTS_FILE):
                with open(TREATMENTS_FILE, 'r', encoding='utf-8') as f:
                    reader = csv.reader(f)
                    header = next(reader) # Skip header
                    for row in reader:
                        if len(row) == 3:
                            patient_uid, doctor_name, description = row
                            if patient_uid in self.patients:
                                self.patients[patient_uid].add_treatment(doctor_name, description)

            # Load Beds
            if os.path.exists(BEDS_FILE):
                with open(BEDS_FILE, 'r', encoding='utf-8') as f:
                    reader = csv.reader(f)
                    header = next(reader) # Skip header
                    for row in reader:
                        if len(row) == 4:
                            bed_id, status, occupied_by_patient_uid, occupied_by_patient_name = row
                            bed = Bed(bed_id)
                            bed.status = status
                            bed.occupied_by_patient_uid = occupied_by_patient_uid if occupied_by_patient_uid != 'None' else None
                            bed.occupied_by_patient_name = occupied_by_patient_name if occupied_by_patient_name != 'None' else None
                            self.beds[bed_id] = bed
            
            # Load Attendance Records
            self.attendance_records = [] # Clear existing to load fresh
            if os.path.exists(ATTENDANCE_FILE):
                with open(ATTENDANCE_FILE, 'r', encoding='utf-8') as f:
                    reader = csv.reader(f)
                    header = next(reader) # Skip header
                    for row in reader:
                        if len(row) == 5:
                            date_str, name, type_str, in_time, out_time = row
                            self.attendance_records.append({
                                'date': date_str,
                                'name': name,
                                'type': type_str,
                                'in_time': in_time,
                                'out_time': out_time
                            })
            
            # Load Diseases (New)
            if os.path.exists(DISEASES_FILE):
                with open(DISEASES_FILE, 'r', encoding='utf-8') as f:
                    reader = csv.reader(f)
                    header = next(reader) # Skip header
                    for row in reader:
                        if len(row) == 3:
                            name, symptoms, common_treatments_str = row
                            common_treatments = common_treatments_str.split("|") if common_treatments_str else []
                            self.diseases[name] = Disease(name, symptoms, common_treatments)

            # Load next patient registration number
            if os.path.exists(NEXT_REG_NUM_FILE):
                with open(NEXT_REG_NUM_FILE, 'r', encoding='utf-8') as f:
                    self.next_patient_reg_num = int(f.read().strip())
                
            print("Data loaded successfully from CSV files.")
        except (IOError, ValueError, csv.Error) as e:
            messagebox.showerror("Load Error", f"Error loading data from CSV: {e}. Starting with empty data.")
            # Clear data in case of error during loading to prevent partial/corrupted state
            self.doctors = {}
            self.patients = {}
            self.beds = {}
            self.diseases = {}
            self.next_patient_reg_num = 1001
            self.attendance_records = []

    def add_doctor(self, name, specialization):
        """Adds a new doctor to the hospital system."""
        if not name or not specialization:
            return None

        doctor_uid = str(uuid.uuid4())
        doctor = Doctor(doctor_uid, name, specialization)
        self.doctors[doctor_uid] = doctor
        self._save_data_to_csv() # Save data after adding
        return doctor_uid

    def register_patient(self, name, age, gender, patient_type="In-patient"): # Updated: added patient_type
        """Registers a new patient."""
        if not name or not age or not gender:
            return None
        try:
            age = int(age)
            if age <= 0: raise ValueError
        except ValueError:
            return None

        patient_uid = str(uuid.uuid4())
        registration_date = date.today().strftime("%Y-%m-%d")
        patient_reg_num = self.next_patient_reg_num
        self.next_patient_reg_num += 1

        patient = Patient(patient_uid, patient_reg_num, name, age, gender, registration_date, patient_type) # Passed patient_type
        self.patients[patient_uid] = patient
        self._save_data_to_csv() # Save data after registering
        return patient_uid

    def assign_treatment(self, patient_uid, doctor_uid, treatment_description):
        """Assigns a treatment to a patient."""
        if not patient_uid or not doctor_uid or not treatment_description:
            return False

        patient = self.patients.get(patient_uid)
        doctor = self.doctors.get(doctor_uid)

        if not patient:
            messagebox.showerror("Error", f"Patient with UID {patient_uid[:8]}... not found.")
            return False
        if not doctor:
            messagebox.showerror("Error", f"Doctor with UID {doctor_uid[:8]}... not found.")
            return False

        patient.add_treatment(doctor.name, treatment_description)
        self._save_data_to_csv() # Save data after assigning treatment
        return True

    def get_doctor_details(self, doctor_uid):
        """Retrieves details of a specific doctor."""
        return self.doctors.get(doctor_uid)

    def get_patient_details(self, patient_uid):
        """Retrieves details of a specific patient, including treatments."""
        return self.patients.get(patient_uid)

    def get_all_doctors(self):
        """Returns a list of all doctor objects."""
        return list(self.doctors.values())

    def get_all_patients(self):
        """Returns a list of all patient objects."""
        return list(self.patients.values())

    def add_bed(self, bed_id):
        """Adds a new bed to the hospital system."""
        if not bed_id:
            return None
        if bed_id in self.beds:
            messagebox.showerror("Error", f"Bed ID '{bed_id}' already exists.")
            return None
        
        bed = Bed(bed_id)
        self.beds[bed_id] = bed
        self._save_data_to_csv() # Save data after adding
        return bed_id

    def occupy_bed(self, bed_id, patient_uid):
        """Occupies a bed with a patient."""
        bed = self.beds.get(bed_id)
        patient = self.patients.get(patient_uid)

        if not bed:
            messagebox.showerror("Error", f"Bed ID '{bed_id}' not found.")
            return False
        if not patient:
            messagebox.showerror("Error", f"Patient with UID {patient_uid[:8]}... not found.")
            return False
        if bed.status == "Occupied":
            messagebox.showerror("Error", f"Bed '{bed_id}' is already occupied by {bed.occupied_by_patient_name}.")
            return False
        
        for existing_bed in self.beds.values():
            if existing_bed.occupied_by_patient_uid == patient_uid:
                messagebox.showerror("Error", f"Patient {patient.name} is already occupying bed '{existing_bed.bed_id}'.")
                return False

        bed.status = "Occupied"
        bed.occupied_by_patient_uid = patient_uid
        bed.occupied_by_patient_name = patient.name
        self._save_data_to_csv() # Save data after occupying
        return True

    def vacate_bed(self, bed_id):
        """Vacates an occupied bed."""
        bed = self.beds.get(bed_id)
        if not bed:
            messagebox.showerror("Error", f"Bed ID '{bed_id}' not found.")
            return False
        if bed.status == "Available":
            messagebox.showinfo("Info", f"Bed '{bed_id}' is already available.")
            return False
        
        bed.status = "Available"
        bed.occupied_by_patient_uid = None
        bed.occupied_by_patient_name = None
        self._save_data_to_csv() # Save data after vacating
        return True

    def get_all_beds(self):
        """Returns a list of all bed objects."""
        return list(self.beds.values())

    def record_attendance(self, staff_name, staff_type, action):
        """Records a staff member's punch in or out."""
        current_time = time.strftime("%Y-%m-%d %H:%M:%S")
        today = date.today().strftime("%Y-%m-%d")

        existing_record_index = -1
        for i, record in enumerate(self.attendance_records):
            if record['date'] == today and record['name'] == staff_name and record['type'] == staff_type:
                existing_record_index = i
                break

        if action == "Punch In":
            if existing_record_index != -1 and self.attendance_records[existing_record_index]['in_time']:
                messagebox.showinfo("Info", f"{staff_name} ({staff_type}) is already punched in today.")
                return False
            elif existing_record_index != -1:
                self.attendance_records[existing_record_index]['in_time'] = current_time
                self.attendance_records[existing_record_index]['out_time'] = ""
            else:
                self.attendance_records.append({
                    'date': today,
                    'name': staff_name,
                    'type': staff_type,
                    'in_time': current_time,
                    'out_time': ""
                })
            messagebox.showinfo("Success", f"{staff_name} ({staff_type}) punched in at {current_time}.")
            self._save_data_to_csv() # Save data after recording attendance
            return True
        
        elif action == "Punch Out":
            if existing_record_index == -1 or not self.attendance_records[existing_record_index]['in_time']:
                messagebox.showerror("Error", f"{staff_name} ({staff_type}) needs to punch in first.")
                return False
            if self.attendance_records[existing_record_index]['out_time']:
                messagebox.showinfo("Info", f"{staff_name} ({staff_type}) is already punched out today.")
                return False
            
            self.attendance_records[existing_record_index]['out_time'] = current_time
            messagebox.showinfo("Success", f"{staff_name} ({staff_type}) punched out at {current_time}.")
            self._save_data_to_csv() # Save data after recording attendance
            return True
        return False

    def get_attendance_records(self):
        """Returns all attendance records."""
        return self.attendance_records

    def add_disease(self, name, symptoms, common_treatments): # New method for adding diseases
        """Adds a new disease to the hospital's knowledge base."""
        if not name or not symptoms:
            return False
        if name in self.diseases:
            messagebox.showerror("Error", f"Disease '{name}' already exists.")
            return False
        
        disease = Disease(name, symptoms, common_treatments)
        self.diseases[name] = disease
        self._save_data_to_csv()
        return True

    def get_all_diseases(self): # New method for getting all diseases
        """Returns a list of all disease objects."""
        return list(self.diseases.values())

class Doctor:
    """Represents a doctor in the hospital."""
    def __init__(self, uid, name, specialization):
        self.uid = uid
        self.name = name
        self.specialization = specialization

    def get_display_details(self):
        """Returns a formatted string of doctor's details."""
        return (f"--- Doctor Details ---\n"
                f"Full UID: {self.uid}\n"
                f"Displayed UID: {self.uid[:8]}...\n"
                f"Name: {self.name}\n"
                f"Specialization: {self.specialization}")

class Patient:
    """Represents a patient in the hospital."""
    def __init__(self, uid, reg_num, name, age, gender, reg_date, patient_type="In-patient"): # Updated: added patient_type with default
        self.uid = uid
        self.reg_num = reg_num
        self.name = name
        self.age = age
        self.gender = gender
        self.reg_date = reg_date
        self.patient_type = patient_type # New attribute
        self.treatments = [] # List to store treatments: [{doctor_name, description}]

    def add_treatment(self, doctor_name, description):
        """Adds a new treatment record to the patient's history."""
        self.treatments.append({"doctor_name": doctor_name, "description": description})

    def get_display_details(self):
        """Returns a formatted string of patient's details and treatment history."""
        treatments_str = ""
        if not self.treatments:
            treatments_str = "No treatments recorded yet."
        else:
            for i, treatment in enumerate(self.treatments, 1):
                treatments_str += f"{i}. By Dr. {treatment['doctor_name']}: {treatment['description']}\n"

        return (f"--- Patient Details ---\n"
                f"Full UID: {self.uid}\n"
                f"Displayed UID: {self.uid[:8]}...\n"
                f"Registration Number: {self.reg_num}\n"
                f"Name: {self.name}\n"
                f"Age: {self.age}\n"
                f"Gender: {self.gender}\n"
                f"Registration Date: {self.reg_date}\n"
                f"Patient Type: {self.patient_type}\n\n" # New: Patient Type
                f"--- Treatments ---\n{treatments_str}")

class Bed:
    """Represents a hospital bed."""
    def __init__(self, bed_id):
        self.bed_id = bed_id
        self.status = "Available" # "Available" or "Occupied"
        self.occupied_by_patient_uid = None
        self.occupied_by_patient_name = None # For easier display

    def get_display_status(self):
        """Returns a formatted string of the bed's status."""
        if self.status == "Occupied":
            return f"{self.status} (by {self.occupied_by_patient_name})"
        return self.status

class Disease: # New Class for Diseases
    """Represents a disease with its symptoms and common treatments."""
    def __init__(self, name, symptoms, common_treatments=None):
        self.name = name
        self.symptoms = symptoms
        self.common_treatments = common_treatments if common_treatments is not None else []

    def get_display_details(self):
        """Returns a formatted string of disease details."""
        treatments_str = ", ".join(self.common_treatments) if self.common_treatments else "N/A"
        return (f"--- Disease Details ---\n"
                f"Name: {self.name}\n"
                f"Symptoms: {self.symptoms}\n"
                f"Common Treatments: {treatments_str}")


# --- Initial Disease Data for HospitalApp (Over 40 entries) ---
# This list is used to pre-populate the diseases in the hospital system if the CSV is empty.
# You can add more entries here, or preferably, manage them directly via the 'Disease Info' tab
# in the application, which will save them to diseases.csv.
INITIAL_DISEASE_DATA = [
    ("Influenza (Flu)", "Fever, Body aches, Chills, Fatigue, Sore throat, Cough", ["Antiviral Medication (e.g., oseltamivir)", "Rest", "Fluids", "Fever Reducers"]),
    ("Dengue Fever", "High fever, Severe headache, Joint and muscle pain, Rash", ["Rest", "Fluids", "Pain relievers (avoid aspirin)", "Monitoring"]),
    ("Malaria", "Fever, Chills, Headache, Muscle aches, Fatigue", ["Antimalarial drugs", "Supportive care"]),
    ("Tuberculosis (TB)", "Chronic cough, Fever, Night sweats, Weight loss", ["Antibiotic therapy (multiple drugs over several months)"]),
    ("Measles", "High fever, Cough, Runny nose, Red eyes, Rash", ["Rest", "Fluids", "Fever reducers", "Vitamin A"]),
    ("Mumps", "Swollen, tender salivary glands, Fever, Headache, Muscle aches", ["Rest", "Pain relievers", "Warm compresses"]),
    ("Chickenpox", "Itchy rash, Fever, Fatigue, Loss of appetite", ["Calamine lotion", "Antihistamines", "Fever reducers", "Oatmeal baths"]),
    ("COVID-19", "Fever, Cough, Fatigue, Loss of taste/smell, Sore throat, Shortness of breath", ["Supportive care", "Antiviral medications (for severe cases)", "Oxygen therapy", "Vaccination"]),
    ("Appendicitis", "Sudden pain in lower right abdomen, Nausea, Vomiting, Loss of appetite, Fever", ["Surgery (appendectomy)", "Antibiotics"]),
    ("Kidney Stones", "Severe pain in back/side, Nausea, Vomiting, Blood in urine, Painful urination", ["Pain medication", "Alpha blockers", "Shock wave lithotripsy", "Ureteroscopy"]),
    ("Gallstones", "Sudden, intensifying pain in upper right abdomen, Back pain, Nausea, Vomiting", ["Pain medication", "Gallbladder removal (cholecystectomy)", "Oral dissolution therapy"]),
    ("Gastroenteritis (Stomach Flu)", "Diarrhea, Vomiting, Nausea, Stomach cramps, Fever", ["Hydration (oral rehydration solutions)", "Bland diet", "Rest"]),
    ("Urinary Tract Infection (UTI)", "Painful urination, Frequent urination, Pelvic pain, Fever", ["Antibiotics", "Increased fluid intake"]),
    ("Conjunctivitis (Pinkeye)", "Redness, Itchiness, Grittiness, Discharge, Crusting of eyelids", ["Antibiotic eye drops (for bacterial)", "Antihistamine eye drops (for allergic)", "Warm compresses"]),
    ("Strep Throat", "Sore throat, Difficulty swallowing, Red, swollen tonsils, Fever, Tiny red spots on roof of mouth", ["Antibiotics", "Pain relievers"]),
    ("Inflammatory Bowel Disease (IBD)", "Abdominal pain, Diarrhea, Rectal bleeding, Weight loss, Fatigue", ["Anti-inflammatory drugs", "Immunosuppressants", "Biologic therapies", "Surgery"]),
    ("Rheumatoid Arthritis", "Joint pain, Stiffness, Swelling, Fatigue, Fever", ["NSAIDs", "Corticosteroids", "DMARDs", "Biologics", "Physical therapy"]),
    ("Osteoarthritis", "Joint pain, Stiffness, Tenderness, Loss of flexibility, Grating sensation", ["Pain relievers", "NSAIDs", "Physical therapy", "Corticosteroid injections", "Joint replacement surgery"]),
    ("Depression", "Persistent sadness, Loss of interest, Changes in appetite/sleep, Fatigue, Feelings of worthlessness", ["Antidepressants", "Psychotherapy (talk therapy)", "Lifestyle changes"]),
    ("Anxiety Disorders", "Excessive worry, Restlessness, Fatigue, Irritability, Muscle tension, Sleep disturbances", ["Psychotherapy", "Medication (antidepressants, anti-anxiety meds)", "Stress management techniques"]),
    ("Pneumothorax (Collapsed Lung)", "Sudden chest pain, Shortness of breath", ["Observation", "Needle aspiration", "Chest tube insertion", "Surgery"]),
    ("Sepsis", "Fever, Chills, Rapid breathing, Rapid heart rate, Confusion, Extreme pain", ["Antibiotics (intravenous)", "Fluids (intravenous)", "Oxygen therapy", "Vasopressors"]),
    ("Meningitis", "Sudden fever, Stiff neck, Severe headache, Nausea, Vomiting, Confusion", ["Antibiotics (bacterial)", "Antivirals (viral)", "Corticosteroids"]),
    ("Bronchitis", "Cough (often with mucus), Fatigue, Shortness of breath, Chest discomfort", ["Rest", "Fluids", "Cough suppressants", "Bronchodilators"]),
    ("Emphysema", "Shortness of breath, Chronic cough, Wheezing, Chest tightness", ["Bronchodilators", "Steroids", "Oxygen therapy", "Pulmonary rehabilitation"]),
    ("Cystic Fibrosis", "Persistent cough, Frequent lung infections, Wheezing, Shortness of breath, Poor weight gain", ["Airway clearance techniques", "Antibiotics", "Mucus-thinning drugs", "Pancreatic enzyme supplements"]),
    ("Crohn's Disease", "Abdominal pain, Diarrhea, Fever, Fatigue, Weight loss", ["Anti-inflammatory drugs", "Immunosuppressants", "Biologics", "Dietary changes"]),
    ("Ulcerative Colitis", "Diarrhea (often bloody), Abdominal pain, Rectal pain, Weight loss, Fatigue", ["Anti-inflammatory drugs", "Immunosuppressants", "Biologics", "Surgery"]),
    ("Celiac Disease", "Diarrhea, Abdominal pain, Bloating, Weight loss, Fatigue, Rash", ["Gluten-free diet"]),
    ("Irritable Bowel Syndrome (IBS)", "Abdominal pain, Cramping, Bloating, Gas, Diarrhea or constipation", ["Dietary changes", "Stress management", "Medications (anti-diarrheals, laxatives)"]),
    ("Gout", "Sudden, severe attacks of pain, swelling, redness, and tenderness in joints (often big toe)", ["NSAIDs", "Colchicine", "Corticosteroids", "Uric acid-lowering medications"]),
    ("Osteoporosis", "Bone fractures (especially spine or hip), Loss of height, Stooped posture", ["Bisphosphonates", "Hormone therapy", "Calcium and Vitamin D supplements", "Weight-bearing exercise"]),
    ("Alzheimer's Disease", "Memory loss, Difficulty with problem-solving, Confusion with time/place, Changes in mood/personality", ["Cholinesterase inhibitors", "Memantine", "Supportive care"]),
    ("Parkinson's Disease", "Tremor, Bradykinesia (slow movement), Rigidity, Postural instability", ["Levodopa", "Dopamine agonists", "MAO-B inhibitors", "Physical therapy"]),
    ("Multiple Sclerosis (MS)", "Fatigue, Numbness or weakness in limbs, Vision problems, Dizziness, Tremor", ["Disease-modifying therapies (DMTs)", "Corticosteroids", "Physical therapy", "Symptom management"]),
    ("Epilepsy", "Recurrent seizures (uncontrolled electrical activity in the brain)", ["Anti-seizure medications", "Surgery", "Vagus nerve stimulation", "Ketogenic diet"]),
    ("Stroke", "Sudden weakness/numbness on one side of body, Vision changes, Difficulty speaking/understanding, Severe headache", ["Thrombolytic drugs (for ischemic stroke)", "Surgery", "Rehabilitation therapy"]),
    ("Chronic Kidney Disease (CKD)", "Nausea, Vomiting, Loss of appetite, Swelling in feet/ankles, Reduced urine output", ["Blood pressure medication", "Diabetes management", "Dietary changes", "Dialysis", "Kidney transplant"]),
    ("Cirrhosis of the Liver", "Fatigue, Nausea, Loss of appetite, Swelling in legs/ankles, Jaundice", ["Diuretics", "Lactulose (for hepatic encephalopathy)", "Dietary changes", "Liver transplant"]),
    ("Pancreatitis", "Upper abdominal pain (radiating to back), Nausea, Vomiting, Fever, Rapid pulse", ["Hospitalization", "IV fluids", "Pain medication", "Enzyme supplements", "Dietary changes"])
]


class HospitalApp:
    def __init__(self, master):
        self.master = master
        master.title("Indira Hospital Management System")
        master.geometry("1000x650")
        master.resizable(True, True)

        # Apply a modern theme to the Tkinter window
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TNotebook', background='#f0f0f0')
        style.configure('TNotebook.Tab', background='#e0e0e0', foreground='black')
        style.map('TNotebook.Tab', background=[('selected', '#d0d0d0')], foreground=[('selected', 'black')])
        
        # Enhanced Button Styling - Added a gradient effect
        style.configure('TButton', 
                        font=('Arial', 10, 'bold'), # Made font bold
                        foreground='white', # Changed text color to white for better contrast
                        relief='raised', 
                        borderwidth=2, 
                        borderradius=5)
        # Use a custom map for background to simulate a gradient (Tkinter limitation for true gradients)
        style.map('TButton', 
                  background=[('active', '#007ACC'), # Darker blue on hover/active
                              ('!active', '#008CBA')]) # Default blue


        style.configure('TLabelFrame', font=('Arial', 11, 'bold'), foreground='#333333')
        style.configure('Treeview.Heading', font=('Arial', 10, 'bold'), background='#d0d0d0', foreground='#333333')
        style.configure('Treeview', font=('Arial', 9), background='white', foreground='#333333', fieldbackground='white')


        self.hospital = CareHospital()

        self._patient_uid_map = {}
        self._doctor_uid_map = {}
        self._bed_id_map = {}
        self._disease_name_map = {} # New: map disease name to disease object (or just name if name is key)

        # Removed 'tab_location' to use default 'north' (top) for horizontal tabs
        self.notebook = ttk.Notebook(master) 
        self.notebook.pack(pady=10, expand=True, fill="both")

        self.create_welcome_frame()
        self.create_doctor_frame()
        self.create_patient_frame()
        self.create_treatment_frame()
        self.create_ongoing_treatment_frame()
        self.create_bed_management_frame()
        self.create_attendance_frame()
        self.create_disease_frame() # New Tab
        self.create_details_frame() # Ensure this is created before any double-click binds

        # Add initial data only if no data was loaded from CSV files
        # and diseases are not already loaded (to prevent duplicates on re-run)
        if not self.hospital.doctors and not self.hospital.patients and \
           not self.hospital.beds and not self.hospital.diseases:
            messagebox.showinfo("Initial Setup", "No saved data found. Adding some initial data for a fresh start.")
            # Doctors
            dr_a_uid = self.hospital.add_doctor("Dr. Arjun Sharma", "Cardiologist")
            dr_b_uid = self.hospital.add_doctor("Dr. Priya Singh", "General Physician")
            dr_c_uid = self.hospital.add_doctor("Dr. Rahul Kumar", "Cardiothoracic Surgeon")
            
            # Patients (Updated: added patient_type)
            p1_uid = self.hospital.register_patient("Anil Kumar", 55, "Male", "In-patient")
            p2_uid = self.hospital.register_patient("Smita Devi", 62, "Female", "In-patient")
            p3_uid = self.hospital.register_patient("Rajesh Gupta", 48, "Male", "Out-patient")
            p4_uid = self.hospital.register_patient("Pooja Verma", 30, "Female", "Out-patient")

            # Beds
            self.hospital.add_bed("B001")
            self.hospital.add_bed("B002")
            self.hospital.add_bed("B003")
            self.hospital.add_bed("ICU-A")
            self.hospital.occupy_bed("B001", p1_uid)
            self.hospital.occupy_bed("B002", p2_uid)

            # Some initial treatments
            self.hospital.assign_treatment(p1_uid, dr_a_uid, "Echocardiogram and medication management for heart condition.")
            self.hospital.assign_treatment(p2_uid, dr_b_uid, "Lifestyle counseling for general health improvement.")
            self.hospital.assign_treatment(p3_uid, dr_b_uid, "Initial check-up and blood tests for suspected diabetes.")
            
            # Initial attendance record
            self.hospital.record_attendance("Dr. Arjun Sharma", "Doctor", "Punch In")
            self.hospital.record_attendance("Nurse Meena", "Nurse", "Punch In")

            # Add default diseases from the INITIAL_DISEASE_DATA list
            for name, symptoms, common_treatments in INITIAL_DISEASE_DATA:
                self.hospital.add_disease(name, symptoms, common_treatments)


        # Refresh all treeviews and comboboxes on startup
        self.refresh_doctor_treeview()
        self.refresh_patient_treeview()
        self.refresh_treatment_combo_boxes()
        self.refresh_ongoing_treatment_treeview()
        self.refresh_bed_treeview()
        self.refresh_attendance_treeview()
        self.refresh_disease_treeview() # New: Refresh disease treeview
        self.refresh_common_treatment_combobox_values() # New: Refresh common treatments

        # Save data when closing the window
        master.protocol("WM_DELETE_WINDOW", self.on_closing)

    def create_welcome_frame(self):
        """Creates the 'Welcome' tab with animated 3D text."""
        self.welcome_frame = ttk.Frame(self.notebook, padding="20 20 20 20")
        self.notebook.add(self.welcome_frame, text="Welcome")

        # Canvas for the animated text and background
        self.welcome_canvas = tk.Canvas(self.welcome_frame, highlightthickness=0)
        self.welcome_canvas.pack(expand=True, fill="both")

        # Bind the <Configure> event to redraw the background and text on resize
        self.welcome_canvas.bind("<Configure>", self.on_canvas_resize)

        self.animation_counter = 0
        self.text_items = []
        self.text_coords = []

        # Initial drawing of background and text (will be called after canvas gets its size)
        self.master.after(100, self.initial_draw_welcome_content) 

        self.animate_text() # Start the animation loop

        self.welcome_frame.grid_rowconfigure(0, weight=1)
        self.welcome_frame.grid_columnconfigure(0, weight=1)

    def initial_draw_welcome_content(self):
        """Called once after a short delay to ensure canvas has dimensions."""
        self.draw_gradient_background(self.welcome_canvas, "#005a8d", "#008ac5") 
        self.draw_animated_text("INDIRA HOSPITAL")

    def on_canvas_resize(self, event):
        """Redraws the background and repositions text on canvas resize."""
        self.welcome_canvas.delete("all") # Clear existing drawings
        self.text_items = [] # Reset text items list
        self.text_coords = [] # Reset original coordinates

        self.draw_gradient_background(self.welcome_canvas, "#005a8d", "#008ac5") 
        self.draw_animated_text("INDIRA HOSPITAL")

    def draw_gradient_background(self, canvas, color1_hex, color2_hex):
        """Draws a vertical gradient background on the canvas."""
        width = canvas.winfo_width()
        height = canvas.winfo_height()
        
        # Fallback for initial state before window is fully rendered
        if width == 1 or height == 1:
            width = self.master.winfo_width() if self.master.winfo_width() > 1 else 1000
            height = self.master.winfo_height() if self.master.winfo_height() > 1 else 650

        # Convert hex colors to RGB tuples
        r1, g1, b1 = int(color1_hex[1:3], 16), int(color1_hex[3:5], 16), int(color1_hex[5:7], 16)
        r2, g2, b2 = int(color2_hex[1:3], 16), int(color2_hex[3:5], 16), int(color2_hex[5:7], 16)

        for i in range(height):
            # Interpolate colors
            r = r1 + (r2 - r1) * i // height
            g = g1 + (g2 - g1) * i // height
            b = b1 + (b2 - b1) * i // height
            
            # Format back to hex color
            color = f'#{r:02x}{g:02x}{b:02x}'
            canvas.create_line(0, i, width, i, fill=color, width=1)


    def draw_animated_text(self, text):
        """Draws the text layers for the simulated 3D effect."""
        font_size = 60 # Increased font size for prominence
        font_family = "Segoe UI" # More professional font
        
        # Shades of white/light blue for depth
        shadow_colors = ["#b0e0e6", "#c0e6ea", "#d0eff0", "#e0f4f5"] # Lighter, subtle shades
        top_color = "#ffffff" # Pure white for the top layer

        canvas_width = self.welcome_canvas.winfo_width()
        canvas_height = self.welcome_canvas.winfo_height()
        
        if canvas_width == 1 or canvas_height == 1:
            canvas_width = self.master.winfo_width() if self.master.winfo_width() > 1 else 1000
            canvas_height = self.master.winfo_height() if self.master.winfo_height() > 1 else 650


        initial_x = canvas_width / 2
        initial_y = canvas_height / 2 

        # Create shadow layers (simulated 3D effect)
        for i, color in enumerate(shadow_colors):
            x_offset = (len(shadow_colors) - i) * 1.5 # Subtle offset
            y_offset = (len(shadow_colors) - i) * 1.5
            
            text_item = self.welcome_canvas.create_text(
                initial_x + x_offset, initial_y + y_offset,
                text=text, font=(font_family, font_size, "bold"), fill=color,
                anchor="center",
                tags="animated_text" # Add a tag for easier management
            )
            self.text_items.append(text_item)
            # Store initial coordinates for this item
            self.text_coords.append(self.welcome_canvas.coords(text_item)) 

        # Create top layer
        top_text_item = self.welcome_canvas.create_text(
            initial_x, initial_y,
            text=text, font=(font_family, font_size, "bold"), fill=top_color,
            anchor="center",
            tags="animated_text" # Add a tag for easier management
        )
        self.text_items.append(top_text_item)
        # Store initial coordinates for this item
        self.text_coords.append(self.welcome_canvas.coords(top_text_item))


    def animate_text(self):
        """Performs a subtle floating/breathing animation on the text."""
        amplitude = 3 # Slightly less pronounced movement
        speed = 0.03 # Slightly slower animation

        y_offset_animation = amplitude * math.sin(self.animation_counter * speed)

        for i, item_id in enumerate(self.text_items):
            # Ensure text_coords has enough elements
            if i < len(self.text_coords):
                original_x, original_y = self.text_coords[i][0], self.text_coords[i][1]
                
                new_y = original_y + y_offset_animation
                self.welcome_canvas.coords(item_id, original_x, new_y)
            else:
                print(f"Warning: text_coords index out of bounds: {i}. Skipping animation for this item.")


        self.animation_counter += 1
        self.master.after(50, self.animate_text)


    def create_doctor_frame(self):
        """Creates the 'Doctor Management' tab."""
        self.doctor_frame = ttk.Frame(self.notebook, padding="20 20 20 20") # Increased padding
        self.notebook.add(self.doctor_frame, text="Doctor Management")
        
        input_frame = ttk.LabelFrame(self.doctor_frame, text="Add New Doctor", padding="15 15 15 15") # Increased padding
        input_frame.grid(row=0, column=0, columnspan=2, padx=10, pady=10, sticky="ew") # Increased padx, pady

        ttk.Label(input_frame, text="Doctor Name:", font=('Arial', 10)).grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.doctor_name_entry = ttk.Entry(input_frame, width=30, font=('Arial', 10))
        self.doctor_name_entry.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        ttk.Label(input_frame, text="Specialization:", font=('Arial', 10)).grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.doctor_specialization_entry = ttk.Entry(input_frame, width=30, font=('Arial', 10))
        self.doctor_specialization_entry.grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        ttk.Button(input_frame, text="Add Doctor", command=self.add_doctor_gui).grid(row=2, column=0, columnspan=2, pady=15) # Increased pady

        ttk.Label(self.doctor_frame, text="Registered Doctors:", font=('Arial', 11, 'bold')).grid(row=1, column=0, columnspan=2, padx=5, pady=10, sticky="w") # Increased pady
        
        self.doctor_tree = ttk.Treeview(self.doctor_frame, columns=("UID", "Name", "Specialization"), show="headings")
        self.doctor_tree.heading("UID", text="UID (First 8)")
        self.doctor_tree.heading("Name", text="Name")
        self.doctor_tree.heading("Specialization", text="Specialization")
        
        self.doctor_tree.column("UID", width=80, anchor=tk.CENTER)
        self.doctor_tree.column("Name", width=150, anchor=tk.W)
        self.doctor_tree.column("Specialization", width=150, anchor=tk.W)

        self.doctor_tree.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=10, pady=5) # Increased padx
        # Bind double-click after the treeview is created
        self.doctor_tree.bind("<Double-1>", self.on_doctor_tree_double_click) 

        doctor_scrollbar = ttk.Scrollbar(self.doctor_frame, orient="vertical", command=self.doctor_tree.yview)
        self.doctor_tree.configure(yscrollcommand=doctor_scrollbar.set)
        doctor_scrollbar.grid(row=2, column=2, sticky="ns")

        self.doctor_frame.grid_rowconfigure(2, weight=1)
        self.doctor_frame.grid_columnconfigure(1, weight=1)
        input_frame.grid_columnconfigure(1, weight=1)

    def add_doctor_gui(self):
        """Handles adding a doctor from GUI input."""
        name = self.doctor_name_entry.get().strip()
        specialization = self.doctor_specialization_entry.get().strip()
        
        if not name or not specialization:
            messagebox.showerror("Input Error", "Doctor name and specialization cannot be empty.")
            return

        added_uid = self.hospital.add_doctor(name, specialization)
        if added_uid:
            messagebox.showinfo("Success", f"Doctor {name} added with UID: {added_uid[:8]}...")
            self.doctor_name_entry.delete(0, tk.END)
            self.doctor_specialization_entry.delete(0, tk.END)
            self.refresh_doctor_treeview()
            self.refresh_treatment_combo_boxes()
            self.refresh_ongoing_treatment_treeview()
            self.refresh_attendance_combo_boxes()

    def refresh_doctor_treeview(self):
        """Refreshes the list of doctors in the Treeview."""
        for i in self.doctor_tree.get_children():
            self.doctor_tree.delete(i)
        
        for doctor in self.hospital.get_all_doctors():
            self.doctor_tree.insert("", tk.END, values=(doctor.uid[:8] + "...", doctor.name, doctor.specialization), iid=doctor.uid)

    def on_doctor_tree_double_click(self, event):
        """Handles double-click on a doctor in the Treeview to show details."""
        selected_item = self.doctor_tree.selection()
        if selected_item:
            doctor_uid = self.doctor_tree.item(selected_item[0], "iid")
            doctor = self.hospital.get_doctor_details(doctor_uid)
            if doctor:
                self.details_text.delete(1.0, tk.END)
                self.details_text.insert(tk.END, doctor.get_display_details())
                self.notebook.select(self.details_frame)

    def create_patient_frame(self):
        """Creates the 'Patient Management' tab."""
        self.patient_frame = ttk.Frame(self.notebook, padding="20 20 20 20") # Increased padding
        self.notebook.add(self.patient_frame, text="Patient Management")
        
        input_frame = ttk.LabelFrame(self.patient_frame, text="Register New Patient", padding="15 15 15 15") # Increased padding
        input_frame.grid(row=0, column=0, columnspan=2, padx=10, pady=10, sticky="ew") # Increased padx, pady

        ttk.Label(input_frame, text="Patient Name:", font=('Arial', 10)).grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.patient_name_entry = ttk.Entry(input_frame, width=30, font=('Arial', 10))
        self.patient_name_entry.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        ttk.Label(input_frame, text="Age:", font=('Arial', 10)).grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.patient_age_entry = ttk.Entry(input_frame, width=30, font=('Arial', 10))
        self.patient_age_entry.grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        ttk.Label(input_frame, text="Gender:", font=('Arial', 10)).grid(row=2, column=0, padx=5, pady=5, sticky="w")
        self.patient_gender_entry = ttk.Entry(input_frame, width=30, font=('Arial', 10))
        self.patient_gender_entry.grid(row=2, column=1, padx=5, pady=5, sticky="ew")

        ttk.Label(input_frame, text="Patient Type:", font=('Arial', 10)).grid(row=3, column=0, padx=5, pady=5, sticky="w") # New Label
        self.patient_type_combo = ttk.Combobox(input_frame, width=28, state="readonly", values=["In-patient", "Out-patient"], font=('Arial', 10)) # New Combobox
        self.patient_type_combo.grid(row=3, column=1, padx=5, pady=5, sticky="ew")
        self.patient_type_combo.set("In-patient") # Default value

        ttk.Button(input_frame, text="Register Patient", command=self.register_patient_gui).grid(row=4, column=0, columnspan=2, pady=15) # Increased pady

        ttk.Label(self.patient_frame, text="Registered Patients:", font=('Arial', 11, 'bold')).grid(row=1, column=0, columnspan=2, padx=5, pady=10, sticky="w") # Increased pady
        
        # Updated patient_tree columns to include "Patient Type"
        self.patient_tree = ttk.Treeview(self.patient_frame, columns=("RegNo", "Name", "Age", "Gender", "RegDate", "Type"), show="headings")
        self.patient_tree.heading("RegNo", text="Reg No.")
        self.patient_tree.heading("Name", text="Name")
        self.patient_tree.heading("Age", text="Age")
        self.patient_tree.heading("Gender", text="Gender")
        self.patient_tree.heading("RegDate", text="Reg Date")
        self.patient_tree.heading("Type", text="Patient Type") # New Column

        self.patient_tree.column("RegNo", width=60, anchor=tk.CENTER)
        self.patient_tree.column("Name", width=120, anchor=tk.W)
        self.patient_tree.column("Age", width=40, anchor=tk.CENTER)
        self.patient_tree.column("Gender", width=60, anchor=tk.CENTER)
        self.patient_tree.column("RegDate", width=90, anchor=tk.CENTER)
        self.patient_tree.column("Type", width=90, anchor=tk.CENTER) # New Column

        self.patient_tree.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=10, pady=5) # Increased padx
        # Bind double-click after the treeview is created
        self.patient_tree.bind("<Double-1>", self.on_patient_tree_double_click) 

        patient_scrollbar = ttk.Scrollbar(self.patient_frame, orient="vertical", command=self.patient_tree.yview)
        self.patient_tree.configure(yscrollcommand=patient_scrollbar.set)
        patient_scrollbar.grid(row=2, column=2, sticky="ns")

        self.patient_frame.grid_rowconfigure(2, weight=1)
        self.patient_frame.grid_columnconfigure(1, weight=1)
        input_frame.grid_columnconfigure(1, weight=1)

    def register_patient_gui(self):
        """Handles registering a patient from GUI input."""
        name = self.patient_name_entry.get().strip()
        age = self.patient_age_entry.get().strip()
        gender = self.patient_gender_entry.get().strip()
        patient_type = self.patient_type_combo.get() # Get patient type
        
        if not name or not age or not gender or not patient_type:
            messagebox.showerror("Input Error", "All patient fields must be filled.")
            return
        try:
            int_age = int(age)
            if int_age <= 0: raise ValueError
        except ValueError:
            messagebox.showerror("Input Error", "Age must be a positive number.")
            return

        registered_uid = self.hospital.register_patient(name, age, gender, patient_type) # Pass patient_type
        if registered_uid:
            messagebox.showinfo("Success", f"Patient {name} registered with Reg No: {self.hospital.patients[registered_uid].reg_num} and UID: {registered_uid[:8]}...")
            self.patient_name_entry.delete(0, tk.END)
            self.patient_age_entry.delete(0, tk.END)
            self.patient_gender_entry.delete(0, tk.END)
            self.patient_type_combo.set("In-patient") # Reset to default
            self.refresh_patient_treeview()
            self.refresh_treatment_combo_boxes()
            self.refresh_ongoing_treatment_treeview()
            self.refresh_bed_combo_boxes()
            self.refresh_attendance_combo_boxes()

    def refresh_patient_treeview(self):
        """Refreshes the list of patients in the Treeview."""
        for i in self.patient_tree.get_children():
            self.patient_tree.delete(i)
        
        for patient in self.hospital.get_all_patients():
            self.patient_tree.insert("", tk.END, values=(
                patient.reg_num, patient.name, patient.age, 
                patient.gender, patient.reg_date, patient.patient_type), iid=patient.uid) # Updated: added patient_type
            
    def on_patient_tree_double_click(self, event):
        """Handles double-click on a patient in the Treeview to show details."""
        selected_item = self.patient_tree.selection()
        if selected_item:
            patient_uid = self.patient_tree.item(selected_item[0], "iid") 
            patient = self.hospital.get_patient_details(patient_uid)
            if patient:
                self.details_text.delete(1.0, tk.END)
                self.details_text.insert(tk.END, patient.get_display_details())
                self.notebook.select(self.details_frame)

    def create_treatment_frame(self):
        """Creates the 'Assign Treatment' tab."""
        self.treatment_frame = ttk.Frame(self.notebook, padding="20 20 20 20") # Increased padding
        self.notebook.add(self.treatment_frame, text="Assign Treatment")

        input_frame = ttk.LabelFrame(self.treatment_frame, text="Assign Treatment Details", padding="15 15 15 15") # Increased padding
        input_frame.grid(row=0, column=0, columnspan=2, padx=10, pady=10, sticky="ew") # Increased padx, pady

        ttk.Label(input_frame, text="Select Patient:", font=('Arial', 10)).grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.patient_combo = ttk.Combobox(input_frame, width=40, state="readonly", font=('Arial', 10))
        self.patient_combo.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        
        ttk.Label(input_frame, text="Select Doctor:", font=('Arial', 10)).grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.doctor_combo = ttk.Combobox(input_frame, width=40, state="readonly", font=('Arial', 10))
        self.doctor_combo.grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        ttk.Label(input_frame, text="Treatment Description:", font=('Arial', 10)).grid(row=2, column=0, padx=5, pady=5, sticky="w")
        self.treatment_desc_entry = ttk.Entry(input_frame, width=40, font=('Arial', 10))
        self.treatment_desc_entry.grid(row=2, column=1, padx=5, pady=5, sticky="ew")
        
        ttk.Label(input_frame, text="Or select common treatment for disease:", font=('Arial', 10)).grid(row=3, column=0, padx=5, pady=5, sticky="w") # Updated text
        self.disease_for_treatment_combo = ttk.Combobox(input_frame, width=40, state="readonly", font=('Arial', 10)) # New combo for diseases
        self.disease_for_treatment_combo.grid(row=3, column=1, padx=5, pady=5, sticky="ew")
        self.disease_for_treatment_combo.bind("<<ComboboxSelected>>", self.on_disease_for_treatment_selected)

        ttk.Label(input_frame, text="Selected Treatments:", font=('Arial', 10)).grid(row=4, column=0, padx=5, pady=5, sticky="w") # New Label
        self.common_treatment_options_combo = ttk.Combobox(input_frame, width=40, state="readonly", font=('Arial', 10)) # New combo for treatments
        self.common_treatment_options_combo.grid(row=4, column=1, padx=5, pady=5, sticky="ew")
        self.common_treatment_options_combo.bind("<<ComboboxSelected>>", self.on_common_treatment_selected)


        ttk.Button(input_frame, text="Assign Treatment", command=self.assign_treatment_gui).grid(row=5, column=0, columnspan=2, pady=15) # Increased pady and row

        input_frame.grid_columnconfigure(1, weight=1)
        self.refresh_treatment_combo_boxes()
        self.treatment_frame.grid_columnconfigure(0, weight=1)

    def refresh_treatment_combo_boxes(self):
        """Populates the patient and doctor dropdowns for treatment assignment."""
        self._patient_uid_map.clear()
        patient_options = []
        for patient in self.hospital.get_all_patients():
            display_str = f"{patient.name} (RegNo: {patient.reg_num})"
            patient_options.append(display_str)
            self._patient_uid_map[display_str] = patient.uid
        self.patient_combo['values'] = patient_options

        self._doctor_uid_map.clear()
        doctor_options = []
        for doctor in self.hospital.get_all_doctors():
            display_str = f"{doctor.name} ({doctor.specialization})"
            doctor_options.append(display_str)
            self._doctor_uid_map[display_str] = doctor.uid
        self.doctor_combo['values'] = doctor_options
        
        # Populate disease combo box
        disease_options = list(self.hospital.diseases.keys())
        self.disease_for_treatment_combo['values'] = disease_options
        self.disease_for_treatment_combo.set('') # Clear previous selection

    def refresh_common_treatment_combobox_values(self):
        """Refreshes the common treatment options based on selected disease or all common treatments."""
        selected_disease_name = self.disease_for_treatment_combo.get()
        if selected_disease_name and selected_disease_name in self.hospital.diseases:
            disease = self.hospital.diseases[selected_disease_name]
            self.common_treatment_options_combo['values'] = disease.common_treatments
        else:
            # If no disease selected, show all treatments from loaded diseases for broader suggestion
            all_treatments = []
            for disease_obj in self.hospital.get_all_diseases():
                all_treatments.extend(disease_obj.common_treatments)
            self.common_treatment_options_combo['values'] = sorted(list(set(all_treatments))) # Remove duplicates and sort
        self.common_treatment_options_combo.set('') # Clear previous selection


    def on_disease_for_treatment_selected(self, event):
        """When a disease is selected, update the common treatment options."""
        self.refresh_common_treatment_combobox_values()

    def on_common_treatment_selected(self, event):
        """Puts selected common treatment description into the entry field."""
        selected_treatment_text = self.common_treatment_options_combo.get()
        if selected_treatment_text:
            self.treatment_desc_entry.delete(0, tk.END)
            self.treatment_desc_entry.insert(0, selected_treatment_text)

    def assign_treatment_gui(self):
        """Handles assigning a treatment from GUI input."""
        selected_patient_str = self.patient_combo.get()
        selected_doctor_str = self.doctor_combo.get()
        treatment_desc = self.treatment_desc_entry.get().strip()

        patient_uid = self._patient_uid_map.get(selected_patient_str)
        doctor_uid = self._doctor_uid_map.get(selected_doctor_str)

        if not selected_patient_str or not patient_uid:
            messagebox.showerror("Input Error", "Please select a patient.")
            return
        if not selected_doctor_str or not doctor_uid:
            messagebox.showerror("Input Error", "Please select a doctor.")
            return
        if not treatment_desc:
            messagebox.showerror("Input Error", "Please enter or select a treatment description.")
            return

        if self.hospital.assign_treatment(patient_uid, doctor_uid, treatment_desc):
            messagebox.showinfo("Success", "Treatment assigned successfully!")
            self.patient_combo.set('')
            self.doctor_combo.set('')
            self.treatment_desc_entry.delete(0, tk.END)
            self.disease_for_treatment_combo.set('') # Clear disease selection
            self.common_treatment_options_combo.set('') # Clear treatment selection
            self.refresh_patient_treeview()
            self.refresh_ongoing_treatment_treeview()
            self.refresh_treatment_combo_boxes() # Re-populate with updated data if any
            self.refresh_common_treatment_combobox_values() # Re-populate common treatments
            selected_patient_item = self.patient_tree.selection()
            if selected_patient_item and self.patient_tree.item(selected_patient_item[0], "iid") == patient_uid:
                 self.on_patient_tree_double_click(None)

    def create_ongoing_treatment_frame(self):
        """Creates the 'Ongoing Treatments' tab."""
        self.ongoing_treatment_frame = ttk.Frame(self.notebook, padding="20 20 20 20") # Increased padding
        self.notebook.add(self.ongoing_treatment_frame, text="Ongoing Treatments")

        ttk.Label(self.ongoing_treatment_frame, text="All Assigned Treatments:", font=('Arial', 11, 'bold')).pack(padx=5, pady=10, anchor="w") # Increased pady

        self.ongoing_treatment_tree = ttk.Treeview(self.ongoing_treatment_frame, 
                                                columns=("Patient Name", "Doctor Name", "Treatment"), 
                                                show="headings")
        self.ongoing_treatment_tree.heading("Patient Name", text="Patient Name")
        self.ongoing_treatment_tree.heading("Doctor Name", text="Doctor Name")
        self.ongoing_treatment_tree.heading("Treatment", text="Treatment Description")

        self.ongoing_treatment_tree.column("Patient Name", width=150, anchor=tk.W)
        self.ongoing_treatment_tree.column("Doctor Name", width=150, anchor=tk.W)
        self.ongoing_treatment_tree.column("Treatment", width=300, anchor=tk.W)

        self.ongoing_treatment_tree.pack(expand=True, fill="both", padx=10, pady=5) # Increased padx

        ongoing_scrollbar = ttk.Scrollbar(self.ongoing_treatment_tree, orient="vertical", command=self.ongoing_treatment_tree.yview)
        self.ongoing_treatment_tree.configure(yscrollcommand=ongoing_scrollbar.set)
        ongoing_scrollbar.pack(side="right", fill="y")

        self.ongoing_treatment_frame.grid_rowconfigure(0, weight=1)
        self.ongoing_treatment_frame.grid_columnconfigure(0, weight=1)
        
    def refresh_ongoing_treatment_treeview(self):
        """Refreshes the list of all treatments in the Ongoing Treatments Treeview."""
        for i in self.ongoing_treatment_tree.get_children():
            self.ongoing_treatment_tree.delete(i)
        
        for patient in self.hospital.get_all_patients():
            if patient.treatments:
                for treatment in patient.treatments:
                    self.ongoing_treatment_tree.insert("", tk.END, values=(
                        patient.name, treatment['doctor_name'], treatment['description']))

    def create_bed_management_frame(self):
        """Creates the 'Bed Management' tab."""
        self.bed_frame = ttk.Frame(self.notebook, padding="20 20 20 20") # Increased padding
        self.notebook.add(self.bed_frame, text="Bed Management")

        # Input for adding bed
        add_bed_frame = ttk.LabelFrame(self.bed_frame, text="Add New Bed", padding="15 15 15 15") # Increased padding
        add_bed_frame.grid(row=0, column=0, padx=10, pady=10, sticky="ew") # Increased padx, pady
        ttk.Label(add_bed_frame, text="Bed ID:", font=('Arial', 10)).grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.new_bed_id_entry = ttk.Entry(add_bed_frame, width=20, font=('Arial', 10))
        self.new_bed_id_entry.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        ttk.Button(add_bed_frame, text="Add Bed", command=self.add_bed_gui).grid(row=0, column=2, padx=10, pady=5) # Increased padx
        add_bed_frame.grid_columnconfigure(1, weight=1)

        # Occupy/Vacate Bed
        manage_bed_frame = ttk.LabelFrame(self.bed_frame, text="Occupy / Vacate Bed", padding="15 15 15 15") # Increased padding
        manage_bed_frame.grid(row=1, column=0, padx=10, pady=10, sticky="ew") # Increased padx, pady

        ttk.Label(manage_bed_frame, text="Select Bed:", font=('Arial', 10)).grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.bed_combo = ttk.Combobox(manage_bed_frame, width=20, state="readonly", font=('Arial', 10))
        self.bed_combo.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        
        ttk.Label(manage_bed_frame, text="Select Patient (to occupy):", font=('Arial', 10)).grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.patient_for_bed_combo = ttk.Combobox(manage_bed_frame, width=20, state="readonly", font=('Arial', 10))
        self.patient_for_bed_combo.grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        ttk.Button(manage_bed_frame, text="Occupy Bed", command=self.occupy_bed_gui).grid(row=2, column=0, padx=5, pady=10, sticky="ew") # Increased pady
        ttk.Button(manage_bed_frame, text="Vacate Bed", command=self.vacate_bed_gui).grid(row=2, column=1, padx=5, pady=10, sticky="ew") # Increased pady
        manage_bed_frame.grid_columnconfigure(1, weight=1)

        # Bed List Treeview
        ttk.Label(self.bed_frame, text="Current Bed Status:", font=('Arial', 11, 'bold')).grid(row=2, column=0, padx=5, pady=10, sticky="w") # Increased pady
        self.bed_tree = ttk.Treeview(self.bed_frame, columns=("Bed ID", "Status", "Occupied By"), show="headings")
        self.bed_tree.heading("Bed ID", text="Bed ID")
        self.bed_tree.heading("Status", text="Status")
        self.bed_tree.heading("Occupied By", text="Occupied By Patient")
        
        self.bed_tree.column("Bed ID", width=80, anchor=tk.CENTER)
        self.bed_tree.column("Status", width=100, anchor=tk.CENTER)
        self.bed_tree.column("Occupied By", width=200, anchor=tk.W)

        self.bed_tree.grid(row=3, column=0, columnspan=2, sticky="nsew", padx=10, pady=5) # Increased padx
        bed_scrollbar = ttk.Scrollbar(self.bed_frame, orient="vertical", command=self.bed_tree.yview)
        self.bed_tree.configure(yscrollcommand=bed_scrollbar.set)
        bed_scrollbar.grid(row=3, column=2, sticky="ns")

        self.bed_frame.grid_rowconfigure(3, weight=1)
        self.bed_frame.grid_columnconfigure(0, weight=1)
        self.refresh_bed_combo_boxes()

    def refresh_bed_combo_boxes(self):
        """Populates bed and patient dropdowns for bed management."""
        self._bed_id_map.clear()
        bed_options = []
        for bed in self.hospital.get_all_beds():
            display_str = f"{bed.bed_id} ({bed.status})"
            bed_options.append(display_str)
            self._bed_id_map[display_str] = bed.bed_id
        self.bed_combo['values'] = bed_options

        self._patient_uid_map.clear() # Re-use patient map
        patient_options = []
        for patient in self.hospital.get_all_patients():
            display_str = f"{patient.name} (RegNo: {patient.reg_num})"
            patient_options.append(display_str)
            self._patient_uid_map[display_str] = patient.uid
        self.patient_for_bed_combo['values'] = patient_options

    def add_bed_gui(self):
        """Handles adding a new bed from GUI input."""
        bed_id = self.new_bed_id_entry.get().strip()
        if not bed_id:
            messagebox.showerror("Input Error", "Bed ID cannot be empty.")
            return

        if self.hospital.add_bed(bed_id):
            messagebox.showinfo("Success", f"Bed '{bed_id}' added successfully.")
            self.new_bed_id_entry.delete(0, tk.END)
            self.refresh_bed_treeview()
            self.refresh_bed_combo_boxes()
        # Error messages handled by hospital.add_bed itself

    def occupy_bed_gui(self):
        """Handles occupying a bed from GUI input."""
        selected_bed_str = self.bed_combo.get()
        selected_patient_str = self.patient_for_bed_combo.get()

        bed_id = self._bed_id_map.get(selected_bed_str)
        patient_uid = self._patient_uid_map.get(selected_patient_str)

        if not bed_id:
            messagebox.showerror("Input Error", "Please select a bed.")
            return
        if not patient_uid:
            messagebox.showerror("Input Error", "Please select a patient to occupy the bed.")
            return
        
        if self.hospital.occupy_bed(bed_id, patient_uid):
            messagebox.showinfo("Success", f"Bed '{bed_id}' successfully occupied by patient {self.hospital.patients[patient_uid].name}.")
            self.bed_combo.set('')
            self.patient_for_bed_combo.set('')
            self.refresh_bed_treeview()
            self.refresh_bed_combo_boxes()
        # Error messages handled by hospital.occupy_bed itself

    def vacate_bed_gui(self):
        """Handles vacating a bed from GUI input."""
        selected_bed_str = self.bed_combo.get()
        bed_id = self._bed_id_map.get(selected_bed_str)

        if not bed_id:
            messagebox.showerror("Input Error", "Please select a bed to vacate.")
            return
        
        if self.hospital.vacate_bed(bed_id):
            messagebox.showinfo("Success", f"Bed '{bed_id}' successfully vacated.")
            self.bed_combo.set('')
            self.patient_for_bed_combo.set('')
            self.refresh_bed_treeview()
            self.refresh_bed_combo_boxes()
        # Info/Error messages handled by hospital.vacate_bed itself

    def refresh_bed_treeview(self):
        """Refreshes the list of beds in the Treeview."""
        for i in self.bed_tree.get_children():
            self.bed_tree.delete(i)
        
        for bed in self.hospital.get_all_beds():
            self.bed_tree.insert("", tk.END, values=(
                bed.bed_id, bed.status, bed.occupied_by_patient_name if bed.occupied_by_patient_name else "N/A"))

    def create_attendance_frame(self):
        """Creates the 'Staff Attendance' tab."""
        self.attendance_frame = ttk.Frame(self.notebook, padding="20 20 20 20") # Increased padding
        self.notebook.add(self.attendance_frame, text="Staff Attendance")

        input_frame = ttk.LabelFrame(self.attendance_frame, text="Record Attendance", padding="15 15 15 15") # Increased padding
        input_frame.grid(row=0, column=0, columnspan=2, padx=10, pady=10, sticky="ew") # Increased padx, pady

        ttk.Label(input_frame, text="Select Staff (Doctor):", font=('Arial', 10)).grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.doctor_for_attendance_combo = ttk.Combobox(input_frame, width=30, state="readonly", font=('Arial', 10))
        self.doctor_for_attendance_combo.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        ttk.Label(input_frame, text="Or Enter Nurse Name:", font=('Arial', 10)).grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.nurse_name_entry = ttk.Entry(input_frame, width=30, font=('Arial', 10))
        self.nurse_name_entry.grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        ttk.Button(input_frame, text="Punch In", command=lambda: self.record_attendance_gui("Punch In")).grid(row=2, column=0, padx=5, pady=10, sticky="ew") # Increased pady
        ttk.Button(input_frame, text="Punch Out", command=lambda: self.record_attendance_gui("Punch Out")).grid(row=2, column=1, padx=5, pady=10, sticky="ew") # Increased pady
        input_frame.grid_columnconfigure(1, weight=1)

        # Attendance Records Treeview
        ttk.Label(self.attendance_frame, text="Today's Attendance Records:", font=('Arial', 11, 'bold')).grid(row=1, column=0, columnspan=2, padx=5, pady=10, sticky="w") # Increased pady
        self.attendance_tree = ttk.Treeview(self.attendance_frame, 
                                            columns=("Date", "Name", "Type", "Punch In", "Punch Out"), 
                                            show="headings")
        self.attendance_tree.heading("Date", text="Date")
        self.attendance_tree.heading("Name", text="Staff Name")
        self.attendance_tree.heading("Type", text="Type")
        self.attendance_tree.heading("Punch In", text="Punch In Time")
        self.attendance_tree.heading("Punch Out", text="Punch Out Time")

        self.attendance_tree.column("Date", width=100, anchor=tk.CENTER)
        self.attendance_tree.column("Name", width=150, anchor=tk.W)
        self.attendance_tree.column("Type", width=80, anchor=tk.CENTER)
        self.attendance_tree.column("Punch In", width=150, anchor=tk.CENTER)
        self.attendance_tree.column("Punch Out", width=150, anchor=tk.CENTER)

        self.attendance_tree.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=10, pady=5) # Increased padx
        attendance_scrollbar = ttk.Scrollbar(self.attendance_frame, orient="vertical", command=self.attendance_tree.yview)
        self.attendance_tree.configure(yscrollcommand=attendance_scrollbar.set)
        attendance_scrollbar.grid(row=2, column=2, sticky="ns")

        self.attendance_frame.grid_rowconfigure(2, weight=1)
        self.attendance_frame.grid_columnconfigure(1, weight=1)
        self.refresh_attendance_combo_boxes()

    def refresh_attendance_combo_boxes(self):
        """Populates the doctor dropdown for attendance."""
        doctor_options = []
        for doctor in self.hospital.get_all_doctors():
            display_str = f"{doctor.name} ({doctor.specialization})"
            doctor_options.append(display_str)
        self.doctor_for_attendance_combo['values'] = doctor_options

    def record_attendance_gui(self, action):
        """Handles recording attendance from GUI input."""
        selected_doctor_str = self.doctor_for_attendance_combo.get()
        nurse_name = self.nurse_name_entry.get().strip()

        staff_name = ""
        staff_type = ""

        if selected_doctor_str:
            staff_name = selected_doctor_str.split('(')[0].strip()
            staff_type = "Doctor"
        elif nurse_name:
            staff_name = nurse_name
            staff_type = "Nurse"
        else:
            messagebox.showerror("Input Error", "Please select a doctor or enter a nurse's name.")
            return

        if self.hospital.record_attendance(staff_name, staff_type, action):
            self.doctor_for_attendance_combo.set('')
            self.nurse_name_entry.delete(0, tk.END)
            self.refresh_attendance_treeview()

    def refresh_attendance_treeview(self):
        """Refreshes the list of attendance records in the Treeview."""
        for i in self.attendance_tree.get_children():
            self.attendance_tree.delete(i)
        
        for record in self.hospital.get_attendance_records():
            self.attendance_tree.insert("", tk.END, values=(
                record['date'], record['name'], record['type'], record['in_time'], record['out_time']))

    def create_disease_frame(self): # New method for disease management tab
        """Creates the 'Disease Information' tab."""
        self.disease_frame = ttk.Frame(self.notebook, padding="20 20 20 20") # Increased padding
        self.notebook.add(self.disease_frame, text="Disease Info")

        input_frame = ttk.LabelFrame(self.disease_frame, text="Add New Disease", padding="15 15 15 15") # Increased padding
        input_frame.grid(row=0, column=0, columnspan=2, padx=10, pady=10, sticky="ew") # Increased padx, pady

        ttk.Label(input_frame, text="Disease Name:", font=('Arial', 10)).grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.disease_name_entry = ttk.Entry(input_frame, width=30, font=('Arial', 10))
        self.disease_name_entry.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        ttk.Label(input_frame, text="Symptoms:", font=('Arial', 10)).grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.symptoms_entry = ttk.Entry(input_frame, width=30, font=('Arial', 10))
        self.symptoms_entry.grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        ttk.Label(input_frame, text="Common Treatments (comma separated):", font=('Arial', 10)).grid(row=2, column=0, padx=5, pady=5, sticky="w")
        self.common_treatments_entry = ttk.Entry(input_frame, width=30, font=('Arial', 10))
        self.common_treatments_entry.grid(row=2, column=1, padx=5, pady=5, sticky="ew")

        ttk.Button(input_frame, text="Add Disease", command=self.add_disease_gui).grid(row=3, column=0, columnspan=2, pady=15) # Increased pady

        ttk.Label(self.disease_frame, text="Registered Diseases:", font=('Arial', 11, 'bold')).grid(row=1, column=0, columnspan=2, padx=5, pady=10, sticky="w") # Increased pady
        
        self.disease_tree = ttk.Treeview(self.disease_frame, columns=("Name", "Symptoms", "Common Treatments"), show="headings")
        self.disease_tree.heading("Name", text="Disease Name")
        self.disease_tree.heading("Symptoms", text="Symptoms")
        self.disease_tree.heading("Common Treatments", text="Common Treatments")
        
        self.disease_tree.column("Name", width=120, anchor=tk.W)
        self.disease_tree.column("Symptoms", width=250, anchor=tk.W)
        self.disease_tree.column("Common Treatments", width=250, anchor=tk.W)

        self.disease_tree.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=10, pady=5) # Increased padx
        self.disease_tree.bind("<Double-1>", self.on_disease_tree_double_click) # Bind double-click

        disease_scrollbar = ttk.Scrollbar(self.disease_frame, orient="vertical", command=self.disease_tree.yview)
        self.disease_tree.configure(yscrollcommand=disease_scrollbar.set)
        disease_scrollbar.grid(row=2, column=2, sticky="ns")

        self.disease_frame.grid_rowconfigure(2, weight=1)
        self.disease_frame.grid_columnconfigure(1, weight=1)
        input_frame.grid_columnconfigure(1, weight=1)

    def add_disease_gui(self):
        """Handles adding a disease from GUI input."""
        name = self.disease_name_entry.get().strip()
        symptoms = self.symptoms_entry.get().strip()
        common_treatments_str = self.common_treatments_entry.get().strip()
        common_treatments = [t.strip() for t in common_treatments_str.split(',') if t.strip()]
        
        if not name or not symptoms:
            messagebox.showerror("Input Error", "Disease name and symptoms cannot be empty.")
            return

        if self.hospital.add_disease(name, symptoms, common_treatments):
            messagebox.showinfo("Success", f"Disease '{name}' added successfully.")
            self.disease_name_entry.delete(0, tk.END)
            self.symptoms_entry.delete(0, tk.END)
            self.common_treatments_entry.delete(0, tk.END)
            self.refresh_disease_treeview()
            self.refresh_common_treatment_combobox_values() # Update treatment combobox in Assign Treatment tab

    def refresh_disease_treeview(self):
        """Refreshes the list of diseases in the Treeview."""
        for i in self.disease_tree.get_children():
            self.disease_tree.delete(i)
        
        for disease in self.hospital.get_all_diseases():
            treatments_display = ", ".join(disease.common_treatments)
            self.disease_tree.insert("", tk.END, values=(disease.name, disease.symptoms, treatments_display), iid=disease.name)

    def on_disease_tree_double_click(self, event):
        """Handles double-click on a disease in the Treeview to show details."""
        selected_item = self.disease_tree.selection()
        if selected_item:
            disease_name = self.disease_tree.item(selected_item[0], "iid")
            disease = self.hospital.diseases.get(disease_name) # Assuming disease_name is the key
            if disease:
                self.details_text.delete(1.0, tk.END)
                self.details_text.insert(tk.END, disease.get_display_details())
                self.notebook.select(self.details_frame)


    def create_details_frame(self):
        """Creates a generic frame to display details."""
        self.details_frame = ttk.Frame(self.notebook, padding="20 20 20 20") # Increased padding
        self.notebook.add(self.details_frame, text="Details View")

        self.details_text = scrolledtext.ScrolledText(self.details_frame, wrap=tk.WORD, width=70, height=20, font=("Arial", 10))
        self.details_text.pack(expand=True, fill="both")

    def on_closing(self):
        """Handles saving data when the application window is closed."""
        if messagebox.askokcancel("Exit", "Do you want to save data before exiting?"):
            self.hospital._save_data_to_csv() # Prompt to save data before exiting
        self.master.destroy()

# Main execution block
if __name__ == "__main__":
    root = tk.Tk()
    app = HospitalApp(root)
    root.mainloop()
