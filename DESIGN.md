### Що робить цей файл? Поясни в 1–2 реченнях так, ніби розповідаєш людині без технічного бекграунду.

Цей файл (модуль) отримує дані через API, обробляє та зберігає у таблицю Google BigQuery. Якщо, при запиті, таблиця існує, оновлюються лише змінені дані, а не переписує все.

---


### У файлі є функція api_data(). Що це таке, навіщо вона тут і що з нею варто зробити перед тим, як модуль піде в production?

`api_data()` - генератор-заглушка для створення 250 випадкових рядків із випадковою статистикою, яка використовується для локального тестування щоб не звертатися до реального API.

Перед production:
  - Видалити або перенести у тести (tests/).
  - Замінити реальним API, який приймає параметри (дати, акаунт тощо).
  - randint у даних означає, що результати не відтворювані — жодних детермінованих тестів на цьому не побудуєш.

---


### Метод _table_creator: якщо таблиця вже існує — він завершується і не завантажує нові дані. Це баг чи фіча? У яких випадках така поведінка може зламати пайплайн?

`_table_creator()` - фіча, але небезпечна.

Якщо таблиця є - не чіпай її, це захист від випадкового перезапису даних.

Але може зламатися пайплайн у наступних випадках:
  1. Змінилась схема даних - з'явилось нове поле, але таблиця стара і його не прийме, тому дані просто не запишуться або впадуть з помилкою.
  2. Таблиця є, але порожня, у такому випадку, для прикладу, хтось створив її вручну без даних, то метод поверне таблицю, але нічого не завантаживши.

---


### У коді є коментар ### ЧЕКНУТЬ. Що це означає для тебе як нового члена команди? Які твої наступні дії?

1. Замінити коментар або на TODO.
2. Дізнатися у автора коду або керівника проекту або у PM, що саме потрібно перевірити.
3. Вручну перевірити сценарій для розуміння, код видає помилку чи ні.

---


### Якщо BigQuery поверне 503 під час load_job.result() — що станеться зараз і що мало б бути в ідеалі?

Зараз - пайплайн впаде, дані не завантажаться, виняток не спрацює і просто вилетить як необроблена помилка.

В Ідеалі - налаштувати повторний запит кілька разів із паузами.

---


### Подивись на ініціалізацію self.client у __init__. У чому проблеми такого підходу? Перепиши явніше.

1. Немає валідації - якщо файл не існує, вилетить помилка без зрозумілого повідомлення.
2. Пріоритет неочевидний - якщо передати одночасно cred_file і cred_file_oauth, незрозуміло який буде задіяний.
3. Важко зрозуміти яка гілка спрацює, тому що три вкладені тернарні оператори в одному виразі

```
def __init__(
        self,
        main_key: str,
        cred_file: str | None = None,
        cred_file_oauth: str | None = None,
        name: str = 'default',
        project_id: str = 'project-id',
        bq_client: bigquery.Client | None = None
    ) -> None:

    self.main_key = main_key
    self.name = name
    self.project_id = project_id
    self.cred_file = cred_file
    self.cred_file_oauth = cred_file_oauth

    self.client = bq_client or self._build_client()

def _build_client(self) -> bigquery.Client:
    if self.cred_file_oauth:
        if not os.path.exists(self.cred_file_oauth):
            raise FileNotFoundError(f"OAuth credentials file not found: {self.cred_file_oauth}")
        credentials = Credentials_oauth.from_authorized_user_file(self.cred_file_oauth)
        return bigquery.Client(credentials=credentials, project=self.project_id)

    if self.cred_file:
        if not os.path.exists(self.cred_file):
            raise FileNotFoundError(f"Service account file not found: {self.cred_file}")
        return bigquery.Client.from_service_account_json(self.cred_file)

    # Fallback — Application Default Credentials (ADC)
    # Працює в GCP середовищі (Cloud Run, GCE, тощо)
    return bigquery.Client(project=self.project_id)
```

---


### Сигнатура cred_file: `str | None = ''`. Знайди логічну неузгодженість.

Проблема - тип каже `str | None`, але дефолтне значення — '' (порожній рядок), а не `None`.

 - Якщо десь буде перевірка `if self.cred_file` - пустий рядок та None спрацюють, як `False`.
 - Але якщо буде явна перевірка `None` (`if self.cred_file is not None`) - у такому пустий рядок сприйметься, як `True`, і логіка продовжиться із порожнім шляхом.

---


### `data_pipeline_run` накопичує всі рядки з генератора в пам'яті, а потім завантажує. Що зміниться, якщо генератор віддасть 50 млн рядків?

Всі 50 млн рядків накопичаться в `data_manager` та з'їсться багато пам'яті або сервер впаде.

---


### Метод повертає кортеж із двох значень, які в різних гілках можуть бути `None`. Як би ти поліпшив контракт цього методу?

У винятку прибрати `return None, None`, та використовувати єдині значення, які завжди `str` - `return const_table_name, tmp_table_name`.

```
def data_pipeline_run(self, ...) -> tuple[str, str]:
    try:
        first_row = next(target_generator)
    except StopIteration:
        raise ValueError("Generator yielded no data — nothing to load.")

    # ... решта логіки без змін ...

    # Єдиний return — обидва значення завжди str
    return const_table_name, tmp_table_name
```

Тепер виклик отримує або отримує два рядки, або ловить конкретний виняток
```
if __name__ == '__main__':
    # ... решта логіки без змін ...

    try:
        const_table, tmp_table = cl.data_pipeline_run(...)
        print(f"Loaded into: {const_table}")
    except ValueError as e:
        print(f"Pipeline skipped: {e}")
    except Exception as e:
        print(f"Pipeline failed: {e}")

```