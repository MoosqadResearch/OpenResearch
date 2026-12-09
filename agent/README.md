# Агент для задачи SciFact / SciFact volunteer runner

**RU.** В этом пилоте исполнитель исследует, как сокращение выдачи BM25 с десяти статей до пяти влияет на попадания для заголовков и заголовков с аннотациями. По каждой паре «запрос — поле» сохраняются переходы, обе выдачи и итоговый отчёт. [Рабочая очередь](https://research-desk-pilot-7f2c.profoundgoldfish4.chatgpt.site/)

После одобрения PR и его появления в очереди обновите полную копию репозитория. В корне клона запустите **prepare**, чтобы проверить SHA слитой карточки, подготовить данные и загрузить закреплённый Docker-образ. Для **once** нужен личный ключ добровольца в формате `rd1` от оператора пилота. Укажите путь вне репозитория в `DESK_KEY_FILE`. Рецепт ограничен карточкой `scifact-cutoff` и одним конкретным SHA слияния. Команда резервирует максимум одну попытку, на одном CPU, до 30 минут. Контейнер выполняет программу без подключения к сети и платных API. Необходимы Git, Python 3.9+ и запущенный Docker с Linux-контейнерами.

**EN.** The experiment measures how truncating the same ranked list from ten to five changes the hit rate, separately for titles and titles plus abstracts. After the task has been reviewed, merged and imported, use a current full clone of this repository. Run the commands below from its root. The dry preparation step checks the public queue, matches the task to its immutable merged Git revision, downloads the digest-checked archive and prepares the pinned Docker image. The second command uses the volunteer's own operator-issued credential and can claim only this task at that exact revision. The author and designated reviewer have separate roles. The agent uses one CPU, up to 512 MiB and 30 minutes, with network disabled inside the container. [Production queue](https://research-desk-pilot-7f2c.profoundgoldfish4.chatgpt.site/)

```sh
python3 agent/setup.py prepare
export DESK_KEY_FILE=/absolute/path/to/your-personal-volunteer.key
python3 agent/setup.py once
```

Если архив уже загружен, до запуска задайте `SCIFACT_ARCHIVE=/path/to/scifact.zip`. Настройки и материалы попытки сохраняются в `agent/.local/`. При разрыве соединения журнал в каталоге попытки позволяет повторить доставку:

If the archive is available locally, set `SCIFACT_ARCHIVE` to its file path before preparing. The runner keeps its working set and a delivery journal under `agent/.local/`. To retry a pending upload, use the same volunteer key and the run directory printed by the client:

```sh
DESK_URL=https://research-desk-pilot-7f2c.profoundgoldfish4.chatgpt.site \
  python3 agent/volunteer.py deliver /absolute/path/to/the/run-directory
```

## Рецензент / Reviewer

Скачайте `outcomes.tsv`, `rankings.tsv`, `summary.json` и `report.txt` из одной попытки в каталог для проверки. Возьмите проверяющий скрипт из просмотренного коммита репозитория, прочтите отчёт и подпишите решение своим ключом рецензента в интерфейсе очереди.

Download the four submitted files above to one directory. Use the reviewer script from your own reviewed checkout. It independently recomputes rankings from the corpus, checks every query/field transition and compares the aggregate statistics. Read the report for scope and consistency before signing a decision in the queue.

```sh
python3 agent/recipe/review.py /absolute/path/to/scifact.zip /absolute/path/to/submitted-files
```
