# PROMT 2.0 – model obiektowo-relacyjny (PostgreSQL 18)

Diagram: `obiektowo-relacyjny-2.0.drawio` (2 strony: diagram ER w układzie relacyjnego · typy, domeny i enumy).
Typy obiektowe (`_t`, `_d`, enumy) są w kolumnach pogrubione.
Kod: `backend/app/<moduł>/adapter/outbound/object_relational_db/models/`, reguły w `<moduł>/core/domain/`, lista obiektów w
`backend/app/object_relational_schema.py`, komenda `migrate_or`, testy w `backend/app/tests/object_relational/`.
Punkt wyjścia: 22 tabele na `main` (wariant relacyjny). Zastępuje szkic `obiektowo-relacyjny.md`.

---

## 1. Czym jest model obiektowo-relacyjny

1. To **baza relacyjna** (tabele, klucze obce, SQL, transakcje) **plus elementy obiektowe** ze standardu SQL:1999.
2. Komórka może przechowywać **wartość złożoną**: obiekt z polami, tablicę obiektów albo własny typ z regułami.
   1NF łamiemy tylko tam, gdzie część nie istnieje bez całości (kwota bez waluty, punkt checklisty bez zadania).
3. Obiekty upraszczają **wnętrze agregatu**. Powiązania **między** agregatami zostają relacyjne (id + FK),
   bo PostgreSQL nie ma typu `REF` z Oracle.
4. Używamy: `ENUM`, `DOMAIN`, typów złożonych, tablic typów; `jsonb` bez zmian; funkcje i trigger tylko jako ochrona danych.
5. Koszt: ORM Django tego nie zna, więc schemat to obiekty Pythona z SQL (`migrate_or`), a repozytoria będą na psycopg.

| Oracle (podręcznik) | PostgreSQL | U nas |
|---|---|---|
| `CREATE TYPE … AS OBJECT` z metodami | `CREATE TYPE … AS (…)`, bez metod | `money_t`, `checklist_item_t`, `attachment_t` |
| constructor / CHECK w typie | `DOMAIN` (także na typie złożonym) | każdy typ złożony opakowany domeną |
| `VARRAY`, `NESTED TABLE` | tablica `typ[]` | `task.checklist`, `*.attachments` |
| `REF` / `DEREF` | brak | zwykłe `bigint` + FK |
| `UNDER` | `INHERITS` | nie używamy |

## 2. Najważniejsza zasada: nie ostrzej niż relacyjny

Warianty mają być przełączalne bez utraty danych. Każdy wiersz, który przyjmuje baza relacyjna, musi przejść
także tutaj. Dlatego obiekty OR **zastępują istniejące reguły** (`CHECK IN` → ENUM, CHECK kolumny → DOMAIN),
ale **nie dokładają nowych**. Pilnuje tego test `test_not_stricter_than_relational`.

Świadomie **nie ma** w bazie (są w relacyjnym tylko jako reguły aplikacji, więc i tu tak zostaje):
katalogu 33 kodów uprawnień, formatu e-maila, wymaganych kluczy i kształtu `jsonb`, sprawdzenia, że
`task.project_funding` należy do tego samego projektu.

Jedyny wyjątek to trigger append-only na `activity_log`. Nie odrzuca żadnego wiersza przy przenoszeniu danych
(blokuje `UPDATE`, `TRUNCATE` i `DELETE` wpisów młodszych niż 6 miesięcy, nie `INSERT`), więc przełączanie baz nic nie traci.

## 3. Gdzie to leży w architekturze (main, dc52156)

| Miejsce | Zawartość |
|---|---|
| `app/<moduł>/core/domain/constants.py` | liczby i wzorce reguł modułu w jednym miejscu |
| `app/<moduł>/core/domain/value_objects/<element>.py` | obiekty wartości z regułami wspólnymi dla wszystkich baz: atrybuty `MIN`, `MAX`, `GREATER_THAN`, `MIN_LENGTH`, `PATTERN` (wartości z `constants.py`) i ich sprawdzenie |
| `app/<moduł>/core/domain/enums/<enum>.py` | enumy (`StrEnum`) |
| `app/shared/adapter/outbound/object_relational_db/objects.py` | bloki `EnumType`, `Domain`, `Statement`, `Table`, `Index`; `value_rule`, `missing_dependencies` |
| `app/shared/.../object_relational_db/migrate.py` | `connect` (z `settings.OBJECT_RELATIONAL_DB`), `apply_migrations` (tabela `schema_version`, blokada) |
| `app/<moduł>/adapter/outbound/object_relational_db/models/<tabela>.py` | tabela modułu, jej indeksy i obiekty używane tylko przez nią (jak `relational_db/models/`) |
| `app/shared/.../models/position.py`, `money.py` | domeny i typy używane przez kilka modułów (`position_d`, `currency_d`, `money_d`) |
| `app/task/.../models/checklist_item.py`, `attachment.py` | typy złożone checklisty i załącznika z funkcjami unikalności id |
| `app/object_relational_schema.py` | `SCHEMA_OBJECTS` w kolejności tworzenia, `INDEXES` + `MIGRATIONS` (jak `app/models.py`) |
| `app/management/commands/migrate_or.py` | komenda tworząca schemat |

