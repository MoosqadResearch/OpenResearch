```json
{
  "id": "scifact-cutoff",
  "title": "SciFact: сколько попаданий теряет поиск при сокращении выдачи с десяти статей до пяти?",
  "question": "Как изменяется доля запросов с релевантной статьёй, когда результат BM25 сокращают с top-10 до top-5? Сравнить переход отдельно для заголовков и для заголовков с аннотациями.",
  "goal": "Оценить наблюдаемую потерю охвата при сокращении списка статей для читателя и определить, на каких запросах понадобится раскрытие полной десятки.",
  "criteria": "Для каждого из 300 test-запросов и каждого из двух вариантов полей воспроизвести десять документов, взять первые пять той же выдачи и сверить оба попадания с qrels. Проверить все 600 переходов, четыре значения Hit@k и две разницы в процентных пунктах. Равенство результатов допустимо. В отчёте указать пределы вывода.",
  "deliverables": "rankings.tsv (по одной строке с двумя десятками на запрос), outcomes.tsv (запрос, вариант полей, два индикатора, переход), summary.json, report.txt, код расчёта, версия среды и SHA-256 набора данных.",
  "topic": "search",
  "tools": [
    "python"
  ],
  "minutes": 30,
  "cores": 1,
  "cost": 0,
  "reviewer": "alexandersmetannikov",
  "translations": {
    "en": {
      "title": "SciFact: how many retrieval hits are lost when BM25 returns five papers instead of ten?",
      "question": "How does the share of queries with at least one relevant paper change when the same BM25 ranking is cut from ten results to five? Measure titles alone and titles with abstracts separately.",
      "goal": "Quantify the loss in coverage from showing a shorter list and identify queries for which a reader would need to expand the top five.",
      "criteria": "Reproduce ten ranked papers for each of the 300 test queries under both indexing conditions. Take the first five of each ranking and check relevance against qrels. Verify all 600 transitions, four Hit@k values, and both differences in percentage points. A tie is a valid outcome. State the limits of the finding.",
      "deliverables": "rankings.tsv with two top-ten lists per query, outcomes.tsv with both hit indicators and their transition per query and indexing condition, summary.json, report.txt, source code, runtime version and dataset SHA-256.",
      "method": "Use the BEIR SciFact archive (SHA-256 536e14446a0ba56ed1398ab1055f39fe852686ecad24a6306c80c490fa8e0165), all 5,183 documents and the same 300 test queries with positive judgments. Index either title alone or title, a space and abstract. Lowercase the input and use [a-z0-9]+ tokens, counting each distinct query term once. Use BM25 with k1=1.2, b=0.75 and IDF=ln(1+(N-df+0.5)/(df+0.5)). Rank scores rounded to 12 decimal places, breaking ties by ascending numeric document ID. Hit@k is one when any of the first k papers is judged relevant. Record lost, gained, stable_hit and stable_miss counts for the 10 to 5 transition. The shorter list is a prefix, so gains must be zero. Report hit counts out of 300 and the change in percentage points for each indexing condition. The reviewer independently rebuilds both rankings, checks all query IDs, rejects missing, extra or duplicate entries, and compares the report against the recomputed figures. Conclusions apply to this corpus, algorithm, test set and relevance judgments."
    }
  }
}
```

## Протокол

Берём публичный архив [BEIR SciFact](https://public.ukp.informatik.tu-darmstadt.de/thakur/BEIR/datasets/scifact.zip) с SHA-256 `536e14446a0ba56ed1398ab1055f39fe852686ecad24a6306c80c490fa8e0165`. Корпус содержит 5 183 документа. Используем одинаковые 300 идентификаторов запросов из тестовой разметки и положительные оценки релевантности. [Описание BEIR](https://github.com/beir-cellar/beir)

В варианте `title` индексируем заголовок, в `combined` — заголовок, пробел и аннотацию. Токены — совпадения `[a-z0-9]+` после приведения к нижнему регистру. Повторяющийся токен запроса учитываем один раз. Параметры BM25 равны k₁ = 1,2 и b = 0,75. Для терма с частотой по документам df и размера корпуса N используем IDF = ln(1 + (N − df + 0,5)/(df + 0,5)). При сортировке округляем суммарный балл до 12 знаков после запятой; равные баллы разрешаем по возрастанию числового идентификатора документа.

Для каждого запроса `Hit@k` равен единице, если среди первых k есть хотя бы одна статья с положительной оценкой. При переходе 10 → 5 фиксируем `lost` (1 → 0), `gained` (0 → 1), `stable_hit` (1 → 1) или `stable_miss` (0 → 0). Для каждого варианта полей приводим числа попаданий из 300 при обоих k, количество переходов каждого типа и разницу в процентных пунктах. Поскольку первые пять документов входят в десятку, проверяем инварианты: число приобретений равно нулю, потеря числа попаданий лежит между нулём и числом попаданий при k = 10. Оценка распространяется на данный корпус, протокол BM25, тестовые запросы и их разметку.

## Независимая приёмка

Рецензент получает результаты попытки и воспроизводит оба ранжирования независимо от индекса исполнителя. Пропуск или повтор любого запроса, лишний документ, другая версия корпуса либо несогласованность метрик требуют исправления. Число строк в итоговой таблице само по себе недостаточно: проверяются множество идентификаторов и обе выдачи. Рецензент сопоставляет текстовый вывод с пересчитанными числами и ограничениями, затем подписывает решение.
