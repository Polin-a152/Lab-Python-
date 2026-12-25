# Вариант 1. «Последняя коробка»
## Установка
```bash
python -m pip install -r requirements-dev.txt
```
## Запуск
```bash
python -m uvicorn app:app
```
## Демонстрационные запросы (bash / Git Bash)
```bash
curl -i -X POST http://127.0.0.1:8000/reservations -H "Content-Type: application/json" -d '{"id":"r1","sku":"A","quantity":5}'
```
Ответ: `201`, `{"id":"r1"}`
```bash
curl -i -X POST http://127.0.0.1:8000/reservations -H "Content-Type: application/json" -d '{"id":"r2","sku":"A","quantity":1}'
```
Ответ: `409`, `{"detail":"insufficient_stock"}`
```bash
curl -i -X DELETE http://127.0.0.1:8000/reservations/r1
```
Ответ: `204`, пустое тело
```bash
curl -i -X POST http://127.0.0.1:8000/reservations -H "Content-Type: application/json" -d '{"id":"r2","sku":"A","quantity":1}'
```
Ответ: `201`, `{"id":"r2"}`
```bash
curl -i http://127.0.0.1:8000/state
```
Ответ: `200`, `{"available":{"A":4},"active_ids":["r2"]}`
## GitHub Actions
- Запуск с ошибкой: https://github.com/Polin-a152/Lab-Python-/actions/runs/51836463375/job/160257021787?pr=1
- Запуск после исправления: https://github.com/Polin-a152/Lab-Python-/actions/runs/51837881612/job/160297984599?pr=1
