# Using Plugins in An Application

When the `initialize_config` function creates the plugins requested in a configuration file it registers them with a module called the **plugin manager**.
Applications use the manager to figure out which plugins are installed, to run the plugins, and to access their outputs when they have finished.

The module is named `plugins`.
To use it, import it into your application:

```
from gawp.plugin import plugins
```

## Accessing Plugins

After the module is imported you can refer to the plugins by name, _e.g._ `plugins.geometry` or `plugins.stages`.
These names are all defined when GAWP is first imported, but they are all set to `None`.
After you call `initialize_config` the names are updated and will be references to the objects that implement the stage.

In this example, a notebook defines a workflow that only has the three geometry plugins, so `plugins.stages` is still None
after the setup.

<img src="../images/plugin_manager_demo.png" style="zoom:45%" />

## Running Plugins

To execute the part of the workflow defined by a plugin call the plugin's `apply` method.
The method carries out all of the steps defined by the plugin and saves the result in a Pandas dataframe stored inside the plugin.

Here is an example.
After opening a spredsheet file we can pass it to the `apply` method in the Geometry plugin.
The plugin reads the positions of the foci and saves them in a frame named `position_frame`.
If the Measurements plugin is installed `apply` will also read those positions, and the resulting line segments will be saved in a frame named `segment_frame`.


<img src="../images/plugin_manager_geo_example.png" style="zoom:80%" />

The sections below have a brief overview of the plugins and methods that are most likely to be used in a Jupyter notebook.
For more details see the complete documentation at [Plugin Manager](manager.md).

### Geometry

`plugins.geometry.foci.apply(xls_file)`

:   Read the positions of foci from an open XLS file.

    Saves the results in `plugins.geometry.foci.position_frame`.

`plugins.geometry.foci.apply(xls_file)`

:   Read the positions of measurement points, assemble them into line segments.

    Saves the results in  `plugins.geometry.measurements.measurement_frame` and `plugins.geometry.measurements.segment_frame`.

`plugins.geometry.foci.apply(xls_file)`

:   Run the linearization algorithm, save the results in `plugins.geometry.linearize.linearized_frame`.

`plugins.geometry.apply(xls_file)`

:   Calls the `apply` method for all installed geometry plugins.

### Join

`plugins.join.apply(xls_file)`

:   Create a Pandas DataFrame that has one column of output for each sheet specified in the
    configuration file.

    The data frame is also saved as `plugins.join.combined_frame`.

### Group

`plugins.group.apply(xls_file)`

:   Create a Pandas DataFrame that has one column of output for each sheet specified in the
    configuration file.

    The data frame is also saved as `plugins.join.grouped_frame`.

### Stages

`plugins.stages.apply(fn, df)`

:   The arguments are the name `fn` of the spreadsheet `fn` and a frame `df` that is
    indexed by data point ID and has the name of the line segment closest to the
    point.  Look up the stage breaks for the file and create a Pandas DataFrame
    that has the meiotic stage for each point.

    The result is also saved as `plugins.stages.stage_frame`

Note: The names of segments are in the frame created by the Geometry plugin, in a
column named `seg_name`.  This is how the main loop in the command line application
calls `stages.apply`:

```
plugins.stages.apply(fn, plugins.geometry.linearized.linearized_frame[['seg_name']])
```
