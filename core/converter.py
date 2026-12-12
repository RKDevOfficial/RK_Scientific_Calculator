"""Unit conversion through SI base units."""
import math

UNITS = {
    'Length': {'mm': .001, 'cm': .01, 'm': 1, 'km': 1000, 'in': .0254, 'ft': .3048, 'mi': 1609.344},
    'Mass': {'mg': .000001, 'g': .001, 'kg': 1, 'lb': .45359237, 'oz': .028349523125},
    'Time': {'ms': .001, 's': 1, 'min': 60, 'h': 3600, 'day': 86400},
    'Speed': {'m/s': 1, 'km/h': 1/3.6, 'mph': .44704, 'knot': 1852/3600},
    'Area': {'cm²': .0001, 'm²': 1, 'km²': 1e6, 'hectare': 10000, 'acre': 4046.8564224},
    'Volume': {'mL': .001, 'L': 1, 'm³': 1000, 'US gal': 3.785411784},
    'Data (decimal/binary)': {'B': 1, 'KB': 1000, 'MB': 1e6, 'GB': 1e9, 'KiB': 1024, 'MiB': 1024**2, 'GiB': 1024**3},
    'Angle': {'rad': 1, 'deg': math.pi/180},
    'Temperature': {'°C': 1, '°F': 1, 'K': 1},
}


def convert(value, category, source, target):
    value = float(value)
    if not math.isfinite(value):
        raise ValueError('Enter a finite number.')
    units = UNITS.get(category, {})
    if source not in units or target not in units:
        raise ValueError('Unsupported units.')
    if category == 'Temperature':
        kelvin = {'°C': lambda v: v+273.15, '°F': lambda v: (v-32)*5/9+273.15, 'K': lambda v:v}[source](value)
        if kelvin < -1e-10:
            raise ValueError('Temperature cannot be below absolute zero.')
        kelvin = max(0, kelvin)
        result = {'°C': lambda v:v-273.15, '°F': lambda v:(v-273.15)*9/5+32, 'K':lambda v:v}[target](kelvin)
    else:
        result = value * (units[source]/units[target])
    if not math.isfinite(result):
        raise ValueError('Result exceeds numerical limits.')
    return result
