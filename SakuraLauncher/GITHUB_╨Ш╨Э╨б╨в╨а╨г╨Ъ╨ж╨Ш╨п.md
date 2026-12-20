# Как залить лаунчер на GitHub

1. Зарегистрируйся на https://github.com и нажми **New repository** → имя `SakuraLauncher` → **Create** (без галочек README/license).
2. Установи Git: https://git-scm.com/downloads
3. В папке лаунчера открой терминал и выполни (подставь свой ник):

```
git init
git add .
git commit -m "Sakura Launcher 2.8"
git branch -M main
git remote add origin https://github.com/ТВОЙ_НИК/SakuraLauncher.git
git push -u origin main
```
(GitHub попросит войти в аккаунт — через браузер.)

## Готовый .exe для скачивания (Releases)
В папке уже лежит `.github/workflows/build.yml` — GitHub сам соберёт exe. Выпусти версию:

```
git tag v2.8
git push origin v2.8
```
Через 3–5 минут на странице репозитория → **Releases** появится `SakuraLauncher.exe`, который можно скинуть друзьям.
Для ручной сборки без релиза: вкладка **Actions → Build Sakura Launcher → Run workflow**.

## Обновления
Изменил код → `git add .` → `git commit -m "что поменял"` → `git push`. Новая версия: новый тег `v2.8` и т.д.

## Важно
- Свой мод в папке `mods/` попадёт в публичный репозиторий. Если не хочешь — добавь `mods/*.jar` в `.gitignore` или сделай репозиторий **Private**.
- Файлы самой игры в репозиторий не кладём — лаунчер скачивает их у Mojang.

---
# Как заново залить (обновить) проект на GitHub

## Через сайт (самое простое)
1. Распакуй новый ZIP. Открой репозиторий на github.com.
2. **Add file → Upload files**. Перетащи ВСЁ содержимое распакованной папки (файлы и папки `assets`, `mods`, `.github`), не сам ZIP. Если GitHub спросит про замену — соглашайся.
3. Внизу **Commit changes**.
4. Выпусти новую версию: **Releases → Draft a new release → Choose a tag → впиши v2.8 → Create new tag → Publish release**.
5. Через 3–5 минут во вкладке Releases появятся `SakuraLauncher_Setup.exe` и `SakuraLauncher.exe`.

## Через GitHub Desktop
1. Скопируй содержимое нового ZIP в папку репозитория (Repository → Show in Explorer), согласись на замену.
2. В GitHub Desktop: Summary (например «Версия 2.2») → **Commit to main** → **Push origin**.
3. Дальше релиз: пункт 4 выше (тег v2.8, каждый раз новый номер).
