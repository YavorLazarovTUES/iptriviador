# Библиотечен каталог: стартов проект

Python 3.10+ и Django 5.2. SQLite е настроена предварително. Работи локално; симулираните източници не използват интернет.

```bash
python -m venv .venv
# Linux / macOS:
source .venv/bin/activate
# Windows PowerShell, вместо source:
# .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py test
python manage.py runserver
```

Отворете `http://127.0.0.1:8000/api/catalog/`. Очакваният първоначален каталог съдържа „Под игото“ с общо 1 наличен екземпляр. Ако PowerShell не разрешава активиране, използвайте `.venv\Scripts\python.exe` вместо `python` за командите след създаване на средата.

Дадени са моделите на каталога, началните данни, изглед за четене, симулираните източници в `catalog/sources.py` и два стартови теста. Няма модел за задача, API за обновяването, worker или логика за публикуване. Стартовите тестове не заместват тестовете от условието. Данните са учебни; ISBN стойностите се третират като идентификатори и не се сверяват с външен каталог.
