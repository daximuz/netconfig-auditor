"""Check that data obeys the YANG model before it is compared."""
from pathlib import Path

from yangson import DataModel
from yangson.enumerations import ContentType
from yangson.exceptions import YangsonException

YANG_DIR = Path(__file__).resolve().parent.parent / "yang"


class ModelError(ValueError):
    """Raised when data does not conform to l1-audit-baseline.yang."""


def validate(data):
    """Validate a dict against the YANG model; raise ModelError if invalid."""
    model = DataModel.from_file(str(YANG_DIR / "yang-library.json"), [str(YANG_DIR)])
    try:
        instance = model.from_raw(data)
        instance.validate(ctype=ContentType.config)
    except YangsonException as error:  # base class of all yangson errors
        raise ModelError("{}: {}".format(type(error).__name__, error)) from error
    return True
