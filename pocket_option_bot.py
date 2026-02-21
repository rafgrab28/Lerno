import yfinance as yf
import pandas as pd
import pandas_ta as ta
import sys

def get_data(ticker, interval='1m', period='1d'):
    """Pobiera dane historyczne dla podanego tickera."""
    try:
        data = yf.download(ticker, interval=interval, period=period, progress=False)
        if data.empty:
            return None
        return data
    except Exception as e:
        print(f"Błąd podczas pobierania danych: {e}")
        return None

def calculate_indicators(df):
    """Oblicza wskaźniki techniczne RSI i EMA."""
    if df is None or len(df) < 20:
        return None

    # Obsługa MultiIndex (często zwracane przez yfinance)
    if isinstance(df.columns, pd.MultiIndex):
        close_prices = df['Close'].iloc[:, 0]
    else:
        close_prices = df['Close']

    # Obliczanie RSI (Relative Strength Index)
    df['RSI'] = ta.rsi(close_prices, length=14)
    # Obliczanie EMA (Exponential Moving Average)
    df['EMA_20'] = ta.ema(close_prices, length=20)

    return df

def get_signal(df):
    """Generuje sygnał inwestycyjny na podstawie wskaźników."""
    if df is None or 'RSI' not in df.columns:
        return "BRAK DANYCH", "Nie można wygenerować sygnału."

    if isinstance(df.columns, pd.MultiIndex):
        last_close = float(df['Close'].iloc[-1, 0])
    else:
        last_close = float(df['Close'].iloc[-1])

    last_rsi = float(df['RSI'].iloc[-1])
    last_ema = float(df['EMA_20'].iloc[-1])

    # Logika sygnałów
    if last_rsi < 30:
        return "GÓRA (CALL)", "RSI < 30 (Wyprzedanie). Rynek może zaraz odbić w górę."
    elif last_rsi > 70:
        return "DÓŁ (PUT)", "RSI > 70 (Wykupienie). Rynek może zaraz odbić w dół."
    elif last_close > last_ema:
        return "GÓRA (CALL)", f"Cena ({last_close:.5f}) > EMA20 ({last_ema:.5f}). Trend wzrostowy."
    elif last_close < last_ema:
        return "DÓŁ (PUT)", f"Cena ({last_close:.5f}) < EMA20 ({last_ema:.5f}). Trend spadkowy."
    else:
        return "CZEKAJ", "Rynek jest w fazie bocznej (konsolidacji)."

def show_info():
    """Wyświetla informacje edukacyjne o Pocket Option."""
    info = """
=== INFORMACJE O POCKET OPTION I INWESTOWANIU ===

Pocket Option to popularna platforma opcji binarnych.
W opcjach binarnych Twoim zadaniem jest przewidzenie kierunku ceny w krótkim czasie.

KIEDY INWESTOWAĆ? (Strategie bota):

1. Strategia Odbicia (RSI):
   - Inwestuj 'GÓRA', gdy RSI spadnie poniżej 30.
   - Inwestuj 'DÓŁ', gdy RSI wzrośnie powyżej 70.
   To sugeruje, że rynek jest ekstremalnie wychylony i zaraz wróci do normy.

2. Strategia Trendu (EMA):
   - Inwestuj 'GÓRA', gdy cena jest powyżej średniej EMA(20) i trend jest wyraźny.
   - Inwestuj 'DÓŁ', gdy cena jest poniżej średniej EMA(20).

WSKAZÓWKI DLA POCZĄTKUJĄCYCH:
- Zawsze sprawdzaj trend na wyższym interwale (np. 5m lub 15m).
- Nie inwestuj podczas ważnych wiadomości ekonomicznych (duża zmienność).
- Zarządzaj ryzykiem: nie stawiaj więcej niż 1-3% kapitału na jedną transakcję.

UWAGA: Ten bot służy wyłącznie do celów edukacyjnych. Inwestowanie wiąże się z ryzykiem!
================================================
"""
    print(info)

def process_ticker(ticker):
    print(f"\nPobieranie i analiza danych dla: {ticker}...")
    df = get_data(ticker)
    if df is not None:
        df = calculate_indicators(df)
        if df is not None:
            if isinstance(df.columns, pd.MultiIndex):
                last_close = df['Close'].iloc[-1, 0]
            else:
                last_close = df['Close'].iloc[-1]

            signal, reason = get_signal(df)
            print("-" * 30)
            print(f"Aktywo:       {ticker}")
            print(f"Cena:         {float(last_close):.5f}")
            print(f"Rekomendacja: {signal}")
            print(f"Powód:        {reason}")
            print("-" * 30)
        else:
            print("Błąd: Za mało danych historycznych, aby obliczyć wskaźniki.")
    else:
        print(f"Błąd: Nie udało się pobrać danych dla {ticker}. Sprawdź symbol.")

def main():
    while True:
        print("\n=== POCKET OPTION ADVISOR BOT ===")
        print("1. Analizuj EUR/USD (Główna para)")
        print("2. Analizuj inne aktywo (wpisz symbol)")
        print("3. Edukacja: Kiedy inwestować i jak działa Pocket Option?")
        print("4. Wyjście")

        try:
            choice = input("\nWybór: ")
        except EOFError:
            break

        if choice == '1':
            process_ticker("EURUSD=X")
        elif choice == '2':
            ticker = input("Podaj symbol (np. GBPUSD=X, BTC-USD, AAPL): ").upper()
            if not ticker:
                ticker = "EURUSD=X"
            process_ticker(ticker)
        elif choice == '3':
            show_info()
        elif choice == '4' or choice.lower() == 'q':
            print("Zamykanie bota. Powodzenia!")
            break
        else:
            print("Nieprawidłowa opcja, spróbuj ponownie.")

if __name__ == "__main__":
    main()
