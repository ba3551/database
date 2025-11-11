from flask import Flask, request, jsonify
import json
from datetime import datetime
import os

# اسم ملف قاعدة البيانات
DATA_FILE = 'data.json'

app = Flask(__name__)

# --- وظائف مساعدة ---

def load_data():
    """تحميل البيانات من ملف JSON. إذا لم يكن الملف موجوداً، يُرجع قائمة فارغة."""
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except json.JSONDecodeError:
        # في حال كان الملف فارغاً أو تالفاً
        return []

def save_data(data):
    """حفظ البيانات إلى ملف JSON."""
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

# --- مسارات API ---

@app.route('/api/data', methods=['POST'])
def add_data():
    """
    مسار POST: يستقبل image_url و description ويخزنهما مع التاريخ.
    مثال على جسم الطلب (JSON):
    {
        "image_url": "https://example.com/image.jpg",
        "description": "صورة تجريبية"
    }
    """
    # 1. التحقق من نوع المحتوى
    if request.json is None:
        return jsonify({"error": "يجب أن يكون محتوى الطلب بصيغة JSON."}), 400

    required_fields = ['image_url', 'description']
    # 2. التحقق من وجود الحقول المطلوبة
    if not all(field in request.json for field in required_fields):
        return jsonify({"error": "الحقول المطلوبة هي: image_url و description"}), 400

    # 3. استخراج البيانات وإضافة التاريخ
    new_entry = {
        "image_url": request.json['image_url'],
        "description": request.json['description'],
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S") # تنسيق التاريخ والوقت
    }

    # 4. تحميل، إضافة، وحفظ البيانات
    data = load_data()
    data.append(new_entry)
    save_data(data)

    return jsonify({
        "message": "تمت إضافة البيانات بنجاح.",
        "data": new_entry
    }), 201


@app.route('/api/data/view', methods=['GET'])
def view_data():
    """
    مسار GET: يعرض جميع البيانات المخزنة في ملف JSON.
    """
    data = load_data()
    return jsonify(data), 200

# --- تشغيل التطبيق ---

if __name__ == '__main__':
    # تأكد من إنشاء ملف البيانات عند التشغيل الأول إذا لم يكن موجوداً
    if not os.path.exists(DATA_FILE):
        save_data([])
    app.run(host='0.0.0.0', port=5000, debug=False)

    