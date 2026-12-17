# Как залить лаунчер на GitHub

1. Зарегистрируйся на https://github.com и нажми **New repository** → имя `SakuraLauncher` → **Create** (без галочек README/license).
2. Установи Git: https://git-scm.com/downloads
3. В папке лаунчера открой терминал и выполни (подставь свой ник):

```
git init
git add .
git commit -m "Sakura Launcher 2.1"
git branch -M main
git remote add origin https://github.com/ТВОЙ_НИК/SakuraLauncher.git
git push -u origin main
```
(GitHub попросит войти в аккаунт — через браузер.)

## Готовый .exe для скачивания (Releases)
В папке уже лежит `.github/workflows/build.yml` — GitHub сам соберёт exe. Выпусти версию:

```
git tag v2.1
git push origin v2.1
```
Через 3–5 минут на странице репозитория → **Releases** появится `SakuraLauncher.exe`, который можно скинуть друзьям.
Для ручной сборки без релиза: вкладка **Actions → Build Sakura Launcher → Run workflow**.

## Обновления
Изменил код → `git add .` → `git commit -m "что поменял"` → `git push`. Новая версия: новый тег `v2.2` и т.д.

## Важно
- Свой мод в папке `mods/` попадёт в публичный репозиторий. Если не хочешь — добавь `mods/*.jar` в `.gitignore` или сделай репозиторий **Private**.
- Файлы самой игры в репозиторий не кладём — лаунчер скачивает их у Mojang.
