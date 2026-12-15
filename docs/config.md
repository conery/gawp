# Configuring Plugins

GAWP configurations are written in a simple language named TOML.

> _TOML stands for "Tom's Obvious Minimal Language".  It's widely used in a variety of settings and as easy to use as its name implies.  Learn more at [`https://toml.io`](https://toml.io)._

## TOML File Organization

TOML files are plain text documents that can be opened and edited by any text editor.

### Sections

A configuration has **sections** that begin with a section name enclosed in brackets.
Below the section header are specifications of options that apply to that section.

Here is an simple example:

```
[io]
spreadsheets = 'data/herm_5.xlsx'

[geometry]
sheet_name = 'Position'
...
```

The document has two sections, one for settings for the IO module and one for settings for the Geometry module.

The options in each section are basically Python assignment statements, with an option name, an equal sign, and the value for that option. Values can be integers, strings, or lists.

### Subsections

A section can have one or more **subsections**.
Subsection names have two parts:  the name of the enclosing section, a period, and the name of the subsection.

Here is the example above with a two subsections added under `geometry`:

```
[io]
spreadsheets = 'data/herm_5.xlsx'

[geometry]
sheet_name = 'Position'
category_column = 'Category'

[geometry.foci]
category = 'Surface'
index = ['Surpass Object','ID']

[geometry.measurements]
category = 'MeasurementPoint'
index = 'Name'
```

Subsections make it easier to organize options that are shared across several parts of the document:

> _All options defined for a top level section also apply to its subsections._

In this example we have a top level `geometry` section that defines values for `sheet_name` and `category_column`.
The two subsections, `foci` and `measurements`, define values for `category` and `index` that will be used in those sectios.

## Plugins Are Defined by Subsections

The most important thing to know about GAWP configuration files is that **plugins correspond to subsections.**

> _To use a plugin in a workflow the configuration file must have a subsection that has the name of the plugin._

Any options defined under the section heading apply to all plugins in that section, while options defined under a subsection heading apply only to that plugin.

This example has two groups, one for Geometry plugins and one for Join plugins (which copy data from a specified sheet to the output frame):

```
[geometry]
sheet_name = 'Position'             # options used by foci and measurements
category_column = 'Category'
...

[geometry.foci]
category = 'Surface'                # category name for foci
...

[geometry.measurements]
category = 'MeasurementPoint'       # category name for measurements
...

[join]

[join.volume]
sheet_name = 'Volume'               # sheet name for volume data
...

[join.sphericity]
sheet_name = 'Sphericity'           # sheet name for sphericity data
...
```

In this example, the value of `sheet_name` defined in the `geometry` section will be used in both the `foci` plugin and the `measurements` plugin.  However, the `volume` and `sphericity` plugins each define their own sheet name.

### Defaults

Every option has a default value.  If an option name does not appear in a section or subsection GAWP will use the default value.

It so happens that `"Postion"` is the default value for `sheet_name` and `"Category"` is the default for `category_column` in the `geometry` plugin.
The settings in the `foci` and `measurements` subsections are also defaults, so the configuration above can be simplified to just

```
[geometry]
[geometry.foci]
[geometry.measurements]

[join]

[join.volume]
sheet_name = 'Volume'               # sheet name for volume data
...
```

Since the top level `geometry` and `join` sections are now empty -- all plugins in those sections will use the same default values for all shared options -- we can leave out the section headers, too.  

But we still need to include the subsection headers, even though all options use defaults, since we need to include the subsection header to tell GAWP to install that plugin. 

The new simplified configuration now has just four subsections, two of them empty:

```
[geometry.foci]

[geometry.measurements]

[join.volume]
sheet_name = 'Volume'               # sheet name for volume data
...

[join.sphericity]
sheet_name = 'Sphericity'           # sheet name for sphericity data
...
```

### Overrides

A subsection can override settings defined in a top level section.  For example, if for some reason the measurement points are on a different sheet there could be a `sheet_name` setting under the `measurements` subsection header:

```
[geometry]
sheet_name = 'Position'
category_column = 'Category'

[geometry.foci]
category = 'Surface'
index = ['Surpass Object','ID']

[geometry.measurements]
sheet_name = 'Other'
category = 'MeasurementPoint'
index = 'Name'
```

In this example the value of `sheet_name` is `"Position"` in the `foci` section but `"Other"` in `measurements`.

## Configuration Sections

Here are some notes about the sorts of things that can be put in a TOML specification for a GAWP workflow.

