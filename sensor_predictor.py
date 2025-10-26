import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import PolynomialFeatures
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import warnings
warnings.filterwarnings('ignore')


class SensorPredictor:
    """
    Predicts sensor parameters based on historical data collected in CSV.
    Uses multiple regression models for different parameter types.
    """
    
    def __init__(self, csv_path):
        self.csv_path = csv_path
        self.data = None
        self.predictions = {}
        self.models = {}
        self.summaries = {}
        
    def load_data(self):
        """Load and prepare data from CSV file."""
        try:
            # Try different encodings to handle various file formats
            encodings = ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']
            data_loaded = False
            
            for encoding in encodings:
                try:
                    self.data = pd.read_csv(self.csv_path, encoding=encoding)
                    data_loaded = True
                    break
                except UnicodeDecodeError:
                    continue
            
            if not data_loaded or self.data is None:
                return False, "Could not decode CSV file with any standard encoding"
                
            if len(self.data) < 10:
                return False, "Insufficient data for prediction (minimum 10 records required)"
            return True, "Data loaded successfully"
        except Exception as e:
            return False, f"Error loading data: {str(e)}"
    
    def prepare_features(self, column_name):
        """Prepare time-based features for prediction."""
        if self.data is None or len(self.data) == 0:
            return None, None
            
        # Use mission time as primary feature
        X = self.data['Mission Time (s)'].values.reshape(-1, 1)
        y = self.data[column_name].values
        
        # Remove any NaN values
        mask = ~(np.isnan(X.flatten()) | np.isnan(y))
        X = X[mask]
        y = y[mask]
        
        if len(X) < 5:
            return None, None
            
        return X, y
    
    def predict_parameter(self, column_name, prediction_steps=30):
        """Predict future values for a specific parameter."""
        X, y = self.prepare_features(column_name)
        
        if X is None or y is None:
            return None, None, None
            
        try:
            # Use polynomial features for better fitting
            poly_features = PolynomialFeatures(degree=2)
            X_poly = poly_features.fit_transform(X)
            
            # Train model
            model = LinearRegression()
            model.fit(X_poly, y)
            
            # Store model for later use
            self.models[column_name] = (model, poly_features)
            
            # Make predictions for next 30 time steps
            last_time = X[-1, 0]
            future_times = np.array([[last_time + i] for i in range(1, prediction_steps + 1)])
            future_times_poly = poly_features.transform(future_times)
            
            predictions = model.predict(future_times_poly)
            
            # Calculate model performance on existing data
            y_pred_existing = model.predict(X_poly)
            mae = mean_absolute_error(y, y_pred_existing)
            rmse = np.sqrt(mean_squared_error(y, y_pred_existing))
            r2 = r2_score(y, y_pred_existing)
            
            performance = {
                'mae': mae,
                'rmse': rmse,
                'r2': r2,
                'accuracy': max(0, min(100, (1 - mae / (np.max(y) - np.min(y))) * 100))
            }
            
            return future_times.flatten(), predictions, performance
            
        except Exception as e:
            print(f"Error predicting {column_name}: {str(e)}")
            return None, None, None
    
    def generate_all_predictions(self):
        """Generate predictions for all sensor parameters."""
        if not self.load_data()[0]:
            return False
            
        parameters = [
            'Temperature (°C)',
            'Humidity (%)',
            'Altitude (m)',
            'Pressure (hPa)',
            'GPS Latitude',
            'GPS Longitude',
            'Signal Strength (%)',
            'Battery (%)',
            'CPU Usage (%)'
        ]
        
        self.predictions = {}
        
        for param in parameters:
            if param in self.data.columns:
                times, preds, perf = self.predict_parameter(param)
                if times is not None:
                    self.predictions[param] = {
                        'times': times,
                        'values': preds,
                        'performance': perf
                    }
        
        return len(self.predictions) > 0
    
    def generate_actual_summary(self):
        """Generate summary statistics for actual sensor data."""
        if self.data is None:
            return {}
            
        summary = {}
        
        numeric_columns = [
            'Temperature (°C)', 'Humidity (%)', 'Altitude (m)', 'Pressure (hPa)',
            'GPS Latitude', 'GPS Longitude', 'Signal Strength (%)', 
            'Battery (%)', 'CPU Usage (%)'
        ]
        
        for col in numeric_columns:
            if col in self.data.columns:
                data_col = pd.to_numeric(self.data[col], errors='coerce')
                summary[col] = {
                    'count': len(data_col.dropna()),
                    'mean': data_col.mean(),
                    'std': data_col.std(),
                    'min': data_col.min(),
                    'max': data_col.max(),
                    'median': data_col.median(),
                    'trend': self._calculate_trend(data_col.dropna()),
                    'stability': self._calculate_stability(data_col.dropna())
                }
        
        # Mission summary
        if len(self.data) > 0:
            mission_duration = self.data['Mission Time (s)'].max()
            summary['mission_info'] = {
                'total_records': len(self.data),
                'duration_seconds': mission_duration,
                'duration_minutes': mission_duration / 60,
                'sampling_rate': len(self.data) / max(mission_duration, 1),
                'start_time': self.data['Timestamp'].iloc[0] if 'Timestamp' in self.data.columns else 'N/A',
                'end_time': self.data['Timestamp'].iloc[-1] if 'Timestamp' in self.data.columns else 'N/A'
            }
        
        self.summaries['actual'] = summary
        return summary
    
    def generate_predicted_summary(self):
        """Generate summary statistics for predicted values."""
        if not self.predictions:
            return {}
            
        summary = {}
        
        for param, pred_data in self.predictions.items():
            values = pred_data['values']
            perf = pred_data['performance']
            
            summary[param] = {
                'count': len(values),
                'mean': np.mean(values),
                'std': np.std(values),
                'min': np.min(values),
                'max': np.max(values),
                'median': np.median(values),
                'trend': self._calculate_trend(values),
                'prediction_accuracy': perf['accuracy'],
                'model_r2': perf['r2'],
                'model_mae': perf['mae']
            }
        
        # Prediction summary
        summary['prediction_info'] = {
            'total_parameters': len(self.predictions),
            'prediction_horizon': 30,
            'prediction_interval': '1 second',
            'average_accuracy': np.mean([pred['performance']['accuracy'] 
                                       for pred in self.predictions.values()]),
            'models_used': list(self.predictions.keys())
        }
        
        self.summaries['predicted'] = summary
        return summary
    
    def _calculate_trend(self, data):
        """Calculate trend direction (increasing, decreasing, stable)."""
        if len(data) < 2:
            return 'insufficient_data'
            
        # Linear regression to determine trend
        x = np.arange(len(data))
        slope = np.polyfit(x, data, 1)[0]
        
        if abs(slope) < 0.01:  # Threshold for stability
            return 'stable'
        elif slope > 0:
            return 'increasing'
        else:
            return 'decreasing'
    
    def _calculate_stability(self, data):
        """Calculate stability score (0-100, higher = more stable)."""
        if len(data) < 2:
            return 0
            
        # Use coefficient of variation
        cv = (np.std(data) / np.mean(data)) * 100 if np.mean(data) != 0 else 100
        stability = max(0, 100 - cv)
        return min(100, stability)
    
    def get_comparison_summary(self):
        """Generate comparison between actual and predicted summaries."""
        if 'actual' not in self.summaries or 'predicted' not in self.summaries:
            return {}
            
        comparison = {}
        actual = self.summaries['actual']
        predicted = self.summaries['predicted']
        
        for param in actual.keys():
            if param != 'mission_info' and param in predicted:
                comparison[param] = {
                    'actual_mean': actual[param]['mean'],
                    'predicted_mean': predicted[param]['mean'],
                    'mean_difference': predicted[param]['mean'] - actual[param]['mean'],
                    'actual_trend': actual[param]['trend'],
                    'predicted_trend': predicted[param]['trend'],
                    'trend_consistency': actual[param]['trend'] == predicted[param]['trend'],
                    'prediction_accuracy': predicted[param]['prediction_accuracy']
                }
        
        return comparison
    
    def get_all_analysis(self):
        """Get complete analysis including predictions and summaries."""
        success = self.generate_all_predictions()
        if not success:
            return None
            
        actual_summary = self.generate_actual_summary()
        predicted_summary = self.generate_predicted_summary()
        comparison = self.get_comparison_summary()
        
        return {
            'predictions': self.predictions,
            'actual_summary': actual_summary,
            'predicted_summary': predicted_summary,
            'comparison': comparison,
            'analysis_timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }