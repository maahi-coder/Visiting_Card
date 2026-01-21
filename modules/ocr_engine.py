import easyocr

reader = easyocr.Reader(['en'], gpu=False)

def extract_text(image):
    # detail=1 gives (box, text, confidence)
    results = reader.readtext(image, detail=1)
    return results
