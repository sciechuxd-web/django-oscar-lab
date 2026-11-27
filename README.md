# LAB1 – Django Oscar: mini-sklep TechShop

Projekt laboratoryjny Django z wbudowanym katalogiem, koszykiem, checkoutem i panelem Oscar. Nie korzysta z Dockera ani Oscar Sandbox.

## Uruchomienie lokalnie (Windows, PowerShell)

Wymagany Python 3.12 lub nowszy, zgodny z wersjami w `requirements.txt`.

```powershell
git clone https://github.com/sciechuxd-web/django-oscar-lab.git
cd django-oscar-lab
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
cd mini-shop
python manage.py migrate
python manage.py oscar_populate_countries
python manage.py seed_lab
python manage.py createsuperuser
python manage.py runserver
```

Gdy PowerShell blokuje aktywację, można użyć bezpośrednio `.venv\Scripts\python.exe` zamiast aktywować środowisko albo skonfigurować politykę wykonywania skryptów dla własnego użytkownika.

- Sklep: http://127.0.0.1:8000/
- Panel Oscar: http://127.0.0.1:8000/dashboard/
- Django Admin: http://127.0.0.1:8000/admin/ (nie zastępuje panelu Oscar).

Polecenie `seed_lab` dodaje przykładową kategorię, klasę, partnera, laptop oraz produkt nadrzędny z trzema wariantami. Nie resetuje istniejących stanów magazynowych. Dane można także tworzyć i edytować ręcznie w dashboardzie.

## Uwaga techniczna: wyszukiwanie

Wersje zależności są przypięte do zweryfikowanej konfiguracji Django 5.2 i Oscar 4.0. Standardowy backend Haystack SimpleEngine interpretuje filtry widoczności i kategorii Oscara jak tekst wyszukiwania, co powoduje pusty katalog. Projekt stosuje niewielkie rozszerzenie LabSimpleEngine oparte na SimpleEngine i SQLite. Nie wymaga osobnej usługi ani indeksu wyszukiwania; obsługuje katalog, kategorie i podstawowe wyszukiwanie.

## Test zakupowy

1. Otwórz **Laptop Lenovo ThinkBook** i dodaj do koszyka.
2. Zmień ilość na 2 i zapisz. Suma to 5 998 PLN.
3. Kliknij Checkout, utwórz konto klienta lub zaloguj się.
4. Wprowadź fikcyjny adres dostawy, przejdź dalej.
5. Na stronie płatności kliknij Continue, potem Place order. **Nie pobieramy rzeczywistych płatności** – Oscar nie ma tu integracji z bramką płatniczą.
6. Zaloguj się jako administrator do dashboardu, przejdź do Orders i sprawdź zamówienie.

Testy automatyczne (osobna baza testowa, bez modyfikacji danych lokalnych):

```powershell
python manage.py check
python manage.py test labdata
```

## Struktura

```text
django-oscar-lab/
├── .venv/                  # tworzone lokalnie, poza Git
├── requirements.txt
├── README.md
├── docs/
│   └── LAB1.md
└── mini-shop/
    ├── manage.py
    ├── mini_shop/
    │   ├── __init__.py
    │   ├── settings.py
    │   ├── urls.py
    │   ├── wsgi.py
    │   └── asgi.py
    └── labdata/
        ├── management/commands/seed_lab.py
        └── tests.py
```

## Wdrożenie PythonAnywhere (opcjonalne)

Projekt ma osobny katalog `mini-shop`, a `requirements.txt` znajduje się w katalogu głównym. Należy użyć Python 3.12 (nie 3.10 z ogólnej instrukcji Git), wykonać migracje, inicjalizację katalogu i `collectstatic --noinput`. W panelu Web należy wskazać wirtualne środowisko i ścieżkę do `mini-shop` w WSGI, a także skonfigurować zasoby:

- `/static/` → `.../django-oscar-lab/mini-shop/staticfiles`
- `/media/` → `.../django-oscar-lab/mini-shop/media`

Na hostingu ustaw zmienne środowiskowe `DJANGO_DEBUG=0`, `DJANGO_ALLOWED_HOSTS` (domena aplikacji) i `DJANGO_SECRET_KEY` (unikalny prywatny klucz). Ustaw je również dla poleceń zarządzania projektem. Nie umieszczaj klucza ani hasła administratora w repozytorium.

## Odpowiedzi

[Odpowiedzi do zadań i wyniki testów – LAB1](docs/LAB1.md)
