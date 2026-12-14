# urfu-ctf-stand

Учебный CTF-стенд для дисциплины «Проектный практикум» (УрФУ).
Автор: Краснов Н. Ю., группа РИВ-251001к.

Стенд состоит из платформы **CTFd 3.8.9** в командном режиме и **18 заданий** в шести категориях:
web, crypto, reverse, pwn, forensics, osint. В каждой категории три уровня сложности: 100, 200 и 300 баллов.
К каждому заданию приложены разбор решения (райтап) и скрипт автоматического решения.
Стенд запускается в Docker на локальном компьютере.

## Содержание

- [Соответствие требованиям](#соответствие-требованиям)
- [Требования к системе](#требования-к-системе)
- [Быстрый старт](#быстрый-старт)
- [Вход администратора](#вход-администратора)
- [Проверка работоспособности](#проверка-работоспособности)
- [Порядок участия](#порядок-участия)
- [Задания](#задания)
- [Архитектура](#архитектура)
- [Управление стендом](#управление-стендом)
- [Структура репозитория](#структура-репозитория)
- [Документы](#документы)

## Соответствие требованиям

| Требование | Реализация | Способ проверки |
|---|---|---|
| Веб-интерфейс с командной аутентификацией | CTFd в командном режиме: участник регистрируется, затем создаёт команду или вступает в неё по паролю | http://127.0.0.1:8000 → «Команда» |
| Баллы начисляются команде, а не участнику | Решение любого участника засчитывается всей команде | `python3 scripts/smoke_test.py` |
| 6 категорий × 100 / 200 / 300 баллов | 18 заданий, см. [таблицу](#задания) | Раздел «Задания» в CTFd |
| Райтап к каждому заданию | Файл `writeup.md` в папке задания | Ссылки в [таблице](#задания) |
| Упаковка в Docker, запуск на localhost | `docker-compose.yml`: 12 контейнеров, все порты открыты только на 127.0.0.1 | `docker compose ps` |

## Требования к системе

- Docker и Docker Compose v2 (проверка: `docker compose version`).
- Python 3 с модулями `requests` и `PyYAML`. В Kali Linux они установлены; в других системах:
  `sudo apt install python3-requests python3-yaml`.
- Свободные порты: 8000, 8101–8103, 8201–8203, 9101–9103.

## Быстрый старт

```bash
git clone https://github.com/VelesSecurity/urfu-ctf-stand
cd urfu-ctf-stand
cp .env.example .env
nano .env                          # заменить все значения change-me на свои пароли и ключ
docker compose up -d --build       # первый запуск занимает несколько минут
docker compose ps                  # все 12 сервисов должны быть в состоянии running
python3 scripts/setup_ctfd.py      # командный режим, учётная запись администратора, импорт 18 заданий
```

Случайное значение для пароля или ключа:

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

После настройки откройте http://127.0.0.1:8000 и войдите под администратором из `.env`
или зарегистрируйтесь как участник.

## Вход администратора

Учётная запись администратора создаётся командой `python3 scripts/setup_ctfd.py` из значений в `.env`:

| Переменная | Назначение | Значение в `.env.example` |
|---|---|---|
| `CTFD_ADMIN_NAME` | логин | `admin` |
| `CTFD_ADMIN_EMAIL` | почта | `admin@ctf.local` |
| `CTFD_ADMIN_PASSWORD` | пароль | `change-me`, обязательно заменить |

Готового пароля в репозитории нет: тот, кто разворачивает стенд, задаёт его сам в `.env` до запуска
`setup_ctfd.py`. Вход: http://127.0.0.1:8000/login → логин из `CTFD_ADMIN_NAME` и пароль из `CTFD_ADMIN_PASSWORD`.
Панель администратора: http://127.0.0.1:8000/admin.

Пароль, заданный при первом запуске, хранится в базе CTFd. Чтобы сменить его позже, войдите администратором
и измените пароль в профиле (Settings), затем обновите `CTFD_ADMIN_PASSWORD` в `.env`:
по этому значению входят `setup_ctfd.py` и `smoke_test.py`.

## Проверка работоспособности

```bash
python3 scripts/smoke_test.py      # командный зачёт: баллы получает команда; тестовые данные затем удаляются
python3 scripts/check_solves.py    # 18 скриптов решения получают флаг с запущенного стенда и сверяют его с challenge.yml
```

`check_solves.py` завершается с кодом 0 только в том случае, если все 18 решений вернули верный флаг.

## Порядок участия

1. Участник регистрируется на http://127.0.0.1:8000.
2. Создаёт команду (задаёт её пароль) или вступает в существующую по паролю. До этого задания недоступны.
3. Открывает раздел «Задания», скачивает файл или подключается к сервису, указанному в карточке задания.
4. Находит флаг в формате `urfu{...}` и отправляет его в карточке задания. Баллы получает вся команда.
5. Платные подсказки уменьшают баллы команды. Итоговая таблица находится в разделе «Рейтинг».

## Задания

| Категория | Баллы | Название | Материалы для участника | Райтап |
|---|---|---|---|---|
| web | 100 | Под капотом | сайт http://localhost:8101 | [writeup](challenges/web/web100-under-the-hood/writeup.md) |
| web | 200 | Вход для своих | сайт http://localhost:8102 | [writeup](challenges/web/web200-insiders-only/writeup.md) |
| web | 300 | Шаблонизатор | сайт http://localhost:8103 | [writeup](challenges/web/web300-templater/writeup.md) |
| crypto | 100 | Матрёшка | файл `matryoshka.txt` | [writeup](challenges/crypto/crypto100-matryoshka/writeup.md) |
| crypto | 200 | Повторяющийся ключ | файлы `encrypt.py`, `cipher.txt` | [writeup](challenges/crypto/crypto200-repeating-key/writeup.md) |
| crypto | 300 | Близнецы | файлы `keygen.py`, `output.txt` | [writeup](challenges/crypto/crypto300-twins/writeup.md) |
| reverse | 100 | Строки | бинарный файл `task` | [writeup](challenges/reverse/reverse100-strings/writeup.md) |
| reverse | 200 | Проверка пароля | бинарный файл `task` | [writeup](challenges/reverse/reverse200-password/writeup.md) |
| reverse | 300 | Головоломка | бинарный файл `task` | [writeup](challenges/reverse/reverse300-keygen/writeup.md) |
| pwn | 100 | Переполнение | бинарный файл `task` и сервис `nc localhost 9101` | [writeup](challenges/pwn/pwn100-overflow/writeup.md) |
| pwn | 200 | Обратный путь | бинарный файл `task` и сервис `nc localhost 9102` | [writeup](challenges/pwn/pwn200-ret2win/writeup.md) |
| pwn | 300 | Записка | бинарный файл `task` и сервис `nc localhost 9103` | [writeup](challenges/pwn/pwn300-format/writeup.md) |
| forensics | 100 | Битый файл | файл `evidence.png` | [writeup](challenges/forensics/forensics100-broken-file/writeup.md) |
| forensics | 200 | Перехват | файл `capture.pcap` | [writeup](challenges/forensics/forensics200-intercept/writeup.md) |
| forensics | 300 | Удалённое | образ флешки `usb.img` | [writeup](challenges/forensics/forensics300-deleted/writeup.md) |
| osint | 100 | Где снято? | фото `photo.jpg` и сайт http://localhost:8201 (3 попытки) | [writeup](challenges/osint/osint100-where-taken/writeup.md) |
| osint | 200 | Никнейм | сайты http://localhost:8202 | [writeup](challenges/osint/osint200-nickname/writeup.md) |
| osint | 300 | Утечка | сайт http://localhost:8203 | [writeup](challenges/osint/osint300-leak/writeup.md) |

Все персонажи, город Кедроград, компании и данные в заданиях osint вымышлены; сайты размещены на самом стенде.

## Архитектура

```
браузер ──► 127.0.0.1:8000 ──► ctfd ──┬──► db (MariaDB 10.11)  ┐ внутренняя сеть,
                                      └──► cache (Redis 7)     ┘ недоступна снаружи

участник ──► 127.0.0.1:8101–8103   web-сервисы (Flask)
         ──► 127.0.0.1:8201–8203   сайты для osint
         ──► 127.0.0.1:9101–9103   pwn-сервисы (socat + бинарный файл)
```

- Сервисы заданий **намеренно уязвимы**, поэтому все порты открыты только на 127.0.0.1.
  Для доступа из локальной сети (например, на занятии) укажите `CTFD_BIND=0.0.0.0` в `.env`.
  Делайте это только в доверенной сети.
- Пароли и ключи хранятся в `.env`; этот файл исключён из репозитория.
- В официальном русском переводе CTFd кнопка отправки флага подписана «Войти», а подсказки и ответы
  не переведены. `setup_ctfd.py` устанавливает скрипт [`ctfd/theme_footer.html`](ctfd/theme_footer.html)
  (Admin → Config → Theme → Theme Footer), который исправляет эти подписи. Английский интерфейс не меняется.

## Управление стендом

```bash
docker compose logs -f ctfd        # журнал платформы
python3 scripts/setup_ctfd.py      # повторный запуск обновляет задания по challenge.yml
docker compose down                # остановить стенд (данные сохраняются)
docker compose down -v             # остановить стенд и удалить все данные (команды, решения)
```

## Структура репозитория

```
challenges/<категория>/<задание>/
  challenge.yml     описание, баллы, флаг, подсказки; по этому файлу setup_ctfd.py импортирует задание
  writeup.md        райтап: разведка → анализ → эксплуатация и флаг → выводы
  files/            файлы для участника
  src/              исходный код и Dockerfile сервиса (для заданий с сервисом)
  solve/solve.py    решение без сторонних библиотек; его запускает check_solves.py
scripts/            настройка CTFd и проверки
ctfd/               скрипт русификации карточки задания
docker-compose.yml  описание всех 12 сервисов
.env.example        образец настроек
```

## Документы

- [PLAN.md](PLAN.md): задание, принятые решения, карта заданий.
- [STATUS.md](STATUS.md): ход работ и результаты проверок по этапам.
- [challenges/README.md](challenges/README.md): правила оформления заданий и импорт в CTFd.
