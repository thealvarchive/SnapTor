import easyocr
import numpy as np
from PIL import Image

# Inisialisasi (taruh di luar fungsi agar tidak loading terus)
reader = easyocr.Reader(['en', 'id'])

def extract_text(image_source):
    try:
        # Jika inputnya hasil screenshot (PIL Image), ubah ke Numpy Array
        if not isinstance(image_source, str):
            image_source = np.array(image_source)
        
        # Jalankan readtext
        results = reader.readtext(image_source)
        
        # Gabungkan teks
        text_list = [res[1] for res in results]
        return " ".join(text_list).strip()
    except Exception as e:
        print(f"DEBUG OCR ERROR: {e}") # Muncul di terminal VS Code
        return ""

# import pytesseract
# import cv2
# import numpy as np
# from PIL import Image

# pytesseract.pytesseract.tesseract_cmd = r'C:\Users\Asus\AppData\Local\Programs\Tesseract-OCR\tesseract.exe'

# def extract_text(image_path):
#     try:
#         # 1. Baca gambar dengan OpenCV
#         img = cv2.imread(image_path)
        
#         # 2. Ubah ke abu-abu
#         gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
#         # 3. Teknik Thresholding (Membuat background jadi putih bersih & teks jadi hitam pekat)
#         # Sangat berguna untuk menghilangkan screentone manga
#         gray = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)[1]
        
#         # 4. Gunakan PSM 11 (Sparse Text) atau 12 (Sparse text with OSD)
#         # Mode ini paling cocok untuk teks yang tersebar di balon kata
#         custom_config = r'--oem 3 --psm 11'
        
#         text = pytesseract.image_to_string(gray, config=custom_config)
#         return text.strip()
#     except Exception as e:
#         return f"Error OCR: {str(e)}"
    
# from PIL import Image, ImageOps, ImageFilter

# # Jika di Windows, arahkan ke path instalasi Tesseract kamu
# pytesseract.pytesseract.tesseract_cmd = r'C:\Users\Asus\AppData\Local\Programs\Tesseract-OCR\tesseract.exe'

# def extract_text(image_path):
#     try:
#         img = Image.open(image_path)
        
#         # --- PROSES PERBAIKAN GAMBAR ---
#         # 1. Ubah ke Grayscale (Abu-abu)
#         img = img.convert('L') 
        
#         # 2. Tingkatkan kontras (mempertegas hitam dan putih)
#         img = ImageOps.autocontrast(img)
        
#         # 3. Opsional: Pertajam gambar
#         img = img.filter(ImageFilter.SHARPEN)
        
#         # --- JALANKAN OCR ---
#         custom_config = r'--oem 3 --psm 6'
#         text = pytesseract.image_to_string(img, config=custom_config)
        
#         return text.strip()
#     except Exception as e:
#         return f"Error OCR: {str(e)}"