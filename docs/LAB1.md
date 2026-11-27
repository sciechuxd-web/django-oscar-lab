# Laboratorium 1 – Django Oscar: własny mini-sklep

## 1. Środowisko wirtualne

Środowisko .venv izoluje biblioteki wykorzystywane przez projekt, dzięki czemu instalacja Django Oscar nie wpływa na inne projekty Pythona. Pozwala także odtworzyć środowisko na innym komputerze za pomocą pliku requirements.txt.

## 2. Zadanie 1 – katalog

1. Kategorię Laptopy można znaleźć w katalogu sklepu oraz w menu Browse store, a administrator zarządza nią w dashboardzie.
2. Nazwa produktu jest widoczna na liście produktów i na stronie szczegółów produktu.
3. Cena jest przechowywana w modelu StockRecord z aplikacji partner, w polach price oraz price_currency.
4. Dostępność również jest związana ze StockRecord (num_in_stock i num_allocated), a polityka dostępności uwzględnia stan i rezerwacje.
5. Oscar oddziela dane katalogowe od informacji handlowych, ponieważ jeden produkt może być oferowany przez różnych partnerów, którzy mają własne ceny, SKU i stany magazynowe.

## 3. Zadanie 2 – wariant produktu

| Produkt | RAM | SSD | Cena (PLN) | Początkowa dostępność |
|---|---|---|---:|---:|
| ThinkBook – wariant 1 | 16 GB | 512 GB | 2999 | 10 |
| ThinkBook – wariant 2 | 16 GB | 1 TB | 3299 | 8 |
| ThinkBook – wariant 3 | 32 GB | 1 TB | 3799 | 5 |

1. Każdy wariant jest osobnym rekordem Product o strukturze child, powiązanym z produktem nadrzędnym parent.
2. Wspólne mogą być nazwa podstawowa, klasa produktu, opis, kategoria i część atrybutów katalogowych.
3. Wariant ma własną konfigurację RAM/SSD, identyfikator, cenę oraz stan magazynowy (w StockRecord).
4. Kolor można dodać jako kolejny atrybut klasy produktu, a kombinacje RAM, SSD i koloru reprezentować przez kolejne produkty podrzędne. Nie trzeba zmieniać podstawowego modelu Product.

## 4. Zadanie 3 – koszyk

Test polegał na dodaniu jednego laptopa Lenovo ThinkBook (2999 PLN), a następnie zmianie jego ilości na dwie sztuki. Suma produktów wyniosła 5998 PLN. W tym momencie nie istnieje jeszcze zamówienie (Order). Koszyk (Basket) jest tymczasową listą wybranych produktów z ilościami, którą klient może modyfikować przed finalizacją zakupu.

## 5. Zadanie 4 – checkout

Kolejne etapy: zalogowanie się na konto klienta, podanie adresu dostawy, wybór lub automatyczne przypisanie dostępnej metody dostawy, etap płatności, podsumowanie i zatwierdzenie zamówienia. W minimalnym projekcie Oscar nie ma rzeczywistej integracji płatniczej. Zamówienie testowe można złożyć bez przekazywania danych karty i bez rzeczywistej płatności. Do utworzenia zamówienia potrzebne są dane klienta, dane produktów i ich ilości, ceny, waluta, metoda i adres dostawy dla produktów fizycznych oraz informacje o płatności, jeśli są wymagane przez sklep.

## 6. Zadanie 5 – zamówienie

Wynik testu automatycznego przeprowadzonego za pomocą klienta testowego Django:

| Pole | Wynik |
|---|---|
| Numer zamówienia | 100002 |
| Status | Pending |
| Klient testowy | customer@example.test |
| Pozycja | Laptop Lenovo ThinkBook |
| Ilość | 2 |
| Cena jednostkowa | 2999 PLN |
| Łączna kwota | 5998 PLN |

Zamówienie zawiera te same pozycje, ilość i wartość, które były w koszyku. Po jego utworzeniu numer zamówienia został znaleziony w panelu dashboard. Dane klienta są fikcyjne, baza użyta do testów jest usuwana po zakończeniu, a numer zamówienia w kolejnych uruchomieniach może być inny.

## 7. Zadanie 6 – mapowanie na aplikacje Oscara

| Czynność użytkownika | Element domeny | Aplikacja Oscara |
|---|---|---|
| Oglądanie produktu | Product, Category, ProductClass | catalogue |
| Dodanie do koszyka | Basket, Line | basket |
| Zmiana ilości | Line.quantity | basket |
| Checkout | Identyfikacja klienta, adres i potwierdzenie | checkout |
| Utworzenie zamówienia | Order, Line | order |
| Obsługa klienta | Konto i historia zamówień | customer |
| Promocja | ConditionalOffer, Benefit, Condition | offer |
| Wysyłka | Metoda i koszt dostawy | shipping |
| Płatność | Source, Transaction | payment |
| Cena i dostępność | Partner, StockRecord | partner |

## 8. Zadanie końcowe

Django jest frameworkiem, który zapewnia podstawowe elementy aplikacji internetowych, takie jak obsługa bazy danych, adresów URL, formularzy i użytkowników. Django Oscar rozszerza Django o gotową domenę e-commerce. Dostarcza model danych sklepu, uwzględniający między innymi produkty, kategorie, partnerów i stany magazynowe. Dzięki temu nie trzeba samodzielnie projektować katalogu i koszyka. Oscar zapewnia także obsługę checkoutu i umożliwia przekształcenie koszyka w zamówienie. Pozwala to skupić się na dostosowaniu sklepu do własnych wymagań zamiast ponownie implementować podstawowe funkcje e-commerce.

## 9. Pytanie kontrolne

Sklep nie powinien traktować produktu jako sprzedanego, jeśli klient jedynie dodał go do koszyka. Basket nie jest zamówieniem (Order), ponieważ nie został zatwierdzony w checkout. Sam fakt dodania produktu nie oznacza zakończenia transakcji ani otrzymania płatności. Nawet utworzone zamówienie może jeszcze oczekiwać na opłacenie.

## Źródła

- Instrukcja LAB1 Django Oscar – własny mini-sklep.
- Dokumentacja: https://django-oscar.readthedocs.io/en/latest/internals/getting_started.html
- Dokumentacja aplikacji: https://django-oscar.readthedocs.io/en/latest/ref/apps/
