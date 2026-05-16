import requests
from .models import Service, Category

# بيانات المورد
API_URL = "https://smmtigers.com/api/v2"
API_KEY = "cfcdff5f1581687197a368c906474eea"
PROFIT_MARGIN = 1.25  # إضافة 25% ربح

def fetch_and_sync(service_id=None, sync_all=False, filter_name=None):
    payload = {'key': API_KEY, 'action': 'services'}
    try:
        response = requests.post(API_URL, data=payload).json()
        count = 0

        for item in response:
            category_name = item.get('category', 'General')
            service_name = item.get('name', '')

            # منطق الفلترة:
            # 1. إذا طلبنا سحب الكل
            # 2. أو إذا طابق رقم الخدمة المكتوب
            # 3. أو إذا كان الفلتر (كلمة مثل TikTok) موجودة في القسم أو اسم الخدمة
            should_sync = (
                sync_all or 
                (service_id and str(item['service']) == str(service_id)) or
                (filter_name and (filter_name.lower() in category_name.lower() or filter_name.lower() in service_name.lower()))
            )

            if should_sync:
                category, _ = Category.objects.get_or_create(name=category_name)
                new_price = float(item['rate']) * PROFIT_MARGIN

                Service.objects.update_or_create(
                    provider_id=item['service'],
                    defaults={
                        'category': category,
                        'name': service_name,
                        'price_per_1k': new_price,
                        'min_amount': item['min'],
                        'max_amount': item['max'],
                    }
                )
                count += 1
                print(f"✅ تم سحب: {service_name[:50]}... | السعر: ${new_price:.4f}")

        return f"✨ تمت العملية! إجمالي الخدمات المتأثرة: {count}"

    except Exception as e:
        return f"❌ خطأ: {str(e)}"