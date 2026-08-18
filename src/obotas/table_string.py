"""obotas main module."""

# ---> Standard library imports <--- #
from functools import cached_property
from typing import Self, override

# ---> Third party imports <--- #
from moredantic import BaseModel
from pydantic import model_validator
from wcwidth import wcswidth

# ---> Local imports <--- #
from .constants import DEFAULT_CONFIGS, SIZE_CONFIG
from .types import ColumnLeafType, ColumnType, ConfigType, PartialConfigType, RowType


class TableString(BaseModel):
  """TableString class for creating and formatting tables as strings."""
  #region Model Config + Class Variables
  #endregion Model Config + Class Variables


  #region Instance Fields + Properties
  title: str
  columns: ColumnType
  rows: list[RowType]
  config: PartialConfigType | None = None
  #endregion Instance Fields + Properties


  #region Init Subclass + Abstract Methods
  #endregion Init Subclass + Abstract Methods


  #region Class + Static Methods
  #region _Internal Helper Methods
  #endregion _Internal Helper Methods

  #region Normal Methods
  #endregion Normal Methods

  #region Custom Tool Methods
  #endregion Custom Tool Methods
  #endregion Class + Static Methods


  #region New + Init + Post Init + Validators Methods
  @override
  def __init__(
    self,
    title: str,
    columns: ColumnType | dict[str, ColumnType | ColumnLeafType],
    rows: list[RowType],
    config: PartialConfigType | None = None
  ) -> None:
    if not isinstance(columns, ColumnType):
      columns = ColumnType(columns)
    super().__init__(title = title, columns = columns, rows = rows, config = config)


  @model_validator(mode='after')
  def rows_data_match_column_identifiers(self) -> Self:
    """Validate that each row has the same column identifiers as the columns."""
    errors: list[str] = []
    for i, row in enumerate(self._final_rows):
      missing = [identifier for identifier in self._column_identifiers if identifier not in row]
      if missing:
        errors.append(f"Row {i} is missing column identifiers: {', '.join(missing)}")

      extra = [identifier for identifier in row if identifier not in self._column_identifiers]
      if extra:
        errors.append(f"Row {i} has extra column identifiers: {', '.join(extra)}")

    if errors:
      raise ValueError(';\n'.join(errors))

    return self
  #endregion New + Init + Post Init + Validators Methods


  #region Instance Methods
  #region _Internal Helper Methods
  @cached_property
  def _final_config(self) -> ConfigType:
    return { **DEFAULT_CONFIGS, **(self.config or {}) }


  @cached_property
  def _column_identifiers(self) -> set[str]:
    return {leaf['identifier'] for leaf in self._final_columns.leafs}


  @cached_property
  def _num_col(self) -> int:
    return len(self._column_identifiers)


  @cached_property
  def _num_rows(self) -> int:
    return len(self.rows)


  @cached_property
  def _depth_col(self) -> int:
    return self.columns.max_depth


  @cached_property
  def _default_col_width(self) -> int:
    return SIZE_CONFIG[self._final_config['size']]


  @cached_property
  def _width_between_columns_texts(self) -> int:
    return self._final_config['padding']['left'] + self._final_config['padding']['right'] + 1


  @cached_property
  def _total_horizontal_padding(self) -> int:
    return self._final_config['padding']['left'] + self._final_config['padding']['right']


  @cached_property
  def _title_text_width(self) -> int:
    return sum(
      self._total_column_name_width(col) for col in self._final_columns.values()
    ) + self._width_between_columns_texts * (len(self._final_columns.values()) - 1)


  @cached_property
  def _final_columns(self) -> ColumnType:
    if not self._final_config['add_count_rows_column']:
      return self.columns
    count_column = ColumnLeafType(
      name = '#',
      identifier = '#',
      str_format = '>{}',
      width = self._num_rows // 10 + 1
    )
    final_columns = { '#': count_column, **dict(self.columns.items()) }
    return ColumnType(final_columns)


  @cached_property
  def _final_rows(self) -> list[RowType]:
    if not self._final_config['add_count_rows_column']:
      return self.rows
    final_rows: list[RowType] = []
    for i, row in enumerate(self.rows):
      new_row = row.copy()
      new_row['#'] = i + 1
      final_rows.append(new_row)
    return final_rows


  def _total_column_name_width(
    self,
    column: ColumnType | ColumnLeafType,
    text: str | None = None
  ) -> int:
    iteratable = column.leafs if isinstance(column, ColumnType) else [column]
    total = 0
    for col in iteratable:
      width = col.get('width', 'default')
      if isinstance(width, int):
        total += width
      elif width == 'default':
        total += self._default_col_width
      elif width == 'full':
        total += max(wcswidth(col['name']),
                     *(wcswidth(str(row[col['identifier']])) for row in self._final_rows))

    total += self._width_between_columns_texts * (len(iteratable) - 1)
    if text:
      return total - (wcswidth(text) - len(text))

    return total


  @cached_property
  def _total_text_width_per_column(self) -> dict[str, int]:
    widths: dict[str, int] = {}
    for column in self._final_columns.leafs:
      width = column.get('width', 'default')
      if isinstance(width, int):
        widths[column['identifier']] = width
      elif width == 'default':
        widths[column['identifier']] = self._default_col_width
      elif width == 'full':
        widths[column['identifier']] = max(
          wcswidth(column['name']),
          *(wcswidth(str(row[column['identifier']])) for row in self._final_rows)
        )

    return widths


  def _row_value_format_width(self, column: str, text: str) -> int:
    return self._total_text_width_per_column[column] - (wcswidth(text) - len(text))


  @cached_property
  def _columns_to_str(self) -> str:  # noqa: C901, PLR0912
    final = ''
    for col_row in range(self._depth_col):
      # Horizontal line before every column row
      final += '+'
      for depth, name, col in self._final_columns.iter_over_depthness(col_row):
        middle = (depth + self._depth_col - 1) / 2.0
        if depth == col_row:
          final += f"{'-' * (self._total_column_name_width(col) + self._total_horizontal_padding)}"
        elif middle == col_row - 0.5:
          if isinstance(col, ColumnType):
            width_format = self._total_column_name_width(col, name)
            final += (f"{' ' * self._final_config['padding']['left']}"
                      f"{name:^{width_format}.{width_format}}"
                      f"{' ' * self._final_config['padding']['right']}")
          else:
            width_format = self._total_column_name_width(col, col['name'])
            final += (f"{' ' * self._final_config['padding']['left']}"
                      f"{col['name']:^{width_format}.{width_format}}"
                      f"{' ' * self._final_config['padding']['right']}")
        else:
          final += f"{' ' * (self._total_column_name_width(col) + self._total_horizontal_padding)}"
        final += '+'
      final += '\n'
      # Padding top
      for _ in range(self._final_config['padding']['top']):
        for _depth, _name, col in self._final_columns.iter_over_depthness(col_row):
          final += f"|{' ' * (self._total_column_name_width(col) + self._total_horizontal_padding)}"
        final += '|\n'
      # Column names row
      for depth, name, col in self._final_columns.iter_over_depthness(col_row):
        if depth == col_row:
          if isinstance(col, ColumnType):
            width_format = self._total_column_name_width(col, name)
            final += (f"|{' ' * self._final_config['padding']['left']}"
                      f"{name:^{width_format}.{width_format}}"
                      f"{' ' * self._final_config['padding']['right']}")
          elif col_row == self._depth_col - 1:
            width_format = self._total_column_name_width(col, col['name'])
            final += (f"|{' ' * self._final_config['padding']['left']}"
                      f"{col['name']:^{width_format}.{width_format}}"
                      f"{' ' * self._final_config['padding']['right']}")
          else:
            final += f"|{' ' * (self._total_column_name_width(col) + self._total_horizontal_padding)}"  # noqa: E501
        else:
          middle = (depth + self._depth_col - 1) / 2.0
          if middle == col_row:
            width_format = self._total_column_name_width(col, col['name']) # pyright: ignore[reportArgumentType]
            final += (f"|{' ' * self._final_config['padding']['left']}"
                      f"{col['name']:^{width_format}.{width_format}}"
                      f"{' ' * self._final_config['padding']['right']}")
          else:
            final += f"|{' ' * (self._total_column_name_width(col) + self._total_horizontal_padding)}"  # noqa: E501
      final += '|\n'
      # Padding bottom
      for _ in range(self._final_config['padding']['bottom']):
        for _depth, _name, col in self._final_columns.iter_over_depthness(col_row):
          final += f"|{' ' * (self._total_column_name_width(col) + self._total_horizontal_padding)}"
        final += '|\n'
      # Horizontal line after last column row
      if col_row == self._depth_col - 1:
        final += '+'
        for _depth, _name, col in self._final_columns.iter_over_depthness(col_row):
          final += f"{'-' * (self._total_column_name_width(col) + self._total_horizontal_padding)}+"
        final += '\n'
    return final


  @cached_property
  def _rows_to_str(self) -> str:
    final = ''
    for row in self._final_rows:
      # Padding top
      for _ in range(self._final_config['padding']['top']):
        for col in self._final_columns.leafs:
          final += f"|{' ' * (self._total_column_name_width(col) + self._total_horizontal_padding)}"
        final += '|\n'
      # values row
      for col in self._final_columns.leafs:
        width_format = self._row_value_format_width(col['identifier'], str(row[col['identifier']]))
        final += (f"|{' ' * self._final_config['padding']['left']}"
                  f"{row[col['identifier']]:{col['str_format'].replace('{}', f'{width_format}')}}"
                  f"{' ' * self._final_config['padding']['right']}")
      final += '|\n'
      # Padding Bottom
      for _ in range(self._final_config['padding']['bottom']):
        for col in self._final_columns.leafs:
          final += f"|{' ' * (self._total_column_name_width(col) + self._total_horizontal_padding)}"
        final += '|\n'
      final += '+'
      for col in self._final_columns.leafs:
        final += f"|{'-' * (self._total_column_name_width(col) + self._total_horizontal_padding)}+"
      final += '|\n'
    return final.replace('+|', '+')


  @cached_property
  def _table_string(self) -> str:
    final = ''
    final += f"+{'-' * (self._title_text_width + self._total_horizontal_padding)}+\n"
    for _ in range(self._final_config['padding']['top']):
      final += f"|{' ' * (self._title_text_width + self._total_horizontal_padding)}|\n"
    final += (f"|{' ' * self._final_config['padding']['left']}"
              f"{self.title:^{self._title_text_width}}"
              f"{' ' * self._final_config['padding']['right']}|\n")
    for _ in range(self._final_config['padding']['bottom']):
      final += f"|{' ' * (self._title_text_width + self._total_horizontal_padding)}|\n"
    final += self._columns_to_str
    final += self._rows_to_str
    return final
  #endregion _Internal Helper Methods

  #region Normal Methods
  @override
  def __str__(self) -> str:
    return self._table_string
  #endregion Normal Methods

  #region Custom Tool Methods
  #endregion Custom Tool Methods
  #endregion Instance Methods
