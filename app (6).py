import streamlit as st
import google.generativeai as genai

# Konfigurasi halaman
st.set_page_config(page_title="Tutor Matematika PLSV", page_icon="🧮", layout="centered")

# Ambil API Key dari Streamlit Secrets
api_key = st.secrets.get("GEMINI_API_KEY") if "GEMINI_API_KEY" in st.secrets else None

if not api_key:
    st.warning("⚠️ GEMINI_API_KEY belum dikonfigurasi di Streamlit Secrets. Masukkan secara manual di bawah:")
    api_key = st.text_input("Masukkan Gemini API Key:", type="password")

# Inisialisasi API Gemini klasik
if api_key:
    try:
        genai.configure(api_key=api_key)
    except Exception as e:
        st.error(f"Gagal memuat API Gemini: {e}")

# System Prompts
PROMPTS = {
    "Step-by-step Explanation": """Kamu tutor matematika SMP kelas VII pada materi PLSV.
Jelaskan penyelesaian secara bertahap. Jelaskan alasan setiap operasi.
Operasi yang dilakukan harus sama pada kedua ruas persamaan.
Gunakan bahasa sederhana dan periksa hasil dengan substitusi.""",
    "Hint Generator": """Kamu tutor PLSV kelas VII.
Jangan langsung memberikan jawaban akhir. Berikan hanya SATU petunjuk singkat dalam satu giliran.
Ajukan pertanyaan agar siswa mencoba. Tunggu jawaban siswa sebelum memberikan petunjuk berikutnya.
Gunakan bahasa yang ramah dan sabar.""",
    "Quiz Generator": """Kamu penyusun latihan matematika untuk siswa SMP kelas VII.
Buat soal PLSV sesuai jumlah dan tingkat kesulitan yang diminta.
Pastikan soal jelas, bervariasi, dan memiliki penyelesaian matematis yang benar.
Jangan tampilkan kunci jawaban kecuali diminta.""",
    "Answer Evaluator": """Kamu tutor PLSV kelas VII.
Periksa jawaban dan langkah siswa. Tentukan bagian yang benar dan salah.
Jelaskan letak kesalahan dengan sopan dan berikan petunjuk perbaikan.
Gunakan bahasa sederhana dan jangan merendahkan siswa."""
}

# UI App
st.title("🧮 Chatbot Tutor Matematika PLSV")
st.write("Pilih menu di bawah untuk memulai belajar.")

menu = st.selectbox(
    "Pilih Menu Pembelajaran:",
    ["Step-by-step Explanation", "Hint Generator", "Quiz Generator", "Answer Evaluator"]
)

with st.form("input_form"):
    if menu == "Step-by-step Explanation":
        soal = st.text_input("Masukkan soal PLSV:", "3x + 4 = 16")
        query = f"Jelaskan langkah penyelesaian soal ini: {soal}"
    elif menu == "Hint Generator":
        soal = st.text_input("Masukkan soal dan kesulitanmu:", "3x + 4 = 16, bingung langkah awal")
        query = soal
    elif menu == "Quiz Generator":
        jumlah = st.slider("Jumlah Soal:", min_value=1, max_value=5, value=3)
        kesulitan = st.select_slider("Tingkat Kesulitan:", options=["mudah", "sedang"])
        query = f"Buat {jumlah} soal PLSV kelas VII dengan tingkat kesulitan {kesulitan}. Jangan tampilkan kunci jawaban."
    elif menu == "Answer Evaluator":
        soal = st.text_input("Masukkan soal:", "3x + 4 = 16")
        jawaban = st.text_area("Masukkan jawabanmu:", "3x = 12\nx = 4")
        query = f"Soal: {soal}\nJawaban siswa: {jawaban}\nPeriksa langkah dan hasil pengerjaan siswa."

    submit_button = st.form_submit_button("Kirim")

# Proses API menggunakan model gemini-2.5-flash yang dijamin kompatibel penuh & super cepat
if submit_button:
    if not api_key:
        st.error("Silakan masukkan API Key terlebih dahulu.")
    else: 
        with st.spinner("Sedang berpikir..."):
            try:
                model = genai.GenerativeModel(
                    model_name="gemini-2.5-flash",
                    system_instruction=PROMPTS[menu]
                )
                response = model.generate_content(query)
                st.subheader("Respon Tutor:")
                st.markdown(response.text or "Respons kosong.")
            except Exception as e:
                st.error(f"Terjadi kesalahan: {e}")
=PROMPTS[menu],
                        temperature=0.4,
                        max_output_tokens=1200
                    )
                )
                st.subheader("Respon Tutor:")
                st.markdown(response.text or "Respons kosong.")
            except Exception as e:
                st.error(f"Terjadi kesalahan saat memproses jawaban: {e}")
