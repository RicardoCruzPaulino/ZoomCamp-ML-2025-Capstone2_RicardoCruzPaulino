import kagglehub
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Input
from tensorflow.keras.optimizers import Adam
import os

def train_model():
    # 1. Data Loading
    print("Loading data...")
    path = kagglehub.dataset_download("sriharshithabattula/foreign-exchange-rates-datasets-from-2020-to-2025")
    file_path = os.path.join(path, "forex_data_2020-2025.csv")
    data = pd.read_csv(file_path)

    # 2. Data Preparation
    print("Preparing data...")
    df = data[data.currency_pair == "EUR/USD"].copy()
    df.drop(columns="currency_pair", inplace=True)
    df['Date'] = pd.to_datetime(df['Date'])
    df = df.set_index('Date')
    df['Log_Return'] = np.log(df['Close'] / df['Close'].shift(1))
    df['Volatility'] = df['Log_Return'].rolling(window=5).std()

    # 3. Feature Engineering
    print("Engineering features...")
    df['Volatility_lag_1'] = df['Volatility'].shift(1)
    df['Log_Return_lag_1'] = df['Log_Return'].shift(1)
    df['Range'] = df['High'] - df['Low']
    df['OHLC_Average'] = (df['Open'] + df['High'] + df['Low'] + df['Close']) / 4
    df.dropna(inplace=True)

    # 4. Data Splitting and Scaling
    print("Splitting and scaling data...")
    X = df.drop('Volatility', axis=1)
    y = df['Volatility']

    X_train, X_temp, y_train, y_temp = train_test_split(X, y, test_size=0.3, shuffle=False, random_state=42)
    X_val, X_test, y_val, y_test = train_test_split(X_temp, y_temp, test_size=0.5, shuffle=False, random_state=42)

    numerical_cols = X_train.select_dtypes(include=np.number).columns
    scaler = StandardScaler()
    X_train[numerical_cols] = scaler.fit_transform(X_train[numerical_cols])
    X_val[numerical_cols] = scaler.transform(X_val[numerical_cols])
    X_test[numerical_cols] = scaler.transform(X_test[numerical_cols])

    # 5. Model Definition
    print("Defining model architecture...")
    model = Sequential()
    model.add(Input(shape=(X_train.shape[1],)))
    model.add(Dense(64, activation='relu'))
    model.add(Dense(32, activation='relu'))
    model.add(Dense(16, activation='relu'))
    model.add(Dense(1))

    # 6. Model Compilation and Training
    print("Compiling and training model...")
    model.compile(
        optimizer=Adam(learning_rate=0.001),
        loss='mean_squared_error',
        metrics=['mean_absolute_error']
    )

    history = model.fit(
        X_train,
        y_train,
        epochs=50,
        batch_size=1,
        validation_data=(X_val, y_val),
        verbose=0
    )
    print("Model training completed.")

    # 7. Model Saving
    model_save_path = 'forex_volatility_model.keras'
    model.save(model_save_path)
    print(f"Model saved successfully as '{model_save_path}'")

    return model, history, X_test, y_test

if __name__ == '__main__':
    model, history, X_test, y_test = train_model()
    
    # Optional: Print evaluation metrics after training
    from sklearn.metrics import mean_squared_error, r2_score
    y_pred = model.predict(X_test)
    mse = mean_squared_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    print(f"\nFinal Test MSE: {mse:.6f}")
    print(f"Final Test R-squared: {r2:.4f}")