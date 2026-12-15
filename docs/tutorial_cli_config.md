## The Configuration File

> _If you haven't done so already you should read the [Introduction to TOML](tutorial_toml.md) section of the tutorial before proceeding with this page._

GAWP configurations use a file format named TOML.
TOML files are plain text and can be opened with any text editor.
Go ahead and open `gawp.toml` now.

Our intial configuration file has just one line:

```
[geometry.foci]
```

That line is a **subsection header**.
In a GAWP configuration subsection headers are the names of plugins, so our first workflow will execute only this one step when we run it.
There are no option specifications, so the workflow will use all of the default values for this plugin.

`geometry.foci` fetches the locations of foci from the Position sheet.
A workflow that consists of just this step will simply read the positions and write them to the output file:

```
$ gawp --log quiet run --preview --file data/herm_5.xlsx
Preview for herm_5:
                          point
                               
pdk.123  POINT (19.469 128.836)
pdk.174   POINT (1.258 138.006)
pdk.293  POINT (21.258 112.538)
...
```

Let's add the linearization algorithm to the workflow.
The linearization algorithm needs to know the locations of line segments so we have to add `geometry.measurements` as well.
The updated configuratin file should look like this:

```
[geometry.foci]
[geometry.measurements]
[geometry.linearize]
```

Save the modified configuration and run the script again:

```
$ gawp --log quiet run --preview --file data/herm_5.xlsx

Preview for herm_5:
        seg_name                   point                    head                   tail   distance ...
uid
pdk.123       AB  POINT (19.469 128.836)  POINT (38.501 141.542)  POINT (39.457 120.56)  19.590598 ...
pdk.174       AB   POINT (1.258 138.006)  POINT (38.501 141.542)  POINT (39.457 120.56)  37.365346 ...
...
```

The column named `point` was there in the previous output.
In the new output the `geometry.measurements` added `seg_name` and all the other columns that are the result of mapping the points to line segments.



