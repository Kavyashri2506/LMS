import os
import qrcode
from barcode import Code128
from barcode.writer import ImageWriter

def generate_qr(text, filename, upload_dir):
    """
    Generates a QR code image for the given text and saves it.
    Returns the relative path from the upload root.
    """
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(text)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    
    qr_dir = os.path.join(upload_dir, 'qrcodes')
    if not os.path.exists(qr_dir):
        os.makedirs(qr_dir, exist_ok=True)
        
    full_path = os.path.join(qr_dir, filename)
    img.save(full_path)
    return f"qrcodes/{filename}"

def generate_barcode(text, filename, upload_dir):
    """
    Generates a Code128 barcode image for the given text and saves it.
    Returns the relative path from the upload root.
    """
    barcode_dir = os.path.join(upload_dir, 'barcodes')
    if not os.path.exists(barcode_dir):
        os.makedirs(barcode_dir, exist_ok=True)
        
    full_path = os.path.join(barcode_dir, filename)
    # python-barcode ImageWriter appends '.png' automatically if not present in filepath.
    # We will strip .png from filename when saving, so it doesn't double append.
    base_path_without_ext = os.path.splitext(full_path)[0]
    
    my_barcode = Code128(text, writer=ImageWriter())
    saved_path = my_barcode.save(base_path_without_ext)
    
    return f"barcodes/{os.path.basename(saved_path)}"
