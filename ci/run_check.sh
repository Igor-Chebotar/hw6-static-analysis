#!/usr/bin/env bash
# Запуск одной проверки с записью вывода в markdown-отчет.
# Использование: ci/run_check.sh "Название" команда [аргументы...]
set -u
REPORT="${REPORT_FILE:-static-analysis-report.md}"
title="$1"
shift

output="$("$@" 2>&1)"
code=$?

{
  echo "## $title"
  echo
  echo "Команда: \`$*\`"
  echo
  if [ "$code" -eq 0 ]; then
    echo "Результат: успешно (код возврата 0)"
  else
    echo "Результат: ошибка (код возврата $code)"
  fi
  echo
  echo '```text'
  echo "$output"
  echo '```'
  echo
} >> "$REPORT"

echo "$output"
exit "$code"
