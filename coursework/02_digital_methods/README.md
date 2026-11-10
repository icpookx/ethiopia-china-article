# Условия китайских займов Эфиопии, 2000–2023 гг.

Самостоятельная работа по практическому гайду «Цифровые методы» (раздел 15). Автор: Бондарев Е. Д., ТюмГУ. 10.11.2026.

## Состав

| Файл | Что это |
|---|---|
| report.docx | Отчёт по шаблону 15.2 |
| analysis.ipynb | Jupyter Notebook, ячейки выполнены сверху вниз |
| data/objects.csv | Исходная таблица: 86 займов, одна строка — один заём (не менять) |
| data/data_dictionary.csv | Словарь данных |
| results/objects_clean.csv | Очищенная копия |
| results/clusters.csv | Главный результат: заём и его кластер |
| results/cluster_profiles.csv | Средние значения по кластерам |
| results/clusters_by_period.csv, clusters_by_creditor.csv, clusters_by_form.csv | Кластеры по этапам, кредиторам и формам |
| results/stability_checks.csv | Проверка устойчивости |
| results/corr_spearman.csv | Матрица корреляций Спирмена |
| results/figure_clusters.png, figure_corr.png | Графики |

## Как повторить

1. Установить Python 3 и Jupyter. В первой ячейке Notebook снять комментарий со строки `%pip install …` и выполнить её один раз.
2. Открыть `analysis.ipynb` из этой папки (рядом должны лежать `data` и `results`).
3. Выполнить «Kernel → Restart & Run All». Папка `results` заполнится заново.

Числа получены на версиях: pandas 3.0.5, numpy 2.5.3, scikit-learn 1.9.1, scipy 1.18.1. В k-means задан `random_state=42`, поэтому результат повторяется.

## Источник данных

AidData. China’s Global Loans and Grants Dataset, Version 1.0. Williamsburg, VA: AidData at William & Mary, 2025. Лицензия ODC-By 1.0. Таблица `objects.csv` получена из датасета автора `bondarev_2026/data/dataset.csv` (выбраны 86 записей с видом потока «заём») с добавлением полей об условиях займов из той же базы.