Reguły leżą w domenie, model OR podaje tylko nazwę typu w bazie:
`EnumType.from_enum("project_status_t", ProjectStatus)`, `Domain.from_value_object("color_d", "text", Color)`.
`CHECK` składa się ze stałych w `constraints/`, więc zmiana reguły w domenie zmienia ją w każdej bazie.
Test sprawdza, że reguła z domeny i domena PostgreSQL odrzucają te same wartości.

Moduły: `access` (user, role, role_assignment), `organization` (4 tabele), `project` (project, task_status, milestone),
`finance` (funding, project_funding, task_template, expense), `task` (task, task_assignment, time_entry, comment),
`activity` (activity_log), `notification` (notification).

Repozytoria OR (implementacje tych samych portów co `relational_db`) to następny krok: `object_relational_db/repositories/`
+ `mappers/` w każdym module i `OBJECT_RELATIONAL_DB_REPOSITORIES` w `dependencies_container.py`.

## 4. Obiekty schematu (wersja 1: 53 obiekty, 20 tabel; wersja 2: 39 indeksów)

### 4.1 ENUM (8) – zastępują `CHECK … IN (TextChoices)`

| Typ | Wartości (kolejność ma znaczenie) | Kolumna |
|---|---|---|
| `member_status_t` | invited, active, suspended, left | `organization_member.status` |
| `project_status_t` | planned, active, closed, cancelled, archived | `project.status` |
| `status_category_t` | todo, in_progress, done, cancelled | `task_status.category` |
| `milestone_status_t` | planned, active, done | `milestone.status` |
| `funding_type_t` | grant, sponsorship, donation, internal | `funding.type` |
| `expense_type_t` | travel, courses, external_services, equipment, other | `expense.type` |
| `entity_type_t` | 18 wartości `EntityType` | `activity_log.entity_type` |
| `activity_action_t` | 24 wartości `ActivityAction` | `activity_log.action` |

`ADD VALUE` działa, usunąć wartości się nie da – dlatego ENUM tylko dla list stałych. Wartości pochodzą z enumów
w domenie. Test porównuje je z `TextChoices` relacyjnego (wartości i kolejność), dopóki relacyjny ma własne kopie,
i z `pg_enum` na żywej bazie.

### 4.2 DOMAIN (10) – zastępują CHECK na jednej kolumnie

| Domena | Definicja | Zastępuje | Kolumny |
|---|---|---|---|
| `login_email_d` | `text CHECK (VALUE = lower(VALUE))` | `user_email_lowercase` | `user.email` |
| `position_d` | `smallint CHECK (VALUE >= 0)` | `PositiveSmallIntegerField` | `task_status`, `milestone`, pole checklisty |
| `priority_d` | `smallint CHECK (VALUE BETWEEN 1 AND 5)` | `*_priority_range` | `task`, `task_template` |
| `est_hours_d` | `numeric(6,2) CHECK (VALUE > 0 AND VALUE <> 'NaN')` | `*_est_hours_positive` | `task`, `task_template` |
| `hours_d` | `numeric(5,2) CHECK (VALUE > 0 AND VALUE <> 'NaN')` | `time_entry_hours_positive` | `time_entry` |
| `due_days_d` | `integer CHECK (VALUE >= 0)` | `task_template_due_days_not_negative` | `task_template` |
| `color_d` | `text CHECK (VALUE ~ '^#[0-9A-Fa-f]{6}$')` | `task_status_color_hex` | `task_status` |
| `currency_d` | `text CHECK (VALUE ~ '^[A-Z]{3}$')` | `*_currency_code` | pole `money_t` |
| `file_size_d` | `bigint CHECK (VALUE > 0)` | `attachment_size_in_range` (bez górnej granicy) | pole `attachment_t` |
| `nonempty_text_d` | `text CHECK (VALUE <> '')` | `comment_content_not_empty` | `comment.content` |

