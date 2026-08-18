"""Types for the obotas package."""

# ---> Standard library imports <--- #
from typing import Annotated, Literal, NotRequired, TypedDict

# ---> Third party imports <--- #
from moredantic import RecursiveDictBaseClass
from pydantic import Discriminator, NonNegativeInt, PositiveInt, Tag


type RowType = dict[str, str | int | float]

type ColumnLeafWidthType = (
  PositiveInt
  | Literal[
    'default',
    'full'
  ]
)

type SizeNameType = Literal[
  'small',
  'medium',
  'large'
]

class PaddingConfigType(TypedDict):
  """PaddingConfigType."""
  left: NonNegativeInt
  right: NonNegativeInt
  top: NonNegativeInt
  bottom: NonNegativeInt

class ColumnLeafType(TypedDict):
  """ColumnLeafType."""
  name: str
  identifier: str
  str_format: str
  width: NotRequired[ColumnLeafWidthType]

class ColumnType(RecursiveDictBaseClass[
  str,
  ColumnLeafType,
  'ColumnOrLeafType'
]):
  """ColumnType."""

type ColumnOrLeafType = Annotated[
  (
    Annotated[ColumnType, Tag('column')] |
    Annotated[ColumnLeafType, Tag('leaf')]
  ),
  Discriminator(lambda v: 'column' if (isinstance(v, ColumnType) or 'str_format' not in v) else 'leaf')  # noqa: E501
]

# ! IMPORTANT : Whatever you add to one, add to the other ->
class ConfigType(TypedDict):
  """Configuration Type for the TableString package."""
  add_count_rows_column: bool
  size: SizeNameType
  padding: PaddingConfigType
class PartialConfigType(TypedDict, total=False):
  """Partial Configuration Type for the TableString package."""
  add_count_rows_column: bool
  size: SizeNameType
  padding: PaddingConfigType
# <- Whatever you add to one, add to the other : IMPORTANT !
