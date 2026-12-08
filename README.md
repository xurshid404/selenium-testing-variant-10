# 10-variant — SauceDemo UI testlari
Ergashov Xurshid, 083-23. Python 3.10+, Google Chrome va internet kerak.

## Windows PowerShell
```powershell
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m pytest -v --html=reports/report.html --self-contained-html
```
ChromeDriver Selenium Manager orqali avtomatik topiladi/yuklanadi. HTML hisobotni brauzerda oching. Skrinshotlar reports/screenshots ichida. PASS/FAIL haqiqiy ishga tushirishdan olinadi. Brauzer ishga tushmasa Chrome va internetni tekshiring.

## GitHub
GitHub saytida bo‘sh repository yarating. Git o‘rnatilgan terminalda:
```bash
git init
git add .
git commit -m "Initial Selenium test project"
git branch -M main
git remote add origin https://github.com/USERNAME/REPO.git
git push -u origin main
git switch -c feature/test-improvement
```
USERNAME va REPO ni almashtiring. Branchda haqiqiy o‘zgarish qiling, commit va push qiling: `git push -u origin feature/test-improvement`. GitHub orqali Pull Request oching, diff va Actions natijasini tekshiring, merge qiling. Jamoa bo‘lsa Settings > Collaborators orqali taklif yuboriladi; bu individual loyihada boshqa ishtirokchi bor deb ko‘rsatilmaydi. Actions bo‘limidan test-results artefaktini oling.
