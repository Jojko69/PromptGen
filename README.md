# 🎨 PromptGen AI

Webowa aplikacja do generowania profesjonalnych promptów dla generatorów obrazów i wideo AI (Midjourney, Flux, Nano Banana 2, Veo 3, Google Flow). Silnikiem konwersacji jest **Google Gemini 3.5 Flash** (przy przeciążeniu: 3.5 Flash-Lite).

## Jak działa

Aplikacja prowadzi użytkownika przez ustrukturyzowany dialog — zbiera kolejno wszystkie wymagane elementy opisu, proponuje szczegółowe opcje dbając o realizm (ludzkie niedoskonałości, naturalna tekstura skóry, itp.), a na końcu generuje gotowy prompt w dwóch wersjach językowych: polskiej i angielskiej.

### Dla obrazów — 5 elementów
1. Typ zdjęcia i kąt kamery
2. Opis postaci (wiek, uroda, niedoskonałości)
3. Ubiór i akcesoria
4. Otoczenie i oświetlenie
5. Styl i detale realizmu

### Dla wideo — 6 elementów
1. Ruch kamery
2. Opis postaci
3. Akcja
4. Otoczenie
5. Oświetlenie i tekstura filmowa
6. Tekst audio i ton głosu

## Wymagania

- Python 3.10+
- Klucz API Google Gemini (bezpłatny): [aistudio.google.com](https://aistudio.google.com/)

## Instalacja i uruchomienie

```bash
git clone https://github.com/Jojko69/PromptGen.git
cd PromptGen
```

Wpisz swój klucz API do pliku `.env`:
```
GEMINI_API_KEY=twój_klucz_tutaj
```

Uruchom aplikację:
```
start.bat
```

Otwórz w przeglądarce: `http://127.0.0.1:5000`

> Przy pierwszym uruchomieniu `start.bat` automatycznie tworzy środowisko wirtualne i instaluje zależności.

## Stos technologiczny

| Warstwa | Technologia |
|---|---|
| Backend | Python 3 + Flask |
| AI Engine | Google Gemini 3.5 Flash (`google-genai`) |
| Frontend | HTML5 + CSS3 + Vanilla JS |
| Markdown | marked.js |

## Struktura projektu

```
PromptGen/
├── app.py               ← Flask + Gemini API
├── requirements.txt
├── start.bat            ← uruchamianie jednym kliknięciem
├── .env                 ← klucz API (nie commitowany)
├── static/
│   ├── style.css        ← dark theme UI
│   └── script.js        ← obsługa czatu, kopiowanie promptów
└── templates/
    └── index.html
```
