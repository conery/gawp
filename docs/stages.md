# Stages

The data for adding transitions between meiotic stages is kept in a separate spreadsheet from the data exported by Imaris.

This extra spreadsheet has one row for every data set.
The leftmost column has the names of Imaris spreadsheets.
Next to that are columns for transitions between stages and additional notes.

<img src="../images/stages_example.png" style="zoom:100%" />

The Stages plugin creates a new column to add to the final output.
For each data point the plugin uses the ID of the closest line segment (now saved in the `seg_name` column of the linearized data frame) to assign the meiotic stage according to the measurement points in the stage table.

## Configuration

The Stages plugin is included in a workflow by adding a section named `stages` to the configuration.

> _This is an exception to the rule that plugin names correspond to subsection headings; for Stages the plugin is a top level section header._

| `[stages]` |  |  |
| -- | -- | -- |
|    |  **Default** | **Note** |
| `file` | (required) | name of the XLS file with stage transitions |
| `index` | `'GonadID'` | the name of the column with file names |
| `filter_column` | `'Stitched?'` | name of a column to filter rows |
| `filter` | `'TRUE'` | use rows that have this value in the filter column |
| `stage_columns` | `['TZ_start','TZ_end','Pachy_end']` | the names of the columns with stage transitions |
| `stage_names` | `['PMT', 'TZ', 'PACH'` | the names to use in the output |

#### Example

Here is part of the output for the example data:

<img src="../images/stages_output.png" style="zoom:40%" />

The plugin looked in columns named `TZ_start`, `TZ_end`, and `Pachy_end` to find the transitions.
For example, since `TZ_start` is `G` for this data set, all rows in the linearized frame that have a segment that starts before `G` are assigned `PMT` (the output name for this stage).
All rows that have segments between `G` and `L` are assigned `TZ`, and so on.

**Note:** The plugin does not make any assumptions about names of stages or how many stages there are.
As long as the number of column names matches the number of stage names the names will be assigned.

## API

The Stages plugin is accessed via the [Plugin Manager](manager.md).

**Attributes**

|  |  |
| -- | -- |
| `stages.file` |  name of the XLS file with stage transitions |
| `stages.index`  | the name of the column with file names |
| `stages.filter_column`  | name of a column to filter rows |
| `stages.filter` | value used by the filter column |
| `stages.stage_columns`  | the names of the columns with stage transitions |
| `stages.stage_names` | the names to use in the output |

**Methods**

- `stages.read_stage_boundaries() -> DataFrame`

:   Opens the XLS file containing stage transitions (using the file name from the configuration), returns the contents as a Pandas DataFrame indexed by the values in the column specified in the configuration.

- `stages.apply(fn, segments) -> DataFrame`

:   Assign meiotic stage names to each data point.  `fn` is the name of a data set (the name of the file used to find stage names in the stage transitions table).
    `segments` is a frame with segment names, indexed by data point ID.
    Returns a copy of the segments frame with a new column containing the meiotic stage assigned to each focus.

**Results**

- `stages.boundaries`

:   A Pandas DataFrame based on the contents of the stage transitions spreadsheet, containing one row per data set.

- `stages.stage_frame`

:   A Pandas DataFrame created by the `apply` method.  It will have the same number of rows and same index as the
    segments frame passed to `apply`, and one column with assigned stage names.

