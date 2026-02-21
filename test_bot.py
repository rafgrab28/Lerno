from pocket_option_bot import get_data, calculate_indicators, get_signal
import pandas as pd

def test_signal():
    print("Testowanie sygnału...")
    # Mock data
    data = {
        'Close': [1.1000] * 20
    }
    df = pd.DataFrame(data)
    df['Close'] = [1.1000 + i*0.0001 for i in range(20)] # Uptrend

    df = calculate_indicators(df)
    signal, reason = get_signal(df)
    print(f"Sygnał (Uptrend): {signal} - {reason}")

    # Mock for RSI > 70
    df.loc[df.index[-1], 'RSI'] = 75
    signal, reason = get_signal(df)
    print(f"Sygnał (RSI > 70): {signal} - {reason}")

    # Mock for RSI < 30
    df.loc[df.index[-1], 'RSI'] = 25
    signal, reason = get_signal(df)
    print(f"Sygnał (RSI < 30): {signal} - {reason}")

if __name__ == "__main__":
    test_signal()
