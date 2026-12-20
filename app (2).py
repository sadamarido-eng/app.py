import streamlit as st
from google import genai
from google.genai import types

# Konfigurasi halaman
st.set_page_config(page_title="Tutor Matematika PLSV", page_icon="🧮", layout="centered")

# Ambil API Key dari secrets Streamlit
api_key = st.secrets.get("GEMINI_API_KEY") if "GEMINI_API_KEY" in st.secrets else None

if not api_key:
    st.warning("⚠️ GEMINI_API_KEY belum dikonfigurasi di Streamlit Secrets. Silakan masukkan secara manual di bawah untuk mencoba:")
    api_key = st.text_input("Masukkan Gemini API Key:", type="password")

# Inisialisasi Client Gemini
client = None
if api_key:
    try:
        client = genai.Client(api_key=api_key)
    except Exception as e:
        st.error(f"Gagal memuat client Gemini: {e}")

# System Prompts
PROMPTS = {
    "Step-by-step Explanation": """
Kamu tutor matematika SMP kelas VII pada materi PLSV.
Jelaskan penyelesaian secara bertahap. Jelaskan alasan setiap operasi.
Operasi yang dilakukan harus sama pada kedua ruas persamaan.
Gunakan bahasa sederhana dan periksa hasil dengan substitusi.
""",
    "Hint Generator": """
Kamu tutor PLSV kelas VII.
Jangan langsung memberikan jawaban akhir. Berikan hanya SATU petunjuk singkat dalam satu giliran.
Ajukan pertanyaan agar siswa mencoba. Tunggu jawaban siswa sebelum memberikan petunjuk berikutnya.
Gunakan bahasa yang ramah dan sabar.
""",
    "Quiz Generator": """
Kamu penyusun latihan matematika untuk siswa SMP kelas VII.
Buat soal PLSV sesuai jumlah dan tingkat kesulitan yang diminta.
Pastikan soal jelas, bervariasi, dan memiliki penyelesaian matematis yang benar.
Jangan tampilkan kunci jawaban kecuali diminta.
""",
    "Answer Evaluator": """
Kamu tutor PLSV kelas VII.
Periksa jawaban dan langkah siswa. Tentukan bagian yang benar dan salah.
Jelaskan letak kesalahan dengan sopan dan berikan petunjuk perbaikan.
Gunakan bahasa sederhana dan jangan merendahkan siswa.
"""
}

# UI App
st.title("🧮 Chatbot Tutor Matematika PLSV")
st.write("Selamat datang! Pilih fitur tutor di bawah ini untuk memulai belajar Persamaan Linear Satu Variabel.")

# Pilihan Fitur
menu = st.selectbox(
    "Pilih Menu Pembelajaran:",
    ["Step-by-step Explanation", "Hint Generator", "Quiz Generator", "Answer Evaluator"]
)

# Form Input dinamis
with st.form("input_form"):
    if menu == "Step-by-step Explanation":
        soal = st.text_input("Masukkan soal PLSV (Contoh: 3x + 4 = 16):", "3x + 4 = 16")
        query = f"Jelaskan langkah penyelesaian soal ini: {soal}"
    elif menu == "Hint Generator":
        soal = st.text_input("Masukkan soal dan bagian yang membuatmu bingung:", "3x + 4 = 16, bingung langkah awal")
        query = soal
    elif menu == "Quiz Generator":
        jumlah = st.slider("Jumlah Soal:", min_value=1, max_value=5, value=3)
        kesulitan = st.select_slider("Tingkat Kesulitan:", options=["mudah", "sedang"])
        query = f"Buat {jumlah} soal PLSV kelas VII dengan tingkat kesulitan {kesulitan}. Jangan tampilkan kunci jawaban."
    elif menu == "Answer Evaluator":
        soal = st.text_input("Masukkan soal:", "3x + 4 = 16")
        jawaban = st.text_area("Masukkan jawaban dan langkah pengerjaanmu:", "3x = 16 - 4 \n3x = 12 \nx = 4")
        query = f"Soal: {soal}\nJawaban siswa: {jawaban}\nPeriksa langkah dan hasil pengerjaan siswa."

    submit_button = st.form_submit_button("Kirim ke Tutor")

# Proses API dengan Sistem Auto-Fallback Multi-Model
if submit_button:
    if not client:
        st.error("Silakan masukkan API Key terlebih dahulu.")
    else:
        with st.spinner("Sedang berpikir..."):
            # Daftar model prioritas dari yang terbaru dan paling stabil
            model_candidates = [
                "gemini-3.8-flash",
                "gemini-3.5-flash",
                "gemini-3.7-flash",
                "gemini-2.5-flash",
                "gemini-2.5-pro"
            ]
            
            response_text = None
            last_error = ""
            
            for model_name in model_candidates:
                try:
                    response = client.models.generate_content(
                        model=model_name,
                        contents=query,
                        config=types.GenerateContentConfig(
                            system_instruction=PROMPTS[menu],
                            temperature=0.4,
                            max_output_tokens=1200
                        )
                    )
                    response_text = response.text
                    if response_text:
                        break
                except Exception as e:
                    last_error = f"[{model_name}]: {str(e)}"
                    continue # Coba model cadangan berikutnya jika terjadi 503/404
            
            if response_text:
                st.subheader("Respon Tutor:")
                st.markdown(response_text)
            else:
                st.error(f"Semua server model sedang sibuk saat ini. Silakan coba klik tombol kirim lagi dalam beberapa detik. Detail error terakhir: {last_error}")
