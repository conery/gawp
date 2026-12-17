# Geometry

All of the "heavy lifting" of the linearization pipeline is done in the Geometry module.

The data used by this module is typically on a sheet named "Positions" in the Imaris spreadsheet, such as this one from an example data set:

<img src="../images/geo_sheet.png" style="zoom:100%" />

The first set of rows (highlighted in blue) have "Surface" in the Category column.
The second group (highlighted in green) has "MeasurementPoint" in the Category column.

For most projects we want the plugin to make a data point for each surface, combine adjacent measurement points into line segments, and use the linearization algorithm to map each point to the closest line segment.  

The Geometry module defines three plugins to carry out these operations.

##### Foci

The Foci plugin, named `geometry.foci` in configuration files, extracts the rows containing locations for foci (the rows shaded in blue in the figure). It saves them in a GeoDataFrame that has one column, a Point object that has the $x$ and $y$ coordinates.  

The index in the frame is a unique ID based on concatenating the values in the "Surpass Object" and "ID" columns of the sheet (the names of the columns to use are specified in the configuration).

An important note is the IDs in this frame will become the IDs in the final output frame and are used to combine the position data with columns from other sheets.

##### Measurements

The Measurements plugin (`geometry.measurements`) extracts the rows that have "MeasurementPoint" in the Category column.  It saves the points in a GeoDataFrame that is indexed by the measurement point name (taken from the Name column in the input sheet).

The plugin then forms line segments by connecting adjacent measurement points.
These are saved in a second GeoDataFrame, indexed by the segment name (formed by concatenating the names of the starting and ending points).

##### Linearize

The third plugin (`geometry.linearize`) does all the calculations required to map foci to line segments.

The plugin computes the distance from each focus point to every line segment and then selects the line segment that has the shortest distance:

- start by making the cross product of the position frame and segment frame in order to make all combinations of foci and segments (in the example data, there are 100 foci and 16 segments, so the cross product will have 1600 rows)
- compute the distances and add them to the cross product frame.
- group the rows by IDs
- find the minimum distance in each group

The final result is a data frame that has one row for each focus.
In that row are the name of the nearest line segment, the point where a line from the nucleus intersects the line segment, and the total length of a path from the first measurement point up to the intersection point.

## Configuration

The top level section defines options that are used by all Geometry plugins.

| `[geometry]` |  |  |
| -- | -- | -- | 
| `sheet_name` | `'Position'` | name of sheet with position data |
| `category_column` | `'Category'` | name of column with category values |
| `x_coord` | `'Position X'` | name of column with $x$ coordinates |
| `y_coord` | `'Position Y'` | name of column with $y$ coordinates |


The Foci plugin has options that specify which rows have foci and how to create their IDs.

| `[geometry.foci]` |  |  |
| -- | -- | -- | 
| `category` | `'Surface'` | extract rows that have this value in the category column |
| `index` | `['Surpass Object','ID']` | names of columns to concatenate to form IDs |

The options for the Measurements plugin have the same names as the Foci options, but the values specify the attributes of rows that have measurement points.

| `[geometry.measurements]` |  |  |
| -- | -- | -- | 
| `category` | `'MeasurementPoint'` | extract rows that have this value in the category column |
| `index` | `['Name']` | names of columns to use for IDs |

> _Note: the value of the `index` option must be a list, even if the list has a single column name._

The Linearize plugin does not have any options. 
Simply including the plugin name in the configuration is enough to tell GAWP to run the linearizaation step in the workflow.

| `[geometry.linearize]` |  |  |
| -- | -- | -- | 


## API

The Geometry module is accessibe via the [Plugin Manager](manager.md) as `plugins.geometry`.

### `geometry`

**Attributes**

|  |  |
| -- | -- |
| `geometry.sheet_name` | name of the sheet with $x$ and $y$ coordinates of foci and measurement points |
| `geometry.category_column` | name of the column that specifies the type of item |
| `geometry.y_coord` | name of the column with $x$-coordinate values |
| `geometry.x_coord` | name of the column with $x$-coordinate values |

**Methods**

- `geometry.apply(f: ExcelFile) -> GeoDataFrame`

:   Apply all plugins to the spreadsheet in file `f`.  Returns a GeoDataFrame where rows and columns depend on which plugins are installed.  Typically the result has one row per focus and columns define the positions of the foci and the locations of the nearest line segment.

