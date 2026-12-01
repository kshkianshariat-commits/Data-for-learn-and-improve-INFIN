# داده‌ها برای آموزش INFIN

این پوشه مرکز فهرست‌برداری، ممیزی و آماده‌سازی منابع داده برای پروژه INFIN است.

## لینک مرکزی برای z.ai
- **پوشه کامل:** https://github.com/kshkianshariat-commits/KianAI-mobile/tree/main/%D8%AF%D8%A7%D8%AF%D9%87%E2%80%8C%D9%87%D8%A7-%D8%A8%D8%B1%D8%A7%DB%8C-%D8%A2%D9%85%D9%88%D8%B2%D8%B4-INFIN
- **فهرست اولیه ۶۶ دیتاست:** https://github.com/kshkianshariat-commits/KianAI-mobile/blob/main/%D8%AF%D8%A7%D8%AF%D9%87%E2%80%8C%D9%87%D8%A7-%D8%A8%D8%B1%D8%A7%DB%8C-%D8%A2%D9%85%D9%88%D8%B2%D8%B4-INFIN/%D9%81%D9%87%D8%B1%D8%B3%D8%AA-%D8%A7%D9%88%D9%84%DB%8C%D9%87.json
- **سازنده فهرست ۵۰۰ منبع:** https://github.com/kshkianshariat-commits/KianAI-mobile/blob/main/%D8%AF%D8%A7%D8%AF%D9%87%E2%80%8C%D9%87%D8%A7-%D8%A8%D8%B1%D8%A7%DB%8C-%D8%A2%D9%85%D9%88%D8%B2%D8%B4-INFIN/%D8%B3%D8%A7%D8%AE%D8%AA-%D9%81%D9%87%D8%B1%D8%B3%D8%AA-%DB%B5%DB%B0%DB%B0-%D9%85%D9%86%D8%A8%D8%B9.py
- **پرامپت فارسی z.ai:** https://github.com/kshkianshariat-commits/KianAI-mobile/blob/main/%D8%AF%D8%A7%D8%AF%D9%87%E2%80%8C%D9%87%D8%A7-%D8%A8%D8%B1%D8%A7%DB%8C-%D8%A2%D9%85%D9%88%D8%B2%D8%B4-INFIN/%D9%BE%D8%B1%D8%A7%D9%85%D9%BE%D8%AA-zai-%D9%81%D8%A7%D8%B1%D8%B3%DB%8C.md
- **سیاست مجوز و کیفیت:** https://github.com/kshkianshariat-commits/KianAI-mobile/blob/main/%D8%AF%D8%A7%D8%AF%D9%87%E2%80%8C%D9%87%D8%A7-%D8%A8%D8%B1%D8%A7%DB%8C-%D8%A2%D9%85%D9%88%D8%B2%D8%B4-INFIN/%D8%B3%DB%8C%D8%A7%D8%B3%D8%AA-%D9%85%D8%AC%D9%88%D8%B2-%D9%88-%DA%A9%DB%8C%D9%81%DB%8C%D8%AA.md

## وضعیت واقعی
- فایل اولیه شامل **۶۶ شناسه دیتاست و لینک مستقیم** است. شناسه‌های این فهرست با جست‌وجوی مخزن Hugging Face بررسی شده‌اند؛ با این حال بررسی وجود مخزن به معنی تأیید مجوز یا مناسب‌بودن آن برای آموزش نیست.
- اسکریپت پایتون با API عمومی Hugging Face تلاش می‌کند تا **حداقل ۵۰۰ مخزن دیتاست** را بر اساس چندین موضوع کشف کند و metadata و لینک مستقیم آن‌ها را در JSON ثبت کند.
- فایل نهایی `dataset_catalog_500.json` هنوز تولید نشده است؛ باید اسکریپت واقعاً در یک محیط Python اجرا شود.
- اسکریپت فایل‌های حجیم دیتاست را دانلود نمی‌کند و هیچ منبعی را خودکار برای آموزش تأیید نمی‌کند.

## ساخت فهرست ۵۰۰تایی
در Kaggle Notebook، Google Colab یا هر محیط Python دارای اینترنت:
```bash
python "ساخت-فهرست-۵۰۰-منبع.py" --target 500 --output dataset_catalog_500.json
```
پس از تولید، فایل `dataset_catalog_500.json` را به همین پوشه اضافه کن. اگر تعداد کمتر از ۵۰۰ شد، اسکریپت تعداد واقعی را گزارش می‌کند؛ عدد ساختگی تولید نمی‌کند.

## دسته‌ها
متن عمومی و چندزبانه، فارسی، ریاضی و علوم، کدنویسی، دستور و گفت‌وگو، تصویر و متن، OCR و اسناد، صوت و گفتار، ویدئو، داده‌های ساختاریافته و رباتیک.

## اصل مهم
۵۰۰ لینک به معنی ۵۰۰ منبع تأییدشده برای آموزش نیست. هر منبع باید از نظر مجوز، منشأ، حریم خصوصی، کیفیت، تکراری‌بودن، محتوای آلوده و splitها بررسی شود. مجموعه‌های benchmark و test نباید وارد داده آموزش شوند. دیتاست‌های gated یا دارای شرایط محدود نیز بدون پذیرش رسمی شرایط استفاده نشوند.
