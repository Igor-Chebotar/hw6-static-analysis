#!/usr/bin/env bash
# Заголовок отчета: дата, коммит и версии инструментов.
set -eu
REPORT="${REPORT_FILE:-static-analysis-report.md}"
{
  echo "# Отчет о статическом анализе"
  echo
  echo "- Дата: $(date -u '+%Y-%m-%d %H:%M:%S') UTC"
  echo "- Коммит: ${GITHUB_SHA:-локальный запуск}"
  echo "- Python: $(python --version 2>&1)"
  echo "- Java: $(java -version 2>&1 | grep -i version | head -n 1)"
  echo
  echo "| Инструмент | Версия |"
  echo "|---|---|"
  for pkg in black flake8 flake8-cognitive-complexity pyrefly vulture bandit pytest; do
    echo "| $pkg | $(pip show "$pkg" 2>/dev/null | awk '/^Version:/{print $2}') |"
  done
  echo
  echo "Проверки выполняются по порядку, при ошибке следующие шаги не запускаются."
  echo
} > "$REPORT"
