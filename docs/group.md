# Group

A Group plugin is a Join plugin with a twist.
Instead of simply copying data from one of the input sheets the data is sorted into groups and the output is the number of items in each group.

> _More precisely, the output can be the result of applying any "aggregation function" to the group.  Counting is the default._

The process is best explained using a sheet from one of the example data sets.

A sheet named "Intensity Max Ch=4 Img=1" has a table that connects spots to surfaces.
This is what the sheet looks like in Excel:

<img src="../images/group_sheet.png" style="zoom:100%" />

There are two parts to the table. 
The upper part has the word "Surface" in the Category column, and the lower part (shaded in green) has "Spot" in that column.

The essential thing to know about this table is that unlike most other sheets, the leftmost column, labeled "Intensity Max", does not actually contain intensity values.
Instead, those numbers are IDs.
For the surface rows IDs are numbers ranging from 1 to 53, which is the number of surfaces in the data set.

For the spots, the number in the left column is the ID of the surface that (according to Imaris) the spot is closest to.
Most spots have a 0 in this column, which means the spot is not associated with any surface.
But you can see at the bottom of the figure, in row 5283, there is a 10 in the leftmost column, which means this spot is closest to surface number 10.
Other spots below that have 9, 10, or 11 in the leftmost column, meaning they are close to surfaces with those IDs.

### Algorithm

The Group stage gets its name from `groupby`, another concept borrowed from relational databases and widely used in Pandas and other data science libraries.
The main steps in this plugin are:

1. Split the sheet into two parts and make two data frames, one for surfaces and one for spots

1. Group the spots according to their IDs, and count the number of rows in each group; note that the name of each group is the ID of one of the surfaces

1. Append the counts to the end of the surfaces frame using a join operation that connects counts to surfaces using the ID column

Here is what the group operation looks like:

<img src="../images/group_count.png" style="zoom:100%" />

Note that the first row is the count of the number of spots that have 0 in the "Intensity Max" column.
This count is ignored when the counts are joined with the surfaces.

The result of that join is shown below.
The yellow shading highlights the fact that the join is using the column named "Intensity Max" and that this column appears in both the spots and surfaces frames.

<img src="../images/group_final.png" style="zoom:100%" />

## Configuration

The top level section does not have any options, so a configuration file that includes this module has just a single line. 

| `[group]` |  |  |
| -- | -- | -- | 

Since the section is empty the top level section can be skipped and the configuration can have only subsections for the plugins to install.

To create a Group plugin, use a subsection header that consists of the word "group", a period, and a name.
The name can be any string; it is not used by the plugin itself.
Within each section define the attributes to use for that plugin:

| `[group.X]` |  |  |
| -- | -- | -- |
| `sheet` | (required) | name of the sheet with data to group |
| `column` | (required) | column that contains the data |
| `category_column` | `''` | column for filtering rows |
| `category` | `''` | value for filtering rows |
| `group` |  (required) | the value for rows to group by |
| `aggregation_function` |  `count` | (see below) |
| `aggregation_name` |  (required) | name for the output column |
| `index` | `''` | names of columns for creating IDs |

If the `category_column`, `category`, or `index` attributes are left out they are copied from the Geometry plugin.

The default aggregation function is `count`.  It can be replaced by any other built-in aggregation functions implemented in Pandas (see [Aggregation](https://pandas.pydata.org/pandas-docs/stable/user_guide/groupby.html#aggregation)).

#### Example

This is the configuration section that was used for the example data shown above:

```
[group.intensity]
sheet = 'Intensity Max Ch=4 Img=1'
category_column = 'Category'
category = 'Surface'
group = 'Spot'
column = 'Intensity Max'
aggregation_function = 'count'
aggregation_name = 'RAD51'
```

<img src="../images/group.png" style="zoom:100%" />

## API

The Group plugins are accessed via the [Plugin Manager](manager.md).

### `group`

**Attributes**

|  |  |
| -- | -- |
| `group.sheets` | a list of GroupSheet objects, one for each installed Group plugin |

**Methods**

- `group.apply(f: ExcelFile) -> GeoDataFrame`

:   Apply all Group plugins to the spreadsheet in file `f`.  Returns a GeoDataFrame with one column per plugin.

**Results**

- `group.grouped_frame`

:   A Pandas DataFrame with one column for each group created from the input spreadsheet.  The frame is indexed by focus point ID.

### `group.X`

Each installed Group plugin has its own attributes.  They can be applied individually, and we can access their results separately.

**Attributes**

|  |  |
| -- | -- | 
| `group.sheets[i].sheet_name` | name of the sheet to use for plugin _i_ |
| `group.sheets[i].column` | column that contains the data for plugin _i_ |
| `group.sheets[i].category_column` |  column for filtering rows for plugin _i_ |
| `group.sheets[i].category` | value for filtering rows for plugin _i_ |
| `group.sheets[i].group` | the value for rows to group by for plugin _i_ |
| `group.sheets[i].aggregation_function` | the aggregation function used by plugin _i_ |
| `group.sheets[i].aggregation_name` | name of the output column for plugin _i_ |
| `group.sheets[i].index` | names of columns for creating IDs for plugin _i_ |


**Methods**

- `group.sheets[i].apply(f: ExcelFile) -> GeoDataFrame`

:   Group the data from the input sheet used for plugin _i_.

**Results**

- `group.sheets[i].output_frame`

:   A DataFrame with a single column containing the data from the Imaris spreasheet grouped by this plugin.

- `group.sheets[i].all_columns`

:   A DataFrame with all of the data read from the Imaris sheet for this plugin.

