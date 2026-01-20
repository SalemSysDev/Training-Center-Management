import bcrypt
import re

def validate_password(pw):
    """
    التحقق من قوة كلمة المرور.
    الشروط:
    - 8 أحرف على الأقل
    - حرف كبير واحد على الأقل
    - حرف صغير واحد على الأقل
    - رقم واحد على الأقل
    - رمز خاص واحد على الأقل
    """
    if len(pw) < 8:
        return "يجب أن تكون كلمة المرور 8 أحرف على الأقل"
    if not re.search("[A-Z]", pw):
        return "يجب أن تحتوي على حرف كبير واحد على الأقل"
    if not re.search("[a-z]", pw):
        return "يجب أن تحتوي على حرف صغير واحد على الأقل"
    if not re.search("[0-9]", pw):
        return "يجب أن تحتوي على رقم واحد على الأقل"
    if not re.search("[@#$%^&+=!]", pw):
        return "يجب أن تحتوي على رمز خاص واحد على الأقل (@#$%^&+=!)"
    return "Valid"

def validate_email(email):
    """
    التحقق من صحة البريد الإلكتروني.
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if re.match(pattern, email):
        return True
    return False

def validate_libyan_phone(phone):
    """
    التحقق من صحة رقم الهاتف .
    الشروط:
    - يتكون من 10 أرقام.
    - يبدأ بـ 091 أو 092 أو 093 أو 094.
    """
    pattern = r'^(091|092|093|094)\d{7}$'
    if re.match(pattern, phone):
        return True
    return False

def hash_password(password):
    """
    تشفير كلمة المرور باستخدام bcrypt.
    """
    # bcrypt يتطلب bytes، لذا نقوم بتحويل النص
    pwd_bytes = password.encode('utf-8')
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(pwd_bytes, salt)
    return hashed.decode('utf-8') # نرجع النص ليتم تخزينه في قاعدة البيانات

def check_password(password, hashed_password):
    """
    التحقق من صحة كلمة المرور.
    """
    pwd_bytes = password.encode('utf-8')
    hashed_bytes = hashed_password.encode('utf-8')
    return bcrypt.checkpw(pwd_bytes, hashed_bytes)
