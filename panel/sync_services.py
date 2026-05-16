import requests
from .models import Service, Category

API_URL = "https://smmtigers.com/api/v2"
API_KEY = "cfcdff5f1581687197a368c906474eea"

def sync_from_provider():
    payload = {
        'key': API_KEY,
        'action': 'services',
    }
    try:
        response = requests.post(API_URL, data=payload).json()
        
        for item in response:
            # 1. إنشاء أو جلب القسم (Category)
            category_name = item.get('category', 'عام')
            category, created = Category.objects.get_or_create(name=category_name)

            # 2. إضافة أو تحديث الخدمة
            Service.objects.update_or_create(
                provider_id=item['service'], # معرف المورد
                defaults={
                    'category': category,
                    'name': item['name'],
                    'price_per_1k': float(item['rate']) * 1.2, # إضافة ربح 20% تلقائياً
                    'min_amount': int(item['min']),
                    'max_amount': int(item['max']),
                }
            )
        return f"تم سحب {len(response)} خدمة بنجاح!"
    except Exception as e:
        return f"حدث خطأ: {str(e)}"