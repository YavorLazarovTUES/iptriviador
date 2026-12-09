План: 
модел RefreshJob (scenario, status, error) с миграция; 
POST /api/catalog/refresh/ създава pending задача или връща вече активната;
GET /api/catalog/refresh/<id>/ връща статуса; 
командата refresh_catalog взима най-старата pending задача, вика трите филиала с asyncio.gather, обединява по ISBN, проверява за конфликт и публикува.

Транзакцията започва с transaction.atomic() при публикуването, след извличането и обединяването. В нея се създават новата версия и записите, PublishedCatalog(pk=1) се мести към нея и задачата става succeeded. Свършва при изхода от блока; при грешка има rollback и задачата се маркира failed извън транзакцията.

Проверки: тестове за success, conflict, source_error, грешка при запис с mock.patch, 400 и 404.

    python manage.py migrate
    python manage.py test
    python manage.py refresh_catalog
