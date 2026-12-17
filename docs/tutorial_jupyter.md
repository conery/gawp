# Using GAWP in a Jupyter Notebook

The Jupyter tutorial is a notebook named `tutorial.ipynb`.
It is included with the sample data that you can download via the README page of the GitHib repo at [https://github.com/conery/gawp](https://github.com/conery/gawp)).

To work on the tutorial, download and unzip the sample data.
You should end up with a new folder named `gawp_demo` with the following items:

```
gawp_demo
├── data                    # a folder for the sample notebooks
│   ├── herm_5.xlsx         # three Imaris spreadsheets with sample data
│   ├── herm_7.xlsx
│   └── herm_9.xlsx
├── gawp.toml               # project configuration file
├── meiotic_stages.xlsx     # spreadsheet with meotic stage definitions
└── tutorial.ipynb          # tutorial for running GAWP in Jupyter
```

Start Jupyter and open the notebook.

> _You can open the notebook with the classic Jupyter web app, Jupyter Lab, or any application that works with `.ipynb` files, as long as that application lets you choose a kernel that uses the Python environment where you installed GAWP._

> _`tutorial.ipynb` was developed and tested using VS Code._

Now simply work through the cells in the notebook, reading the markdown cells that explain what each step does and then executing the code cells.

> _Make sure you execute all of the cells, and execute them in order.  If you're not seeing the output you expect try restarting the kernel and clearing all of the outputs.  Then click in one of the code cells and use the "run all cells above" option._

### What's in the Notebook

Here is a short overview of the tutorial:

- how to open an Imaris spreadsheet
- how to confiure the plugins used in a workflow
- working with the Plugin Manager
- how to use a plugin's `apply` method
- how to automate the workflow (run the `apply` method on all installed plugins)
- saving results in a CSV file

The notebook has several example workflows, from a trivial version that only reads the locations of foci, up through a full workflow that linearizes germlines.
