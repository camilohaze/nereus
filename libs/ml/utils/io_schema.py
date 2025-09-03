from __future__ import annotations

INPUT_SCHEMA = {"type":"object","required":["features"],"properties":{"features":{"type":"array","items":{"type":"number"}}}}
OUTPUT_SCHEMA = {"type":"object","required":["prediction"],"properties":{"prediction":{"type":"number"}}}
