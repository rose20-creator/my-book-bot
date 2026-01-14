import streamlit as st
import wikipedia
from youtube_transcript_api import YouTubeTranscriptApi
from googletrans import Translator
from fpdf import FPDF
import arabic_reshaper
from bidi.algorithm import get_display

# إعدادات التطبيق
st.set_page_config(page_title="روبوت الكتيبات الرقمية", layout="wide")

def fix_arabic(text):
    if not text: return ""
    reshaped_text = arabic_reshaper.reshape(text)
    return get_display(reshaped_text)

class PDF(FPDF):
    def footer(self):
        self.set_y(-15)
        if 'Cairo' in self.fonts:
            self.set_font('Cairo', '', 8)
        else:
            self.set_font('Arial', '', 8)
        self.cell(0, 10, fix_arabic('جميع الحقوق محفوظة - تم الإنتاج بواسطة روبوت المحتوى'), 0, 0, 'C')

def create_pdf(title, content):
    pdf = PDF()
    # محاولة إضافة الخط إذا كان موجوداً
    try:
        pdf.add_font('Cairo', '', 'Cairo-Regular.ttf')
        pdf.set_font('Cairo', '', 12)
    except:
        pdf.set_font('Arial', '', 12)
    
    pdf.add_page()
    # صفحة الغلاف
    pdf.set_font_size(30)
    pdf.ln(80)
    pdf.cell(0, 20, fix_arabic(title), 0, 1, 'C')
    
    # صفحة المحتوى
    pdf.add_page()
    pdf.set_font_size(14)
    pdf.multi_cell(0, 10, fix_arabic(content), align='R')
    return pdf.output(dest='S').encode('latin-1')

st.title("🤖 صانع الكتيبات الرقمية الاحترافي")

source = st.selectbox("اختر مصدر المحتوى", ["Wikipedia", "YouTube"])
query = st.text_input("أدخل الكلمة المفتاحية أو رابط الفيديو")

if st.button("صناعة الكتيب"):
    with st.spinner("جاري استخراج المحتوى..."):
        text_content = ""
        if source == "Wikipedia":
            wikipedia.set_lang("ar")
            text_content = wikipedia.summary(query, sentences=10)
        else:
            video_id = query.split("v=")[-1]
            try:
                transcript = YouTubeTranscriptApi.get_transcript(video_id, languages=['ar', 'en'])
                text_content = " ".join([t['text'] for t in transcript])
            except:
                st.error("تعذر جلب نص الفيديو")

        if text_content:
            st.subheader("معاينة")
            st.write(text_content)
            pdf_file = create_pdf(query, text_content)
            st.download_button("تحميل الكتيب PDF", pdf_file, "booklet.pdf", "application/pdf")
