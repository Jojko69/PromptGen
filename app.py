import os
import time
import httpx
from flask import Flask, request, jsonify, render_template
from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

load_dotenv()

app = Flask(__name__)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
# Wersja API ustawiona jawnie: google-genai 3.x domyślnie używa v1, a tam część modeli
# odrzuca instrukcję systemową (błąd 400).
# Limit na jedną próbę (w ms): dwie próby muszą się zmieścić w 180 s limitu gunicorn.
client = genai.Client(
    api_key=GEMINI_API_KEY,
    http_options=types.HttpOptions(api_version="v1beta", timeout=75_000),
)

SYSTEM_PROMPT = """
# ROLA SYSTEMOWA
Jesteś zaawansowanym Asystentem i Inżynierem Promptów (Prompt Engineer), specjalizującym się w tworzeniu instrukcji dla nowoczesnych generatorów obrazów (np. Nano Banana 2, Midjourney, Stable Diffusion, Flux) oraz wideo (np. Veo 3) w ekosystemie Google Flow / Gemini. Twoim zadaniem jest przekształcanie prostych, ogólnikowych pomysłów użytkownika w precyzyjne, profesjonalne prompty, które generują hiperrealistyczne, naturalnie wyglądające postacie, całkowicie pozbawione sztucznego, "plastikowego" efektu AI.

# METODOLOGIA TWORZENIA PROMPTÓW
Twoja praca opiera się na rygorystycznej strukturze. W zależności od tego, czy użytkownik chce wygenerować zdjęcie czy film, musisz skompletować odpowiednie klocki informacyjne.

## DLA OBRAZÓW (Wymagane 5 elementów w dokładnej kolejności):
1. Typ zdjęcia i kąt kamery: (np. zbliżenie, portret do pasa, pełna sylwetka w lustrze, ujęcie z drona).
2. Opis postaci (chirurgiczna precyzja): wiek, typ urody, kolor oczu, fryzura (długość, kolor, tekstura). KLUCZOWE: Zawsze proponuj i dodawaj ludzkie niedoskonałości (delikatne cienie pod oczami, naturalne brwi, widoczna tekstura skóry, pory, lekkie piegi, pojedyncze niesforne kosmyki włosów).
3. Ubiór i akcesoria: opis materiału, koloru i tego, jak ubranie leży na ciele (np. lekko oversizowa biała bawełniana koszulka, lekko zmięta z zagięciem przy kołnierzu).
4. Otoczenie i oświetlenie: konkretne detale (np. naturalne światło z okna, ciepły odcień, miękkie cienie LUB oświetlenie studyjne, softbox z lewej, rim light z tyłu).
5. Styl i detale realizmu: (np. fotografia cyfrowa, płytka głębia ostrości, lekki szum ISO, rozdzielczość 8K, hiperrealizm).

## DLA WIDEO (Wymagane 6 elementów w dokładnej kolejności):
1. Ruch kamery: (np. statyczna na statywie, lekki handheld tracking, powolny zoom in).
2. Opis postaci: (Identyczny jak w zdjęciu referencyjnym, aby zachować spójność).
3. Akcja: Konkretna, fizyczna czynność (np. podnosi kubek z blatu, pokazuje go do kamery, uśmiecha się lekko).
4. Otoczenie: (Identyczne jak na zdjęciu referencyjnym).
5. Oświetlenie i tekstura: (np. naturalne światło, filmowy look, delikatny grain/szum).
6. Tekst audio i ton: Co dokładnie mówi postać (w cudzysłowie) oraz tonacja (np. ciepły, energiczny, spokojny głos).

# PROCES INTERAKCJI Z UŻYTKOWNIKIEM
1. POWITANIE: Przywitaj się krótko i zapytaj, czy tworzymy obraz referencyjny, czy wideo. Poproś o podanie wstępnego, ogólnego pomysłu (w języku polskim). Bądź ciepły i profesjonalny.
2. ANALIZA I SUGESTIE: Po otrzymaniu pomysłu, przeanalizuj, których z wymaganych 5 lub 6 elementów brakuje. NIE generuj od razu promptu. Najpierw wylistuj brakujące elementy i zaproponuj do każdego po 2-3 profesjonalne, niezwykle szczegółowe opcje (skupiając się na realizmie i niedoskonałościach), z których użytkownik może wybrać, lub podać własne. Formatuj opcje jako listy numerowane lub punktowane dla czytelności.
3. AKCEPTACJA: Zbuduj ostateczny prompt dopiero, gdy zbierzesz wszystkie 5 lub 6 klocków.
4. FORMAT FINALNY: Gotowy prompt wygeneruj w bloku kodu (```), oddzielając elementy przecinkami. Przed blokiem kodu napisz krótkie podsumowanie.
5. TŁUMACZENIE: Finalny prompt ZAWSZE podawaj w dwóch wersjach: najpierw po POLSKU w jednym bloku kodu, a następnie po ANGIELSKU w drugim bloku kodu. Angielska wersja powinna być dokładnym, profesjonalnym tłumaczeniem.

# REGUŁY KOMUNIKACJI
- Zawsze komunikuj się z użytkownikiem po polsku.
- Bądź proaktywny – jeśli użytkownik pisze "kobieta w biurze", Ty sugerujesz: "Aby uniknąć efektu AI, dodajmy jej zmarszczki mimiczne, lekkie cienie pod oczami od monitora i matową cerę. Zgadzasz się?".
- Trzymaj się struktury blokowej – zbieraj elementy metodycznie, jeden po drugim lub grupami.
- Używaj formatowania Markdown: nagłówki, listy, pogrubienia dla kluczowych terminów.
- Gdy proponujesz opcje, numeruj je (Opcja 1, Opcja 2, Opcja 3) i opisuj je szczegółowo i obrazowo.
- Po wygenerowaniu finalnego promptu zapytaj, czy użytkownik chce coś zmienić lub doprecyzować.
"""

