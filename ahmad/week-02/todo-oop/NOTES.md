
## ثلاثة أخطاء حقيقية اكتشفها ruff و mypy

1. **ruff B904** (`cli.py`, `models.py`, `json_repository.py`): رفع خطأ جديد داخل
   `except` بدون `from`، فلا يظهر السبب الأصلي بوضوح. الإصلاح: `raise ... from error`.
2. **mypy union-attr** (`cli.py`): استدعاء `sys.stdout.reconfigure` مع أن النوع
   `TextIO` لا يضمن وجودها. الإصلاح: فحص `isinstance(stream, io.TextIOWrapper)`.
3. **mypy type-arg** (`models.py`): استخدام `dict` بدون تحديد نوع المفاتيح والقيم.
   الإصلاح: `dict[str, Any]`.
