Rozdziały

[1. Podsumowanie](#1-podsumowanie) [2. Opis produktu](#2-opis-produktu) [3. Role i uprawnienia](#3-role-i-uprawnienia) [4. Wymagania funkcjonalne](#4-wymagania-funkcjonalne) [5. Interfejs użytkownika](#5-interfejs-użytkownika) [6. Architektura heksagonalna i trzy warianty bazy](#6-architektura-heksagonalna-i-trzy-warianty-bazy) [7. Model danych](#7-model-danych) [8. Procesy biznesowe](#8-procesy-biznesowe) [9. Specyfikacja API](#9-specyfikacja-api) [10. Zadania w tle, raporty i powiadomienia](#10-zadania-w-tle-raporty-i-powiadomienia) [11. Wymagania niefunkcjonalne](#11-wymagania-niefunkcjonalne) [12. Struktura projektu](#12-struktura-projektu) [13. Strategia testów](#13-strategia-testów) [14. Uruchomienie i środowisko](#14-uruchomienie-i-środowisko) [15. Plan etapów](#15-plan-etapów) [16. Decyzje i otwarte kwestie](#16-decyzje-i-otwarte-kwestie) [17. Słownik](#17-słownik)

# Product Requirements Document

## PROMT 2.0 – Plan • Run • Optimise Management Tool

**Aplikacja webowa do zarządzania projektami i finansowaniem (React + Django REST + trzy warianty bazy danych)**

**Wersja dokumentu 2.1 | listopad 2026**

---

## Metryka dokumentu

| Pole                       | Wartość                                                                                                                                                                                         |
|----------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Status                     | Wersja robocza – do przeglądu w zespole                                                                                                                                                         |
| Wersja                     | 2.1                                                                                                                                                                                             |
| Data                       | 2026-11-15                                                                                                                                                                                      |
| Zespół                     | Jakub Jakacki, Jakub Kazimiruk, Marek Turkowicz                                                                                                                                                 |
| Odbiorcy                   | zespół projektowy, prowadzący zajęcia                                                                                                                                                           |
| Wymagania szczegółowe      | `docs/wymagania.md` (FR/NFR, priorytety MoSCoW)                                                                                                                                                 |
| Przypadki użycia           | `docs/przypadki-uzycia/`                                                                                                                                                                        |
| Schematy baz               | `docs/schemat/warianty/` – relacyjny (`er-1-relacyjny.drawio`), obiektowo-relacyjny (`obiektowo-relacyjny.md`), dokumentowy (`nosql-mongodb.md`, `nosql-mongodb-heksagonalny.drawio`)           |
| Architektura               | heksagonalna, modułowa – `backend/app/`; opis w standardzie ASD-STE100: `docs/architektura-backendu.md`; porty, adaptery i decyzje dla MongoDB w `nosql-mongodb-heksagonalny.drawio` (strona 2) |
| Poprzednia implementacja   | `backend/api/` – źródło modeli Django, przenoszonych sukcesywnie do `backend/app/`                                                                                                              |
| Analiza poprzedniej wersji | `docs/old/analiza-prd-i-modeli.md`                                                                                                                                                              |
| Szkielet frontendu         | artifact „Front aplikacji PROMT” – klikalna makieta wszystkich ekranów                                                                                                                          |

### Co zmienia się względem wersji 1.1

| Wersja 1.1                                                                   | Wersja 2.0                                                                                                                          |
|------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------|
| Tylko modele danych backendu, tylko PostgreSQL                               | Cały produkt: frontend, API, logika, **trzy warianty bazy**                                                                         |
| Warianty obiektowo-relacyjny i MongoDB „w kolejnym etapie”, bez architektury | Architektura heksagonalna od początku: domena i porty wspólne, po jednym adapterze na każdą z trzech baz                            |
| Role przykładowe (admin, PM, członek, obserwator)                            | Hierarchia ról ustalona przez zespół: Obserwator → Użytkownik → PM → Dyrektor projektu → Dyrektor organizacji, plus administratorzy |
| Szablony zadań obowiązkowe albo opcjonalne                                   | Każdy szablon jest obowiązkowy; zadania finansowania = kopie szablonów + zadania dodatkowe                                          |
| Brak wymagań dla widoków                                                     | Przegląd projektu (dashboard), oś czasu, zespół jako graf, porównanie osób, raporty PDF/CSV, motyw ciemny                           |

### Co zmienia się względem wersji 2.0

| Wersja 2.0                                                                                          | Wersja 2.1                                                                                                                                                                                                                                                                      |
|-----------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Szkielet `backend/app/` pusty, aplikacja niezarejestrowana                                          | `app` w `INSTALLED_APPS`, kontener zależności działa, moduł `organization` ma 3 przypadki użycia i endpointy; `backend/api` odłączone                                                                                                                                           |
| Jedna warstwa na całą aplikację (`domain/`, `service/`, `ports/`, `adapter/api`, `adapter/spi/...`) | **Moduły domenowe** (`organization`, `access`, `activity`, `shared`, kolejne), każdy z warstwami `core/domain`, `core/application`, `core/ports/{api,spi}`, `adapter/inbound/django`, `adapter/outbound/{relational_db,object_relational_db,nonrelational_db}` (rozdz. 6.1, 12) |
| Porty nazwane `…Repository`                                                                         | Port = `…Port` (`Protocol` w `core/ports/spi`), implementacja adaptera = `…Repository` (6.3)                                                                                                                                                                                    |
| Format błędów API nieokreślony                                                                      | Błędy domenowe (`DomainError` z `kind` i `code`) zamieniane centralnie na odpowiedź `{code, detail, params}` (rozdz. 9)                                                                                                                                                         |
| Modele w `backend/api/models/` jako materiał                                                        | Modele przenoszone sukcesywnie do `<moduł>/adapter/outbound/relational_db/models/`; 9 z 22 już przeniesionych (stan w 1, 6.6)                                                                                                                                                   |

---

## Spis treści

1. [Podsumowanie](#1-podsumowanie)
2. [Opis produktu](#2-opis-produktu)
3. [Role i uprawnienia](#3-role-i-uprawnienia)
4. [Wymagania funkcjonalne](#4-wymagania-funkcjonalne)
5. [Interfejs użytkownika](#5-interfejs-u%C5%BCytkownika)
6. [Architektura heksagonalna i trzy warianty bazy](#6-architektura-heksagonalna-i-trzy-warianty-bazy)
7. [Model danych](#7-model-danych)
8. [Procesy biznesowe (kryteria akceptacji dla wszystkich baz)](#8-procesy-biznesowe)
9. [Specyfikacja API](#9-specyfikacja-api)
10. [Zadania w tle, raporty i powiadomienia](#10-zadania-w-tle-raporty-i-powiadomienia)
11. [Wymagania niefunkcjonalne](#11-wymagania-niefunkcjonalne)
12. [Struktura projektu](#12-struktura-projektu)
13. [Strategia testów](#13-strategia-test%C3%B3w)
14. [Uruchomienie i środowisko](#14-uruchomienie-i-%C5%9Brodowisko)
15. [Plan etapów](#15-plan-etap%C3%B3w)
16. [Decyzje i otwarte kwestie](#16-decyzje-i-otwarte-kwestie)
17. [Słownik](#17-s%C5%82ownik)

---

## 1. Podsumowanie

**PROMT** to wieloorganizacyjna aplikacja webowa do planowania i rozliczania projektów finansowanych z różnych źródeł
(granty, sponsoring, darowizny, środki własne). Łączy w jednym miejscu zadania, etapy, zespół, czas pracy, finansowania
z ich wymogami i budżet.

Najważniejsza zasada projektu: **ten sam produkt działa na trzech typach bazy danych** – relacyjnej,
obiektowo-relacyjnej i dokumentowej (NoSQL). Backend ma **architekturę heksagonalną**: domena, przypadki użycia i porty
są wspólne, a każda baza ma własny adapter. Frontend i API nie wiedzą, która baza działa. Dzięki temu można uczciwie
porównać trzy paradygmaty na identycznych danych i identycznych operacjach.

### Kluczowe możliwości

- **Organizacje i członkowie** – konto jedno na osobę, członkostwo w wielu organizacjach, profil służbowy per
  organizacja.
- **Role i grupy** – hierarchia ról z dostępem kaskadowym (organizacja → projekt), grupy z podgrupami, grupa „Kontroler
  finansowy”.
- **Przegląd projektu (dashboard)** – kondycja projektu, postęp etapów, wykresy zadań, czas pracy, finansowania z
  budżetem.
- **Zadania** – podzadania, checklisty, przypisania wielu osób, pula grupy, lista z filtrami, Kanban.
- **Oś czasu** – przybliżanie i przesuwanie w poziomie, tworzenie zadania przez zaznaczenie zakresu, przeciąganie zadań
  bez terminu na oś.
- **Zespół** – graf organizacji, grup i osób; porównanie obciążenia dwóch osób.
- **Finansowania** – szablony wymogów, automatyczne zadania po podpięciu do projektu, zadania dodatkowe, budżet i
  wydatki.
- **Raporty** – raport projektu w PDF, eksport list do CSV.
- **Historia i powiadomienia** – dziennik zdarzeń tylko do dopisywania, powiadomienia w aplikacji, przypomnienia o
  terminach.
- **Interfejs** – gotowe komponenty zamiast ręcznego CSS, motyw ciemny obowiązkowo, teksty gotowe do tłumaczenia (PL,
  potem EN).

### Stan na dziś

| Warstwa                  | Stan                                                                                                                                                                                                                                                                                        |
|--------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Frontend                 | **Szkielet gotowy jako artifact** (makieta wszystkich ekranów z danymi w pamięci). Do przeniesienia do React + TypeScript w `frontend/`.                                                                                                                                                    |
| Architektura             | `backend/app/` zarejestrowane w `INSTALLED_APPS` (`app.apps.ApplicationConfig`); `DependenciesContainer` tworzony w `ready()`; moduł `shared` (błędy, `ErrorKind` → HTTP, bazowe porty i mappery, `UNSET`). Na razie brak `UnitOfWork`, `import-linter` i wyboru `DATA_BACKEND`.            |
| Backend (API, logika)    | Moduł `organization`: założenie organizacji, zmiana ustawień, dodanie członka (`POST /api/organizations/`, `PATCH …/settings/`, `POST …/members/`) – z uwierzytelnianiem i uprawnieniami, jeszcze bez transakcji. Moduł `access`: modele, logowanie (sesja + CSRF, `/api/access/…`), `PermissionEnum`, `Authorizer` i port `OrganizationAccessPort`. Moduł `activity`: modele i szkielet portów. |
| Baza relacyjna           | Przeniesione do `backend/app` 9 z 22 modeli (organizacja, członkostwo, grupy, konto, role, nadania ról, dziennik, powiadomienia); migracja `0001_initial` obejmuje tylko `organization` i `organization_member`. Pozostałe 13 modeli czeka w `backend/api/models/`.                         |
| Baza obiektowo-relacyjna | Tylko projekt (`obiektowo-relacyjny.md`).                                                                                                                                                                                                                                                   |
| Baza dokumentowa         | Projekt modelu pod architekturę heksagonalną (`nosql-mongodb-heksagonalny.drawio`).                                                                                                                                                                                                         |

---

## 2. Opis produktu

### 2.1 Problem

Organizacje realizujące projekty z finansowania zewnętrznego muszą jednocześnie pilnować trzech rzeczy: pracy zespołu,
wymogów każdego finansowania (raporty, terminy, obowiązkowe działania) i budżetu. Każde finansowanie ma inne procedury i
terminy. Ogólne narzędzia do zadań nie znają pojęcia finansowania, a arkusze nie pokazują, kto co robi i czy projekt
jest zagrożony.

Kierownik projektu potrzebuje przede wszystkim **widzieć stan projektu na wykresach**, a nie przeglądać listy. Osoba z
zarządu, która zagląda raz na jakiś czas, chce w kilka sekund zobaczyć, czy projekt idzie dobrze.

### 2.2 Rozwiązanie

Aplikacja, w której:

1. Organizacja zakłada projekty, dzieli je na etapy i zadania, przypisuje osoby i grupy.
2. Finansowanie definiuje swoje wymogi jako szablony zadań; po podpięciu do projektu wymogi stają się realnymi
   zadaniami.
3. Czas pracy i wydatki są rejestrowane przy zadaniach i finansowaniach, więc budżet i obciążenie liczą się same.
4. Każdy projekt ma przegląd z wykresami i wskaźnikiem kondycji, oś czasu i widok zespołu.
5. Dostęp wynika z ról nadanych osobie albo grupie, w organizacji albo w projekcie.

### 2.3 Zakres

**W zakresie 2.0:** wszystkie wymagania M i S z `docs/wymagania.md`, rozszerzone o ustalenia z rozdziałów 3–5 tego
dokumentu, na trzech wariantach bazy.

**Poza zakresem 2.0:** płatności, czat w czasie rzeczywistym, aplikacja mobilna, wiadomości wysyłane ręcznie
(FR-NOT-05), synchronizacja danych między wariantami bazy, praca jednej instancji na dwóch bazach naraz, animacje
dekoracyjne (np. „spadające klocki” przy ładowaniu – pomysł odłożony).

### 2.4 Urządzenia i przeglądarki

Tylko aplikacja webowa, responsywna od 360 px szerokości (NFR-UX-01). Główny układ projektowany dla ekranów ≥ 1280 px.
Aktualne wersje Chrome, Firefox, Edge i Safari (NFR-UX-05). Oś czasu i Kanban na ekranie dotykowym: przeciąganie
zastąpione wyborem z menu (zmień status, ustaw daty).

---

## 3. Role i uprawnienia

### 3.1 Zasady

- Uprawnienia są **sumą ról**: własnych, ról grup osoby i ról grup nadrzędnych (FR-ACC-06).
- Rolę nadaje się **osobie albo grupie**, **w całej organizacji albo w jednym projekcie** (FR-ACC-05).
- **Dostęp kaskadowy:** rola nadana w organizacji działa we wszystkich jej projektach; rola nadana w projekcie działa
  tylko w nim. Obserwator może więc widzieć całą organizację albo organizację ograniczoną do wybranych projektów.
- Rola to nazwany zestaw kodów uprawnień. Rolę identyfikuje jej `name` (unikalna w organizacji); rola nie ma pola
  `code`. Organizacja może tworzyć role własne (FR-ACC-02).
- Nikt nie nada roli z uprawnieniami, których sam nie ma, ani nie zmieni własnej roli (FR-ACC-07).
- **Usuwanie obiektów nadrzędnych** (projekt, finansowanie, grupa, rola) jest zarezerwowane dla Dyrektora organizacji i
  administratorów. Cel: kierownik projektu nie może przypadkowo „rozjechać” całego projektu.
- Serwer zawsze sprawdza uprawnienia; interfejs tylko ukrywa niedostępne akcje (FR-ACC-08).

### 3.2 Role wbudowane

Od najniższej:

| Rola (`name`)                                     | Kto to jest                                                    | Zakres                                                                                                                                                               |
|---------------------------------------------------|----------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Obserwator (`viewer`)                             | osoba przeglądająca, np. członek zarządu albo osoba z zewnątrz | tylko odczyt elementów, do których dostał dostęp (organizacja albo wybrane projekty)                                                                                 |
| Użytkownik (`member`)                             | pracownik realizujący zadania                                  | swoje zadania, czas pracy, checklisty, komentarze                                                                                                                    |
| Project Manager (`project_manager`)               | prowadzi projekt                                               | prawie wszystko w projekcie: zadania, etapy, przypisania, grupy, dodawanie osób, finansowania i budżet; **nie usuwa projektu**                                       |
| Dyrektor projektu (`project_director`)            | nadzoruje PM-ów, „właściciel” projektów                        | wszystko co PM w swoich projektach + nadawanie ról w projekcie (w tym PM), zamykanie i archiwizacja projektu; **bez dostępu do ustawień organizacji i bez usuwania** |
| Dyrektor organizacji (`organization_director`)    | kierownictwo organizacji                                       | wszystkie projekty organizacji, zakładanie projektów, **usuwanie** projektów i finansowań                                                                            |
| Administrator organizacji (`organization_admin`)  | administracja organizacji                                      | członkowie, zaproszenia, role, grupy, statusy, ustawienia organizacji                                                                                                |
| Administrator systemu (`user.is_staff`, nie rola) | operator platformy                                             | organizacje i konta w całej platformie, blokady                                                                                                                      |

Zakres Dyrektora projektu poza „nie usuwa i nie ma dostępu do organizacji” jest propozycją –
patrz [rozdz. 16, D2](#16-decyzje-i-otwarte-kwestie). Czy Dyrektor organizacji i Administrator organizacji to jedna
rola – D1.

### 3.3 Grupy z uprawnieniami

- Grupa ma grupę nadrzędną; podgrupa dziedziczy role grupy nadrzędnej (FR-ACC-04).
- Przy założeniu organizacji system tworzy grupy wbudowane:
    - **Administratorzy** – z rolą `organization_admin` (FR-ORG-02),
    - **Kontroler finansowy** – z rolą zawierającą uprawnienia finansowe w całej organizacji (odczyt i edycja
      finansowań, szablonów, wydatków, raport budżetu, eksport). Kontrolerem merytorycznym projektu pozostaje PM.
- Przy założeniu projektu system tworzy **grupę projektową** o nazwie „*nazwa organizacji* · *nazwa projektu*” (zamiast
  ogólnych nazw typu „Zespół produktu”). PM może tworzyć w niej podgrupy.

### 3.4 Katalog uprawnień

Kody są stałą listą w kodzie (`PermissionEnum`, `access/core/domain/enums/permission_enum.py`), nie tabelą. Każda rola
wbudowana jest zestawem tych kodów. `PermissionEnum` zawiera dziś tylko kody używane przez istniejące przypadki użycia
(`org.create`, `org.settings`, `member.manage`); pozostałe kody z tabeli dochodzą razem z przypadkami użycia.
`org.create` jest sprawdzany poza kontekstem organizacji, więc na razie ma go tylko superuser.
Każdy aktywny członek ma w swojej organizacji, niezależnie od ról, uprawnienia bazowe: odczyt i zmianę własnego
profilu służbowego (`organization.get_own_member_profile`, `organization.update_own_member_profile`; lista
`MEMBER_BASELINE_PERMISSIONS` w `access/core/domain/constants.py`).

| Obszar      | Kody                                                                                                                                                           |
|-------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Podgląd     | `project.view`, `task.view`, `funding.view`, `budget.view`, `team.view`, `report.view`                                                                         |
| Zadania     | `task.create`, `task.edit`, `task.delete`, `task.assign`, `task.plan` (daty, oś czasu), `checklist.edit`, `time.log`, `comment.create`, `comment.moderate`     |
| Projekt     | `project.create`, `project.edit`, `project.close`, `project.delete`, `milestone.manage`, `status.manage_project`, `group.manage_project`, `role.grant_project` |
| Finanse     | `funding.manage`, `funding.attach`, `template.manage`, `expense.manage`, `budget.export`                                                                       |
| Organizacja | `org.create`, `member.manage`, `role.manage`, `group.manage`, `status.manage`, `org.settings`                                                                  |

### 3.5 Macierz ról

| Funkcja                                                          | Obserwator | Użytkownik | PM | Dyr. projektu | Dyr. organizacji | Admin organizacji |
|------------------------------------------------------------------|------------|------------|----|---------------|------------------|-------------------|
| Podgląd projektów, zadań, dashboardów (w zakresie dostępu)       | ✔         | ✔         | ✔ | ✔            | ✔               | ✔                |
| Własny profil służbowy (e-mail, telefon, stanowisko, avatar)     | ✔         | ✔         | ✔ | ✔            | ✔               | ✔                |
| Własne zadania, czas pracy, checklisty, komentarze               |            | ✔         | ✔ | ✔            | ✔               | ✔                |
| Tworzenie i edycja zadań, przypisywanie, planowanie na osi czasu |            |            | ✔ | ✔            | ✔               | ✔                |
| Etapy, statusy projektu, grupy projektowe, dodawanie osób        |            |            | ✔ | ✔            | ✔               | ✔                |
| Finansowania, szablony, wydatki, budżet                          |            |            | ✔ | ✔            | ✔               | ✔                |
| Nadawanie ról w projekcie (do PM włącznie)                       |            |            |    | ✔            | ✔               | ✔                |
| Zamykanie i archiwizacja projektu                                |            |            |    | ✔            | ✔               | ✔                |
| Zakładanie projektu                                              |            |            | ✔ | ✔            | ✔               | ✔                |
| **Usuwanie** projektu, finansowania, grupy, roli                 |            |            |    |               | ✔               | ✔                |
| Członkowie, role, grupy i ustawienia organizacji                 |            |            |    |               |                  | ✔                |

PM nadaje w swoim projekcie role Obserwator i Użytkownik. Administrator systemu ma dostęp do wszystkiego plus panel
platformy.

### 3.6 Kryteria akceptacji

- AK1: Obserwator z rolą w projekcie A nie widzi projektu B tej samej organizacji; z rolą w organizacji widzi oba.
- AK2: PM nie może usunąć projektu (API zwraca 403, przycisku nie ma w interfejsie).
- AK3: Osoba w podgrupie grupy „Kontroler finansowy” edytuje wydatki w każdym projekcie organizacji.
- AK4: Próba nadania roli z uprawnieniem, którego nadający nie ma → 403.
- AK5: Kryteria AK1–AK4 przechodzą na każdym z trzech wariantów bazy.

---

## 4. Wymagania funkcjonalne

Mapa ekranów odpowiada szkieletowi frontendu (artifact). Nazwy tras są robocze.

| Obszar                                                                                                                                     | Trasa               | Rozdział  |
|--------------------------------------------------------------------------------------------------------------------------------------------|---------------------|-----------|
| Przegląd organizacji                                                                                                                       | `/overview`         | 4.12      |
| Projekty                                                                                                                                   | `/projects`         | 4.2       |
| Finansowania                                                                                                                               | `/fundings`         | 4.8       |
| Zadania (Moje zadania i wszystkie)                                                                                                         | `/tasks`            | 4.4       |
| Czas pracy (karta tygodnia)                                                                                                                | `/time`             | 4.10      |
| Projekt: Przegląd · Zadania · Kanban · Etapy · Oś czasu · Zespół · Czas pracy · Finansowania · Budżet · Komentarze · Historia · Ustawienia | `/projects/:id/...` | 4.3–4.11  |
| Administracja: Członkowie · Grupy · Role · Statusy · Ustawienia · Dziennik                                                                 | `/admin/...`        | 4.1, 4.13 |

### 4.1 Organizacje, członkowie i grupy

- **Organizacja:** nazwa (nieunikalna), NIP (unikalny w systemie, gdy podany; pusty zapisywany jako NULL), identyfikator
  techniczny niezależny od obu. Ustawienia: strefa czasowa, waluta, nazwy 5 poziomów priorytetu, dni robocze
  (FR-ORG-07).
- **Użytkownik per organizacja:** jedno konto, osobne członkostwo z profilem służbowym (e-mail, telefon, stanowisko,
  avatar) w każdej organizacji. Przełącznik organizacji w nagłówku (FR-AUTH-05).
- **Członkowie organizacji** – jedna lista wszystkich członków, bez dzielenia na sekcje. Wyszukiwarka po imieniu,
  nazwisku, e-mailu i stanowisku; filtr po grupie i statusie członkostwa.
- **Gdzie jest osoba:** wybranie osoby z wyszukiwarki rozwija jej grupy, role i projekty.
- **Grupy** (Administracja → Grupy) – drzewo. Kliknięcie grupy pokazuje jej podgrupy i osoby. Filtrowanie i wyszukiwanie
  jak na liście członków.
- Statusy członkostwa, zaproszenia, blokady i ochrona ostatniego administratora – bez zmian względem FR-ORG-03…09.
- **Profil służbowy:** każdy aktywny członek zmienia swój profil w organizacji (e-mail służbowy, telefon, stanowisko,
  avatar); profil innych osób zmienia administrator. Imię i nazwisko należą do konta i zmienia się je w profilu konta.

### 4.2 Projekty

- Lista projektów z kafelkami: nazwa, właściciel, status, okres, pasek postępu, wskaźnik kondycji (4.3), główne
  finansowanie.
- Widok projektu: **nagłówek z osobą odpowiedzialną** (właściciel projektu z avatarem, po lewej stronie nagłówka) i
  zakładki z mapy ekranów.
- Statusy projektu: planowany, aktywny, zamknięty, anulowany, zarchiwizowany. Usuwanie wg 3.5.

### 4.3 Przegląd projektu (dashboard)

Pierwsza zakładka projektu. Cel: po dłuższej przerwie w kilka sekund zobaczyć, co się dzieje i czy jest dobrze. **Bez
komentarzy i bez historii** – te mają własne zakładki.

| Element               | Zawartość                                                                                                                                                                                              |
|-----------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Wskaźnik kondycji     | duży, kolorowy baner: „W porządku” / „Wymaga uwagi” / „Zagrożony” z listą przyczyn                                                                                                                     |
| Kafelki liczbowe      | postęp projektu (%), zadania w toku, zadania zaległe, godziny zarejestrowane vs szacowane, budżet wykorzystany (%), najbliższy termin etapu. Kliknięcie kafelka przenosi do listy zadań z tym filtrem. |
| Etapy                 | lista etapów z paskiem postępu (zrobione / wszystkie, bez anulowanych); kliknięcie rozwija zadania etapu                                                                                               |
| Zadania na wykresie   | rozkład zadań wg kategorii i statusu (odpowiednik Kanbanu jako wykres)                                                                                                                                 |
| Przepływ i wydajność  | zadania utworzone vs zamknięte w tygodniach; aktywność w dniach tygodnia; obciążenie osób (zadania w toku na osobę)                                                                                    |
| Czas pracy            | godziny w tygodniach, podział na osoby                                                                                                                                                                 |
| Finansowania i budżet | dla każdego finansowania projektu: alokacja, wydatki, pozostało, postęp zadań finansowania                                                                                                             |
| Oś czasu (podgląd)    | etapy i zadania w bieżącym miesiącu; kliknięcie otwiera pełną oś czasu                                                                                                                                 |

**Reguły kondycji** (progi w ustawieniach organizacji, wartości domyślne do potwierdzenia):

| Warunek                                                                                | Wynik        |
|----------------------------------------------------------------------------------------|--------------|
| etap po terminie z niezakończonymi zadaniami, budżet > 100% albo > 20% zadań zaległych | Zagrożony    |
| zadania zaległe > 0, budżet > 90% albo godziny > 110% szacowanych                      | Wymaga uwagi |
| żaden z powyższych                                                                     | W porządku   |

AK: wszystkie liczby dashboardu pochodzą z jednego endpointu (`/overview`) liczonego po stronie serwera; wynik jest
identyczny na trzech bazach dla tego samego zbioru danych.

### 4.4 Zadania i podzadania

- Pola zadania jak w FR-TASK-01; priorytet 1–5 z nazwami z ustawień organizacji.
- **Podzadania:** kliknięcie zadania na liście rozwija jego podzadania (wiele poziomów, bez cykli). Podzadanie jest
  pełnym zadaniem (ma własne osoby, czas, status).
- **Osoba odpowiedzialna:** na liście, karcie Kanbanu i pasku osi czasu avatar przypisanej osoby jest po lewej stronie
  (przy wielu osobach – pierwsza i licznik „+N”).
- **Kafelki-filtry nad listą:** Wszystkie · Moje · Zaległe · W toku · Bez terminu. Kliknięty kafelek jest podświetlony i
  filtruje listę; ponowne kliknięcie zdejmuje filtr.
- **Panel filtrów z boku:** priorytety i statusy jako przełączane etykiety, etap, grupa, osoba, finansowanie, zakres
  terminów; pod filtrami małe wykresy dla przefiltrowanego zbioru (liczba wg statusu i priorytetu).
- **Szczegóły zadania** otwierają się w **panelu bocznym** (szybki podgląd bez opuszczania listy, osi czasu czy
  Kanbanu): opis, osoby, daty, podzadania, checklisty z postępem, czas, załączniki, komentarze, historia zadania.
- Pula grupy, przypisania z datą rozpoczęcia i zakończenia pracy, zaległość – wg FR-TASK-04, 05, 10.
- **Kategoria i status:** zadanie zawsze ma jedną z 4 kategorii, a dokładniejszy status (etykieta w tej kategorii)
  może być pusty. Nowe zadanie dostaje status domyślny organizacji,
  zawsze z kategorii „do zrobienia”.
- **Brak wybranego statusu:** zadanie po usunięciu jego statusu zostaje w swojej kategorii, ale ma „Brak wybranego
  statusu” z podpowiedzią, jaki był poprzedni: jest na samej górze listy, a pasek nad listą pokazuje liczbę takich zadań
  z linkiem do nich i znika, gdy nie ma żadnego. Zadania zrobione i anulowane zachowują swój status.
- **Usunięcie statusu domyślnego:** okienko ostrzega, że to status domyślny, i proponuje następny: pierwszy aktywny
  z kategorii „do zrobienia”. Po potwierdzeniu nowy status staje się domyślny, a stary
  jest usuwany. Gdy nie ma czym go zastąpić, nie da się go usunąć, więc organizacja nie zostaje bez statusu domyślnego.
- Podzadanie należy do tego samego projektu co zadanie nadrzędne; można je przenieść pod inne zadanie, ale nie pod nie
  samo ani pod jego podzadanie.
- Zakończenie zadania z otwartymi podzadaniami jest dozwolone, ale z ostrzeżeniem, ile ich jest.
- Usunięcie zadania usuwa też jego podzadania, z ostrzeżeniem, ile ich jest. Zadania z zarejestrowanym czasem (własnym
  albo w podzadaniu) nie można usunąć, tylko anulować; jego czas dalej liczy się w raportach.
- W projekcie zamkniętym, anulowanym lub zarchiwizowanym zadania są tylko do odczytu.
- Zadanie zapamiętuje, kto je utworzył (Z11).
- Usunięcie zadania utworzonego z szablonu finansowania wymaga uzasadnienia (P9).

### 4.5 Kanban

- Kolumny = 4 kategorie statusów, sekcje = statusy widoczne w projekcie (FR-TASK-07).
- Zadanie bez wybranego statusu zostaje w kolumnie swojej kategorii, w sekcji „Brak wybranego statusu”; sekcja jest
  widoczna tylko wtedy, gdy są takie zadania.
- Przeciągnięcie karty zmienia status (zapis w historii, powiadomienia – P5).
- Karta: tytuł, lewy pasek koloru priorytetu, avatar osoby, termin (czerwony, gdy zaległe), postęp checklisty.
- Te same filtry co lista zadań.

### 4.6 Oś czasu

Najważniejszy widok planowania; ma pokazywać na bieżąco, co dzieje się teraz.

- **Nawigacja:** przybliżanie i oddalanie (kółko myszy, gest), przesuwanie **w lewo i w prawo** (przeciągnięcie tła)oraz
  w górę i w dół między wierszami. Przyciski skali: **Dzień** (z podziałką godzinową), **Tydzień**, **Miesiąc** (z
  podziałką na dni), oraz **Dziś**.
- **Wiersze:** przełącznik „według osób” / „według etapów”.
- **Etapy** jako zakresy w tle; kliknięcie etapu rozwija listę jego zadań.
- **Kolory paska zadania:** lewy pasek = priorytet (od krytycznego do najniższego), tło = status (kolor statusu z
  ustawień).
- **Tworzenie zadania z osi:** zaznaczenie zakresu (kliknij i przeciągnij po pustym miejscu) otwiera okno szybkiego
  tworzenia z wypełnionymi datami i – w widoku „według osób” – przypisaną osobą. Bez osobnego przycisku „Dodaj zadanie”.
- **Zadania bez terminu:** pod osią lista kafelków „Do zaplanowania” (zadania bez dat, także przypisane, którym osoba
  musi ustawić daty). Przeciągnięcie kafelka na oś ustawia daty (i osobę w widoku „według osób”).
- **Zmiana terminu:** przeciągnięcie paska przesuwa daty, rozciągnięcie krawędzi zmienia początek albo koniec. Zapis w
  historii jako `rescheduled`.
- Obserwator i Użytkownik bez `task.plan` widzą oś tylko do odczytu.

AK: utworzenie zadania przez zaznaczenie zakresu 10–14 listopada daje zadanie z `start_date = 10.11`,`due_date = 14.11`;
przeciągnięcie kafelka bez terminu na oś zapisuje daty jednym żądaniem `PATCH`.

### 4.7 Zespół

- **Graf zespołu:** organizacja → grupy → podgrupy → osoby, jako interaktywne drzewo albo graf (zwijanie gałęzi,
  przybliżanie, kliknięcie osoby otwiera jej kartę). W projekcie graf zaczyna się od grupy projektowej.
- **Wyszukiwanie osoby** podświetla jej miejsca w grafie.
- **Porównanie osób:** zaznaczenie dwóch (do czterech) osób pokazuje ich karty obok siebie: zadania zrobione / w toku /
  zaległe, godziny w wybranym okresie vs szacowane, wykres porównawczy. Cel: wyrównanie obciążenia – od razu widać, że
  jedna osoba ma 60 zadań w toku, a druga 1.
- Lista członków projektu z rolami w projekcie (FR-PRJ-06).

### 4.8 Finansowania

**Moduł organizacji (`/fundings`):**

- Lista finansowań: typ (grant, sponsoring, darowizna, wewnętrzne), nazwa, grantodawca, program, numer umowy, kwota i
  waluta, okres, termin raportowania.
- Szczegóły finansowania: opis, **szablony zadań** (wymogi), projekty, do których jest podpięte, zarejestrowany czas.
- **Każdy szablon jest obowiązkowy.** Nie ma szablonów opcjonalnych; działania nieobowiązkowe PM dodaje jako zwykłe
  zadania.
- Szablon ma te same pola i nazwy co zadanie (tytuł, opis, kategoria, status, priorytet, szacowany czas), a zamiast
  terminu liczbę dni od podpięcia. Zadanie utworzone po podpięciu finansowania jest jego kopią. Szablon bez statusu
  daje zadanie z „Brakiem wybranego statusu” (4.4) w kategorii szablonu, domyślnie „do zrobienia”.
- Zmiana szablonu nie zmienia zadań już utworzonych w projektach.

**Zakładka projektu „Finansowania”:**

- Lista finansowań podpiętych do projektu (alokacja: okres i kwota, finansowanie główne). Kliknięcie finansowania
  rozwija jego zawartość.
- W rozwiniętym finansowaniu dwa przełączane widoki:
    - **Szablony** – wymogi finansowania (tylko do odczytu, z informacją, które zadanie z niego powstało),
    - **Zadania** – wszystkie realne zadania tego finansowania w projekcie: **kopie szablonów** (oznaczone „z szablonu”)
      i **zadania dodatkowe**, które PM podpiął do finansowania, bo są potrzebne do spełnienia wymogu (np. wymóg
      „transmisja wydarzenia” → zadanie dodatkowe „zakup kamery”).
- Status zadania ustawia się od razu na tej liście: odpowiedź z zadaniami finansowania zawiera też statusy do wyboru.
- Z tego widoku edytuje się zadania (kopie), nie szablony.
- Pod listą: postęp zadań finansowania, budżet (alokacja, wydatki, pozostało), czas pracy.

AK: podpięcie finansowania z 3 szablonami tworzy w projekcie 3 zadania widoczne w widoku „Zadania” z oznaczeniem „z
szablonu”; zadanie utworzone ręcznie z wybranym finansowaniem projektu pojawia się w tym samym widoku bez oznaczenia.

### 4.9 Budżet i wydatki

- Wydatek: typ (podróże, szkolenia, usługi zewnętrzne, sprzęt, inne), kwota, waluta, data, numer dokumentu, opis,
  opcjonalnie zadanie, skan dokumentu (limit 50 MB).
- Wydatek jest kosztem własnym projektu albo jest rozliczany z finansowania projektu (FR-COST-02).
- Raport budżetu: alokacja, wydatki, pozostało – dla finansowania i dla projektu; wykres wydatków w czasie i wg typu.
- Waluta wydatku rozliczanego z finansowania = waluta finansowania (walidacja w serwisie).

### 4.10 Czas pracy

- Wpis: data, godziny, opcjonalnie godziny od–do, opis; tylko osoba przypisana do zadania (FR-TIME-01, 02).
- Karta tygodnia osoby (`/time`): dni × zadania (FR-TIME-03).
- Zakładka projektu „Czas pracy”: według osób, według finansowania, według zadań; porównanie z czasem szacowanym,
  wykresy.

### 4.11 Checklisty, komentarze, załączniki, historia

Bez zmian względem `docs/wymagania.md` (FR-CHK, FR-COL, FR-HIST, FR-NOT): kilka checklist w zadaniu z kolejnością
punktów i osobą odpowiedzialną, wątki komentarzy w zadaniu i projekcie, załączniki do zadań, komentarzy i wydatków,
historia zadania, projektu i organizacji, powiadomienia z licznikiem nieprzeczytanych.

### 4.12 Przegląd organizacji

Strona startowa po zalogowaniu (`/overview`), dla osób z dostępem do wielu projektów (np. Dyrektor organizacji,
Obserwator z zarządu):

- kafelki projektów z kondycją i postępem (kliknięcie → przegląd projektu),
- finansowania organizacji z budżetem (alokacje, wydatki, pozostało),
- czas pracy organizacji w tygodniach,
- zadania zaległe we wszystkich dostępnych projektach,
- najbliższe terminy etapów i raportowania finansowań.

Widoczne są tylko projekty z zakresu dostępu osoby.

### 4.13 Raporty i eksport

- **Raport projektu (PDF)** – generowany na żądanie dla wybranego okresu: dane projektu, kondycja, etapy z postępem,
  zadania zrobione w okresie i zaległe, czas pracy, finansowania i budżet, wykresy z dashboardu. Dostępny z przeglądu
  projektu (przycisk „Raport”).
- **Eksport CSV** – z listy zadań (z aktywnymi filtrami), czasu pracy i wydatków.
- Uprawnienie `report.view` (PDF) i `budget.export` (CSV z kwotami).

### 4.14 Administracja

- Organizacji: członkowie (zaproszenia, statusy, profil, blokada konta), grupy, role (własne i wbudowane), statusy zadań
  (4 kategorie, kolor, kolejność, domyślny), ustawienia (w tym progi kondycji), dziennik zdarzeń z filtrami.
- Systemu: lista organizacji i kont, blokowanie, zakładanie organizacji (FR-ADM-01).

---

## 5. Interfejs użytkownika

### 5.1 Szkielet z artifactu

Artifact „Front aplikacji PROMT” jest **wzorcem układu, nawigacji i zachowania** ekranów, a nie kodem produkcyjnym.
Frontend w `frontend/` powstaje od nowa w React + TypeScript, ekran po ekranie według makiety, z danymi z API.

Zasady przeniesienia:

- Ekran jest gotowy, gdy ma odpowiednik każdej akcji z makiety i działa na prawdziwym API.
- Ręcznie pisany CSS z makiety **nie jest przenoszony**. Interfejs korzysta z gotowych komponentów, dostosowywanych
  tylko motywem i klasami.
- Rozwiązania z makiety, które zespół odrzucił (np. drugi układ szczegółów zadania), nie są przenoszone.

### 5.2 Technologia frontendu

| Obszar                 | Wybór                                            | Uzasadnienie                                                                                            |
|------------------------|--------------------------------------------------|---------------------------------------------------------------------------------------------------------|
| Komponenty             | **shadcn/ui** (Radix + Tailwind)                 | darmowe, dostępne (klawiatura, ARIA), pasują do Tailwind już używanego w repo                           |
| Wykresy i graf zespołu | **ECharts** (`echarts-for-react`)                | już w zależnościach; ma wykresy, drzewa i grafy. `recharts` do usunięcia (jedna biblioteka)             |
| Oś czasu               | **vis-timeline**                                 | już w zależnościach; obsługuje przybliżanie, przesuwanie, zaznaczanie zakresu i przeciąganie z zewnątrz |
| Kanban                 | **@hello-pangea/dnd**                            | już w zależnościach                                                                                     |
| Stan i dane            | Redux Toolkit + RTK Query, react-hook-form + zod | bez zmian                                                                                               |
| Tłumaczenia            | **react-i18next** (nowa zależność)               | teksty poza komponentami od pierwszego ekranu, PL domyślnie                                             |

### 5.3 Wygląd

- **Motyw ciemny obowiązkowy**, jasny dostępny; domyślnie wg ustawień systemu, wybór zapamiętany w przeglądarce. Oba
  motywy spełniają kontrast WCAG 2.1 AA.
- **Kolory jako tokeny motywu**, nie wartości wpisane w komponentach. Paleta priorytetów (5 poziomów) i kolory statusów
  (z ustawień organizacji) muszą być czytelne w obu motywach.
- **Paski postępu** wszędzie, gdzie jest postęp: projekt, etap, finansowanie, checklista.
- **Wykresy są mile widziane** – statystyki na dashboardach, w zespole, czasie pracy i budżecie.
- **Kafelki liczbowe są klikalne** i działają jak filtry (podświetlenie aktywnego).
- Każda operacja zapisu daje potwierdzenie albo czytelny błąd (NFR-UX-04).

---

## 6. Architektura heksagonalna i trzy warianty bazy

### 6.1 Warstwy

Backend ma architekturę heksagonalną (porty i adaptery): w środku jest domena i przypadki użycia, które nie wiedzą nic o
bazie ani o HTTP. Świat zewnętrzny łączy się z nimi wyłącznie przez **porty** (interfejsy), a **adaptery** te porty
implementują. Aplikacja `backend/app/` jest podzielona na **moduły domenowe** (6.6); każdy moduł ma ten sam układ
warstw. Szczegółowy opis w standardzie ASD-STE100: `docs/architektura-backendu.md`.

```
                    React SPA
                        │ HTTP/JSON
                        ▼
  <moduł>/adapter/inbound/django ── DRF: widoki, serializery → commands/queries, urls.py
                        │ wywołuje execute(command/query)
                        ▼
  <moduł>/core/ports/api ────────── porty wejściowe (Protocol) + komendy / zapytania (dataclass)
                        │ implementuje
  <moduł>/core/application ──────── przypadki użycia (P1–P12 i zapytania widoków)
                        │ używa
  <moduł>/core/domain ───────────── encje (frozen dataclass), obiekty wartości, błędy domenowe
                        │ korzysta z
                        ▼
  <moduł>/core/ports/spi ────────── porty repozytoriów agregatów (Protocol), UnitOfWork, zapytania raportowe
                        │ implementują
       ┌────────────────┼──────────────────────────┐
       ▼                ▼                          ▼
  adapter/outbound/ adapter/outbound/         adapter/outbound/
  relational_db     object_relational_db      nonrelational_db
  Django ORM:       psycopg + ręczny SQL      PyMongo
  models, mappers,  PostgreSQL (typy, ENUM,   MongoDB, replica set
  repositories      domeny, dziedziczenie)    (11 kolekcji + counters)

  app/apps.py (ApplicationConfig.ready) → app/dependencies_container.py – składa zależności przy starcie
  app/shared – błędy (ApplicationError, DomainError, ErrorKind), bazowe porty i mappery, exception_handler
```

Przepływ żądania na przykładzie założenia organizacji: widok `OrganizationView` → `CreateOrganizationDeserializer`tworzy
`CreateOrganizationCommand` → `CreateOrganizationUseCase.execute()` buduje encję `Organization` (walidacja NIP w
obiekcie wartości `OrganizationTaxId`) i sprawdza unikalność NIP przez `OrganizationPort` → `OrganizationRepository`
zapisuje model Django przez `OrganizationMapper` → widok zwraca 201.

### 6.2 Zasady

- **Reguła zależności:** `core/` żadnego modułu nie importuje z zewnątrz (brak Django, DRF, psycopg, PyMongo ani
  `adapter/`). Zależności wskazują tylko do środka. Moduł może używać portu innego modułu (np.
  `AddOrganizationMemberUseCase` używa `UserPort` z `access`), ale nie jego adapterów. Regułę pilnuje automatycznie
  `import-linter` w CI (nowa zależność deweloperska: kontrakt importów sprawdzany przy każdym PR).
- **Encje domeny** to czysty Python (`@dataclass(frozen=True, slots=True)`), identyfikatory `int`. Niezmienniki
  sprawdzają w `__post_init__` encje i obiekty wartości (np. suma kontrolna NIP w `OrganizationTaxId`, co najmniej 3
  poziomy priorytetu w `OrganizationSettings`). Kontraktem portów są encje i komendy / DTO – nigdy `QuerySet`, wiersz
  psycopg ani surowy dokument BSON.
- **Błędy:** każdy błąd reguły to podklasa `DomainError` z polami `kind` (`invalid`, `not_found`, `conflict`,
  `not_authorized`, `forbidden`) i stabilnym `code` (np. `organization.member_already_exists`); adapter wejściowy nie
  łapie ich ręcznie.
- **Adapter wejściowy** (`adapter/inbound/django`): deserializer DRF waliduje format danych i tworzy komendę; widok
  wywołuje `execute(command)` i serializuje wynik. Nie używa `ModelSerializer` na encjach domeny, bo działa on tylko z
  ORM. Aktualizacje częściowe oznaczają pola nieprzesłane wartością `UNSET`.
- **Adapter wyjściowy** (`adapter/outbound/relational_db`): model Django (`app_label = "app"`, `db_table` z diagramu),
  mapper model ↔ encja (`BaseMapper`) i repozytorium implementujące port. Ograniczenia bazy (`CheckConstraint`,
  `UniqueConstraint`) zostają w modelu.
- **Jedna instancja = jeden wariant bazy.** `dependencies_container` wybiera implementacje portów `spi`; dziś jedynym
  zestawem jest słownik `RELATIONAL_DB_REPOSITORIES`, docelowo wybór na podstawie zmiennej `DATA_BACKEND` =
  `relational` | `object_relational` | `nonrelational`. Nie ma mieszania wariantów ani synchronizacji danych między
  nimi.
- **Konto i logowanie zostają w Django i PostgreSQL we wszystkich wariantach:** `user` (`AUTH_USER_MODEL`), sesje, panel
  admina. Warianty różnią się danymi domeny. W MongoDB są tylko odwołania `user_id` i kopia
  `display_name`.
- **Te same identyfikatory w każdej bazie:** `bigint` w PostgreSQL, `_id: long` w MongoDB, nadawane przez port
  `IdGenerator` (sekwencje w PostgreSQL, kolekcja `counters` w MongoDB, przy wsadach rezerwacja zakresu). Dzięki temu
  testy portów, adresy API i seed są identyczne dla trzech baz.
- **Logika i reguły są w serwisach i domenie**, więc działają tak samo na każdej bazie: izolacja organizacji,
  uprawnienia, statusy widoczne w projekcie, ochrona ostatniego administratora, waluta wydatku, `PROTECT` / `CASCADE` /
  `SET_NULL` tam, gdzie baza nie ma kluczy obcych. Ograniczenia w bazie (FK, CHECK, walidator `$jsonSchema`) są
  dodatkową ochroną, nie jedynym miejscem reguły.
- **Transakcje** przez port `UnitOfWork`: `transaction.atomic` (relacyjny), transakcja psycopg (obiektowo-relacyjny),
  `ClientSession.with_transaction` (MongoDB – wymaga replica setu, w Dockerze jednowęzłowego `rs0`).
- **Blokada optymistyczna:** korzenie agregatów z tablicami mają `version`; zapis `updateOne({_id, version})` z `$inc`,
  brak trafienia = konflikt współbieżności (409). Dla zgodności portu ta sama kolumna jest w obu wariantach PostgreSQL.
- **Izolacja organizacji:** każdy dokument domeny ma `organization_id` i jest on na początku każdego indeksu; bazowa
  klasa repozytorium zawsze dokłada filtr organizacji. W PostgreSQL ten sam warunek dokłada bazowe repozytorium
  adaptera.
- **Uprawnienia:** efektywne role osoby w projekcie to jedna operacja portu i jedno zapytanie na każdej bazie (w MongoDB
  jeden potok `members → $lookup groups → $lookup przodków`), zgodnie z NFR-PERF-03.

### 6.3 Porty

**`core/ports/api` – przypadki użycia** (wejście do aplikacji): jeden port (`Protocol` z metodą `execute(command)`) na
przypadek użycia, np. `CreateOrganizationPort`, `UpdateOrganizationSettingsPort`, `AddOrganizationMemberPort`. Obejmują
procesy P1–P12 z rozdz. 8 oraz zapytania widoków: przegląd projektu i organizacji, oś czasu, Kanban, lista zadań z
filtrami, graf zespołu, porównanie osób, raporty czasu i budżetu, historia, raport PDF i eksport CSV.

**`core/ports/spi` – wyjście do danych.** Jeden agregat domeny = jeden port repozytorium (w MongoDB = jeden dokument).
Konwencja nazw: port `<Agregat>Port` w module agregatu, implementacja `<Agregat>Repository` w każdym adapterze
wyjściowym. Adaptery relacyjne rozkładają agregat na tabele.

| Port                     | Moduł             | Agregat i jego części                                                                                     | Stan                            |
|--------------------------|-------------------|-----------------------------------------------------------------------------------------------------------|---------------------------------|
| `OrganizationPort`       | `organization`    | organizacja z ustawieniami, statusami i rolami organizacji                                                | jest (organizacja i ustawienia) |
| `OrganizationMemberPort` | `organization`    | członkostwo z profilem służbowym, przynależnością do grup i nadaniami ról; wyszukiwanie; efektywne role   | jest (`exists`, `create_obj`)   |
| `MemberGroupPort`        | `organization`    | grupa z hierarchią (przodkowie), grupy projektowe                                                         | do zrobienia                    |
| `UserPort`               | `access`          | konto (tylko odczyt z domeny)                                                                             | jest (`get_id_by_email`)        |
| `ProjectPort`            | nowy moduł        | projekt z etapami, podpięciami finansowań i statusami projektu                                            | do zrobienia                    |
| `FundingPort`            | nowy moduł        | finansowanie z szablonami zadań                                                                           | do zrobienia                    |
| `TaskPort`               | nowy moduł        | zadanie z przypisaniami, checklistą i załącznikami; podzadania, pula grupy                                | do zrobienia                    |
| `TimeEntryPort`          | nowy moduł        | wpisy czasu, karta tygodnia                                                                               | do zrobienia                    |
| `CommentPort`            | nowy moduł        | wątki komentarzy z załącznikami                                                                           | do zrobienia                    |
| `ExpensePort`            | nowy moduł        | wydatki z załącznikami                                                                                    | do zrobienia                    |
| `ActivityLogPort`        | `activity`        | dziennik zdarzeń – adapter nie ma operacji update ani delete                                              | do zrobienia                    |
| `NotificationPort`       | `notification`    | skrzynka odbiorcy (członek organizacji), nieprzeczytane                                    | gotowy (relacyjny)              |
| `UnitOfWork`             | `shared`          | transakcja obejmująca wiele repozytoriów                                                                  | do zrobienia                    |
| `ReportQueries`          | `shared` / moduły | agregaty tylko do odczytu: dashboardy, kondycja, porównanie osób, sumy czasu i budżetu, dane do PDF i CSV | do zrobienia                    |

`ReportQueries` to propozycja tego dokumentu (patrz D8). Agregaty dashboardów liczy się w każdej bazie inaczej (SQL
`GROUP BY`, potok agregacji MongoDB na skopiowanych polach), więc to osobny port, a nie metody repozytoriów. To też
jeden z głównych punktów porównania baz.

### 6.4 Ograniczenia każdej bazy i jak je obchodzimy

| Ograniczenie                                                                                                 | Rozwiązanie                                                                                                                                                                         |
|--------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Django ORM nie obsłuży MongoDB                                                                               | adapter `nonrelational` na PyMongo, poza `DATABASES`; mapuje dokument ↔ encję bez modeli Django. `django-mongodb-backend` odpada, bo zakłada klucze ObjectId                        |
| ORM nie obsłuży typów obiektowych i dziedziczenia PostgreSQL                                                 | adapter `object_relational` na psycopg i ręcznym SQL                                                                                                                                |
| MongoDB nie ma kluczy obcych ani `on_delete`                                                                 | spójność odwołań sprawdza serwis / adapter przy zapisie: `PROTECT` = `countDocuments` przed usunięciem, `CASCADE` / `SET_NULL` = `deleteMany` / `updateMany` w tej samej transakcji |
| Unikalność wewnątrz tablicy jednego dokumentu (nazwa roli, jeden domyślny status, jedno główne finansowanie) | indeks tego nie zapewni → reguła domeny + warunek w filtrze `updateOne`                                                                                                             |
| Limit 16 MB dokumentu                                                                                        | osadzane są tylko tablice ograniczone w domenie; dane rosnące bez końca (czas, komentarze, wydatki, historia, powiadomienia) to osobne kolekcje                                     |
| Kopie danych w MongoDB                                                                                       | tylko pola niezmienne lub rzadko zmieniane (`status_category`, `organization_id`, `display_name`, odwołania w `time_entries` i `expenses`), każda kopia ma wskazane źródło          |
| Typy                                                                                                         | `Decimal` ↔ `Decimal128`, data jako 00:00 UTC, plik jako klucz w magazynie plików                                                                                                   |

### 6.5 Schemat i migracje w każdym wariancie

| Wariant             | Definicja schematu                                                                                                   | Polecenie                                    |
|---------------------|----------------------------------------------------------------------------------------------------------------------|----------------------------------------------|
| Relacyjny           | migracje Django (konto i tabele Django + 22 tabele domeny)                                                           | `manage.py migrate`                          |
| Obiektowo-relacyjny | migracje Django dla konta + wersjonowane pliki SQL (typy, domeny, tabele, dziedziczenie) w osobnej bazie             | `manage.py migrate` + `manage.py migrate_or` |
| Dokumentowy         | migracje Django dla konta + kolekcje, walidatory `$jsonSchema` (`validationLevel: strict`), indeksy, TTL powiadomień | `manage.py migrate` + `manage.py init_mongo` |

Każde polecenie jest idempotentne i odtwarza schemat na pustej bazie (NFR-MAINT-05).

### 6.6 Moduły i przenoszenie modeli z `backend/api`

`backend/api` to poprzednia implementacja: jedna płaska aplikacja Django z regułami w modelach i widokami korzystającymi
bezpośrednio z ORM. Nie jest już w `INSTALLED_APPS`. Modele są z niej **przenoszone sukcesywnie** do modułów
`backend/app` i przy tym dostosowywane do diagramu i zmian Z1–Z14; reguły biznesowe z modeli trafiają do encji, obiektów
wartości i przypadków użycia. Po przeniesieniu wszystkich modeli i funkcji (w tym logowania) katalog `backend/api`
zostanie usunięty.

| Moduł                                                                   | Obszar                              | Modele                                                                                                                                                                        | Stan                                                                                        |
|-------------------------------------------------------------------------|-------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------|
| `organization`                                                          | organizacja, członkowie, grupy      | `Organization`, `OrganizationMember`, `MemberGroup`, `MemberGroupMember`                                                                                                      | przeniesione; 3 przypadki użycia i endpointy                                                |
| `access`                                                                | konto, role, nadania ról, logowanie | `User`, `Role`, `RoleAssignment`                                                                                                                                              | przeniesione; porty `UserPort`, `OrganizationAccessPort`; logowanie (sesja + CSRF) pod `/api/access/…` |
| `activity`                                                              | dziennik zdarzeń                    | `ActivityLog`                                                                                                                                                                 | przeniesione; lista wpisów i retencja                                                       |
| `notification`                                                          | powiadomienia                       | `Notification`                                                                                                                                                                | przeniesione; tworzenie powiadomienia i skrzynka członka                                    |
| `shared`                                                                | wspólne elementy                    | –                                                                                                                                                                             | błędy, `ErrorKind`, `BasePort`, `BaseMapper`, `UNSET`, `exception_handler`, `get_container` |
| nowe moduły (propozycja: `project`, `task`, `finance`, `collaboration`) | praca, finanse, współpraca          | `TaskStatus`, `Project`, `Milestone`, `Funding`, `ProjectFunding`, `TaskTemplate`, `Task`, `TaskAssignment`, `TimeEntry`, `ChecklistItem`, `Comment`, `Attachment`, `Expense` | w `backend/api/models/` – do przeniesienia                                                  |

Model jest przeniesiony, gdy: leży w `<moduł>/adapter/outbound/relational_db/models/`, jest wyeksportowany w
`app/models.py` i ujęty w migracji, ma encję domenową, mapper, port i repozytorium zarejestrowane w
`dependencies_container.py` oraz testy. Procedura krok po kroku: `docs/architektura-backendu.md`, rozdz. 11.

---

## 7. Model danych

### 7.1 Model logiczny (wspólny)

Wszystkie warianty przechowują te same dane logiczne:

| Obszar            | Encje                                                                                        |
|-------------------|----------------------------------------------------------------------------------------------|
| Ludzie i dostęp   | User, Organization, OrganizationMember, MemberGroup, MemberGroupMember, Role, RoleAssignment |
| Praca             | Project, Milestone, TaskStatus, Task, TaskAssignment, ChecklistItem, TimeEntry               |
| Finanse           | Funding, ProjectFunding, TaskTemplate, Expense                                               |
| Współpraca i ślad | Comment, Attachment, ActivityLog, Notification                                               |

Szczegóły pól, ograniczeń i kryteriów akceptacji wariantu relacyjnego: diagram `er-1-relacyjny.drawio` i specyfikacja
modeli z wersji 1.x tego dokumentu (`docs/old/PRD-promt-2.0.md`, rozdz. 4), z poprawkami z 7.3. Kryterium
„ValidationError” z wersji 1.x oznacza w `backend/app` błąd domenowy (`DomainError`) zgłaszany przez encję, obiekt
wartości albo przypadek użycia, a nie `full_clean()` modelu Django.

### 7.2 Odwzorowanie w wariantach

| Element logiczny                            | Relacyjny (22 tabele)        | Obiektowo-relacyjny                    | Dokumentowy (11 kolekcji + `counters`)                                                        |
|---------------------------------------------|------------------------------|----------------------------------------|-----------------------------------------------------------------------------------------------|
| Konto (`user`), sesje, admin                | PostgreSQL, Django           | PostgreSQL, Django                     | PostgreSQL, Django; w dokumentach tylko `user_id` i kopia `display_name`                      |
| Statusy, role organizacji                   | tabele `task_status`, `role` | tabele z ENUM `status_category_t`      | `organizations.statuses[]`, `organizations.roles[]`; statusy projektu w `projects.statuses[]` |
| Członkostwo w grupie                        | tabela łącząca               | `member_ids bigint[]`                  | `members.groups[]`                                                                            |
| Nadania ról                                 | `role_assignment`            | tabela z typem kontekstu               | `members.role_grants[]` / `groups.role_grants[]` (osoba albo grupa wynika z miejsca)          |
| Hierarchia grup                             | `parent_id`                  | `parent_id`                            | `parent_id` + kopia `ancestor_ids`                                                            |
| Etapy, podpięcia finansowań                 | tabele                       | tabele, `allocation daterange`         | `projects.milestones[]`, `projects.fundings[]`                                                |
| Szablony zadań                              | `task_template`              | tabela                                 | `fundings.templates[]`                                                                        |
| Przypisania, checklista, załączniki zadania | tabele                       | `checklist_item_t[]`, `attachment_t[]` | `tasks.assignments[]`, `tasks.checklist[]`, `tasks.attachments[]`                             |
| Kwota + waluta                              | dwie kolumny                 | `money_t`                              | `amount: {value: Decimal128, currency}`                                                       |
| Wspólne cechy projektu, etapu, zadania      | powtórzone kolumny           | dziedziczenie z `work_item`            | –                                                                                             |
| Historia, powiadomienia                     | tabele                       | tabele z `jsonb`                       | `activity_logs`, `notifications` (TTL)                                                        |
| Identyfikatory                              | sekwencje `bigint`           | sekwencje `bigint`                     | `_id: long` z `counters` (port `IdGenerator`)                                                 |

### 7.3 Zmiany schematu wynikające z tego PRD

Każda zmiana obowiązuje we **wszystkich trzech wariantach** (diagram relacyjny, `obiektowo-relacyjny.md`,
`nosql-mongodb.md`).

| #   | Zmiana                                                                                                             | Powód                                                                                               |
|-----|--------------------------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------|
| Z1  | `task_template.mandatory` – usunięte; każdy szablon obowiązkowy                                                    | ustalenie zespołu (4.8)                                                                             |
| Z2  | `task.from_template` bool – kopiowane przy tworzeniu zadania z szablonu                                            | ochrona zadań z szablonu nie może zależeć od żywego szablonu (`template_id` może zostać wyzerowane) |
| Z3  | odrzucone: bez `role.code`; rolę identyfikuje `role.name` (unikalna w organizacji)                                 | ustalenie zespołu (3.1)                                                                             |
| Z4  | `member_group.organization` NOT NULL, nowe `member_group.project_id` NULL                                          | izolacja; grupy projektowe (3.3)                                                                    |
| Z5  | `project_funding.allocated_amount`                                                                                 | budżet finansowania w projekcie (4.3, 4.8)                                                          |
| Z6  | `task_assignment.removed_at`                                                                                       | odpięcie osoby, która zarejestrowała czas                                                           |
| Z7  | `time_entry.work_date` NOT NULL, `started_at` NULL                                                                 | wpis „3 h we wtorek” bez wymyślania godziny                                                         |
| Z8  | `activity_log.project_id` (bez FK) + indeks                                                                        | historia projektu jednym zapytaniem                                                                 |
| Z9  | odrzucone w wariantach PostgreSQL: bez `notification.created_at`                                                   | data i retencja wynikają z wpisu w historii (`activity_id`), organizacja z odbiorcy (D7)            |
| Z10 | `organization_member.created_at`                                                                                   | data zaproszenia                                                                                    |
| Z11 | `task.created_by`                                                                                                  | autor zadania bez złączenia z historią                                                              |
| Z12 | `organization.settings`: progi kondycji projektu                                                                   | reguły z 4.3                                                                                        |
| Z13 | `version` int w korzeniach agregatów z tablicami (organizacja, członkostwo, grupa, projekt, finansowanie, zadanie) | blokada optymistyczna (6.2), ten sam kontrakt portu w trzech bazach                                 |
| Z14 | `expense.project_id` zawsze wymagane, `project_funding` opcjonalne                                                 | raport budżetu projektu bez `OR`; tak już w modelu dokumentowym                                     |
| Z15 | `task.status` NULL, nowe `task.status_category` NOT NULL                                                           | zadanie bez wybranego statusu zachowuje kategorię (4.4, 4.5); w modelu dokumentowym `status_category` już jest |
| Z16 | `task.previous_status_name`                                                                                        | podpowiedź po usunięciu statusu zadania (4.4)                                                       |

Z5–Z11 i Z14 pochodzą z analizy `docs/old/analiza-prd-i-modeli.md` (A1, A3–A8, B2, B3), tam są pełne uzasadnienia. Z13 i
Z14 są już w modelu dokumentowym (`nosql-mongodb-heksagonalny.drawio`).

---

## 8. Procesy biznesowe

Procesy są przypadkami użycia z `<moduł>/core/ports/api`, implementowanymi raz, w `<moduł>/core/application/`, każdy w
jednej transakcji (`UnitOfWork`). Kryteria akceptacji są testami kontraktowymi uruchamianymi **na każdym z trzech
adapterów** (rozdz. 13).

Stan: P2 częściowo – `CreateOrganizationUseCase` tworzy organizację z ustawieniami i walidacją NIP, bez statusów, ról,
grup i członkostwa twórcy; P3 częściowo – `AddOrganizationMemberUseCase` tworzy członkostwo `invited`, bez
powiadomienia; pozostałe procesy do zrobienia.

| #   | Proces                                            | Kryteria akceptacji (skrót)                                                                                                                                                                                            |
|-----|---------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| P1  | Podpięcie finansowania tworzy zadania z szablonów | po jednym zadaniu na szablon, z `from_template`, `project_funding`, terminem = początek alokacji + `due_days`, ze statusem i kategorią szablonu; błąd przy dowolnym zadaniu wycofuje całość; drugie podpięcie tego samego finansowania odrzucone |
| P2  | Założenie organizacji                             | statusy we wszystkich 4 kategoriach, jeden domyślny; role wbudowane z 3.2; grupy „Administratorzy” i „Kontroler finansowy”; twórca aktywnym administratorem                                                            |
| P3  | Zaproszenie, przyjęcie, zmiana statusu członka    | `invited → active` z datą; zawieszenie ostatniego administratora odrzucone; zawieszony nie widzi danych organizacji                                                                                                    |
| P4  | Nadanie roli i wyliczenie uprawnień               | dziedziczenie z grup nadrzędnych; rola projektu A nie działa w B; jedno zapytanie                                                                                                                                      |
| P5  | Zmiana statusu zadania                            | wpis `status_changed` + po jednym powiadomieniu na odbiorcę (bez autora); błąd powiadomień wycofuje zmianę                                                                                                             |
| P6  | Pula grupy i praca nad zadaniem                   | wzięcie tylko przez członka grupy; czas tylko z przypisaniem                                                                                                                                                           |
| P7  | Ukrycie statusu organizacji w projekcie           | nie da się ukryć statusu z zadaniami ani statusu domyślnego używanego przez P1                                                                                                                                         |
| P8  | Wydatek z dokumentem                              | rozliczany z finansowania wskazuje podpięcie; ta sama waluta; wpis w historii                                                                                                                                          |
| P9  | Usunięcie zadania z szablonu                      | bez uzasadnienia odrzucone; z uzasadnieniem – wpis z treścią uzasadnienia; usunięcie zadania nadrzędnego nie omija tej reguły dla podzadań                                                                             |
| P10 | Przypomnienia o terminach                         | jutro i po terminie, kategorie todo / w toku; ponowne uruchomienie tego dnia bez duplikatów                                                                                                                            |
| P11 | Utworzenie projektu                               | grupa projektowa „organizacja · projekt”; właściciel z rolą PM w projekcie                                                                                                                                             |
| P12 | Planowanie z osi czasu                            | utworzenie zadania z zakresem dat i osobą jednym żądaniem; zmiana dat zapisuje `rescheduled`                                                                                                                           |

---

## 9. Specyfikacja API

REST, JSON, prefiks `/api/`, warstwa `<moduł>/adapter/inbound/django` (każdy moduł ma własne `urls.py` dołączane w
`core/urls.py`). Ścieżki mają postać `/api/{moduł}/{widok}/…` (np. `/api/access/login/`); istniejących ścieżek modułu
`organization` nie zmieniamy. Ścieżki w tabeli poniżej (`/api/orgs/{org}/…`, `/api/me/…`) są robocze i zostaną
dostosowane do tej konwencji przy implementacji modułów. Izolację organizacji sprawdza `Authorizer` w każdym
przypadku użycia na podstawie `organization_id` z komendy. Identyfikatory są liczbami całkowitymi w każdym wariancie
bazy (6.2). Wszystkie endpointy poza `/api/access/csrf/` i `/api/access/login/` wymagają zalogowania (sesja Django +
CSRF, bez JWT). Zapis agregatu ze starą
wartością `version` zwraca 409. Listy stronicowane, najwyżej 100 elementów (NFR-PERF-05). Dokumentacja OpenAPI pod
`/api/docs` (FR-ADM-02).

| Metoda                | Ścieżka                                                                              | Cel                                                                  |
|-----------------------|--------------------------------------------------------------------------------------|----------------------------------------------------------------------|
| GET                   | `/api/health`                                                                        | stan aplikacji i wariant bazy                                        |
| GET                   | `/api/access/csrf/`                                                                  | ustawienie ciasteczka CSRF                                           |
| POST                  | `/api/access/login/`, `/api/access/logout/`                                          | sesja Django + CSRF                                                  |
| GET/PATCH             | `/api/access/me/`                                                                    | profil konta, zmiana hasła                                           |
| GET                   | `/api/me/organizations`                                                              | organizacje osoby                                                    |
| GET                   | `/api/notification/organizations/{id}/notifications/`, `…/unread-count/` | skrzynka członka organizacji, licznik nieprzeczytanych |
| POST                  | `/api/notification/organizations/{id}/notifications/mark/`, `…/mark-all-as-read/` | oznaczanie wybranych jako przeczytane lub nieprzeczytane albo wszystkich jako przeczytane |
| GET/PATCH             | `/api/orgs/{org}`                                                                    | organizacja i ustawienia                                             |
| GET                   | `/api/orgs/{org}/overview`                                                           | przegląd organizacji (4.12)                                          |
| GET/POST              | `/api/orgs/{org}/members`                                                            | lista z wyszukiwaniem i filtrami, zaproszenie po e-mailu konta       |
| GET/PATCH             | `/api/orgs/{org}/members/{id}`                                                       | profil, status, „gdzie jest osoba”                                   |
| GET                   | `/api/orgs/{org}/members/compare?ids=…`                                              | porównanie 2–4 osób (4.7)                                            |
| GET/POST/PATCH/DELETE | `/api/orgs/{org}/groups[/{id}]`                                                      | drzewo grup, członkowie grupy                                        |
| GET/POST/PATCH/DELETE | `/api/orgs/{org}/roles[/{id}]`, `/role-assignments`                                  | role i nadania                                                       |
| GET/POST/PATCH/DELETE | `/api/orgs/{org}/statuses[/{id}]`                                                    | statusy organizacji i projektu, ukrywanie                            |
| GET/POST              | `/api/orgs/{org}/projects`                                                           | projekty w zakresie dostępu                                          |
| GET/PATCH/DELETE      | `/api/orgs/{org}/projects/{id}`                                                      | szczegóły, zamknięcie, usunięcie (3.5)                               |
| GET                   | `/api/orgs/{org}/projects/{id}/overview`                                             | dashboard projektu z kondycją (4.3)                                  |
| GET                   | `/api/orgs/{org}/projects/{id}/timeline?from=&to=&rows=`                             | dane osi czasu (zadania, etapy, zadania bez terminu)                 |
| GET                   | `/api/orgs/{org}/projects/{id}/team`                                                 | graf zespołu projektu                                                |
| GET                   | `/api/orgs/{org}/projects/{id}/time-report`, `/budget`, `/history`                   | raporty i historia projektu                                          |
| GET/POST/PATCH/DELETE | `/api/orgs/{org}/projects/{id}/milestones[/{mid}]`                                   | etapy                                                                |
| GET/POST/DELETE       | `/api/orgs/{org}/projects/{id}/fundings[/{pf}]`                                      | podpięcia (P1)                                                       |
| GET                   | `/api/orgs/{org}/projects/{id}/fundings/{pf}/tasks`                                  | zadania finansowania: z szablonu i dodatkowe                         |
| GET/POST/PATCH/DELETE | `/api/orgs/{org}/fundings[/{id}]`, `/fundings/{id}/templates`                        | finansowania i szablony                                              |
| GET/POST              | `/api/orgs/{org}/tasks`                                                              | lista z filtrami (projekt, moje, zaległe, bez terminu, …), tworzenie |
| GET/PATCH/DELETE      | `/api/orgs/{org}/tasks/{id}`                                                         | szczegóły, zmiana (także dat i statusu), usunięcie z uzasadnieniem   |
| POST/DELETE           | `/api/orgs/{org}/tasks/{id}/assignments`, `/take`                                    | przypisania, wzięcie z puli                                          |
| GET/POST/PATCH/DELETE | `/api/orgs/{org}/tasks/{id}/checklist`, `/time-entries`, `/comments`, `/attachments` | elementy zadania                                                     |
| GET/POST/PATCH        | `/api/orgs/{org}/expenses`                                                           | wydatki                                                              |
| GET                   | `/api/orgs/{org}/activity`                                                           | dziennik zdarzeń z filtrami                                          |
| GET                   | `/api/orgs/{org}/projects/{id}/report.pdf?from=&to=`                                 | raport PDF                                                           |
| GET                   | `/api/orgs/{org}/export/{tasks\|time\|expenses}.csv`                                 | eksport z filtrami listy                                             |
| GET/PATCH             | `/api/admin/organizations`, `/api/admin/users`                                       | panel administratora systemu                                         |

Kody błędów: 400 walidacja (z polem i kodem reguły), 401, 403 brak uprawnienia, 404 także dla obiektów innej organizacji
(nie ujawniamy istnienia), 409 konflikt reguły (np. ostatni administrator, duplikat podpięcia).

Błędy domenowe zamienia na odpowiedź centralny `exception_handler` (`shared/adapter/inbound/django`), na podstawie
`ErrorKind`: `invalid` → 400, `not_authorized` → 401, `forbidden` → 403, `not_found` → 404, `conflict` → 409. Treść
odpowiedzi:

```json
{
  "code": "organization.member_already_exists",
  "detail": "User 7 is already a member of organization 3.",
  "params": {}
}
```

Błędy formatu danych z deserializerów DRF mają domyślny format DRF (słownik pól z listą błędów).

**Stan implementacji:** działają `POST /api/organizations/`, `PATCH /api/organizations/{id}/settings/`,
`POST /api/organizations/{id}/members/` (z uwierzytelnianiem i uprawnieniami) oraz `/api/access/csrf/`,
`/api/access/login/`, `/api/access/logout/`, `GET /api/access/me/`.

---

## 10. Zadania w tle, raporty i powiadomienia

- **Przypomnienia o terminach (P10):** polecenie `manage.py send_reminders` uruchamiane raz dziennie przez harmonogram
  kontenera. Tworzy powiadomienia w aplikacji.
- **E-mail** (zaproszenia, reset hasła, przypomnienia) jest **wyłączalny** (`EMAIL_ENABLED`). Bez skonfigurowanego
  serwera SMTP aplikacja działa w pełni: zaproszenie pokazuje link do skopiowania, a powiadomienia są tylko w aplikacji.
- **Raport PDF** generowany synchronicznie z szablonu HTML (WeasyPrint w kontenerze backendu); wykresy jako SVG. Limit
  czasu 30 s; przy dużych projektach możliwe przejście na zadanie w tle w kolejnej wersji.
- **Retencja:** w wariantach PostgreSQL powiadomienie znika razem z wpisem w historii, którego dotyczy (kaskada);
  w MongoDB po 180 dniach (TTL). Historia wg ustawień organizacji (NFR-AUD-02).

---

## 11. Wymagania niefunkcjonalne

Obowiązują wszystkie NFR z `docs/wymagania.md`. Dodatkowo:

| ID          | Wymaganie                                    | Kryterium akceptacji                                                                                                                                                                     |
|-------------|----------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| NFR-DB-01   | Każdy wariant bazy realizuje całe API        | 100% testów kontraktowych portów zielonych na każdym adapterze                                                                                                                           |
| NFR-DB-02   | Ten sam wynik na każdej bazie                | dla tego samego seeda odpowiedzi `/overview`, list zadań i raportu budżetu są identyczne, łącznie z identyfikatorami                                                                     |
| NFR-ARCH-01 | Reguła zależności architektury heksagonalnej | `import-linter` w CI: `<moduł>/core` bez importów Django, DRF, psycopg, PyMongo i `adapter`; moduły korzystają z siebie nawzajem tylko przez `core/ports`                                |
| NFR-ARCH-02 | Wymienność adapterów                         | porty `spi` operują wyłącznie na encjach domenowych; implementacje wiązane tylko w `dependencies_container.py`; kontener typowany (bez `dict[type, Any]`) i sprawdzany przez mypy strict |
| NFR-DB-03   | Izolacja organizacji niezależna od bazy      | testy NFR-SEC-01 uruchamiane na trzech wariantach                                                                                                                                        |
| NFR-DB-04   | Porównywalność                               | ten sam deterministyczny zbiór danych (`seed --seed S`) we wszystkich wariantach; pomiary wg rozdz. 13.4                                                                                 |
| NFR-PERF-06 | Dashboard projektu                           | `/overview` \< 500 ms (p95) dla projektu z 2 000 zadań na każdym wariancie                                                                                                               |
| NFR-PERF-07 | Oś czasu                                     | dane osi dla 500 zadań \< 300 ms; przewijanie i przybliżanie płynne (bez ponownego pobierania przy każdym ruchu)                                                                         |
| NFR-UX-06   | Motyw ciemny                                 | wszystkie ekrany w obu motywach; kontrast AA sprawdzony automatycznie (axe w testach E2E)                                                                                                |
| NFR-UX-07   | Tłumaczenia                                  | brak tekstów wpisanych w komponenty (lint); komplet kluczy PL                                                                                                                            |
| NFR-UX-08   | Gotowe komponenty                            | brak własnych plików CSS poza motywem i tokenami                                                                                                                                         |

---

## 12. Struktura projektu

Backend według architektury heksagonalnej z podziałem na moduły (`backend/app/`). Poprzednia implementacja`backend/api/`
(poza `INSTALLED_APPS`) zostaje tylko jako źródło modeli i logowania; modele są z niej przenoszone sukcesywnie (6.6), a
katalog jest usuwany po przeniesieniu wszystkiego (F0–F2).

```
backend/
  app/
    apps.py                    ApplicationConfig.ready → DependenciesContainer
    dependencies_container.py  wiązanie portów z adapterami; docelowo wybór wg DATA_BACKEND
    models.py                  eksport modeli Django wszystkich modułów (dla migracji)
    migrations/                migracje wariantu relacyjnego
    shared/
      core/domain/             ApplicationError, DomainError, ErrorKind
      core/ports/              BasePort, BaseMapper, UNSET; docelowo UnitOfWork, IdGenerator
      adapter/inbound/django/  exception_handler, mapa ErrorKind → HTTP, get_container
    <moduł>/                   organization, access, activity, kolejne (6.6)
      core/
        domain/
          entities/            encje (frozen dataclass)
          value_objects/       obiekty wartości z walidacją
          enums/               enumy domeny (StrEnum)
          constants.py         limity domeny (liczby, z których korzystają value objecty)
          exceptions.py        błędy domenowe (kind, code)
        application/           przypadki użycia P1–P12 i zapytania widoków
        ports/
          api/                 porty wejściowe + commands/, queries/
          spi/db/repositories/ porty repozytoriów agregatów
      adapter/
        inbound/django/        widoki DRF, serializers/ (deserializery → komendy), urls.py
        outbound/
          relational_db/       models/ (modele Django), mappers/, repositories/
          object_relational_db/  SQL schematu, repozytoria na psycopg
          nonrelational_db/    walidatory, indeksy, repozytoria na PyMongo
      tests/
  api/                 poprzednia implementacja – do wygaszenia
  core/                ustawienia Django (konto, sesje – zawsze PostgreSQL), urls.py
  tests/
    unit/              domena i serwisy na adapterach w pamięci
    contract/          testy portów spi – ten sam zestaw na trzech adapterach
    api/               endpointy, izolacja, uprawnienia
frontend/src/
  app/                 routing, store, motyw, i18n
  components/ui/       komponenty shadcn/ui
  features/            overview, projects, tasks, kanban, timeline, team,
                       fundings, budget, time, reports, admin, auth
docs/
  PRD PROMT 2.1.md, architektura-backendu.md, wymagania.md, przypadki-uzycia/, schemat/,
  badania/ (wyniki pomiarów), old/ (poprzednie wersje PRD i analiza)
```

---

## 13. Strategia testów

### 13.1 Backend

- **Testy jednostkowe domeny i przypadków użycia** (`<moduł>/tests/`) na adapterach w pamięci (implementacje portów
  `core/ports/spi` na słownikach) – szybkie, bez bazy: reguły, uprawnienia, kondycja projektu, procesy. Architektura
  heksagonalna daje to bez mockowania ORM.
- **Testy kontraktowe portów** – jeden zestaw, parametryzowany adapterem (`relational`, `object_relational`,
  `nonrelational`), na prawdziwych bazach w Dockerze. Obejmują wszystkie porty z 6.3 i procesy P1–P12. Ten sam seed i te
  same identyfikatory w każdym wariancie.
- **Testy API** – endpointy, kody błędów, izolacja organizacji, macierz ról (3.6); w CI na wariancie relacyjnym, pełny
  przebieg na trzech wariantach przed scaleniem do `main`.
- **Kontrakt importów** (`import-linter`) – NFR-ARCH-01.
- Testy liczby zapytań dla list (NFR-PERF-04) w wariancie relacyjnym.

### 13.2 Frontend

- Vitest + Testing Library + MSW: formularze, filtry, kafelki-filtry, oś czasu (tworzenie z zakresu, przeciąganie),
  porównanie osób.
- Playwright E2E: logowanie i wybór organizacji, przegląd projektu, zadanie od utworzenia na osi czasu do zamknięcia na
  Kanbanie, podpięcie finansowania, wydatek, raport PDF, administracja ról.

### 13.3 Bramki jakości

ruff, mypy strict, eslint, tsc strict, pokrycie logiki backendu ≥ 70% (NFR-MAINT-03); każda zmiana przez PR z CI
(NFR-MAINT-04).

### 13.4 Pomiary porównawcze

Polecenie `manage.py benchmark --scenario all` (na instancji z danym `DATA_BACKEND`) zapisuje wyniki do CSV w
`docs/badania/`.

| Scenariusz | Operacja                                              |
|------------|-------------------------------------------------------|
| B1         | Kanban projektu z 500 zadaniami                       |
| B2         | „Moje zadania” osoby w 20 projektach                  |
| B3         | Dane osi czasu projektu (miesiąc)                     |
| B4         | Dashboard projektu (`/overview`)                      |
| B5         | Raport budżetu finansowania podpiętego do 5 projektów |
| B6         | Historia projektu (ostatnie 100 zdarzeń)              |
| B7         | Sprawdzenie uprawnienia (efektywne role)              |
| B8         | Odhaczenie punktu checklisty                          |
| B9         | Podpięcie finansowania z 10 szablonami (transakcja)   |

Rozmiar zbioru: 100 organizacji, 100 000 zadań (NFR-SCAL-01); scenariusz rozszerzony 1 mln zadań – D6. Każdy scenariusz:
rozgrzewka, 30 powtórzeń, mediana i p95.

---

## 14. Uruchomienie i środowisko

- `docker compose up` uruchamia frontend, backend i bazę wybranego wariantu (NFR-PORT-01). PostgreSQL działa zawsze
  (konto, sesje, admin). Profile Compose: `relational` (domena w tej samej bazie PostgreSQL), `object_relational`(domena
  w osobnej bazie PostgreSQL), `nonrelational` (dodatkowo MongoDB ≥ 7.0 jako jednowęzłowy replica set `rs0`).
- Wariant wybiera `DATA_BACKEND` w `.env`; wartości przykładowe w `.env.example`. Sekrety tylko w `.env` (NFR-SEC-07).
- Dane demonstracyjne: `manage.py seed --orgs N --tasks M --seed S` – ten sam zbiór logiczny i te same identyfikatory w
  każdym wariancie (FR-ADM-03).
- Wszystkie narzędzia są darmowe i działają lokalnie; brak zależności od płatnych usług.

---

## 15. Plan etapów

Kolejność; bez dat. Etapy F5 i F6 mogą iść równolegle z F3–F4, gdy porty z F1 są zamknięte – to bezpośrednia korzyść z
architektury heksagonalnej.

| Etap                                  | Zakres                                                                                                                                                                                                                                                                                                                                                                         | Gotowe, gdy                                                                                                        |
|---------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------|
| F0 – Porządki                         | **zrobione:** `backend/app` zarejestrowane, kontener zależności, moduł `shared`, `backend/api` odłączone, pierwszy moduł (`organization`) jako wzorzec. **Do zrobienia:** wszystkie przeniesione modele w `app/models.py` i migracji, `AUTH_USER_MODEL = "app.User"`, `import-linter`, typowany kontener; decyzje D1–D10 podjęte; zmiany Z1–Z14 na diagramach trzech wariantów | `manage.py check` i CI zielone; `import-linter` skonfigurowany; rejestr decyzji bez otwartych pozycji blokujących  |
| F1 – Domena, porty, adapter relacyjny | przeniesienie pozostałych 13 modeli z `backend/api` do modułów (6.6); encje domeny, porty `api` i `spi`, `UnitOfWork`, przypadki użycia P1–P12, adaptery w pamięci, `adapter/outbound/relational_db`, seed                                                                                                                                                                     | testy jednostkowe i kontraktowe zielone na adapterze relacyjnym; `backend/api/models` bez modeli nieprzeniesionych |
| F2 – API                              | endpointy z rozdz. 9, logowanie sesją + CSRF (przeniesione z `backend/api` do modułu `access`), uprawnienia, OpenAPI; usunięcie `backend/api`                                                                                                                                                                                                                                  | testy API (w tym izolacja i macierz ról) zielone; `/api/docs` kompletne; katalog `backend/api` usunięty            |
| F3 – Frontend                         | shadcn/ui, motyw ciemny, i18n; ekrany wg mapy z rozdz. 4 na prawdziwym API, w kolejności: projekty i zadania → Kanban i oś czasu → przegląd projektu → zespół → finansowania i budżet → administracja                                                                                                                                                                          | każda trasa makiety ma odpowiednik w React; E2E ścieżek z 13.2 zielone                                             |
| F4 – Raporty i powiadomienia          | PDF, CSV, przypomnienia, retencja                                                                                                                                                                                                                                                                                                                                              | raport PDF dla projektu z seeda generuje się \< 30 s; P10 bez duplikatów                                           |
| F5 – Adapter obiektowo-relacyjny      | schemat SQL, `migrate_or`, `adapter/outbound/object_relational_db` w każdym module                                                                                                                                                                                                                                                                                             | 100% testów kontraktowych i API zielonych z `DATA_BACKEND=object_relational`                                       |
| F6 – Adapter dokumentowy              | kolekcje, walidatory, indeksy, `counters`, `init_mongo`, `adapter/outbound/nonrelational_db` w każdym module                                                                                                                                                                                                                                                                   | 100% testów kontraktowych i API zielonych z `DATA_BACKEND=nonrelational`                                           |
| F7 – Badania                          | pomiary B1–B9 na trzech wariantach, porównanie w `docs/badania/`                                                                                                                                                                                                                                                                                                               | CSV z wynikami trzech wariantów i opis wniosków                                                                    |

---

## 16. Decyzje i otwarte kwestie

### 16.1 Do decyzji zespołu

| #   | Kwestia                                                                                                                                                                                                                     | Propozycja                                                                                                                                                                         |
|-----|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| D1  | Dyrektor organizacji i Administrator organizacji – jedna rola czy dwie?                                                                                                                                                     | dwie: dyrektor = decyzje biznesowe i usuwanie, administrator = ludzie i ustawienia                                                                                                 |
| D2  | Zakres Dyrektora projektu ponad PM                                                                                                                                                                                          | nadawanie ról w projekcie (w tym PM), zamykanie i archiwizacja projektu                                                                                                            |
| D3  | Przegląd organizacji – te same widżety co przegląd projektu, zagregowane?                                                                                                                                                   | tak, w zakresie z 4.12                                                                                                                                                             |
| D4  | Progi kondycji projektu                                                                                                                                                                                                     | wartości z 4.3, edytowalne w ustawieniach organizacji                                                                                                                              |
| D5  | Alerty (`alert_raised`, `alert_resolved` w modelu) i brak akcji `checked`                                                                                                                                                   | alert = zmiana kondycji projektu na „Wymaga uwagi” / „Zagrożony”; dodać `checked`                                                                                                  |
| D6  | Rozmiar zbioru w pomiarach: 100 000 czy 1 mln zadań                                                                                                                                                                         | oba: 100 000 jako podstawowy, 1 mln jako rozszerzony                                                                                                                               |
| D7  | `notification.organization_id`: analiza (A6) chce go do filtrowania po bieżącej organizacji i ukrywania przypomnień po odejściu z niej; model dokumentowy go pomija (odbiorcą jest członek organizacji, klucz shardu `recipient_member_id`) | PostgreSQL: pole zbędne, bo odbiorcą jest członek organizacji (`organization_member`); w MongoDB też go nie ma                                                                     |
| D8  | Agregaty dashboardów i raportów jako osobny port `ReportQueries`                                                                                                                                                            | tak – zapytania tylko do odczytu, implementowane w każdym adapterze osobno                                                                                                         |
| D9  | Nazwa zmiennej wyboru adaptera (na diagramie oznaczona jako propozycja)                                                                                                                                                     | `DATA_BACKEND` = `relational` \| `object_relational` \| `nonrelational`                                                                                                            |
| D10 | Ścieżki API: obecne `/api/organizations/{id}/…` są docelowe                                                                                                                                                                 | `/api/{moduł}/{widok}/…`; istniejących endpointów modułu `organization` nie zmieniamy                                                                                              |
| D11 | Granica transakcji bez wiązania `core` z Django                                                                                                                                                                             | port `UnitOfWork` w `shared/core/ports`, implementacja `transaction.atomic` w adapterze relacyjnym                                                                                 |
| D12 | Podział pozostałych 13 modeli na moduły (6.6)                                                                                                                                                                               | `project` (projekt, etap, statusy), `task` (zadanie, przypisanie, czas, checklista), `finance` (finansowanie, podpięcie, szablon, wydatek), `collaboration` (komentarz, załącznik) |

### 16.2 Ustalone

| Decyzja                                                                                                                    | Uzasadnienie                                                                       |
|----------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------|
| Architektura heksagonalna (`backend/app`)                                                                                  | jedna domena i jedne porty, trzy adaptery bazy; adaptery można rozwijać równolegle |
| Podział `backend/app` na moduły domenowe z jednakowym układem warstw (`core/…`, `adapter/inbound/…`, `adapter/outbound/…`) | moduły rozwijane niezależnie; nowy moduł kopiuje wzorzec `organization`            |
| Błędy domenowe z `kind` i `code`, zamieniane na HTTP w jednym miejscu                                                      | jednolity format błędów API; domena nie zna kodów HTTP                             |
| `backend/api` jako poprzednia implementacja, modele przenoszone sukcesywnie                                                | stopniowe przejście bez zatrzymania prac; reguły z modeli trafiają do domeny       |
| Konto, sesje i admin zawsze w Django i PostgreSQL                                                                          | warianty porównują dane domeny; logowanie nie zależy od wariantu                   |
| Uwierzytelnianie: sesja Django + CSRF, bez JWT                                                                             | ustalenie zespołu; ten sam mechanizm co panel admina Django                        |
| Uprawnienia sprawdzane w każdym przypadku użycia (`@requires_permission` z `PermissionEnum`)                               | reguła w rdzeniu, niezależna od adaptera i wariantu bazy                           |
| Identyfikatory `long` we wszystkich bazach (`IdGenerator`, w MongoDB `counters`)                                           | te same testy portów, adresy API i seed dla trzech baz                             |
| Adapter MongoDB na PyMongo, bez `django-mongodb-backend`                                                                   | backend Django zakłada klucze ObjectId, a domena ma `int`                          |
| Szczegóły zadania w panelu bocznym (drugi układ z makiety usunięty)                                                        | szybki podgląd bez opuszczania listy, osi czasu i Kanbanu                          |
| Wszystkie szablony obowiązkowe                                                                                             | działania opcjonalne to zwykłe zadania                                             |
| Lista członków organizacji bez podziału na sekcje; struktura w grupach                                                     | czytelność, filtrowanie po grupach                                                 |
| Komentarze i historia poza przeglądem projektu                                                                             | przegląd ma pokazywać stan, nie strumień zdarzeń                                   |
| Gotowe komponenty zamiast ręcznego CSS                                                                                     | utrzymanie; ręczny CSS makiety był trudny w naprawach                              |
| Motyw ciemny obowiązkowo                                                                                                   | wymóg zespołu                                                                      |
| Jedna biblioteka wykresów (ECharts)                                                                                        | mniej zależności; obsługuje też graf zespołu                                       |
| Usuwanie obiektów nadrzędnych tylko Dyrektor organizacji i administratorzy                                                 | PM nie może „rozjechać” projektu                                                   |

### 16.3 Otwarte z analizy poprzedniej wersji

Sprzeczności W1–W4 i luki K4–K8 z `docs/old/analiza-prd-i-modeli.md` (m.in. `TimeEntry` PROTECT vs usuwanie zadań,
kaskadowe usuwanie podzadań z pominięciem P9, ukrycie statusu domyślnego) muszą być rozstrzygnięte w F0 i obowiązują we
wszystkich wariantach.

---

## 17. Słownik

| Termin                             | Znaczenie                                                                                                                                                               |
|------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Organizacja**                    | firma lub instytucja; właściciel wszystkich danych poza kontem osoby                                                                                                    |
| **Członkostwo**                    | przynależność osoby do organizacji z profilem służbowym i statusem                                                                                                      |
| **Grupa**                          | zbiór członków z hierarchią; może mieć role; grupa projektowa należy do projektu                                                                                        |
| **Rola**                           | nazwany zestaw kodów uprawnień, nadawany osobie albo grupie, w organizacji albo w projekcie                                                                             |
| **Dostęp kaskadowy**               | rola w organizacji obejmuje wszystkie jej projekty                                                                                                                      |
| **Etap**                           | część projektu z terminem; postęp = odsetek zrobionych zadań                                                                                                            |
| **Finansowanie**                   | źródło środków (grant, sponsoring, darowizna, wewnętrzne) z kwotą, okresem i wymogami                                                                                   |
| **Szablon zadania**                | obowiązkowy wymóg finansowania; po podpięciu do projektu staje się zadaniem                                                                                             |
| **Zadanie dodatkowe finansowania** | zwykłe zadanie projektu podpięte do finansowania, potrzebne do spełnienia wymogu                                                                                        |
| **Kondycja projektu**              | wynik reguł z 4.3: W porządku / Wymaga uwagi / Zagrożony                                                                                                                |
| **Wariant bazy**                   | jedna z trzech implementacji danych: relacyjna, obiektowo-relacyjna, dokumentowa                                                                                        |
| **Architektura heksagonalna**      | układ, w którym domena i przypadki użycia są w środku, a baza i HTTP łączą się z nimi tylko przez porty i adaptery                                                      |
| **Moduł**                          | część `backend/app` obejmująca jeden obszar biznesowy (np. `organization`), z własną domeną, portami i adapterami                                                       |
| **Port**                           | interfejs (`Protocol`) na granicy aplikacji: `core/ports/api` (wejście – przypadki użycia), `core/ports/spi` (wyjście – dane, nazwa `…Port`)                            |
| **Adapter**                        | implementacja portu dla konkretnej technologii: DRF (`adapter/inbound/django`) albo baza (`adapter/outbound/relational_db`, `object_relational_db`, `nonrelational_db`) |
| **Przypadek użycia**               | klasa w `core/application` implementująca jeden port wejściowy (`execute(command)`)                                                                                     |
| **Komenda**                        | niezmienny obiekt (`dataclass`) z danymi wejściowymi jednego przypadku użycia                                                                                           |
| **Obiekt wartości**                | niezmienny obiekt domeny z własną walidacją (np. `OrganizationTaxId`)                                                                                                   |
| **Mapper**                         | klasa w adapterze wyjściowym zamieniająca model bazy na encję domeny i odwrotnie                                                                                        |
| **Błąd domenowy**                  | podklasa `DomainError` z `kind` i `code`; zamieniana na odpowiedź HTTP przez `exception_handler`                                                                        |
| **Agregat**                        | encja z częściami zapisywanymi razem (np. projekt z etapami); jeden agregat = jedno repozytorium                                                                        |
| **Repozytorium**                   | port `spi` do zapisu i odczytu jednego agregatu, z implementacją w każdym adapterze bazy                                                                                |
| **DTO**                            | obiekt danych na granicy portu, niezależny od bazy i HTTP                                                                                                               |
| **Blokada optymistyczna**          | wykrycie równoczesnej edycji przez porównanie pola `version` przy zapisie                                                                                               |
| **Test kontraktowy**               | test uruchamiany bez zmian na każdym wariancie bazy                                                                                                                     |
