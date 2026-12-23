# structured_output_pydantic.py
# Validates model-like JSON output with Pydantic (no API key).
from pydantic import BaseModel, Field, ValidationError
from typing import Literal
import json

class CodeReview(BaseModel):
    risk: Literal["low", "medium", "high"]
    explanation: str = Field(min_length=5)
    safe_to_run: bool

def parse_and_validate(raw_text: str) -> CodeReview:
    # In production, use strict JSON mode / tool schema where available.
    data = json.loads(raw_text)  # may raise JSONDecodeError
    return CodeReview.model_validate(data)

if __name__ == "__main__":
    good = '{"risk":"high","explanation":"Uses shell=True with untrusted input.","safe_to_run":false}'
    bad = '{"risk":"critical","explanation":"ok","safe_to_run":"yes"}'
    print(parse_and_validate(good))
    try:
        parse_and_validate(bad)
    except (ValidationError, json.JSONDecodeError) as e:
        print("VALIDATION ERROR:")
        print(e)
