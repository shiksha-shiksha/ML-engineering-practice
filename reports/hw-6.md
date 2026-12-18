# HW-6: Project website

## 1. Build

Из корня репозитория (Quarto 1.11.9):

```bash
quarto render docs
```

```text
[1/3] index.qmd
[2/3] setup.qmd
[3/3] results.qmd

Output created: _site/index.html
```

Проверила сборку в отдельной папке, где были только исходники сайта. Для сборки не понадобились ни данные, ни обученная модель.

## 2. Result

[Открыть сайт](https://shiksha-shiksha.github.io/ML-engineering-practice/)

На сайте три страницы: **Project & data**, **Getting started** и **Results**. В Results перенесла таблицу из ДЗ 3 и добавила график accuracy и F1. Все три страницы доступны из меню.

![Главная страница сайта Gallstone Classification](images/hw-6/home.png)

Команды из Getting started тоже проверила в чистом клоне: DVC скачал данные и сохранил модель в `models/model.joblib`.