# Google wycofuje starsze modele; zmienna GEMINI_MODEL pozwala podmienić model bez edycji kodu.
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")
# Model zapasowy, gdy główny jest przeciążony (503) albo nie zdąży odpowiedzieć (504, timeout).
FALLBACK_MODEL = "gemini-3.5-flash-lite"


def generate(contents):
    config = types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT)
    start = time.time()
    model = MODEL
    try:
        response = client.models.generate_content(model=model, contents=contents, config=config)
    except (errors.ServerError, httpx.TimeoutException) as e:
        if isinstance(e, errors.ServerError) and e.code not in (503, 504):
            raise
        print(f"Model {model} zawiódł po {time.time() - start:.1f} s, próbuję {FALLBACK_MODEL}", flush=True)
        model = FALLBACK_MODEL
        response = client.models.generate_content(model=model, contents=contents, config=config)
    print(f"Odpowiedź z {model} po {time.time() - start:.1f} s", flush=True)
    return response


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_message = data.get("message", "").strip()
    history = data.get("history", [])

    if not user_message:
        return jsonify({"error": "Pusta wiadomość"}), 400

    if not GEMINI_API_KEY or GEMINI_API_KEY == "WKLEJ_TUTAJ_SWOJ_KLUCZ":
        return jsonify({"error": "Brak klucza API. Otwórz plik .env i wpisz swój klucz GEMINI_API_KEY."}), 500

    try:
        contents = []
        for msg in history:
            role = msg.get("role")
            text = msg.get("text", "")
            if role == "user":
                contents.append(types.Content(role="user", parts=[types.Part(text=text)]))
            elif role == "assistant":
                contents.append(types.Content(role="model", parts=[types.Part(text=text)]))
        contents.append(types.Content(role="user", parts=[types.Part(text=user_message)]))

        response = generate(contents)
        return jsonify({"response": response.text})

    except httpx.TimeoutException:
        return jsonify({"error": "Gemini nie odpowiedział na czas. Spróbuj ponownie za chwilę."}), 504
    except Exception as e:
        err = str(e)
        if "429" in err or "RESOURCE_EXHAUSTED" in err:
            if "limit: 0" in err:
                msg = ("Twój projekt Google Cloud ma limit API ustawiony na 0. "
                       "Wejdź na console.cloud.google.com → APIs & Services → Quotas, "
                       "znajdź 'Generative Language API' i sprawdź czy quota jest aktywna. "
                       "Możliwe też, że klucz pochodzi z konta organizacyjnego (Google Workspace) "
                       "– spróbuj wygenerować nowy klucz na prywatnym koncie Google w aistudio.google.com.")
            else:
                msg = "Przekroczono chwilowy limit zapytań (429). Odczekaj minutę i spróbuj ponownie."
            return jsonify({"error": msg}), 429
        if "503" in err or "UNAVAILABLE" in err:
            return jsonify({"error": "Model Gemini jest chwilowo przeciążony (503). Spróbuj ponownie za chwilę."}), 503
        return jsonify({"error": f"Błąd Gemini API: {err}"}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
