# Introduction to TOML

GAWP uses TOML as the format for defining plugins to use in a workflow.

> _TOML stands for "Tom's Obvious Minimal Language".  It's widely used in a variety of settings and as easy to use as its name implies.  Learn more at [`https://toml.io`](https://toml.io)._

TOML specifications are written in plain text and typically saved in a file with a `.toml` extension.

GAWP's command line application always reads a TOML file.  By default it looks for `gawp.toml` in the directory where the command is run, but users can override that and specify a different file.

Jupyter notebooks can also load configurations from a file, but since one of the main reasons to use a notebook is for interactive experimentation it's often more convenient to write a configuration in a code cell in the noteboo.  We'll see how to do that in the notebook tutorial.

## Document Structure

Here is an example of a TOML specification for a GAWP workflow:

```
[io]
spreadsheets = 'data/herm*.xlsx'
output_dir = './output'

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

The lines that have names enclosed in square brackets are **section headers**.

- A section header that is just a single word, like `io` or `geometry`, is a **top level** section

- A header that has two words separated by a period defines a **subsection**.  In this example `foci` and `measurements` are subsections of the top level `geometry` section.

The lines that look like Python assignment statements are **options**.


#### Subsection Names Specify Plugins

As mentioned on the home page GAWP is organized as a set of **plugins**.  The plugins to use in any given workflow are specified in a TOML file.  Now we can see that the plugins that will be installed correspond to the subsection names in the document.

In the example above, the workflow has just two plugins, `foci` and `measurements`.  When GAWP executes this workflow it will open a spreadheet, extract the locations of the foci and measurements, and write the locations of the foci to an output file.

If we want the workflow to do anything else, _e.g._ execute the linearization algorithm to map foci to measurements, we'll have to add the plugin for that step to the configuration.  We'll see how to do so in the tutorials.

## Options

Inside each section there are **options** on lines that look like Python assignment statements: they have an option name, an equal sign, and a value.  In most cases the values are strings, but it's possible to have numbers, lists, or other Python data types.

#### Top Level Options Apply to All Subsections

Any options defined in a top level section define values that can be used in all subsections.

In the example above, `sheet_name` is defined in the `geometry` section, so that means the two plugins in that section (`foci` and `measurements`) have options named `sheet_name` with a value of `"Positions"`.  In other words, both plugins will read their data from the sheet named "Positions" in the Imaris spreadsheet.

#### Subsection Options are Local to the Subsection

Options defined in a subsection are specific to that plugin.  In the example above we can see that the `foci` plugin will use rows where the "Category" column has the word "Surface" and the `measurements` plugin will use rows where "Category" is "MeasurementPoint".

It is also possible to use a subsection option to override the settings in the top level section.  For example, if for some reason the measurement points are on a different sheet there could be a `sheet_name` setting under the `measurements` subsection header.

## Options Have Default Values

Sections and subsections have many more options than the ones shown in the example above.  For example, `geometry` has options that specify which columns in the spreadsheet have the coordinates of data points:

```
x_coord = 'Position X'
y_coord = 'Position Y'
```

Since these options are in the top level `geometry` section they apply to both the `foci` and `measurements` plugins.

The implied option values are created automatically and used by all plugins.  When the workflow shown above is executed GAWP will read the locations of foci and measurement points from the "Position X" and "Position Y" columns.

A complete list of all of the default settings and their values can be found in the Plugins section of the documentation.

!!! tip "Summary"
    The key point in this introduction to TOML is that the plugins used in a GAWP workflow correspond to the names of **subsections** in the TOML file.  If we want our workflow to include a certain step we need to add a subsection with the name of that step to the TOML file.


