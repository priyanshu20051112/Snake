from tensorflow.keras.layers import Dense
from tensorflow.keras.models import Sequential
import tensorflow as tf

def build_model():
    model=Sequential([
        tf.keras.Input(shape=(11,)),
        Dense(256,activation='relu'),
        Dense(3)
    ])
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=0.001),
        loss='mse'
    )
    return model

if __name__ == "__main__":
    import numpy as np
    model = build_model()
    model.summary()
    print(model.predict(np.random.rand(1, 11)).shape)   # expect (1, 3)
    print(model.predict(np.random.rand(5, 11)).shape)   # expect (5, 3)

