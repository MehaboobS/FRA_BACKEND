import pickle
import pandas as pd
import numpy as np


def get_prediction_model(parameters):
    with open("C:\\Users\\Mehaboob\\OneDrive\\Desktop\\FRA_PROJECT\\FRA\\app\\routes\\random_forest_model.pkl", "rb") as f:
        model = pickle.load(f)
        print("Model loaded successfully.")
        print(parameters)
        class_arr=model.predict(parameters)
        prob=model.predict_proba(parameters)
        final_res={
            'class':class_arr[0],
            'probability_class':prob
        }
        return final_res
