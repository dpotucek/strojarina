"""Shared helpers for strojarina Flask app."""

import logging
import math
import re
from fractions import Fraction

from flask import jsonify


logger = logging.getLogger(__name__)

# Generic message for unexpected failures - never leak internals to the client.
_GENERIC_ERROR = 'Internal calculation error. Check server logs for details.'


def api_error_response(error):
    """Map an exception to an API error payload and HTTP code.

    ValueError/TypeError/ZeroDivisionError are treated as bad input (400);
    anything else is logged server-side and masked with a generic message (500).
    """
    if isinstance(error, (ValueError, TypeError, ZeroDivisionError)):
        return jsonify({'success': False, 'error': str(error)}), 400
    logger.exception('Unhandled API error: %s', error)
    return jsonify({'success': False, 'error': _GENERIC_ERROR}), 500


def parse_numeric(value):
    """Parse a decimal or fractional number entered in the web UI."""
    if isinstance(value, bool):
        raise ValueError("boolean is not a number")
    if isinstance(value, (int, float)):
        result = float(value)
    else:
        text = str(value).strip().replace(',', '.').replace('⁄', '/')
        if not text:
            raise ValueError("empty value")
        match = re.fullmatch(
            r'([+-]?(?:\d+(?:\.\d*)?|\.\d+))(?:\s+|-)(\d+/\d+)', text
        )
        if match:
            numerator, denominator = match.group(2).split('/')
            if denominator == '0':
                raise ValueError("fraction denominator cannot be zero")
            result = float(match.group(1)) + float(Fraction(int(numerator), int(denominator)))
        elif re.fullmatch(r'[+-]?\d+/\d+', text):
            numerator, denominator = text.split('/')
            if denominator == '0':
                raise ValueError("fraction denominator cannot be zero")
            result = float(Fraction(int(numerator), int(denominator)))
        else:
            result = float(text)
    if not math.isfinite(result):
        raise ValueError("value must be finite")
    return result


def safe_float(value, param_name):
    """Safely convert a decimal or fraction to float with validation."""
    if value is None:
        raise ValueError(f"Missing required parameter: {param_name}")
    try:
        return parse_numeric(value)
    except (ValueError, TypeError, ZeroDivisionError):
        raise ValueError(f"Invalid numeric value for {param_name}: {value}")


def safe_int(value, param_name):
    """Safely convert value to int with validation"""
    if value is None:
        raise ValueError(f"Missing required parameter: {param_name}")
    try:
        return int(value)
    except (ValueError, TypeError):
        raise ValueError(f"Invalid integer value for {param_name}: {value}")
