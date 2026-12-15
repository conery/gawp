#
# Configuration
#
# Read the configuration file and instantiate plugins
#

import logging
from pathlib import Path
import tomllib

from .plugin import plugins
from .io import IO
from .stages import Stages
from .geometry import Geometry
from .foci import Foci
from .measurements import Measurements
from .linearize import Linearize
from .join import Join, JoinSheet
from .groupby import Group, GroupSheet

# Constants imported by other modules

DEFAULT_CONFIG_FILE_NAME = 'gawp.toml'

def initialize_config(text = None, fn = None):
    '''
    Configure the plugins usings TOML formatted specs, either from
    text (e.g. when called from a notebook) or from a file (when
    called from a command line app).)  

    Arguments:
        text: a string in TOML format
        fn:  the name of a TOML file
    '''

    def create_geometry_plugins(dct):
        '''
        Pull out the subsections for foci, measurements, and linearization to insantiate
        the plugins, then instantiate the top level section.
        '''
        foci_opts = dct.pop('foci', None)
        meas_opts = dct.pop('measurements', None)
        line_opts = dct.pop('linearize', None)

        if line_opts and (foci_opts is None or meas_opts is None):
            raise ValueError("configuration: linearization requires foci and measurements")

        if bogus := [k for (k,v) in dct.items() if isinstance(v,dict)]:
            raise ValueError(f'unknown geometry sections: {bogus}')

        gp = Geometry('geometry', **dct)

        if foci_opts is not None:
            fp = Foci('geometry.foci', **(gp.config|foci_opts))
            gp.foci = fp

        if meas_opts is not None:
            mp = Measurements('geometry.measurements', **(gp.config|meas_opts))
            gp.measurements = mp

        if line_opts is not None:
            lp = Linearize('geometry.linearize', **(gp.config|line_opts))
            gp.linearize = lp

        return gp

        logging.debug(f'  config: geometry.foci')

        if meas_opts is None:
            mp = None
        else:
            mp = Measurements(**(dct|meas_opts))
            logging.debug(f'  config: geometry.measurements')

        lp = dct.pop('linearize', None)
        if lp is None:
            logging.debug(f'  config: no linearization')
        else:
            lp = True
            logging.debug(f'  config: linearize')
            

        return Geometry(fp, mp, lp)

    def create_join_plugins(dct):
        sheets = []
        for name, params in dct.items():
            section = 'join.' + name
            sheets.append(JoinSheet(section, **params))
            logging.debug(f'  config: join {name} {params}')
        return Join(sheets)

    def create_group_plugins(dct):
        sheets = []
        for name, params in dct.items():
            section = 'group.' + name
            sheets.append(GroupSheet(section, **params))
            logging.debug(f'  config: group {name} {params}')
        return Group(sheets)

    if text is not None:
        logging.debug(f'config: initializing from text')
        dct = tomllib.loads(text)
    elif cpath := find_toml_file(fn):
        logging.debug(f'config: reading configuration from {cpath}')
        try:
            with open(cpath, 'rb') as f:
                dct = tomllib.load(f)
        except tomllib.TOMLDecodeError as err:
            logging.error(err)
            raise ValueError(f'Error while parsing {cpath}')
    else:
        raise ValueError(f'initialize_config: specify text or file name')

    plugins.reset()
    err_count = 0
    for name, fields in dct.items():
        match name:
            case 'io': obj = IO(**fields)
            case 'stages': obj = Stages(**fields)
            case 'geometry': obj = create_geometry_plugins(fields)
            case 'join': obj = create_join_plugins(fields)
            case 'group': obj = create_group_plugins(fields)
            case _: 
                logging.error(f'no class for {name}')
                err_count += 1
                continue
        plugins.add_module(name, obj)
        logging.info(f'config: added {name}')

    # Add a default IO module if one was not specified
    if plugins.io is None:
        logging.debug(f'adding default IO plugin')
        plugins.add_module('io', IO())
        
    if err_count:
        raise ModuleNotFoundError(f'config file has {err_count} unknown plugin names')

###
#
# Helper functions
#

def find_toml_file(fn):
    '''
    Helper function for initialize_config.  Looks for the config file
    in known locations.
    '''
    if fn:
        config_path = Path(fn).resolve()
        if not config_path.is_file():
            raise FileNotFoundError(f'init_config: no such file: {config_path}')
        return config_path
    
    config_path = Path.cwd() / DEFAULT_CONFIG_FILE_NAME
    if config_path.is_file():
        return config_path
    
    return None


