#
# Plugin for groups
#

import logging
import tomllib

import pandas as pd

from .io import fetch_sheet
from .plugin import Plugin, plugins


class GroupSheet(Plugin):

    fields = {
        'sheet_name': '',
        'column': '',
        'category_column': '',
        'category': '',
        'group': '',
        'aggregation_function': 'count',
        'aggregation_name': '',
        'index': '',
    }

    def __init__(self, section, **kwargs):
        super().__init__(self.fields,kwargs)
        for field in ['sheet_name','column','group','aggregation_function','aggregation_name']:
            assert getattr(self,field), '[group] section is missing a {field} value'
        try:
            for field in ['category_column','category','index']:
                if getattr(self,field) == '':
                    setattr(self,field,getattr(plugins.geometry.foci,field))
                    logging.debug(f'group.{self.sheet_name}.{field} set to default: {getattr(self,field)}')
        except AttributeError as err:
            logging.error(f'Group plugin for "{self.sheet_name}" expecting {field} attribute from geometry.foci')
        self.section = section
        self.all_columns = None
        self.output_frame = None

    def apply(self, xls):

        # Helper function, make a frame from the specified category
        def fetch_rows(category):
            return fetch_sheet(
                f = xls,
                name = self.sheet_name,
                id_cols = self.index,
                filter = [self.category_column, category]
            )

        # fetch the rows that correspond to foci
        data_frame = fetch_rows(self.category)

        # fetch the rows that will be grouped
        grp_frame = fetch_rows(self.group)

        # make the groups
        agg = pd.NamedAgg(column=self.column, aggfunc=self.aggregation_function)
        grouped = grp_frame.groupby(self.column).agg(**{self.aggregation_name: agg})

        # join the groups with the data
        joined = data_frame.join(grouped, on=self.column)

        # save the results; the frame to return is has the same index as the data and one column
        # with the aggregates
        self.all_columns = joined
        self.output_frame = joined[[self.aggregation_name]]
        logging.debug(f'  group: added {self.sheet_name}')   

        return self.output_frame

class Group(Plugin):

    fields = { }

    def __init__(self, lst):
        '''
        Create a new Group plugin.
        '''
        super().__init__({},{})
        self.section = 'group'
        self.sheets = lst
        self.grouped_frame = None

    def apply(self, xls):
        '''
        Create groups in each individual sheet, return them in a single frame.

        Arguments:
            xls:  the spreadsheet file containing the sheets
        '''

        frames = [s.apply(xls) for s in self.sheets]            
        self.grouped_frame = pd.concat(frames, axis=1)
        return self.grouped_frame
    