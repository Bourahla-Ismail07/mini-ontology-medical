def create_symptoms(onto):
    with onto:

        # physical symptoms
        fever = onto.PhysicalSymptom("Fever")
        fever.hasSymptomName = ["Fever"]
        fever.hasSeverity = ["Moderate"]

        cough = onto.PhysicalSymptom("Cough")
        cough.hasSymptomName = ["Cough"]
        cough.hasSeverity = ["Mild"]

        headache = onto.PhysicalSymptom("Headache")
        headache.hasSymptomName = ["Headache"]
        headache.hasSeverity = ["Moderate"]

        fatigue = onto.PhysicalSymptom("Fatigue")
        fatigue.hasSymptomName = ["Fatigue"]
        fatigue.hasSeverity = ["Mild"]

        nausea = onto.PhysicalSymptom("Nausea")
        nausea.hasSymptomName = ["Nausea"]
        nausea.hasSeverity = ["Moderate"]

        sorethroat = onto.PhysicalSymptom("SoreThroat")
        sorethroat.hasSymptomName = ["Sore throat"]
        sorethroat.hasSeverity = ["Mild"]

        shortnessofbreath = onto.PhysicalSymptom("ShortnessOfBreath")
        shortnessofbreath.hasSymptomName = ["Shortness of breath"]
        shortnessofbreath.hasSeverity = ["Severe"]

        musclepain = onto.PhysicalSymptom("MusclePain")
        musclepain.hasSymptomName = ["Muscle pain"]
        musclepain.hasSeverity = ["Moderate"]

        polyuria = onto.PhysicalSymptom("Polyuria")
        polyuria.hasSymptomName = ["Polyuria"]
        polyuria.hasSeverity = ["Moderate"]

        polydipsia = onto.PhysicalSymptom("Polydipsia")
        polydipsia.hasSymptomName = ["Polydipsia"]
        polydipsia.hasSeverity = ["Moderate"]

        polyphagia = onto.PhysicalSymptom("Polyphagia")
        polyphagia.hasSymptomName = ["Polyphagia"]
        polyphagia.hasSeverity = ["Mild"]

        # psychological symptoms
        anxiety = onto.PsychologicalSymptom("Anxiety")
        anxiety.hasSymptomName = ["Anxiety"]
        anxiety.hasSeverity = ["Moderate"]

        depressedmood = onto.PsychologicalSymptom("DepressedMood")
        depressedmood.hasSymptomName = ["Depressed mood"]
        depressedmood.hasSeverity = ["Moderate"]


def create_diseases(onto):
    with onto:

        # infectious diseases
        influenza = onto.InfectiousDisease("Influenza")
        influenza.hasDiseaseName = ["Influenza"]
        influenza.hasDiseaseDescription = ["Viral respiratory infection"]

        cold = onto.InfectiousDisease("Cold")
        cold.hasDiseaseName = ["Cold"]
        cold.hasDiseaseDescription = ["Viral infection of the upper respiratory tract"]

        tuberculosis = onto.InfectiousDisease("Tuberculosis")
        tuberculosis.hasDiseaseName = ["Tuberculosis"]
        tuberculosis.hasDiseaseDescription = ["Bacterial infectious disease"]

        chickenpox = onto.InfectiousDisease("Chickenpox")
        chickenpox.hasDiseaseName = ["Chickenpox"]
        chickenpox.hasDiseaseDescription = ["Viral infection causing an itchy rash"]

        measles = onto.InfectiousDisease("Measles")
        measles.hasDiseaseName = ["Measles"]
        measles.hasDiseaseDescription = ["Highly contagious viral infection"]

        # non-infectious diseases
        diabetes = onto.NonInfectiousDisease("Diabetes")
        diabetes.hasDiseaseName = ["Diabetes"]
        diabetes.hasDiseaseDescription = ["Disease affecting blood glucose regulation"]

        hypertension = onto.NonInfectiousDisease("Hypertension")
        hypertension.hasDiseaseName = ["Hypertension"]
        hypertension.hasDiseaseDescription = ["Persistently elevated blood pressure"]

        asthma = onto.NonInfectiousDisease("Asthma")
        asthma.hasDiseaseName = ["Asthma"]
        asthma.hasDiseaseDescription = ["Chronic inflammatory airway disease"]

        migraine = onto.NonInfectiousDisease("Migraine")
        migraine.hasDiseaseName = ["Migraine"]
        migraine.hasDiseaseDescription = ["Neurological disorder causing recurrent headaches"]


def link_diseases_to_symptoms(onto):
    with onto:

        # infectious diseases
        onto.Influenza.diseaseHasSymptom = [
            onto.Fever, onto.Cough, onto.Headache,
            onto.Fatigue, onto.MusclePain
        ]
        onto.Cold.diseaseHasSymptom = [
            onto.Cough, onto.SoreThroat, onto.Headache, onto.Fatigue
        ]
        onto.Tuberculosis.diseaseHasSymptom = [
            onto.Cough, onto.Fever, onto.Fatigue
        ]
        onto.Chickenpox.diseaseHasSymptom = [
            onto.Fever, onto.Headache, onto.Fatigue
        ]
        onto.Measles.diseaseHasSymptom = [
            onto.Fever, onto.Cough
        ]

        # non-infectious diseases
        onto.Diabetes.diseaseHasSymptom = [ onto.Polyuria, onto.Polydipsia, onto.Polyphagia,onto.Fatigue]
        onto.Asthma.diseaseHasSymptom = [onto.Cough, onto.ShortnessOfBreath]
        onto.Migraine.diseaseHasSymptom = [onto.Headache, onto.Nausea]


def create_patients(onto):
    with onto:

        # adult patients (class given directly)
        patient1 = onto.AdultPatient("Patient_001")
        patient1.hasId = ["P001"]
        patient1.hasName = ["Ahmed"]
        patient1.hasAge = 25
        patient1.hasGender = ["Male"]
        patient1.hasDisease = [onto.Influenza]
        patient1.hasSymptom = [onto.Fever, onto.Cough, onto.Headache]

        patient2 = onto.AdultPatient("Patient_002")
        patient2.hasId = ["P002"]
        patient2.hasName = ["Sarah"]
        patient2.hasAge = 32
        patient2.hasGender = ["Female"]
        patient2.hasDisease = [onto.Migraine]
        patient2.hasSymptom = [onto.Headache, onto.Nausea]

        # child patient (class given directly)
        patient3 = onto.ChildPatient("Patient_003")
        patient3.hasId = ["P003"]
        patient3.hasName = ["Yacine"]
        patient3.hasAge = 12
        patient3.hasGender = ["Male"]
        patient3.hasDisease = [onto.Cold]
        patient3.hasSymptom = [onto.Cough, onto.SoreThroat]

        # plain patients: the reasoner will classify them from their age
        patient4 = onto.Patient("Patient_004")
        patient4.hasId = ["P004"]
        patient4.hasName = ["Meriem"]
        patient4.hasAge = 40
        patient4.hasGender = ["Female"]
        patient4.hasSymptom = [onto.Fever, onto.Cough]   # symptoms but no known disease

        patient5 = onto.Patient("Patient_005")
        patient5.hasId = ["P005"]
        patient5.hasName = ["Lina"]
        patient5.hasAge = 7
        patient5.hasGender = ["Female"]                  # healthy: no disease, no symptom