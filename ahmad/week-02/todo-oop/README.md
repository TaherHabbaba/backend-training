# Todo CLI

برنامج سطر أوامر لإدارة المهام، يحفظها في `tasks.json` بجانب `cli.py`.

## المتطلبات
Python 3.8 أو أحدث، دون مكتبات خارجية.

## التشغيل
من داخل مجلد `todo-cli`:

```bash
python cli.py add "Write report" --priority high --due 2027-01-05
python cli.py list
python cli.py list --status pending --sort due
python cli.py list --sort priority
python cli.py done 1
python cli.py edit 1 --title "New title" --priority low --due 2027-02-01
python cli.py delete 1
python cli.py --help
```

الأولويات: `low` و `medium` (الافتراضية) و `high`.

## معالجة الأخطاء
| الحالة | السلوك | كود الخروج |
|---|---|---|
| `tasks.json` غير موجود | تبدأ بقائمة فارغة، ويُنشأ عند أول إضافة | 0 |
| ملف JSON تالف | رسالة خطأ دون تعديل الملف | 1 |
| معرّف غير موجود | رسالة خطأ | 1 |
| تاريخ أو مُدخل خاطئ | رسالة من `argparse` | 2 |
