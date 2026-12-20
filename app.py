import joblib
import pandas as pd
import streamlit as st

import labels

st.set_page_config(page_title="Jaya Jaya Institut - Dropout Prediction", page_icon="🎓", layout="wide")


@st.cache_resource
def load_model():
    return joblib.load("model/rf_dropout_model.joblib")


bundle = load_model()
model, features = bundle["model"], bundle["features"]


st.title("🎓 Student Dropout Prediction")
st.write(
    "Prototype untuk staf akademik Jaya Jaya Institut. Isi data mahasiswa, lalu tekan **Prediksi** "
    "untuk melihat risiko dropout dan menentukan apakah mahasiswa perlu bimbingan khusus."
)

with st.form("student"):
    st.subheader("Data diri dan pendaftaran")
    c1, c2, c3 = st.columns(3)
    gender = c1.radio("Gender", [0, 1], format_func=labels.GENDER.get, horizontal=True)
    age = c2.number_input("Usia saat mendaftar", 17, 70, 20)
    displaced = c3.radio("Displaced (pindah domisili)", [0, 1], format_func=labels.YES_NO.get, horizontal=True)
    c1, c2, c3 = st.columns(3)
    course = c1.selectbox("Jurusan", list(labels.COURSE), format_func=labels.COURSE.get)
    app_mode = c2.selectbox("Jalur pendaftaran", list(labels.APPLICATION_MODE), format_func=labels.APPLICATION_MODE.get)
    admission = c3.number_input("Nilai masuk (admission grade, 0-200)", 0.0, 200.0, 127.0, step=0.5)

    st.subheader("Finansial")
    c1, c2, c3 = st.columns(3)
    tuition = c1.radio("Uang kuliah up to date?", [1, 0], format_func=labels.YES_NO.get, horizontal=True)
    debtor = c2.radio("Memiliki tunggakan (debtor)?", [0, 1], format_func=labels.YES_NO.get, horizontal=True)
    scholarship = c3.radio("Penerima beasiswa?", [0, 1], format_func=labels.YES_NO.get, horizontal=True)

    st.subheader("Akademik")
    sem = {}
    for col, (name, prefix) in zip(st.columns(2), [("Semester 1", "1st"), ("Semester 2", "2nd")]):
        col.markdown(f"**{name}**")
        enrolled = col.number_input("MK diambil (enrolled)", 0, 30, 6, key=f"{prefix}_enr")
        evaluations = col.number_input("Jumlah evaluasi/ujian", 0, 50, 8, key=f"{prefix}_eval")
        approved = col.number_input("MK lulus (approved)", 0, 30, 5, key=f"{prefix}_app")
        grade = col.number_input("Nilai rata-rata (0-20)", 0.0, 20.0, 12.0, step=0.1, key=f"{prefix}_grade")
        sem[prefix] = (enrolled, evaluations, approved, grade)

    submitted = st.form_submit_button("Prediksi", type="primary", width="stretch")

if submitted:
    errors = [f"{n}: MK lulus tidak boleh melebihi MK diambil." for n, (e, _, a, _) in
              zip(["Semester 1", "Semester 2"], sem.values()) if a > e]
    if errors:
        for e in errors:
            st.error(e)
        st.stop()

    row = {
        "Tuition_fees_up_to_date": tuition, "Debtor": debtor, "Scholarship_holder": scholarship,
        "Age_at_enrollment": age, "Gender": gender, "Course": course,
        "Application_mode": app_mode, "Admission_grade": admission, "Displaced": displaced,
    }
    for prefix, (e, ev, a, g) in sem.items():
        row |= {
            f"Curricular_units_{prefix}_sem_enrolled": e, f"Curricular_units_{prefix}_sem_evaluations": ev,
            f"Curricular_units_{prefix}_sem_approved": a, f"Curricular_units_{prefix}_sem_grade": g,
        }
    proba = model.predict_proba(pd.DataFrame([row])[features])[0, 1]

    st.divider()
    c1, c2 = st.columns([1, 2])
    c1.metric("Probabilitas dropout", f"{proba:.0%}")
    c1.progress(float(proba))
    if proba >= 0.7:
        c2.error("**Risiko tinggi.** Segera jadwalkan konseling akademik dan cek kondisi finansial mahasiswa.")
    elif proba >= 0.4:
        c2.warning("**Risiko sedang.** Pantau nilai dan kehadiran, tawarkan mentoring atau tutor sebaya.")
    else:
        c2.success("**Risiko rendah.** Mahasiswa diprediksi dapat menyelesaikan studi.")

    signals = []
    if tuition == 0:
        signals.append("Uang kuliah belum up to date (dropout rate historis 87%).")
    if debtor == 1:
        signals.append("Memiliki tunggakan (dropout rate historis 62%).")
    if sem["2nd"][2] == 0 or sem["1st"][2] == 0:
        signals.append("Tidak ada MK yang lulus dalam satu semester (dropout rate historis 84%).")
    if age > 25:
        signals.append("Usia saat mendaftar di atas 25 tahun (dropout rate historis di atas 50%).")
    if signals:
        c2.markdown("**Faktor risiko yang terdeteksi:**\n" + "\n".join(f"- {s}" for s in signals))
