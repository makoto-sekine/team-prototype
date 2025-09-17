import json
from typing import Any, Dict

def get_json_safely(req) -> Dict[str, Any]:
    """Parse JSON body using Flask's cache to avoid consuming the stream.
    Returns empty dict on any failure.
    """
    try:
        raw = req.get_data(cache=True, as_text=True)
        if not raw:
            return {}
        return json.loads(raw)
    except Exception:
        return {}
