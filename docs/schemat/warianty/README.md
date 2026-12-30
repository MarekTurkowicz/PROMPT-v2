# Warianty modelu danych PROMT 2.0

Ten sam zakres danych zaprojektowany na kilka sposobów – materiał do porównań i sprawozdań.

## Modele relacyjne (diagramy ER, notacja crow's foot)

| Plik | Koncepcja | Tabele |
|---|---|---|
| `er-1-relacyjny.drawio` | model zrównoważony – 3NF z praktycznymi uproszczeniami (schemat wdrażany w aplikacji) | 22 |
| `er-2-maksymalnie-rozbity.drawio` | maksymalna dekompozycja – słowniki, tabele łączące zamiast kolumn „albo–albo” | 62 |
| `er-3-NOWA.drawio` | model zagregowany – wariant 1 z tabelami zależnymi (checklista, załączniki, członkowie grup, szablony, powiadomienia) jako jsonb w tabeli nadrzędnej; te same dane, mniej tabel | 17 |

Końce linii: `||` dokładnie jeden · `|o` zero lub jeden · `|<` jeden lub wiele · `o<` zero lub wiele.

## Inne paradygmaty

| Pliki | Model |
|---|---|
| `nosql-mongodb.drawio`, `nosql-mongodb.md` | dokumentowy (MongoDB), pierwsza wersja: kolekcje, dokumenty osadzone, odwołania, indeksy, zapytania |
| `nosql-mongodb-2.0.drawio` | aktualny model dokumentowy (MongoDB), wersja do oddania: 6 zakładek — przegląd, organizacja i dostęp, projekty i finansowanie, zadania i czas, współpraca i zdarzenia, spójność i architektura; 11 kolekcji biznesowych + counters |
| `obiektowo-relacyjny.drawio`, `obiektowo-relacyjny.md` | obiektowo-relacyjny (PostgreSQL): typy złożone, ENUM, domeny, dziedziczenie, tablice, zakresy |
| `obiektowo-relacyjny-2.0.drawio`, `obiektowo-relacyjny-2.0.md` | aktualny model obiektowo-relacyjny (PostgreSQL 18), zaimplementowany: 20 tabel, 8 ENUM, 13 DOMAIN, 3 typy złożone, trigger append-only; uruchomienie i testy w sekcji 7 pliku `.md` |

Diagramy przypadków użycia: `docs/przypadki-uzycia/`.
Pliki `.drawio` otwiera rozszerzenie Draw.io Integration w VS Code albo https://app.diagrams.net.

W aktualnym modelu pola, typy i indeksy odpowiadają definicjom z
`backend/app/adapter/spi/nonrelational/models`. Jasne tło i jednolite oznaczenia ułatwiają
wydruk oraz eksport. Reguły aplikacji i architektura docelowa są oznaczone jako projekt;
zaimplementowano schematy, walidatory, indeksy i inicjalizację bazy. Starsze pliki NoSQL
pozostają wariantami historycznymi.

## Uruchomienie schematu MongoDB 2.0

Przy aktualizacji istniejącej instalacji **przed pierwszym `up`** zabezpiecz dane.
Poprzednia konfiguracja używała anonimowego wolumenu obrazu MongoDB; nowy `mongo_data`
nie przejmie go automatycznie. Zapisz nazwę starego wolumenu z `docker inspect promt_mongo`,
wstrzymaj zapisy aplikacji i wykonaj logiczną kopię przez `mongodump`, zapisując archiwum
poza kontenerem. Po uruchomieniu nowego replica setu odtwórz ją przez `mongorestore`,
uzupełnij dane opisane poniżej, a następnie uruchom `manage.py init_mongo` i sprawdź zawartość bazy.
Stary wolumen i kopię zachowaj do potwierdzenia poprawności odtworzenia.
Sama zmiana montowania wolumenu uruchomi pustą bazę zamiast przenieść istniejącą.

Z katalogu głównego repozytorium:

```sh
docker compose --env-file .env.example --profile nonrelational up -d --wait mongo
```

