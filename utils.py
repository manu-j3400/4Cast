#utils.py

def f_to_c(fahrenheit):
    """Convert Fahrenheit to Celsius."""
    return (fahrenheit - 32) * 5.0/9.0

def c_to_f(celsius):
    """Convert Celsius to Fahrenheit."""
    return (celsius * 9.0/5.0) + 32

def heat_index(temp_f, humidity):
    "Calculate heat index (Farenheit)"
    T = temp_f
    H = humidity

    return (
        -42.379
        + 2.04901523 * T
        + 10.14333127 * H
        - 0.22475541 * T * H
        - 6.83783e-3 * T**2
        - 5.481717e-2 * H**2
        + 1.22874e-3 * T**2 * H
        + 8.5282e-4 * T * H**2
        - 1.99e-6 * T**2 * H**2
    )

def wind_chill(temp_f, wind_mph):
    "Calculate wind chill (Farenheit)"
    T = temp_f
    W = wind_mph

    return (35.74 + 0.6215 * T + (- 35.75 * (W ** 0.16)) + (0.4275 * T * (W ** 0.16)))

def feels_like(temp_f, humidity, wind_mph):
    if temp_f >= 68:
        return heat_index(temp_f, humidity)
    elif temp_f <= 50 and wind_mph > 3:
        return wind_chill(temp_f, wind_mph)
    else:
        return temp_f



