#
# Definition of Foci, the Geometry subclass for positions of cells
#

import logging

import geopandas as gp
import numpy as np
import pandas as pd
from shapely.geometry import Point

from .io import fetch_sheet
from .geometry import Geometry
from .plugin import Plugin


class Foci(Geometry):

    fields = {
        'category': 'Surface',
        'index': ['Surpass Object','ID'],
    }

    def __init__(self, section, **kwargs):
        Plugin.__init__(self, self.fields|Geometry.fields, kwargs)
        self.section = section
        self.all_columns = None
        self.position_frame = None

    # @staticmethod
    # def defaults():
    #     return Plugin.defaults("geometry.foci", Foci.fields)

    # def _config(self):
    #     return Plugin.config(self)
    # #     return {p: getattr(self,p) for p in self.fields | GeoBase.fields}

    # config = property(Plugin.config)

    def apply(self, xls):
        '''
        Fetch the position sheet from the XLS file, get the locations of foci,
        return them in a GeoPandas frame.

        Arguments:
            xls: an ExcelFile object
        
        Returns:
            a GeoDataFrame containing unique IDs for each measurement ppint and a Point object with the
            x and y coordinates of the measurement.
        '''
        logging.debug(f'geometry.foci.apply')
        
        pf = fetch_sheet(
            f = xls,
            name = self.sheet_name,
            id_cols = self.index,
            filter = [self.category_column, self.category]
        )
        self.all_columns = pf

        res =  gp.GeoDataFrame({
            'point': [Point(pf.iloc[i][self.x_coord], pf.iloc[i][self.y_coord]) for i in range(len(pf))]
        }).set_index(pf.index).set_geometry('point')

        self.position_frame = res
        return res
    
