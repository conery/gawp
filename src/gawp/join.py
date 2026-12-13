#
# Plugin for joins
#

import logging
import tomllib

import pandas as pd

from .io import fetch_sheet
from .plugin import Plugin, plugins


class JoinSheet:

    fields = {
        'sheet_name': '',
        'column': '',
        'category_column': '',
        'category': '',
        'index': '',
    }

    def __init__(self, toml=None, **kwargs):
        if toml:
            dct = tomllib.loads(toml)
            kwargs = dct['join']
        Plugin.__init__(self,JoinSheet.fields,kwargs)
        for field in ['sheet_name','column']:
            assert getattr(self,field), f'join section is missing a {field} value'
        try:
            for field in ['category_column','category','index']:
                if getattr(self,field) == '':
                    setattr(self,field,getattr(plugins.geometry.foci,field))
                    logging.debug(f'join.{self.sheet_name}.{field} set to default: {getattr(self,field)}')
        except AttributeError as err:
            logging.error(f'Join plugin for "{self.sheet_name}" expecting {field} attribute from geometry.foci')

    def _config(self):
        return {p: getattr(self,p) for p in self.fields}

    config = property(_config)

class Join(Plugin):

    def __init__(self, lst):
        '''
        Create a new Join plugin that will add sheets to a position frame.
        '''
        super().__init__({},{})
        self.sheets = lst
        self.combined_frame = None

    @staticmethod
    def defaults():
        return Plugin.defaults("join.x", JoinSheet.fields)

    def apply(self, xls):
        '''
        Parse each of the sheets, extract the data columns, return them in a
        single frame.

        Argumnets:
            xls:  the spreadsheet file containing the sheets
        '''
        frames = []
        for obj in self.sheets:
            kwargs = {
                'f': xls,
                'name': obj.sheet_name,
                'id_cols': obj.index,
            }
            if obj.category_column:
                kwargs['filter'] = [obj.category_column, obj.category]
            df = fetch_sheet(**kwargs)
            frames.append(df[obj.column])
            logging.debug(f'  join: added {obj.sheet_name}')

        self.combined_frame = pd.concat(frames, axis=1)
        return self.combined_frame
    