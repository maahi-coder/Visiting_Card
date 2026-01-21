import cv2

def preprocess_image(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # LIGHT blur only
    gray = cv2.GaussianBlur(gray, (3, 3), 0)

    return gray
