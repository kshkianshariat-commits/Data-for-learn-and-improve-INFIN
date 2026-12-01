# داده‌ها برای آموزش INFIN

این پوشه مرکز گردآوری لینک‌ها، ممیزی و آماده‌سازی منابع داده برای پروژه INFIN است.

## مهم‌ترین بخش: فهرست عمومی Hugging Face
- **پوشهٔ لینک‌های تمام مخازن عمومی Dataset:** https://github.com/kshkianshariat-commits/KianAI-mobile/tree/main/%D8%AF%D8%A7%D8%AF%D9%87%E2%80%8C%D9%87%D8%A7-%D8%A8%D8%B1%D8%A7%DB%8C-%D8%A2%D9%85%D9%88%D8%B2%D8%B4-INFIN/%D9%81%D9%87%D8%B1%D8%B3%D8%AA-%D8%AA%D9%85%D8%A7%D9%85-%D8%AF%DB%8C%D8%AA%D8%A7%D8%B3%D8%AA%E2%80%8C%D9%87%D8%A7%DB%8C-HF
- **راهنمای z.ai برای استفاده از همهٔ لینک‌ها:** https://github.com/kshkianshariat-commits/KianAI-mobile/blob/main/%D8%AF%D8%A7%D8%AF%D9%87%E2%80%8C%D9%87%D8%A7-%D8%A8%D8%B1%D8%A7%DB%8C-%D8%A2%D9%85%D9%88%D8%B2%D8%B4-INFIN/%D8%B1%D8%A7%D9%87%D9%86%D9%85%D8%A7%DB%8C-%D8%A7%D8%B3%D8%AA%D9%81%D8%A7%D8%AF%D9%87-%D8%A7%D8%B2-%D8%AA%D9%85%D8%A7%D9%85-%D9%84%DB%8C%D9%86%DA%A9%E2%80%8C%D9%87%D8%A7%DB%8C-HF-%D8%AF%D8%B1-zai.md
- **سازندهٔ پیمایش کامل Hub:** https://github.com/kshkianshariat-commits/KianAI-mobile/blob/main/%D8%AF%D8%A7%D8%AF%D9%87%E2%80%8C%D9%87%D8%A7-%D8%A8%D8%B1%D8%A7%DB%8C-%D8%A2%D9%85%D9%88%D8%B2%D8%B4-INFIN/%D8%B3%D8%A7%D8%AE%D8%AA-%D9%81%D9%87%D8%B1%D8%B3%D8%AA-%D8%AA%D9%85%D8%A7%D9%85-%D8%AF%DB%8C%D8%AA%D8%A7%D8%B3%D8%AA%E2%80%8C%D9%87%D8%A7%DB%8C-%D8%B9%D9%85%D9%88%D9%85%DB%8C-HF.py
- **صفحهٔ اجرای خودکار:** https://github.com/kshkianshariat-commits/KianAI-mobile/actions/workflows/build-infin-dataset-catalog.yml

## منابع قبلی
- **فهرست اولیهٔ ۶۶ منبع:** https://github.com/kshkianshariat-commits/KianAI-mobile/blob/main/%D8%AF%D8%A7%D8%AF%D9%87%E2%80%8C%D9%87%D8%A7-%D8%A8%D8%B1%D8%A7%DB%8C-%D8%A2%D9%85%D9%88%D8%B2%D8%B4-INFIN/%D9%81%D9%87%D8%B1%D8%B3%D8%AA-%D8%A7%D9%88%D9%84%DB%8C%D9%87.json
- **کاتالوگ غربال‌شدهٔ قبلی (حداکثر ۱۰۰۰، خروجی واقعی قبلی ۶۶۴):** https://github.com/kshkianshariat-commits/KianAI-mobile/blob/main/%D8%AF%D8%A7%D8%AF%D9%87%E2%80%8C%D9%87%D8%A7-%D8%A8%D8%B1%D8%A7%DB%8C-%D8%A2%D9%85%D9%88%D8%B2%D8%B4-INFIN/dataset_catalog_1000.json

## تعریف و محدودیت
کاتالوگ جدید همهٔ مخازن عمومی Dataset را که API رسمی Hugging Face هنگام پیمایش برمی‌گرداند فهرست می‌کند؛ برای این مرحله هیچ فیلتر موضوعی یا حجمی اعمال نمی‌شود. این فهرست شامل مخازن خصوصی، حذف‌شده یا دیگر فهرست‌نشده نیست و ممکن است شامل مخازن gated باشد.

**وجود لینک به معنی مناسب‌بودن دیتاست برای آموزش نیست.** باید محتوا، مجوز، منشأ، حریم خصوصی، کیفیت، تکراری‌ها و آلودگی ارزیابی بررسی شوند. مجموعه‌های benchmark/test نباید وارد دادهٔ آموزش شوند.

## وضعیت تولید
فایل‌های نهایی در پوشهٔ بالا پس از اجرای workflow ساخته می‌شوند. فقط وقتی `manifest.json` مقدار `enumeration_complete: true` دارد و شمارش `unique_dataset_repository_links` بررسی شده، می‌توان گفت کل پیمایش عمومی کامل شده است. هیچ payload دیتاستی به GitHub آپلود نمی‌شود؛ خروجی فقط لینک و اطلاعات شمارش است.