**Results**

Access results via the plugins, _e.g._ `geometry.foci.position_frame`.

### `geometry.foci`

**Attributes**

|  |  |
| -- | -- |
| `geometry.foci.category` |  value in the Category colunn the specifies the row contains a focus |
| `geometry.foci.index` |  names of the columns to use when creating the unique IDs for foci |

> **Note**: The Foci plugin "inherits" settings from Geometry and may have its own value for those settings.  For example, `geometry.foci.sheet_name` is the name of the sheet containing foci._

**Methods**

-  `geometry.foci.apply(f: ExcelFile) -> GeoDataFrame`

:   Extract the locations of foci from the spreadsheet in file `f`, returning a GeoDataFrame.


**Results**

- `geometry.foci.position_frame`

:   A GeoDataFrame with the locations of the foci read from the Imaris spreadsheeet. The index is the unique ID of the focus.

    |  |  |
    | --- | --- |
    | `position` | A Point object with $x$ and $y$ coordinates of the focus |

- `geometry.foci.all_columns`

:   A DataFrame with all of the data used to create the position frame.


### `geometry.measurements`

**Attributes**

|  |  |
| -- | -- |
| `geometry.measurements.category` |  value in the Category colunn the specifies the row contains a focus |
| `geometry.measurements.index` |  names of the columns to use when creating the unique IDs for measurements |

> **Note**: The Measurements plugin "inherits" settings from Geometry and may have its own value for those settings.  For example, `geometry.measurements.sheet_name` is the name of the sheet containing measurement points._

**Methods**

-  `geometry.measurements.apply(f: ExcelFile) -> GeoDataFrame`

:   Extract the locations of measurement points from the spreadsheet in file `f`.  Returns a frame of line segments created from adjance measurement points.


**Results**

- `plugins.geometry.measurement_frame`

:   A GeoDataFrame with the locations of the measurement points read from the Imaris spreadsheeet.  The index is the name of the measurement point.

    |  |  |
    | --- | --- |
    | `point` | a Point object with the $x$ and $y$ coordinates of the measurement point |

- `plugins.geometry.segment_frame`

:   A GeoDataFrame with descriptions of line segments formed by connecting adjacent measurement points.  The index is the name of the line segment, formed by concatenating two measurement point IDs.

    |  |  |
    | --- | --- |
    | `head` |  the point at the start of the segment |
    | `tail` |  the point at the end of the segment |
    | `segment` |  a GeoPandas LINESTRING object with the head and tail of the segment |
    | `orientation` |   a string (NW, NE, SE, SW) intended to be used by visualizaation algorithms |
    | `A` | parameter of the linear equation of the segment (see below) |
    | `C` | parameter of the linear equation of the segment (see below) |
    | `length` |  the length of the segment |
    | `pathlen` |  the sum of distances from the start of the first segment to the start of this segment |

> The `A` and `C` columns have the parameters of the line $Ax + By + C = 0$ connecting each focus to a point on the nearest segment.

- `geometry.measurements.all_columns`

:   A DataFrame with all of the data used to create the measurements frame.

### `geometry.linearize`

**Attributes**

None.

**Methods**

-  `geometry.linearize.apply(points: GeoDataFrame, segments: GeoDataFrame) -> GeoDataFrame`

:   Apply the linearization algorithm using the points read by the Foci plugin and the line segments created by the Measurements plugin.  Returns a frame with linearized foci.

**Results**

- `plugins.geometry.linearized_frame`

:   A GeoDataFrame with the output of the linearization algorithm.  The frame is indexed by the name of a focus point.

    |  |  |
    | --- | --- |
    | `seg_name` | the ID of the line segment closest to the point |
    | `point` | the coordinates of the data point |
    | `head` | the of the closest line segment |
    | `tail` | the tail of the closest line segment |
    | `distance` | the distance from the data point to the line segment |
    | `loc` | the point on the segment that is closest to the data point |
    | `orientation` | a string (NW, NE, SE, SW) intended to be used by visualizaation algorithms |
    | `pathlen` | the sum of distances from the start of the first segment to the start of the segments closest to the point |
    | `pathseg` | the distance from the start of the segment to the location where a line from the data point intersects the segment |
    | `pathloc` | the normalized distance from the start of the first segment to the location where the data point intersects the segment |