Limity długości i rozmiaru (`max_length`, 50 MiB na załącznik) trzyma domena, nie baza: zmiana limitu nie wymaga
zmian w trzech bazach. Dlatego wszystkie teksty to `text`. W bazie zostają reguły, które nie są limitami: format
(regex), wartości > 0, zakresy, ENUM. `numeric` przyjmuje `NaN`, a w PostgreSQL `NaN > 0` jest prawdą, więc domeny
liczbowe odrzucają go osobno. Waluta to `text` z regexem, bo jawne rzutowanie na `char(3)` obcina wartość przed CHECK.

### 4.3 Typy złożone (3), każdy opakowany domeną

Pola typu złożonego nie mogą mieć `NOT NULL` ani `CHECK`, a pole NULL pomija CHECK swojej domeny.
Domena opakowująca powtarza więc wszystkie reguły.

| Typ → domena | Pola | Zastępuje |
|---|---|---|
| `money_t` → `money_d` | `amount numeric(14,2)`, `currency currency_d` | pary `amount_total`+`currency` (`funding`) i `amount`+`currency` (`expense`) |
| `checklist_item_t` → `checklist_item_d` | id, checklist_title, element, "order", done_by_id, done_at, created_at, updated_at | tabelę `checklist_item` → `task.checklist checklist_item_d[]` |
| `attachment_t` → `attachment_d` | id, file, original_name, mime_type, size_bytes, uploaded_by_id, created_at | tabelę `attachment` → `attachments attachment_d[]` w `task`, `comment`, `expense` |

Reguły w domenach są te z relacyjnego, bez limitów: kwota > 0 (i nie `NaN`) i waluta, `done_by` i `done_at`
razem albo wcale, rozmiar > 0, wymagane pola. Kolumny zachowują nazwy z relacyjnego (`amount_total`, `amount`).

### 4.4 Funkcje i trigger

| Obiekt | Rola |
|---|---|
| `checklist_ids_unique(checklist_item_d[])` | `CHECK` w `task`: id punktów bez powtórzeń (w relacyjnym to były PK) |
| `attachment_ids_unique(attachment_d[])` | `CHECK` w `task`, `comment`, `expense` |
| `activity_log_guard()` + 2 triggery | historia tylko do dopisywania |

```sql
-- retencja: usuwa tylko wpisy starsze niż 6 miesięcy, młodsze trigger odrzuca
DELETE FROM activity_log WHERE created_at < now() - interval '6 months';
```

`UPDATE` i `TRUNCATE` są odrzucane zawsze, `DELETE` tylko dla wpisów młodszych niż 6 miesięcy, niezależnie od
tego, kto je wykonuje. `TRUNCATE` nie odpala triggerów wierszowych, dlatego jest drugi trigger
`BEFORE TRUNCATE`. Retencję ma uruchamiać harmonogram (polecenie jak `send_reminders`), nie człowiek.

### 4.5 Partial uniques

W relacyjnym to `UniqueConstraint` z warunkiem; w PostgreSQL może to być tylko indeks, więc są to obiekty
`Statement`: `task_status_one_default_in_org`, `project_funding_unique`, `project_funding_one_primary`,
`task_template_once_per_project_funding`. `role_assignment_unique` i `task_status_name_unique` to
`UNIQUE NULLS NOT DISTINCT` (PostgreSQL 15+), jak `nulls_distinct=False` w Django.

### 4.6 Indeksy (39) – wersja 2

Te same co w relacyjnym: indeks na każdej kolumnie FK, na której Django go tworzy, i wszystkie `Meta.indexes`.
Obiekty `Index` leżą obok tabel (`<TABELA>_INDEXES`). PostgreSQL sam nie indeksuje kolumn FK.

**Klucze obce (28)**, nazwa `<tabela>_<kolumna>_ix`:

| Tabela | Kolumny |
|---|---|
| `role_assignment` | `member_id`, `group_id`, `project_id` |
| `organization_member` | `user_id` |
| `member_group` | `parent_id` |
| `member_group_member` | `member_id` |
| `project` | `organization_id`, `owner_id` |
| `task_status` | `project_id` |
| `funding` | `organization_id` |
| `project_funding` | `funding_id` |
| `task_template` | `funding_id`, `default_status_id` |
| `task` | `project_funding_id`, `milestone_id`, `parent_id`, `template_id`, `status_id`, `group_id` |
| `task_assignment` | `assigned_to_id`, `assigned_by_id` |
| `comment` | `author_id`, `parent_id` |
| `expense` | `project_funding_id`, `task_id`, `created_by_id` |
| `activity_log` | `actor_id` |
| `notification` | `recipient_id` |

