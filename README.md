# ДЗ 6. Статический анализ и CI

Клиент банковского сервера на Python и настройка цепочки статического анализа в GitHub Actions.

## Структура

- src: исходный код клиента;
- tests: модульные и системные тесты pytest;
- server: сервер HomeTask04Java.jar для системных тестов (нужна Java 17+);
- .github/workflows/static-analysis.yml: workflow GitHub Actions;
- ci: скрипты запуска проверок и формирования отчета;
- docs: аналитическая часть отчета и вывод анализаторов до исправлений.

## Локальный запуск

```
pip install -r requirements.txt -r requirements-dev.txt
black --check --diff .
flake8 src --extend-ignore=CCR001
flake8 src --select=CCR001 --max-cognitive-complexity=7
pyrefly check
vulture src vulture_whitelist.py
bandit -r src
python -m pytest
```

Фактическая часть отчета формируется в GitHub Actions и доступна в artifact static-analysis-report.
