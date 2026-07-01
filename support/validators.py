#validators.py
import os
import uuid
import magic
from django.core.exceptions import ValidationError
from PIL import Image
from django.utils.timezone import now
# حداکثر حجم‌ها (بایت)
MAX_IMAGE_SIZE = 5 * 1024 * 1024      # 5MB
MAX_VIDEO_SIZE = 10 * 1024 * 1024     # 10MB
MAX_FILE_SIZE = 10 * 1024 * 1024      # برای PDF

# نگاشت پسوند به MIME مجاز
ALLOWED_TYPES = {
    '.jpg':  ['image/jpeg'],
    '.jpeg': ['image/jpeg'],
    '.png':  ['image/png'],
    '.gif':  ['image/gif'],
    '.pdf':  ['application/pdf'],
    '.mp4':  ['video/mp4'],
    '.m4v':  ['video/mp4', 'video/quicktime'],
}


def validate_chat_file(file):
    # -----------------------
    # 1. بررسی پسوند
    # -----------------------
    ext = os.path.splitext(file.name)[1].lower()

    if ext not in ALLOWED_TYPES:
        raise ValidationError("این نوع فایل مجاز نیست.")

    # -----------------------
    # 2. بررسی حجم بر اساس نوع
    # -----------------------
    size = file.size

    if ext in ['.jpg', '.jpeg', '.png', '.gif']:
        if size > MAX_IMAGE_SIZE:
            raise ValidationError("حجم تصویر نباید بیشتر از ۵ مگابایت باشد.")

    elif ext in ['.mp4', '.m4v']:
        if size > MAX_VIDEO_SIZE:
            raise ValidationError("حجم ویدیو نباید بیشتر از ۱۰ مگابایت باشد.")

    else:  # pdf
        if size > MAX_FILE_SIZE:
            raise ValidationError("حجم فایل نباید بیشتر از ۱۰ مگابایت باشد.")

    # -----------------------
    # 3. تشخیص MIME واقعی
    # -----------------------
    try:
        file_head = file.read(2048)
        file.seek(0)
        mime = magic.from_buffer(file_head, mime=True)
    except Exception:
        raise ValidationError("خطا در بررسی نوع فایل.")

    if mime not in ALLOWED_TYPES[ext]:
        raise ValidationError("نوع واقعی فایل با پسوند آن مطابقت ندارد.")

    # -----------------------
    # 4. اعتبار تصویر (ضد فایل خراب/مخرب)
    # -----------------------
    if ext in ['.jpg', '.jpeg', '.png', '.gif']:
        try:
            img = Image.open(file)
            img.verify()
            file.seek(0)
        except Exception:
            raise ValidationError("فایل تصویر معتبر نیست.")

    return file


# -----------------------
# 5. تغییر نام امن فایل
# -----------------------
def chat_upload_path(instance, filename):
    date_str = now().strftime("%Y/%m/%d")
    ext = os.path.splitext(filename)[1].lower()
    # فایل‌ها در مسیر: chat_files/2026/02/28/uuid.jpg ذخیره می‌شوند
    return f"support/chat_files/{date_str}/{uuid.uuid4().hex}{ext}"