FK bez osobnego indeksu: w relacyjnym mają `db_index=False` albo zaczyna się od nich `UNIQUE` / klucz główny
(`notification.activity_id`). Częściowy unique nie liczy się, bo nie obejmuje wszystkich wierszy
(`task.project_funding_id` ma więc własny indeks).

**Z `Meta.indexes` (11)**, nazwy jak w relacyjnym:

| Indeks | Definicja |
|---|---|
| `role_permissions_gin` | `role` GIN (`permissions`) |
| `milestone_project_ix` | `milestone` (`project_id`, `position`) |
| `task_project_status_ix` | `task` (`project_id`, `status_id`, `priority DESC`) |
| `task_due_ix` | `task` (`due_date`) |
| `time_entry_assignment_ix` | `time_entry` (`assignment_id`, `started_at`) |
| `comment_task_ix` | `comment` (`task_id`, `created_at`) |
| `comment_project_ix` | `comment` (`project_id`, `created_at`) |
| `expense_project_ix` | `expense` (`project_id`, `spent_on_date`) |
| `activity_log_entity_ix` | `activity_log` (`entity_type`, `entity_id`, `created_at`) |
| `activity_log_org_ix` | `activity_log` (`organization_id`, `created_at`) |
| `notification_unread_ix` | `notification` (`recipient_id`) `WHERE read_at IS NULL` |

**Bez odpowiednika** (tabele zwinięte do tablic):

| Indeks relacyjny | Powód |
|---|---|
| `checklist_item_task_ix` | checklista to tablica w `task`, czytana i zapisywana z wierszem zadania |
| FK `checklist_item.done_by_id` | pole elementu tablicy, bez FK |
| FK `attachment.task_id`, `comment_id`, `expense_id` | załączniki to tablice w wierszu rodzica |
| FK `attachment.uploaded_by_id` | pole elementu tablicy, bez FK |

Test `test_indexes.py` porównuje indeksy modeli relacyjnych (z `_meta`, także modeli spoza `app/models.py`:
`Attachment`, `Comment`, `Notification`, `ChecklistItem`, `TaskAssignment`, `TimeEntry`) z `pg_indexes`
i dopuszcza tylko powyższe wyjątki.

## 5. Zmiany tabela po tabeli (main → OR)

Wszystkie kolumny, klucze, nazwy constraintów i reguły `ON DELETE` z `main` zostają (`PROTECT` = `ON DELETE RESTRICT`).
Bez `DEFAULT` – wartości domyślne ustawia aplikacja, jak w relacyjnym (Django ustawia je w Pythonie, nie w bazie).
Indeksy: punkt 4.6.

| Tabela | Zmiana w OR |
|---|---|
| `organization`, `member_group`, `member_group_member`, `role`, `role_assignment`, `project_funding`, `task_assignment`, `notification` | bez zmian |
| `user` | `email login_email_d` |
| `organization_member` | `status member_status_t` |
| `project` | `status project_status_t` |
| `task_status` | `category status_category_t`, `color color_d`, `position position_d` |
| `milestone` | `status milestone_status_t`, `position position_d` |
| `funding` | `type funding_type_t`, `amount_total money_d` (zamiast 2 kolumn) |
| `task_template` | `default_priority priority_d`, `default_est_hours est_hours_d`, `default_due_days due_days_d` |
| `task` | `priority priority_d`, `est_hours est_hours_d`, **+** `checklist checklist_item_d[]`, **+** `attachments attachment_d[]` |
| `time_entry` | `hours hours_d` |
| `comment` | `content nonempty_text_d`, **+** `attachments attachment_d[]` |
| `expense` | `type expense_type_t`, `amount money_d` (zamiast 2 kolumn), **+** `attachments attachment_d[]` |
| `activity_log` | `entity_type entity_type_t`, `action activity_action_t`, trigger append-only |
| `checklist_item` | **znika** → `task.checklist[]` (te same pola i id) |
| `attachment` | **znika** → `attachments[]` w `task`, `comment`, `expense` |

Liczba tabel: 22 → 20.

## 6. Ograniczenia modelu i jak je obchodzimy

