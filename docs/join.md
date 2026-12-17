# Join

A Join plugin copies data without modifying it and saves it in a table that can be combined with results from other plugins.
The configuration file specifies which sheets have the data and which columns on those sheets to copy.

The name "join" comes from relational databases, where the concept originated.
It is now standard terminology in R, Pandas, and other data science libraries that work with tabular data.
The tables created by the Join plugin have names for data points that are compatible with the names assigned by other plugins.
Typically this is a name formed by combining the Category and ID columns in each table.
A join operation makes sure rows with matching IDs are aligned with each other.

<img src="../images/join_example.png" style="zoom:100%" />

A confguration can define any number of Join plugins.
Each of these is implemented by a JoinSheet object.
The API for accessing the individual plugins uses the `sheets` attribute of the top level module, which returns a list of JoinSheet objects.

Here is an example that shows how to access one of the plugins and get its attributes:

<img src="../images/join_sheets.png" style="zoom:50%" />

## Configuration

The top level section does not have any options, so a configuration file that includes this module has just a single line. 

| `[join]` |  |  |
| -- | -- | -- | 

Since the section is empty the top level section can be skipped and the configuration can have only subsections for the plugins to install.

To create a Join plugin, use a subsection header that consists of the word "join", a period, and a name.
The name can be any string; it is not used by the plugin itself.
Below the subsection header define the attributes to use for that plugin.

| `[join.X]` |  |  |
| -- | -- | -- | 
| `sheet_name` | (required) | name of the sheet with data to join |
| `column` | (required) | column that contains the data to copy |
| `category_column` | `''` | column for filtering rows |
| `category` | `''` | value for filtering rows |
| `index` | `''` | names of columns for creating IDs |

The first two attributes are required.  If the remaining attributes are left out they are copied from the Geometry module (which means the configuration needs to include `[geometry]` if any defaults are used).

#### Example

This configuration copies data from the Volume and Sphericity sheets, using the default column names for IDs.

```
[join.volume]
sheet = 'Volume'
column = 'Volume'

[join.sphericity]
sheet = 'Sphericity'
column = 'Sphericity'
```

Here is the frame produced by the stage, with columns ready to be included in the final output:

<img src="../images/join_output.png" style="zoom:45%" />


## API

The Join plugins are accessed via the [Plugin Manager](manager.md).

### `join`

**Attributes**

|  |  |
| -- | -- |
| `join.sheets` | a list of JoinSheet objects, one for each installed Join plugin |

**Methods**

- `join.apply(f: ExcelFile) -> GeoDataFrame`

:   Apply all Join plugins to the spreadsheet in file `f`.  Returns a GeoDataFrame with one column per plugin.

**Results**

- `join.combined_frame`

:   A Pandas DataFrame with one column for each sheet copied from the input spreadsheet.  The frame is indexed by focus point ID.

### `join.X`

Each installed Join plugin has its own attributes.  They can be applied individually, and we can access their results separately.

**Attributes**

|  |  |
| -- | -- | 
| `join.sheets[i].sheet_name` | name of the sheet to use for plugin _i_ |
| `join.sheets[i].column` | column that contains the data for plugin _i_ |
| `join.sheets[i].category_column` |  column for filtering rows for plugin _i_ |
| `join.sheets[i].category` | value for filtering rows for plugin _i_ |
| `join.sheets[i].index` | names of columns for creating IDs for plugin _i_ |

**Methods**

- `join.sheets[i].apply(f: ExcelFile) -> GeoDataFrame`

:   Copy the data from the input sheet used for plugin _i_.

**Results**

- `join.sheets[i].output_frame`

:   A DataFrame with a single column containing the data copied from the Imaris spreasheet for this plugin.

- `join.sheets[i].all_columns`

:   A DataFrame with all of the data read from the Imaris sheet for this plugin.
