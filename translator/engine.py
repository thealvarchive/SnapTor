from googletrans import Translator

def translate_text(text, dest_lang='id'):
    try:
        if not text: return ""
        translator = Translator()
        result = translator.translate(text, dest=dest_lang)
        return result.text
    except Exception as e:
        return f"Error Translate: {str(e)}"