| Ograniczenie | Decyzja |
|---|---|
| pola typu złożonego bez `NOT NULL` / `CHECK` | każdy typ opakowany domeną |
| `ROW(10, NULL)` nie jest ani `IS NULL`, ani `IS NOT NULL` | domena sprawdza każde pole osobno |
| brak FK do elementów tablicy (`done_by_id`, `uploaded_by_id`; na main `PROTECT`) | sprawdza serwis, jak w MongoDB |
| brak `UNIQUE` wewnątrz tablicy | `CHECK` z funkcją `*_ids_unique` |
| odhaczenie punktu przepisuje cały wiersz zadania | adapter: atomowy `UPDATE` elementu albo `version` |
| ENUM: nie da się usunąć wartości | ENUM tylko dla list stałych |
| ORM nie zna typów i domen | schemat w `models/`, repozytoria na psycopg |

## 7. Uruchomienie

Baza ma własny kontener `prompt_ordb` w profilu Compose `object_relational`, więc samo `docker compose up` go nie uruchamia.

```sh
docker compose --env-file .env.example --profile object_relational up -d --build ordb migrate_or
docker logs prompt_ordb_migrate          # Applied versions: [1, 2]  (baza z wersją 1: [2]; kolejne uruchomienie: … up to date)
```

| Zmienna | Domyślnie | Znaczenie |
|---|---|---|
| `OR_DB_NAME` | `promt_or` | nazwa bazy |
| `OR_DB_HOST` / `OR_DB_PORT` | `localhost` / `27016` | z hosta; w Dockerze compose ustawia `ordb:27016` |
| `OR_DB_USER` / `OR_DB_PASSWORD` | jak `DB_USER` / `DB_PASSWORD` | |

Zmienne czyta tylko `core/settings.py` (`OBJECT_RELATIONAL_DB`, obok `DATABASES`), reszta kodu bierze je z ustawień.

Lokalnie (z `backend/`, kontener `prompt_ordb` działa):

```sh
python manage.py migrate_or
OR_DB_PASSWORD=mt123 pytest app/tests/object_relational
```

Testy tworzą własną bazę `<OR_DB_NAME>_test` i usuwają ją na końcu – danych w `promt_or` nie ruszają.
Testy na żywej bazie wymagają działającego kontenera `prompt_ordb` (jak testy MongoDB – bez pomijania).
Nowa zmiana schematu = nowa wersja w `MIGRATIONS` z poleceniami `ALTER`.

## 8. Bilans

| | Relacyjny | Obiektowo-relacyjny | MongoDB |
|---|---|---|---|
| tabele / kolekcje | 22 | 20 | 11 + counters |
| obiekty poza tabelami | – | 8 ENUM · 10 DOMAIN + 3 opakowujące · 3 typy złożone · 2 funkcje · 1 trigger | walidatory |
| FK między agregatami | tak | tak | nie |
| FK wewnątrz agregatu | tak | nie – serwis | nie – serwis |
| historia append-only w bazie | nie | tak | nie |
| karta zadania | 3 tabele | 1 wiersz | 1 dokument |
| definicja schematu | migracje Django | obiekty `models/` + `migrate_or` | `init_mongo` |

## 9. Do decyzji zespołu

1. Nowe pola z PRD 2.1 (m.in. `task.from_template`, `project_funding.allocated_amount`, `version`): do OR razem z relacyjnym.
2. `organization.settings`: wymagane klucze – reguła domeny we wszystkich bazach?
3. `modified_at` vs `updated_at` w `organization`.
4. Katalog uprawnień: dziś sprawdza tylko aplikacja. Jeśli kiedyś w bazie, to we wszystkich 3 wariantach.
5. `project.hidden_status_ids` bez powtórzeń – reguła domeny czy bazy.
6. `notification`: `kind`, `dedup_key`, `organization_id` – nie wchodzą: szablon wynika z wpisu w logu (`entity_type.action`), organizacja z odbiorcy (`organization_member`).
7. Aktywny członek ⇒ `joined_at` – reguła domeny.
8. Limity tablic (maxItems z MongoDB): w domenie, jak pozostałe limity.
9. `expense`: XOR projekt / podpięcie (main) vs nowa reguła z PRD 2.1.
10. Psycopg 3 przy repozytoriach OR – przełącza też sterownik Django.
11. `task.project_funding` z tego samego projektu – reguła aplikacji we wszystkich bazach.
12. Port repozytorium `activity_log`: tylko dopisywanie + retencja (trigger jest tylko w OR).
