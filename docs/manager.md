# Plugin Manager

The Plugin Manager is a module that keeps track of which plugins have been installed for an application and provides us an interface for working with the plugins.

To use the manager import a global variable named `plugins`:

```
from gawp.plugin import plugins
```

The variable is a reference to an object with attributes that have the same names as the top level sections in a configuration file.
For example, `plugins.geometry` is a reference to the Geometry module, `plugins.join` gives us access to the Join plugins, and so on.

Here is a complete list:

- `plugins.io`
:   Provides access to the IO module; use it to call functions defined in that module, _e.g._ 
```
        >>> plugins.io.get_spreadsheet_names()
```

- `plugins.geometry`
:   A reference to the Geometry module.  Any Geometry plugins that were installed are accessibe by name, for example `plugins.geometry.foci`.

- `plugins.join`
:   A reference to the Join module. Use an expression of the form `plugins.join.sheets[i]` to access one of the plugins.

- `plugins.group`
:   References the Group module.  Use `plugins.group.sheets[i]` to access a plugin.

- `plugins.stages`
:   A reference to the Stages plugin.

#### Test to Make Sure Modules Are Installed

GAWP uses a function named `initialize_config` to install plugins (it's described on the page for the [Config module](config.md#configuration-cells-in-jupyter-notebooks)).
When it is called it resets all of the fields of `plugins` to None.

If you try to make a reference to an attribute of a plugin that was not installed you will get a error message that might seem confusing.
Here is an example, after initializing a workflow that does not include Join plugins:

<img src="../images/plugins_error.png" style="zoom:45%" />

This error occurred because `plugins.join` is None and Python tried to look up the "sheets" attribute of None.

To avoid these kinds of errors, check to make sure a plugin exists before accessing its attributes:

<img src="../images/plugins_ok.png" style="zoom:45%" />



