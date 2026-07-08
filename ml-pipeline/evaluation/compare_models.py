class ModelEvaluator:
    @staticmethod
    def get_baseline_prediction(temperature, humidity, lag_1h):
        """
        Calculates a fast thermodynamic baseline prediction 
        to visually compare against XGBoost precision vectors.
        """
        # Baseline physics approximation: Base load modified by temp and historic lag
        base_load = 2000.0
        temp_factor = temperature * 14.5
        humidity_factor = humidity * 2.1
        lag_factor = lag_1h * 0.4
        
        calculated_baseline = base_load + temp_factor + humidity_factor + lag_factor
        return round(calculated_baseline, 2)