# Регистрация пользователей

Полнофункциональное веб-приложение для регистрации и авторизации пользователей с аутентичным интерфейсом в стиле Windows 7.

## Технологии

- **Frontend**: React 18, TypeScript, Vite, CSS3
- **Backend**: FastAPI, SQLAlchemy (async), PostgreSQL
- **Контейнеризация**: Docker, Docker Compose, Nginx
- **Безопасность**: Argon2id хэширование паролей, валидация данных
- **Логирование**: Структурированное логирование с уровнями INFO/ERROR

## Функциональность

### Регистрация пользователей
- Форма с полями логин и пароль
- Валидация в реальном времени
- Хэширование паролей Argon2id
- Защита от дублирования логинов

### Авторизация пользователей
- Форма входа в систему
- Проверка учетных данных
- Обработка ошибок аутентификации

### Интерфейс в стиле Windows 7
- Аутентичный дизайн ОС Windows 7
- Градиентный фон с сеткой
- 3D-эффекты кнопок и полей ввода
- Адаптивный дизайн

## Запуск

### Через Docker (рекомендуется)

```bash
# Клонировать репозиторий
git clone <repository-url>
cd fullstack-auth-broiler

# Создать файл окружения
cp .env.example .env
# Отредактировать .env при необходимости

# Сборка и запуск всех сервисов
docker compose up --build -d

# Приложение будет доступно на:
# - Главная страница: http://localhost
# - API документация: http://localhost:8000/docs
# - База данных: localhost:5432
```

### Локальная разработка

```bash
# Установка зависимостей фронтенда
cd frontend
npm install

# Запуск фронтенда в режиме разработки
npm run dev

# В другом терминале - запуск бэкенда
cd backend
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## Структура проекта

```
├── backend/                    # FastAPI сервер
│   ├── app/
│   │   ├── api/               # API эндпоинты
│   │   │   └── routers/auth.py
│   │   ├── core/              # Конфигурация и безопасность
│   │   ├── db/                # Модели и сессии БД
│   │   ├── schemas/           # Pydantic схемы
│   │   ├── services/          # Бизнес-логика
│   │   └── repositories/      # Работа с БД
│   ├── alembic/               # Миграции БД
│   ├── tests/                 # Автотесты
│   ├── Dockerfile
│   └── requirements.txt
│
├── frontend/                   # React приложение
│   ├── src/
│   │   ├── App.jsx           # Основная логика с роутингом
│   │   ├── index.css         # Стили Windows 7
│   │   └── main.jsx          # Точка входа
│   ├── Dockerfile
│   ├── nginx.conf            # Конфигурация веб-сервера
│   └── package.json
│
├── docker-compose.yml         # Оркестрация контейнеров
├── .env.example              # Пример переменных окружения
└── README.md
```

## API Эндпоинты

### Регистрация
```bash
POST /api/v1/auth/register
Content-Type: application/json

{
  "login": "username",
  "password": "SecurePass123!"
}
```

**Ответы:**
- `201`: `{"message": "user создан"}`
- `409`: `{"detail": "User with this login already exists"}`
- `422`: Ошибки валидации

### Авторизация
```bash
POST /api/v1/auth/login
Content-Type: application/json

{
  "login": "username",
  "password": "SecurePass123!"
}
```

**Ответы:**
- `200`: `{"message": "Authentication successful"}`
- `401`: `{"detail": "Invalid login or password"}`

## Валидация

### Логин
- Длина: 3-32 символа
- Допустимые символы: латиница, цифры, `._-`
- Обязательное поле

### Пароль
- Минимум 8 символов
- Минимум 1 заглавная буква
- Минимум 1 строчная буква
- Минимум 1 цифра
- Минимум 1 специальный символ

## Безопасность

### Что реализовано:

1. **Хэширование паролей**
   - Используется алгоритм Argon2id
   - Настроены оптимальные параметры для Docker-среды
   - Никогда не хранятся в открытом виде

2. **Защита от дублирования логинов**
   - Уникальный индекс на поле login в БД
   - Конфликт при попытке создать дубликат

3. **Валидация данных**
   - Строгая валидация всех входных данных
   - Предотвращение injection атак

4. **Логирование безопасности**
   - Структурированное логирование всех событий
   - Не логируются сырые пароли
   - Отслеживание попыток аутентификации

5. **Безопасная конфигурация**
   - Переменные окружения для чувствительных данных
   - Разделение конфигурации по средам

## Тестирование

### Автоматизированные тесты

```bash
# Запуск всех тестов
cd backend
pytest tests/ -v

# Тесты включают:
# - Успешная регистрация
# - Дублирующий логин
# - Слабый пароль
# - Успешная авторизация
# - Неверные учетные данные
```

### Ручное тестирование

1. Откройте браузер на `http://localhost`
2. Нажмите "Регистрация"
3. Введите корректные данные (логин: `testuser`, пароль: `TestPass123!`)
4. Должна появиться страница авторизации
5. Введите те же данные для входа
6. Должна появиться главная страница с поздравлением

## Переменные окружения

Создайте файл `.env` на основе `.env.example`:

```bash
# Application Environment
APP_ENV=development

# Backend Configuration
BACKEND_PORT=8000
SECRET_KEY="your-super-secret-key-for-jwt-change-this-in-production"

# PostgreSQL Database
POSTGRES_USER=appuser
POSTGRES_PASSWORD=strongpassword
POSTGRES_DB=appdb
DATABASE_URL=postgresql+asyncpg://appuser:strongpassword@db:5432/appdb

# Password Hashing Scheme
HASH_SCHEME=argon2

# Argon2id Parameters (tuned for development speed)
ARGON2_TIME_COST=3
ARGON2_MEMORY_COST=65536
ARGON2_PARALLELISM=4
```

## Лицензия

Этот проект создан в образовательных целях для лабораторной работы по Программно-аппаратным средствам защиты информации.