The details about the names of plugins, their options and default settings can be found in the Modules section.

### IO

There are no plugins defined in the IO module, but the module does define several functions that can be imported into a script or a notebook for batch processing of several Imaris spreadsheets.
The `io` section of a configuration has options that are used by these functions.

- `spreadsheets` is a pattern, for example `"data/*.xlsx"`; the `workflow` module will use this pattern to open every file with a name that matches this pattern

- `output_dir` is the name of a directory where output files will be written

- `output_name` is a pattern used to create output file names so each output has a name that is associated with the input file name

See [IO](io.md) for a complete description.

### Geometry

The Geometry module defines three plugins:

- `foci` reads the $x$ and $y$ coordinates of foci

- `measurements` reads coordinates of measurement points and organizes adjacent points into a sequence of line segments

- `linearize` runs the linearization algorithm, mapping all foci to the closest line segment

Usually a configuration will include all three plugins, but there might be situations where a workflow could leave out one or more of them.

- A workflow with `foci` only will have only the locations of the foci in its final output, matched with volume and sphericity if those plugins are also included

- A workflow with `measurements` only will save descriptions of the line segments (but Join plugins could not be included because they depend on foci locations)

- A workflow with no Geometry plugins won't have any location data, but if combined with Join plugins could be used to save the volume and sphericity of the foci

See [Geometry](geometry.md) for a complete description of all plugins and their options.

### Join and Group

The Join and Group modules do not define any plugins, but rather a template for creating new plugins based on names from the configuration.

When a configuration has a subsection with a name like `join.x` GAWP will use the template to create and install a Join plugin named `x`.  Similarly, a heading like `group.x` will create and install a Group plugin named `x`.

The new module does not have any default option settings.
At a minimum, each of these plugin sections need `sheet_name` and `column` options (as shown in the examples above).

See [Join](join.md) and [Group](group.md) for descriptions of what these plugins do and what their options are.

## Configuration Cells in Jupyter Notebooks

When running GAWP from a Jupyter notebook the easiest way to configure a workflow is to define a multiline string that has the TOML specification.

Here is an example of how to define the workflow that uses all three Geometry plugins:

```
WF = '''
[geometry]
[geometry.foci]
[geometry.measurements]
'''
```

Now to install the plugins import the function that configures a workflow and pass it the string:

```
from gawp.config import initialize_config

initialize_config(WF)
```

From here you can access the installed plugins via the [plugin manager](manager.md).
For example, this code cell opens an Imaris spreadsheet and then runs all of the installed Geometry plugins:

```
from gawp.io import open_spreadsheet
from gawp.plugin import plugins

xls_file = open_spreadsheet('data/herm_5.xlsx')
df = plugins.geometry.apply(xls_file)
```

The next section ([Using Plugins in an Application](manager_intro.md)) has some more examples of how to use plugins and access their results.

## Configuration Files for the Command Line Script

By default `gawp`, the command line application installed by pip, looks for a file named `gawp.toml` in the directory where the script is started.

When you type `gawp run` in a terminal window the script will open the configuration, install the plugins, and run the full workflow.

Here is an example, using the simple `gawp.toml` file sample data for the command line tutorial.
This file has just one plugin, `geometry.foci`, so all it will do is print the locations of all the foci.

```
$ gawp --log quiet run --preview --file data/herm_5.xlsx
Preview for herm_5:
                          point
                               
pdk.123  POINT (19.469 128.836)
pdk.174   POINT (1.258 138.006)
pdk.293  POINT (21.258 112.538)
```

You can tell the script to use a different configuration by including the `--config` option on the command line.
In this example we're using a configuration that has a complete set of Geometry and Join plugins:

```
 $ gawp --log quiet run --preview --file data/herm_5.xlsx --config configs/full.toml
Preview for herm_5:
        seg_name                   point                    head                   tail orientation  ...     pathlen    pathseg   pathloc  Volume  Sphericity
uid                                                                                                  ...                                                     
pdk.123       AB  POINT (19.469 128.836)  POINT (38.501 141.542)  POINT (39.457 120.56)          SE  ...    0.000000  11.826586  0.049429   0.017       0.731
pdk.174       AB   POINT (1.258 138.006)  POINT (38.501 141.542)  POINT (39.457 120.56)          SE  ...    0.000000   1.837206  0.007679   0.001       0.561
pdk.293       BC  POINT (21.258 112.538)   POINT (39.457 120.56)  POINT (40.56 110.826)          SE  ...   21.003778   5.921892  0.112534   0.025       0.747
```