Serwis `mongo` jest w profilu Compose `nonrelational` (PRD 2.1 §14), więc samo `docker compose up`
go nie uruchamia. Podanie serwisu z nazwy (jak w CI) włącza jego profil automatycznie.
MongoDB działa jako jednowęzłowy replica set `rs0`; healthcheck inicjalizuje go przy pierwszym
uruchomieniu i czeka na primary. Dane przechowuje nazwany wolumen `mongo_data`.
CI uruchamia tę samą konfigurację i sprawdza również rollback transakcji wielodokumentowej.

Następnie z katalogu `backend`, w środowisku z zainstalowanymi zależnościami:

```sh
python manage.py init_mongo
pytest app/adapter/spi/nonrelational/tests
```

Domyślny adres dla poleceń z hosta to
`mongodb://localhost:27017/?replicaSet=rs0&directConnection=true`.
`directConnection=true` pozwala używać opublikowanego portu bez rozwiązywania nazwy `mongo`
z konfiguracji replica setu. Backend wewnątrz Compose otrzymuje adres
`mongodb://mongo:27017/?replicaSet=rs0`. Inny serwer lub bazę wybierają `MONGO_URL` i `MONGO_DB`.

`init_mongo` aktualizuje walidatory i indeksy, ale nie migruje istniejących dokumentów.
Przed zastosowaniem schematu do bazy z danymi trzeba usunąć powtórzone `_id`
wewnątrz osadzonych tablic, zmienić nazwy pól na nazwy kolumn PostgreSQL
(`organizations.updated_at` → `modified_at`; `created_by`, `assigned_by`, `done_by`,
`uploaded_by` → z sufiksem `_id`; `tasks.assignments[].member_id` → `assigned_to_id`),
usunąć `fundings.updated_at` i `expenses.updated_at` oraz wprowadzić zmiany z PRD 2.1 §7.3:
usunąć `fundings.templates[].mandatory`, dodać `tasks.from_template`, `time_entries.work_date`
i `groups.organization_id`.
Powiadomienia wygasają po 180 dniach od `created_at` (indeks TTL). `content` trzyma tylko dane
do szablonu wiadomości, a klucz szablonu wynika z wpisu w logu (`entity_type.action`). MongoDB nie
ma kaskady, więc po wygaśnięciu logu `activity_id` może wskazywać nieistniejący wpis.

## Zgodność z wariantami PostgreSQL

Walidator przyjmuje te same dane co modele relacyjny i obiektowo-relacyjny: nazwy pól to nazwy
kolumn, typy liczbowe odpowiadają `numeric(p,s)` i `smallint` (bez NaN), a reguły w bazie to
odpowiedniki `UNIQUE` i `CHECK` z PostgreSQL. Limity długości tekstów, liczby elementów tablic
i rozmiaru pliku, unikalność wartości w `permissions` i `hidden_status_ids`, struktura
`organizations.settings` (jak `jsonb`) oraz reguła „aktywny członek ma `joined_at`” należą do
domeny, tak samo jak w wariancie obiektowo-relacyjnym.

Celowe różnice:

- zmiany Z1–Z14 z PRD 2.1 §7.3 są już w MongoDB, a w PostgreSQL czekają na #85;
- pola z #72 (`projects.health`, `groups.code`) czekają na decyzję zespołu (#132);
- MongoDB nie ma kluczy obcych ani reguł usuwania (pilnuje ich serwis), osadza tabele zależne
  w dokumentach i trzyma kopie (`organization_id`, `status_category`, `display_name`,
  odwołania w `time_entries` i `expenses`, `ancestor_ids`);
- kwota to `{value, currency}`, a odbiorca powiadomienia to członek organizacji
  `recipient_member_id` (przyszły klucz shardingu);
- powiadomienie ma te same dane co w PostgreSQL (#151, #160); tylko MongoDB ma dodatkowo
  `created_at`, którego wymaga indeks TTL;
- TTL usuwa powiadomienia po 180 dniach i wpisy historii z `expires_at`; w PostgreSQL retencję
  wykonuje osobne polecenie.
Inicjalizacja schematu nie wdraża serwisów, repozytoriów, UoW ani przełączania `DATA_BACKEND`.
