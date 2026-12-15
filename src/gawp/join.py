#
# Plugin for joins
#

import logging
import tomllib

import pandas as pd

from .io import fetch_sheet
from .plugin import Plugin, plugins


class JoinSheet(Plugin):

    fields = {
        'sheet_name': '',
        'column': '',
        'category_column': '',
        'category': '',
        'index': '',
    }

    def __init__(self, section, **kwargs):
        super().__init__(self.fields,kwargs)
        for field in ['sheet_name','column']:
            assert getattr(self,field), f'join section is missing a {field} value'
        try:
            for field in ['category_column','category','index']:
                if getattr(self,field) == '':
                    setattr(self,field,getattr(plugins.geometry.foci,field))
                    logging.debug(f'join.{self.sheet_name}.{field} set to default: {getattr(self,field)}')
        except AttributeError as err:
            logging.error(f'Join plugin for "{self.sheet_name}" expecting {field} attribute from geometry.foci')
        self.section = section
        self.all_columns = None
        self.output_frame = None

    def apply(self, xls):
        kwargs = {
            'f': xls,
            'name': self.sheet_name,
            'id_cols': self.index,
        }
        if self.category_column:
            kwargs['filter'] = [self.category_column, self.category]
        df = fetch_sheet(**kwargs)
        self.all_columns = df
        self.output_frame = df[self.column]
        logging.debug(f'  join: added {self.sheet_name}')    
            
        return self.output_frame

class Join(Plugin):

    fields = { }

    def __init__(self, lst):
        '''
        Create a new Join plugin that will add sheets to a position frame.
        '''
        super().__init__({},{})
        self.section = 'join'
        self.sheets = lst
        self.combined_frame = None

    def apply(self, xls):
        '''
        Parse each of the sheets, extract the data columns, return them in a
        single frame.

        Arguments:
            xls:  the spreadsheet file containing the sheets
        '''
        frames = [s.apply(xls) for s in self.sheets]
        self.combined_frame = pd.concat(frames, axis=1)
        return self.combined_frame
    