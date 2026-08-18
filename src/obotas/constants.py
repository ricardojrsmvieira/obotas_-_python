"""obotas constants module."""

# ---> Third party imports <--- #
from moredantic import LiterallyValidatedDict

# ---> Local imports <--- #
from .types import ConfigType, SizeNameType


SIZE_CONFIG = LiterallyValidatedDict[SizeNameType, int]({
  'small': 4,
  'medium': 7,
  'large': 10
})


DEFAULT_CONFIGS = ConfigType(
  add_count_rows_column = True,
  size = 'medium',
  padding = {
    'left': 1,
    'right': 1,
    'top': 0,
    'bottom': 0
  }
)
