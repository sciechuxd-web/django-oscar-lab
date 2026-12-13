#!/usr/bin/env bash
set -euo pipefail

LAB="${1:-}"
case "$LAB" in
  LAB0) PROJECT="mojeZadania"; MODULE="mojProjekt.settings" ;;
  LAB1|LAB3|LAB4|LAB5) PROJECT="mini-shop"; MODULE="mini_shop.settings" ;;
  *) echo "Uzycie: bash przelacz.sh LAB0|LAB1|LAB3|LAB4|LAB5"; exit 1 ;;
esac

REPO="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PYTHON="$REPO/.venv/bin/python"
TARGET="$REPO/$LAB/$PROJECT"
if [[ ! -x "$PYTHON" || ! -f "$TARGET/manage.py" ]]; then
  echo "Brak srodowiska .venv lub projektu w $TARGET"; exit 1
fi

cd "$TARGET"
FRESH=0
[[ -f db.sqlite3 ]] || FRESH=1
"$PYTHON" manage.py check
"$PYTHON" manage.py migrate --noinput
if [[ "$LAB" != LAB0 ]]; then
  if [[ "$FRESH" == 1 ]]; then
    "$PYTHON" manage.py oscar_populate_countries
    "$PYTHON" manage.py seed_lab
    if [[ "$LAB" == LAB3 || "$LAB" == LAB4 || "$LAB" == LAB5 ]]; then
      "$PYTHON" manage.py seed_lab3
    fi
  fi
  if [[ "$LAB" == LAB4 || "$LAB" == LAB5 ]]; then
    "$PYTHON" manage.py seed_lab4
  fi
  if [[ "$LAB" == LAB5 ]]; then
    "$PYTHON" manage.py seed_lab5
  fi
  "$PYTHON" manage.py collectstatic --noinput
fi
mkdir -p staticfiles media

"$PYTHON" - "$TARGET" "$MODULE" "$LAB" <<'PY'
import os
import pathlib
import shutil
import sys

target = pathlib.Path(sys.argv[1]).resolve(strict=True)
module = sys.argv[2]
lab = sys.argv[3]
home = pathlib.Path.home()
active = home / "aktywny_lab"
temporary = home / ("aktywny_lab_" + str(os.getpid()))
if active.exists() and not active.is_symlink():
    raise RuntimeError("aktywny_lab istnieje i nie jest dowiazaniem")
temporary.symlink_to(target, target_is_directory=True)
temporary.replace(active)

wsgi = pathlib.Path("/var/www/mateuszsciesiek_pythonanywhere_com_wsgi.py")
backup = home / "wsgi_przed_przelaczaniem.py"
if not backup.exists():
    shutil.copy2(wsgi, backup)
content = f'''import os
import sys
from pathlib import Path
sys.path.insert(0, {str(target)!r})
os.environ["DJANGO_SETTINGS_MODULE"] = {module!r}
os.environ["DJANGO_DEBUG"] = "0"
os.environ["DJANGO_ALLOWED_HOSTS"] = "mateuszsciesiek.pythonanywhere.com"
os.environ["DJANGO_SECRET_KEY"] = Path({str(home / '.django_oscar_secret')!r}).read_text().strip()
from django.conf import settings
settings.SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
'''
wsgi.write_text(content, encoding="utf-8")
print("Wybrano " + lab + ". Teraz kliknij Reload w zakladce Web.")
PY
